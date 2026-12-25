"""Compatibilidad con Windows personalizados y estabilidad (sin necesitar Windows)."""
import gzip
import http.client
import io
import json
import logging
import os
import socket
import ssl
import sys
import tempfile
import threading
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import MagicMock, patch

from core import diagnostics, launcher, net, paths, webview_runtime
from ui import web_app
from ui.web_server import BrowserServer


class PathsTests(unittest.TestCase):
    def test_data_dir_skips_unwritable_localappdata(self):
        with tempfile.TemporaryDirectory() as good:
            blocked = Path(good) / 'blocked'
            blocked.write_text('a file, so a folder cannot be created below it')
            env = {'LOCALAPPDATA': str(blocked), 'APPDATA': str(Path(good) / 'roaming')}
            with patch.dict('os.environ', env), patch('core.paths.tempfile.gettempdir', return_value=good):
                folder = paths.data_dir()
            self.assertEqual(folder, Path(good) / 'roaming' / paths.APP_FOLDER)

    def test_system_path_is_repaired_only_on_windows(self):
        with patch.object(paths.sys, 'platform', 'linux'):
            self.assertEqual(paths.ensure_system_path(), [])
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / 'System32' / 'WindowsPowerShell' / 'v1.0').mkdir(parents=True)
            with patch.object(paths.sys, 'platform', 'win32'), \
                    patch.dict('os.environ', {'SystemRoot': root, 'PATH': 'C:\\Tools'}):
                missing = paths.ensure_system_path()
                self.assertIn(str(Path(root) / 'System32' / 'WindowsPowerShell' / 'v1.0'), os.environ['PATH'].split(os.pathsep))
            self.assertTrue(missing)


class NetworkTests(unittest.TestCase):
    def test_certificate_failure_retries_with_bundled_certificates_never_unverified(self):
        error = urllib.error.URLError(ssl.SSLCertVerificationError('CERTIFICATE_VERIFY_FAILED'))
        calls = []

        def fake(request, timeout, context=None):
            calls.append(context)
            if context is None:
                raise error
            return 'ok'

        context = ssl.create_default_context()
        with patch('core.net.urllib.request.urlopen', side_effect=fake), \
                patch('core.net._certifi_context', return_value=context):
            self.assertEqual(net.open_url('request', 5), 'ok')
        self.assertIsNone(calls[0])
        self.assertIs(calls[1], context)
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)

    def test_other_errors_are_not_masked(self):
        with patch('core.net.urllib.request.urlopen', side_effect=urllib.error.URLError('down')), \
                patch('core.net._certifi_context') as certifi:
            with self.assertRaises(urllib.error.URLError):
                net.open_url('request', 5)
            certifi.assert_not_called()

    def test_retry_once_only_for_transient_failures(self):
        attempts = []

        def flaky():
            attempts.append(1)
            if len(attempts) == 1:
                raise ConnectionResetError()
            return 'done'

        with patch('core.net.time.sleep'):
            self.assertEqual(net.retry_once(flaky), 'done')
            fatal = MagicMock(side_effect=ValueError('no retry'))
            with self.assertRaises(ValueError):
                net.retry_once(fatal)
        self.assertEqual(fatal.call_count, 1)

    def test_friendly_messages(self):
        self.assertIn('HTTP 404', net.describe_error(urllib.error.HTTPError('u', 404, 'x', {}, None)))
        self.assertIn('fecha', net.describe_error(urllib.error.URLError(ssl.SSLCertVerificationError('CERTIFICATE_VERIFY_FAILED'))))
        self.assertIn('DNS', net.describe_error(urllib.error.URLError(socket.gaierror())))
        self.assertIn('antivirus', net.describe_error(PermissionError()))
        self.assertIn('corto', net.describe_error(http.client.IncompleteRead(b'')))

    def test_download_retries_a_cut_connection_once(self):
        payload = b'MZ' + b'x' * 30

        class Response(io.BytesIO):
            headers = {'Content-Length': str(len(payload))}
            def __enter__(self):
                return self
            def __exit__(self, *_args):
                self.close()

        responses = [ConnectionResetError('cut'), Response(payload)]

        def fake(*_args, **_kwargs):
            item = responses.pop(0)
            if isinstance(item, Exception):
                raise item
            return item

        with tempfile.TemporaryDirectory() as folder, \
                patch('core.net.urllib.request.urlopen', side_effect=fake), \
                patch('core.launcher.time.sleep'):
            path = launcher._download_to_temp('https://example.invalid/t.exe', folder)
            self.assertEqual(Path(path).read_bytes(), payload)

    def test_http_exceptions_do_not_escape_the_launcher(self):
        tool = {'name': 'Broken', 'path': 'Broken.exe', 'url': 'https://example.invalid/Broken.exe'}
        errors = []
        with tempfile.TemporaryDirectory() as folder, \
                patch.dict('os.environ', {'USERPROFILE': folder}), \
                patch('core.launcher._download_tool', side_effect=http.client.IncompleteRead(b'')):
            ok = launcher.launch_tool('orbdiff', tool, on_error=errors.append)
        self.assertFalse(ok)
        self.assertIn('Broken', errors[0])

    def test_programs_folder_falls_back_when_downloads_is_blocked(self):
        with tempfile.TemporaryDirectory() as folder:
            blocked = Path(folder) / 'Downloads'
            blocked.write_text('file where a folder is expected')
            launcher._ROOT_CACHE.clear()
            with patch.dict('os.environ', {'USERPROFILE': folder, 'LOCALAPPDATA': str(Path(folder) / 'local')}):
                root = launcher.tools_root_directory()
            launcher._ROOT_CACHE.clear()
            self.assertTrue(root.startswith(str(Path(folder) / 'local')))
            self.assertTrue(root.endswith(os.path.join('PsicoseadoSSTool', 'Programs')))


class DownloadResolutionTests(unittest.TestCase):
    class _Response:
        def __init__(self, body, url):
            self._body = io.BytesIO(body)
            self.headers = self
            self._url = url
            self.final_url = url

        def read(self, size=-1):
            return self._body.read(size)

        def get_content_charset(self):
            return 'utf-8'

        def geturl(self):
            return self.final_url

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

    class _Opener:
        def __init__(self, pages, payload):
            self.pages = pages
            self.payload = payload
            self.posted = []

        def open(self, request, timeout=0):
            url = request.full_url
            if request.data:
                self.posted.append(request.data.decode('ascii'))
                return DownloadResolutionTests._Response(json.dumps(self.payload).encode(), url)
            body = self.pages[url]
            return DownloadResolutionTests._Response(body.encode(), url)

    def test_mediafire_advisory_cookie_token_flow(self):
        page = "https://www.mediafire.com/file/nnd6qzjzk2go1yk/file.exe/file"
        redirect = "/download/file/abc/security_token=token123"
        token_page = "https://www.mediafire.com" + redirect
        token = 'b' * 72
        pages = {
            page: f"<script>window.location.href = '{redirect}';</script>",
            token_page: (
                f'<div id="deferredDownloadButton" data-security-token="{token}"></div>'
                "<script>download({pass: 'e7ff9'});</script>"
            ),
        }
        download_url = 'https://download1654.mediafire.com/abc/file.exe'
        opener = self._Opener(pages, {'result': 'success', 'status': 'success',
                                      'download_url': download_url})
        with patch('core.launcher._mediafire_cookie_opener', return_value=opener):
            source = launcher._resolve_mediafire_request(page)
        self.assertEqual(source.url, download_url)
        self.assertEqual(source.data, {'pass': 'e7ff9'})
        self.assertEqual(opener.posted, ['security_token=' + token])

    def test_mediafire_form_data_only_uses_real_download_consent(self):
        page = ("<!-- example: handleDeferredDownload({malware_consent: '1'}) -->"
                "window.handleDeferredDownload('u', 'e', {pass: 'abc123'});")
        self.assertEqual(launcher._mediafire_form_data(page), {'pass': 'abc123'})

    def test_mediafire_rejects_unexpected_download_host_and_repair_loop(self):
        with self.assertRaises(launcher.ToolDownloadError):
            launcher._validate_mediafire_download_url('https://example.com/file.exe')
        with self.assertRaises(launcher.ToolDownloadError):
            launcher._validate_mediafire_download_url(
                'https://www.mediafire.com/download_repair.php?x=1'
            )

    def test_mediafire_direct_button_still_works(self):
        page = 'https://www.mediafire.com/file/abc/file.exe/file'
        pages = {page: '<a id="downloadButton" href="https://download1.mediafire.com/abc/file.exe">x</a>'}
        opener = self._Opener(pages, {})
        with patch('core.launcher._mediafire_cookie_opener', return_value=opener):
            self.assertEqual(
                launcher._resolve_mediafire_url(page),
                'https://download1.mediafire.com/abc/file.exe',
            )

    def test_gzip_tool_is_decompressed_before_install(self):
        payload = b'MZ' + b'x' * 64
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'velociraptor.exe.gz'
            with gzip.open(archive, 'wb') as output:
                output.write(payload)
            target = Path(folder) / 'tools' / 'nirsoft' / 'Velociraptor.exe'
            tool = {'name': 'Velociraptor', 'path': 'Velociraptor.exe', 'gzip': True,
                    'url': 'https://example.test/velociraptor.exe.gz'}
            with patch('core.launcher._download_to_temp', return_value=str(archive)):
                result = launcher._download_tool('nirsoft', tool, str(target))
            self.assertEqual(result, str(target))
            self.assertEqual(target.read_bytes(), payload)

    def test_invalid_gzip_reports_a_clear_error(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'broken.exe.gz'
            archive.write_bytes(b'not a gzip file')
            with self.assertRaises(launcher.ToolDownloadError) as ctx:
                launcher._decompress_gzip(str(archive), folder)
            self.assertIn('GZIP', str(ctx.exception))
            self.assertEqual(list(Path(folder).glob('.sstool-gzip-*')), [])

    def test_failed_single_file_update_keeps_the_previous_copy(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / 'tools' / 'nirsoft' / 'MftParser.exe'
            target.parent.mkdir(parents=True)
            original = b'MZ' + b'good' * 16
            target.write_bytes(original)
            tool = {
                'name': 'MftParser',
                'path': 'MftParser.exe',
                'url': 'https://example.test/MftParser.exe',
                'always_download': True,
            }
            launcher._write_install_marker(str(target), tool)
            broken = Path(folder) / 'broken.tmp'
            broken.write_bytes(b'not an executable')
            with patch('core.launcher._download_to_temp', return_value=str(broken)):
                with self.assertRaises(launcher.ToolDownloadError):
                    launcher._download_tool('nirsoft', tool, str(target))
            self.assertEqual(target.read_bytes(), original)
            self.assertEqual(
                launcher._previous_install(str(target), tool), str(target)
            )

    def test_ftk_archive_installs_into_its_own_folder(self):
        import zipfile
        payload = b'MZ' + b'f' * 64
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'ftk.zip'
            with zipfile.ZipFile(archive, 'w') as z:
                z.writestr('Exterro_FTK_Imager_(x64).exe', payload)
                z.writestr('readme.txt', 'x')
            target = Path(folder) / 'tools' / 'nirsoft' / 'FTK Imager' / 'Exterro_FTK_Imager_(x64).exe'
            tool = {'name': 'FTK Imager', 'path': 'FTK Imager/Exterro_FTK_Imager_(x64).exe',
                    'archive': True, 'url': 'https://example.test/ftk.zip'}
            with patch('core.launcher._download_to_temp', return_value=str(archive)):
                result = launcher._download_tool('nirsoft', tool, str(target))
            self.assertEqual(result, str(target))
            self.assertEqual(target.read_bytes(), payload)
            self.assertTrue((target.parent / 'readme.txt').is_file())


class RuntimeTests(unittest.TestCase):
    def test_detection_is_a_noop_outside_windows(self):
        self.assertTrue(webview_runtime.detect())
        self.assertEqual(webview_runtime.ensure_runtime(), 'webview')

    def test_missing_runtime_declined_opens_browser_mode(self):
        with patch.object(webview_runtime, 'detect', return_value=False), \
                patch.object(webview_runtime, '_ask_install', return_value=False):
            self.assertEqual(webview_runtime.ensure_runtime(), 'browser')

    def test_missing_runtime_installed_uses_native_window(self):
        with patch.object(webview_runtime, 'detect', return_value=False), \
                patch.object(webview_runtime, '_ask_install', return_value=True), \
                patch.object(webview_runtime, 'install_runtime', return_value=True):
            self.assertEqual(webview_runtime.ensure_runtime(), 'webview')

    def test_unsigned_bootstrapper_is_never_executed(self):
        class Response(io.BytesIO):
            def __enter__(self):
                return self
            def __exit__(self, *_a):
                self.close()
        data = b'MZ' + b'0' * (webview_runtime.MIN_BOOTSTRAPPER + 10)
        with patch.object(webview_runtime.net, 'open_url', return_value=Response(data)), \
                patch.object(webview_runtime, '_microsoft_signature_valid', return_value=False), \
                patch.object(webview_runtime.subprocess, 'run') as run:
            self.assertFalse(webview_runtime.install_runtime())
            run.assert_not_called()

    def test_portable_runtime_next_to_the_exe_is_detected(self):
        with tempfile.TemporaryDirectory() as base:
            runtime = Path(base) / 'WebView2Runtime' / '120.0'
            runtime.mkdir(parents=True)
            (runtime / 'msedgewebview2.exe').write_bytes(b'MZ')
            fake_main = str(Path(base) / 'main.py')
            with patch.object(webview_runtime, 'is_windows', return_value=True), \
                    patch.object(webview_runtime.sys, 'argv', [fake_main]), \
                    patch.dict('os.environ', {}, clear=False):
                os.environ.pop('WEBVIEW2_BROWSER_EXECUTABLE_FOLDER', None)
                self.assertTrue(webview_runtime.detect())
                self.assertEqual(os.environ['WEBVIEW2_BROWSER_EXECUTABLE_FOLDER'], str(runtime))
                os.environ.pop('WEBVIEW2_BROWSER_EXECUTABLE_FOLDER', None)


class PageTests(unittest.TestCase):
    def test_gui_background_is_a_fixed_black_layer(self):
        page = web_app.document()
        self.assertIn('id="sstool-background"', page)
        self.assertIn('position:fixed', page.split('sstool-background')[1])
        self.assertIn('background:#000', page)
        self.assertIn('body::before', page)

    def test_animated_network_background_and_gray_secondary_theme(self):
        page = web_app.document()
        self.assertIn('id="sstool-network"', page)
        self.assertIn('id="sstool-network-js"', page)
        self.assertIn('#sstool-network{position:fixed', page)
        self.assertIn('pointer-events:none', page.split('id="sstool-network-theme"')[1])
        network = page.split('id="sstool-network-js"')[1].split('</script>')[0]
        self.assertIn('raf=requestAnimationFrame(frame)', network)
        self.assertIn('document.hidden', network)
        self.assertIn("root.classList.contains('no-animations')", network)
        self.assertIn('new MutationObserver(sync)', network)
        self.assertIn("attributeFilter:['class']", network)
        self.assertIn('cancelAnimationFrame(raf)', network)
        self.assertNotIn('prefers-reduced-motion', network)
        self.assertIn('step(dt)', network)
        self.assertIn('html.no-animations #intro-frame{display:none!important}', page)
        theme = page.split('id="sstool-network-theme"')[1].split('</style>')[0]
        self.assertIn('--blue:#2e2f34', theme)
        self.assertIn('--blue2:#85868c', theme)
        self.assertIn('--bg:#000;', theme)
        self.assertIn('--panel:rgba(0,0,0,.62)', theme)
        self.assertIn("ctx.fillStyle='#000000'", page)
        self.assertNotIn('#1b3590', theme)
        self.assertNotIn('rgba(42,76,191', theme)
        self.assertIn('background:transparent!important', theme)

    def test_brand_has_one_santa_hat_over_both_s(self):
        page = web_app.document()
        brand_html = page.split('<span class="brand-name">', 1)[1].split('</span>', 1)[0]
        self.assertEqual(brand_html.count('<svg class="santa-hat"'), 1)
        self.assertNotIn('hat-1', brand_html)
        self.assertNotIn('hat-2', brand_html)
        self.assertTrue(brand_html.endswith('SSTool+'))
        self.assertIn('fill="#c62828"', page)
        self.assertIn('fill="#f8f8f8"', page)
        self.assertIn('.brand-name .santa-hat{position:absolute;top:-11px;left:-2px;width:23px;height:17px', page)
        self.assertIn('<rect x=".8" y="17.6" width="32.4" height="6.4" rx="3.2"', page)

    def test_category_descriptions_match_requested_metadata(self):
        page = web_app.document()
        for snippet in (
            "orbdiff:{en:'Tools made by Orbdiff - github.com/Orbdiff'",
            "detect_ac:{en:'Tools made by detect.ac - detect.ac'",
            "redlotus:{en:'Tools made by Spokwn - github.com/Spokwn'",
            "vigil:{en:'Tools made by Inkenal - github.com/Inkenal'",
            "dma_faker:{en:'Tools made to detect DMA & Fakers - multiple creators'",
            "nirsoft_utilities:{en:'Tools made by NirSoft - Nirsoft.net'",
            "ericzimmerman:{en:'Tools made by Eric Zimmerman - github.com/EricZimmerman'",
            "scripts:{en:'Multi purpose .ps1 scripts made by multiple creators - DFIR analysis'",
            "sysinternals:{en:'Tools made by Mark Russinovich - https://learn.microsoft.com/en-us/sysinternals/'",
            "nirsoft:{en:'Multi purpose tools made by multiple creators - DFIR analysis'",
            "websites:{en:'Multi purpose websites made by multiple creators - DFIR & Other things Analysis'",
        ):
            self.assertIn(snippet, page)

    def test_sidebar_removes_category_counts_ctrl_f_hint_and_header(self):
        page = web_app.document()
        for gone in ('class="tab-count"', '.tab-count{', 'class="side-head"', 'class="side-count"',
                     'id="cat-count"', 'id="side-title"', 'class="search-hint"', 'Ctrl+F'):
            self.assertNotIn(gone, page)
        self.assertIn('placeholder="Search every tool…"', page)
        self.assertIn('id="settings-btn"', page)

    def test_brand_and_settings_use_monochrome_motion(self):
        page = web_app.document()
        motion = page.split('id="sstool-mono-motion"')[1].split('</style>')[0]
        theme = page.split('id="sstool-network-theme"')[1].split('</style>')[0]
        self.assertIn('#000000', motion)
        self.assertIn('#cfcfd6', motion)
        self.assertIn('#settings-btn .nav-label', motion)
        brand_rule = next(line for line in motion.splitlines() if line.startswith('#settings-btn .nav-label'))
        self.assertNotIn('#fff', brand_rule.lower())
        self.assertNotIn('#22d3ee', brand_rule)
        self.assertIn('settings-gray-sweep', motion)
        self.assertIn('settings-gear-pulse', motion)
        self.assertIn('html.no-animations #settings-btn', motion)
        self.assertIn('html.low-effects #settings-btn', motion)
        self.assertNotIn('#ffffff', theme)
        self.assertNotIn('#e6e6ea', theme)

    def test_ascii_intro_is_grayscale(self):
        page = web_app.document()
        intro_css = page.split('id="sstool-intro-terminal"')[1].split('</style>')[0]
        for old in ('#22d3ee', '#7dd3fc', '#7fb6cc', '#eaf8ff', '#5f8fa6', '#8fd6ee', '#b6e6f8'):
            self.assertNotIn(old, intro_css)
        self.assertIn('--it-ink:#f2f2f4', intro_css)
        self.assertIn('--it-aqua:#b8b8be', intro_css)
        pal = page.split('const PAL=[')[1].split('];')[0]
        for old in ('#1f4fc4', '#2f6bff', '#4f86ff', '#86b0ff', '#b6d2ff', '#e2a56a',
                    '80,170,230', '160,215,255'):
            self.assertNotIn(old, pal)
        self.assertIn("'#2f3036'", pal)
        self.assertIn("'#ffffff'", pal)
        skip = page.split('id="oceanica-skip-intro"')[1].split('</style>')[0]
        for old in ('#7fb6cc', '#22d3ee', '#eaf8ff', '34,211,238'):
            self.assertNotIn(old, skip)

    def test_gui_background_is_black_and_replaces_starfield(self):
        normal = web_app.document()
        safe = web_app.document(safe=True)
        self.assertIn('id="sstool-background"', normal)
        self.assertIn('body::before', normal)
        self.assertNotIn('function createAscii(', normal)
        self.assertNotIn('class="gui-ocean-video"', normal)
        self.assertNotIn('__sstoolStarfield', normal)
        self.assertNotIn('sstool-stars', normal)
        self.assertNotIn('__sstoolStarfield', safe)
        self.assertIn('background:#000!important', normal)

    def test_brand_tag_side_footer_status_center_and_discord_are_removed(self):
        page = web_app.document()
        self.assertNotIn('class="brand-tag"', page)
        self.assertIn('class="side-foot"', page)
        self.assertIn('id="settings-btn"', page)
        self.assertNotIn('class="status-center"', page)
        self.assertNotIn('class="discord-float"', page)
        self.assertNotIn('id="discord-btn"', page)
        self.assertNotIn('discord.gg', page)

    def test_safe_mode_skips_intro_and_effects(self):
        self.assertNotIn('finishIntro()}catch', web_app.document())
        safe = web_app.document(safe=True)
        self.assertIn('try{finishIntro()}catch', safe)
        self.assertIn('window.SSToolSafeMode=true', safe)

    def test_intro_has_watchdog_for_missing_codecs(self):
        self.assertIn('setTimeout(finishIntro,13000)', web_app.document())

    def test_intro_canvas_and_deep_ocean_background_are_packaged(self):
        page = web_app.document()
        self.assertIn('class="it-water"', page)
        self.assertIn('id="sstool-background"', page)
        self.assertIn('id="intro-sea"', page)
        self.assertIn('id="intro-canvas"', page)
        self.assertIn('createDeepOcean(', page)

    def test_intro_koi_has_no_rectangular_panel_and_is_frame_limited(self):
        page = web_app.document()
        self.assertNotIn('.it-art:before', page)
        self.assertNotIn('.it-art:after', page)
        self.assertNotIn('filter:drop-shadow(0 0 26px', page)
        self.assertIn('if(lastDraw&&now-lastDraw<(calm?50:30))return;', page)

    def test_prepare_page_writes_template(self):
        with tempfile.TemporaryDirectory() as folder:
            page, text = web_app._prepare_page(Path(folder), safe=False)
            self.assertTrue(page.is_file())
            self.assertEqual(page, Path(folder) / 'interface.html')
            self.assertIn('id="sstool-background"', text)
            self.assertFalse((Path(folder) / 'background.jpg').exists())

    def test_failed_previous_start_enables_safe_mode_and_cleans_profile(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            safe, flag = web_app._begin_start(folder, False)
            self.assertFalse(safe)
            (folder / 'WebView2').mkdir()
            safe, flag = web_app._begin_start(folder, False)  # la marca seguia ahi
            self.assertTrue(safe)
            self.assertFalse((folder / 'WebView2').exists())
            web_app._clear_flag(flag)
            safe, _flag = web_app._begin_start(folder, False)
            self.assertFalse(safe)

    def test_native_window_failure_before_load_switches_to_browser(self):
        with tempfile.TemporaryDirectory() as folder, \
                patch.dict('os.environ', {'LOCALAPPDATA': folder}), \
                patch.object(web_app, '_run_webview', side_effect=RuntimeError('no WebView2')), \
                patch.object(web_app, '_run_browser') as browser:
            web_app.run([])
        browser.assert_called_once()

    def test_forced_browser_mode_never_touches_native_window(self):
        with tempfile.TemporaryDirectory() as folder, \
                patch.dict('os.environ', {'LOCALAPPDATA': folder}), \
                patch.object(web_app, '_run_webview') as native, \
                patch.object(web_app, '_run_browser') as browser:
            web_app.run(['--browser'])
        native.assert_not_called()
        browser.assert_called_once()


class BrowserServerTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.bridge = web_app.Bridge()
        self.server = BrowserServer(self.bridge, '<!doctype html><html><head></head><body>hi</body></html>')
        self.thread = threading.Thread(target=self.server._httpd.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server._httpd.shutdown()
        self.server._httpd.server_close()
        self.folder.cleanup()

    def request(self, method, path, body=None, headers=None, host=None):
        connection = http.client.HTTPConnection('127.0.0.1', self.server.port, timeout=5)
        merged = {'Host': host or f'127.0.0.1:{self.server.port}'}
        merged.update(headers or {})
        connection.request(method, path, body=body, headers=merged)
        response = connection.getresponse()
        data = response.read()
        connection.close()
        return response.status, data, response

    def rpc(self, method, args, token=None):
        body = json.dumps({'m': method, 'a': args})
        headers = {'Content-Type': 'application/json', 'X-SSTool-Token': self.server.token if token is None else token}
        return self.request('POST', '/rpc', body, headers)

    def test_page_requires_token_and_injects_bridge_shim(self):
        self.assertEqual(self.request('GET', '/')[0], 403)
        self.assertEqual(self.request('GET', '/?t=wrong')[0], 403)
        status, data, response = self.request('GET', f'/?t={self.server.token}')
        self.assertEqual(status, 200)
        self.assertIn(b'window.pywebview', data)
        policy = response.getheader('Content-Security-Policy')
        self.assertIn('default-src', policy)
        self.assertIn('font-src data:', policy)

    def test_dns_rebinding_host_is_rejected(self):
        self.assertEqual(self.request('GET', f'/?t={self.server.token}', host='evil.example')[0], 403)
        self.assertEqual(self.rpc('ping', [])[0], 200)
        status, _data, _r = self.request('POST', '/rpc', '{}', {'X-SSTool-Token': self.server.token}, host='evil.example')
        self.assertEqual(status, 403)

    def test_rpc_needs_token_and_only_launches_catalogued_tools(self):
        self.assertEqual(self.rpc('ping', [], token='bad')[0], 403)
        status, data, _r = self.rpc('launch', ['C:\\Windows\\System32\\calc.exe'])
        self.assertEqual(status, 200)
        self.assertFalse(json.loads(data)['r']['accepted'])
        self.assertEqual(self.rpc('os_system', ['calc'])[0], 500)

    def test_body_limit_and_bad_json(self):
        headers = {'Content-Type': 'application/json', 'X-SSTool-Token': self.server.token}
        self.assertEqual(self.request('POST', '/rpc', 'x' * 5000, headers)[0], 413)
        self.assertEqual(self.request('POST', '/rpc', 'not json', headers)[0], 400)

    def test_only_page_and_rpc_are_served_and_close_stops_the_server(self):
        self.assertEqual(self.request('GET', '/background.jpg')[0], 404)
        self.assertEqual(self.request('GET', '/secret.txt')[0], 404)
        self.assertEqual(self.rpc('window_control', ['minimize'])[0], 200)
        self.assertFalse(self.server.stop.is_set())
        self.assertEqual(self.rpc('window_control', ['close'])[0], 200)
        self.assertTrue(self.server.stop.wait(2))

    def test_window_controls_without_native_window_do_not_crash(self):
        self.assertFalse(web_app.Bridge().window_control('maximize'))


class DiagnosticsTests(unittest.TestCase):
    def test_log_file_and_hooks_are_installed_once(self):
        old_hook, old_thread_hook = sys.excepthook, threading.excepthook
        logger = diagnostics.get_logger()
        handlers = list(logger.handlers)
        diagnostics._configured = False
        try:
            with tempfile.TemporaryDirectory() as folder, patch.dict('os.environ', {'LOCALAPPDATA': folder}):
                diagnostics.setup_logging()
                logger.error('probe-line')
                for handler in logger.handlers:
                    handler.flush()
                text = (Path(folder) / paths.APP_FOLDER / 'sstool.log').read_text(encoding='utf-8')
                self.assertIn('probe-line', text)
                self.assertIsNot(sys.excepthook, old_hook)
                for handler in list(logger.handlers):
                    handler.close()
                    logger.removeHandler(handler)
                # Windows no deja borrar la carpeta con el log nativo abierto.
                import faulthandler
                faulthandler.disable()
                if diagnostics._fault_file:
                    diagnostics._fault_file.close()
                    diagnostics._fault_file = None
        finally:
            sys.excepthook, threading.excepthook = old_hook, old_thread_hook
            logger.handlers[:] = handlers
            diagnostics._configured = True
            if diagnostics._fault_file:
                import faulthandler
                faulthandler.disable()
                diagnostics._fault_file.close()
                diagnostics._fault_file = None


if __name__ == '__main__':
    unittest.main()
