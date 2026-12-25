import unittest
from unittest.mock import Mock, patch
from ui.web_app import Bridge, catalogue, document
from core.data import CATEGORIES


class WebTests(unittest.TestCase):
    def test_intro_keeps_header_visible_and_has_exit_fallback(self):
        page = document()
        self.assertIn('id="intro-canvas"', page)
        self.assertIn('setTimeout(finishIntro,300)', page)
        self.assertNotIn('FORENSIC TOOLKIT', page)
        self.assertIn('setTimeout(finishIntro,13000)', page)
        self.assertIn('.app.intro-waiting{opacity:1;pointer-events:auto}', page)
        self.assertNotIn('class="app intro-waiting" inert', page)
        other = next(c for c in CATEGORIES if c['id'] == 'nirsoft')
        self.assertNotIn('USB Deview', [t['name'] for t in other['tools']])

    def test_intro_exit_is_a_plain_fade_without_the_extra_ring(self):
        page = document()
        self.assertNotIn('intro-ring', page)
        self.assertNotIn('clip-path:circle', page)
        self.assertIn('#intro-frame.leaving{opacity:0', page)
        self.assertIn("lite?350:520", page)

    def test_intro_shows_click_to_skip_and_is_clickable(self):
        page = document()
        self.assertIn('id="oceanica-skip-intro"', page)
        self.assertIn("content:'Click to skip....'", page)
        self.assertIn(
            '#intro-frame #intro-bar,#intro-frame #intro-pct{display:none!important}',
            page,
        )
        self.assertIn("frame.addEventListener('click', skip)", page)
        self.assertIn('introPainted = true', page)
        self.assertIn("typeof finishIntro === 'function'", page)

    def test_requested_moves_and_script_commands(self):
        other = next(c for c in CATEGORIES if c['id'] == 'nirsoft')
        names = [t['name'] for t in other['tools']]
        self.assertNotIn('PJ Cheat Scanner Lite', names)
        self.assertNotIn('Jumplens', names)
        self.assertLess(names.index('Velociraptor'), names.index('FTK Imager'))
        for removed in ('Siege', 'Eventvwr', 'ConsoleHostHistory', 'VirusTotal',
                        'Luyten', 'PJ Cheat Scanner Lite', 'Jumplens',
                        'HateFileless (HateTools)', 'AstralChecker (HateTools)',
                        "Critical's Carve"):
            self.assertNotIn(removed, names)
        scripts = next(c for c in CATEGORIES if c['id'] == 'scripts')
        by_name = {t['name']: t for t in scripts['tools']}
        for removed in ('Signatures', 'Real Doomsday Detector', 'Lilith DoomsDay Finder',
                        'VPN Detector', 'Journal Deleted Detector', 'Pca-Files',
                        'DoomsDayDetector', 'AnyDesk (Spokwn)', 'RedLotus BAM', 'Signatures (Spokwn)',
            'Spokwn-Collect (Lilith)', 'IHateScreenSharing (Lilith)', 'BAM Parser Script',
            'Prefetch Integrity', 'Nicc Services Checker', 'PureIntent BAM',
            'SSITA Process Info', 'Streams (Spokwn)', 'Lilith Script', 'ShellSearch',
            'LogFileParser', 'RedLotus Mod Analyzer', 'ChangeReg (HateTools)',
            'Browser Checker', 'Sakura Scanner', 'JVM Fucker (Roxi)'):
            self.assertNotIn(removed, by_name)
        for t in (by_name['Class Loader Dump'],):
            self.assertTrue(t['run_as_admin'])
            self.assertTrue(t['cmd_command'].startswith('powershell '))
            self.assertNotIn('https\\:', t['cmd_command'])
        self.assertEqual(
            by_name['PsicoChecker']['cmd_command'],
            'powershell -NoProfile -ExecutionPolicy Bypass -Command "iex (irm '
            "'https://raw.githubusercontent.com/Psicosiadov2/Script/main/PsicoChecker.ps1')\"",
        )

    def test_nirsoft_archives_have_unique_admin_actions(self):
        category = next(c for c in CATEGORIES if c['id'] == 'nirsoft_utilities')
        self.assertEqual(len(category['tools']), 19)
        self.assertEqual(len({t['path'] for t in category['tools']}), 19)
        for t in category['tools']:
            self.assertTrue(t['archive'])
            self.assertTrue(t['run_as_admin'])
            self.assertTrue(t['url'].startswith('https://www.nirsoft.net/utils/'))
            self.assertTrue(t['url'].endswith('.zip'))
            self.assertEqual(Bridge()._tools[t['id']][1]['name'], t['name'])

    def test_spokwn_additions_keep_existing_ids_and_admin_launch(self):
        category = next(c for c in CATEGORIES if c['label'] == 'Spokwn')
        tools = {t['name']: t for t in category['tools']}
        self.assertEqual(len(tools), 11)
        self.assertEqual(tools['ReplaceParser']['id'], 'redlotus:new0')
        self.assertEqual(tools['JournalTrace']['id'], 'redlotus:0')
        self.assertEqual(tools['KernelDumpTool']['id'], 'redlotus:1')
        for name in ('BAMParser', 'PrefetchParser', 'BAMDeletedKeys', 'ActivitiesCache', 'PathsParser', 'ProcessParser', 'PcaSvcExecuted'):
            self.assertTrue(tools[name]['run_as_admin'])
            self.assertTrue(tools[name]['url'].startswith('https://github.com/spokwn/'))
        self.assertNotIn('Espouken Tool', tools)

    def test_desktop_starts_movable_with_explicit_title_drag_region(self):
        import tempfile
        from ui.web_app import run
        from unittest.mock import MagicMock
        fake = MagicMock()
        fake.settings = {}
        with tempfile.TemporaryDirectory() as folder:
            with patch.dict('sys.modules', {'webview': fake}), patch.dict('os.environ', {'LOCALAPPDATA': folder}):
                run()
        self.assertFalse(fake.create_window.call_args.kwargs['fullscreen'])
        self.assertTrue(fake.create_window.call_args.kwargs['frameless'])
        self.assertEqual(fake.settings['DRAG_REGION_SELECTOR'], '.pywebview-drag-region')
        self.assertTrue(fake.settings['DRAG_REGION_DIRECT_TARGET_ONLY'])

    def test_relocated_cards_keep_their_original_actions(self):
        bridge = Bridge()
        cards = [t for c in catalogue() for t in c['tools']]
        self.assertEqual(len({t['id'] for t in cards}), 168)
        for card in cards:
            self.assertEqual(bridge._tools[card['id']][1]['name'], card['name'])
        other = next(c for c in catalogue() if c['id'] == 'nirsoft')
        other_names = [t['name'] for t in other['tools']]
        self.assertIn('P1AE Scanner', other_names)
        for removed in ('Siege', 'Eventvwr', 'ConsoleHostHistory', 'VirusTotal'):
            self.assertNotIn(removed, other_names)
        self.assertNotIn('nirsoft:new0', bridge._tools)
        self.assertNotIn('sorted', [c['id'] for c in catalogue()])

    def test_progress_is_bounded_and_does_not_wait_for_renderer(self):
        bridge = Bridge()
        bridge._window = Mock()
        for n in range(1000):
            bridge._emit(dict(id='orbdiff:0', kind='progress', percent=n))
        bridge._emit(dict(id='orbdiff:0', kind='done', ok=True))
        self.assertEqual(bridge.poll_events(), [dict(id='orbdiff:0', kind='progress', percent=999), dict(id='orbdiff:0', kind='done', ok=True)])
        self.assertEqual(bridge.poll_events(), [])
        bridge._window.evaluate_js.assert_not_called()

    def test_worker_limit_and_failed_thread_recovery(self):
        bridge = Bridge()
        with patch('ui.web_app.threading.Thread'):
            self.assertTrue(bridge.launch('orbdiff:0')['accepted'])
            self.assertTrue(bridge.launch('orbdiff:1')['accepted'])
            self.assertFalse(bridge.launch('orbdiff:2')['accepted'])
        bridge = Bridge()
        with patch('ui.web_app.threading.Thread') as worker:
            worker.return_value.start.side_effect = RuntimeError('no resources')
            self.assertFalse(bridge.launch('orbdiff:0')['accepted'])
            self.assertFalse(bridge._busy)
            self.assertFalse(bridge._until)

    def test_social_buttons_open_requested_profiles(self):
        page = document()
        self.assertNotIn('id="language"', page)
        self.assertIn('id="author"', page)
        self.assertNotIn('id="github"', page)
        bridge = Bridge()
        with patch('ui.web_app.webbrowser.open_new_tab', return_value=True) as open_tab:
            bridge.open_link('github')
            open_tab.assert_called_with('https://github.com/ps1coseado')
            bridge.open_link('discord')
            open_tab.assert_called_with('https://discord.gg/bhD5sheFf4')
            self.assertFalse(bridge.open_link('releases'))

    def test_logo_click_opens_author_github(self):
        page = document()
        self.assertIn('author.onclick', page)
        self.assertNotIn('brand-logo', page)
        self.assertIn("api.open_link('github')", page)
        self.assertIn('https://github.com/ps1coseado', page)

    def test_other_tools_additions(self):
        category = next(c for c in CATEGORIES if c['id'] == 'nirsoft')
        tools = {t['name']: t for t in category['tools']}
        expected = {
            'Disk Drill': 'nirsoft:new15',
            'Hollows Hunter': 'nirsoft:new16',
            'Magnet RAM Capture': 'nirsoft:new17',
            'JarSentinel': 'nirsoft:new19',
        }
        for name, tool_id in expected.items():
            self.assertEqual(tools[name]['id'], tool_id)
        self.assertEqual(
            tools['Disk Drill']['url'],
            'https://win.cleverfiles.com/disk-drill-win.exe',
        )
        self.assertEqual(
            tools['Hollows Hunter']['url'],
            'https://github.com/hasherezade/hollows_hunter/releases/download/v0.4.1.1/hollows_hunter32.exe',
        )
        self.assertEqual(
            tools['Magnet RAM Capture']['browser_url'],
            'https://www.magnetforensics.com/resources/magnet-ram-capture/',
        )
        self.assertNotIn('url', tools['Magnet RAM Capture'])
        self.assertEqual(
            tools['JarSentinel']['url'],
            'https://github.com/ScaanSs/JarSentinel/releases/download/v1.4.1/JarSentinel-1.4.1.exe',
        )
        self.assertEqual(tools['JarSentinel']['path'], 'JarSentinel-1.4.1.exe')
        self.assertNotIn('runner', tools['JarSentinel'])
        cards = {
            t['id']: t
            for c in catalogue() if c['id'] == 'nirsoft'
            for t in c['tools']
        }
        self.assertEqual(len(cards), 26)
        self.assertEqual(cards['nirsoft:new19']['kind'], 'exe')
        self.assertIn(
            'JD-GUI-style Java decompiler',
            cards['nirsoft:new19']['descriptions']['en'],
        )
        self.assertIn(
            'Decompilador Java estilo JD-GUI',
            cards['nirsoft:new19']['descriptions']['es'],
        )

    def test_jar_runner_uses_compatible_java(self):
        import os
        import tempfile
        import zipfile
        from unittest.mock import patch
        from core import launcher
        with tempfile.TemporaryDirectory() as folder:
            jar = os.path.join(folder, 'JarSentinel.jar')
            with zipfile.ZipFile(jar, 'w') as archive:
                archive.writestr(
                    'META-INF/MANIFEST.MF',
                    'Manifest-Version: 1.0\nMain-Class: jarsentinel.Launcher\n',
                )
            launcher._validate_jar(jar)
            with patch.object(launcher, '_java_executable', return_value=r'C:\Java\bin\javaw.exe'):
                self.assertEqual(
                    launcher._tool_command(jar, {'runner': 'java'}),
                    [r'C:\Java\bin\javaw.exe', '-jar', jar],
                )
            bad = os.path.join(folder, 'bad.jar')
            with open(bad, 'wb') as handle:
                handle.write(b'not a jar')
            with self.assertRaises(launcher.ToolDownloadError):
                launcher._validate_jar(bad)

    def test_search_heading_uses_matching_category_and_brand_animates(self):
        page = document()
        self.assertIn('function searchCategory()', page)
        self.assertIn('const cat=searchCategory()||catalogue.find(c=>c.id===selected)||catalogue[0];', page)
        self.assertNotIn("titleEl.textContent=query||", page)
        self.assertIn('brand-name', page)
        self.assertNotIn('class="brand-caret"', page)
        self.assertIn('brand-glow', page)
        # Motion is controlled by the app's own setting. The OS "best
        # performance" switch must not silently disable every animation.
        self.assertNotIn('@media(prefers-reduced-motion', page)
        self.assertNotIn('@media (prefers-reduced-motion', page)
        self.assertIn('SSToolCardsReveal', page)

    def test_spokwn_journal_uses_permanent_download(self):
        category = next(c for c in CATEGORIES if c['label'] == 'Spokwn')
        tool = next(t for t in category['tools'] if t['name'] == 'JournalTrace')
        self.assertEqual(tool['url'], 'https://github.com/spokwn/JournalTrace/releases/download/1.2/JournalTrace.exe')
        self.assertTrue(tool['run_as_admin'])

    def test_toolbar_is_above_categories(self):
        html = document()
        self.assertLess(html.index('<header class="titlebar pywebview-drag-region"'), html.index('<nav class="nav"'))
        self.assertEqual(html.count('id="search"'), 1)

    def test_original_intro_is_embedded(self):
        html = document()
        self.assertIn('id="intro-frame"', html)
        self.assertIn('intro-canvas', html)
        self.assertNotIn('__INTRO_IMAGE__', html)
        self.assertIn('class="app intro-waiting"', html)

    def test_monochrome_theme(self):
        html = document()
        self.assertNotIn('<footer', html)
        self.assertIn('accent-color:var(--yellow)', html)

    def test_embedded_catalogue_matches_the_app_catalogue(self):
        import json
        import re
        page = document()
        match = re.search(r"const catalogue=(\[.*?\]);\s*const categoryImages", page, re.S)
        self.assertIsNotNone(match)
        self.assertEqual(json.loads(match.group(1)), catalogue())

    def test_complete_catalogue(self):
        items = catalogue()
        self.assertEqual(sum(len(c['tools']) for c in items), 168)
        self.assertEqual(len(items), 13)
        for old, new in zip(CATEGORIES, items):
            self.assertEqual([t['name'] for t in old['tools']], [t['name'] for t in new['tools']])
            self.assertEqual([t['desc'] for t in old['tools']], [t['descriptions']['en'] for t in new['tools']])

    def test_catalogue_labels_executables_and_powershell_scripts(self):
        cards = {t['id']: t for c in catalogue() for t in c['tools']}
        self.assertEqual(cards['orbdiff:0']['kind'], 'exe')
        self.assertEqual(cards['scripts:0']['kind'], 'ps1')
        self.assertEqual(sum(1 for t in cards.values() if t['kind'] == 'ps1'), 23)
        self.assertEqual(sum(1 for t in cards.values() if t['kind'] == 'exe'), 145)
        page = document()
        self.assertIn('tool-kind', page)
        self.assertIn('kindPs1', page)
        self.assertIn('PowerShell Script', page)

    def test_unknown_command_rejected(self):
        bridge = Bridge()
        self.assertFalse(bridge.launch('cmd.exe')['accepted'])
        self.assertFalse(bridge.launch({'command':'bad'})['accepted'])
        self.assertFalse(bridge.open_link('https://example.com'))

    def test_detect_ac_category_follows_spokwn_without_anydesk(self):
        ids = [c['id'] for c in CATEGORIES]
        self.assertEqual(ids.index('spokwn') + 1, ids.index('detect_ac'))
        self.assertEqual(ids.index('detect_ac') + 1, ids.index('redlotus'))
        self.assertEqual(ids.index('redlotus') + 1, ids.index('vigil'))
        self.assertEqual(ids.index('vigil') + 1, ids.index('dma_faker'))
        self.assertEqual(ids.index('dma_faker') + 1, ids.index('nirsoft_utilities'))
        self.assertEqual(ids.index('nirsoft_utilities') + 1, ids.index('ericzimmerman'))
        self.assertEqual(ids.index('ericzimmerman') + 1, ids.index('scripts'))
        self.assertEqual(ids.index('scripts') + 1, ids.index('sysinternals'))
        self.assertEqual(ids.index('sysinternals') + 1, ids.index('nirsoft'))
        self.assertEqual(ids.index('nirsoft') + 1, ids.index('dependencies'))
        self.assertEqual(ids.index('dependencies') + 1, ids.index('websites'))
        self.assertEqual(CATEGORIES[-1]['id'], 'websites')
        dma = next(c for c in CATEGORIES if c['id'] == 'dma_faker')
        self.assertEqual(dma['label'], 'DMA & Faker')
        dma_tools = {t['name']: t for t in dma['tools']}
        self.assertEqual(len(dma_tools), 13)
        self.assertEqual(dma_tools['HWiNFO']['path'], 'HWiNFO64.exe')
        self.assertEqual(dma_tools['Storm Fuser Finder']['path'], 'Storm Fuser Finder.exe')
        web = next(c for c in CATEGORIES if c['id'] == 'websites')
        web_names = {t['name'] for t in web['tools']}
        self.assertEqual(len(web_names), 11)
        for removed in ('Strings Analyzer (HateTools)', 'Everything (web)', 'Eric Zimmerman',
                        'FTK Imager (web)', 'Detect It Easy (web)', 'NTFS Log Tracker',
                        'NirSoft', 'Disk Drill (web)', 'System Informer (web)'):
            self.assertNotIn(removed, web_names)
        for added in ('filescan.io', 'Hybrid Analysis', 'loldrivers', 'devicehunt'):
            self.assertIn(added, web_names)
        self.assertNotIn('turkicc', ids)
        detect_ac = next(c for c in CATEGORIES if c['id'] == 'detect_ac')
        self.assertEqual(len(detect_ac['tools']), 20)
        self.assertTrue(all(t['url'].startswith('https://detect.ac/tool/') for t in detect_ac['tools']))
        self.assertTrue(all(t['run_as_admin'] for t in detect_ac['tools']))
        self.assertFalse(any('anydesk' in t['name'].lower() or 'anydesk' in t['url'].lower()
                             for t in detect_ac['tools']))

    def test_cooldown_enforced_in_host(self):
        bridge = Bridge()
        with patch('ui.web_app.threading.Thread') as thread:
            self.assertTrue(bridge.launch('orbdiff:0')['accepted'])
            self.assertFalse(bridge.launch('orbdiff:0')['accepted'])
            thread.assert_called_once()

    def test_window_actions(self):
        bridge = Bridge()
        bridge._window = Mock()
        bridge.window_control('maximize')
        bridge._window.maximize.assert_called_once()
        bridge.window_control('maximize')
        bridge._window.restore.assert_called_once()
        bridge.window_control('fullscreen')
        bridge._window.toggle_fullscreen.assert_called_once()

    def test_no_animations_optimized_setting_is_wired(self):
        page = document()
        self.assertIn("setAnim:'No Animations (Optimized Version)'", page)
        self.assertIn("setAnim:'Sin animaciones (versión optimizada)'", page)
        self.assertIn('noAnimations:false', page)
        self.assertIn("classList.add('no-animations','low-effects')", page)
        self.assertIn("classList.toggle('no-animations',settings.noAnimations)", page)
        self.assertIn("classList.toggle('low-effects',lowEffects)", page)
        self.assertIn("row(t('setAnim'),t('setAnimDesc'),swAnim)", page)
        self.assertIn('if(settings.noAnimations)finishIntro()', page)
        self.assertIn('if(!settings.noAnimations)(()=>{', page)

    def test_document_uses_static_dark_background_and_no_blur(self):
        html = document()
        self.assertNotIn('class="wallpaper"', html)
        self.assertIn('background:#0b0b0c', html)
        self.assertIn('<title>SSTool+</title>', html)
        self.assertIn('backdrop-filter:none!important', html)
        self.assertIn('Meow Imports Checker', html)
        self.assertNotIn("'launch-tool'", html)

    def test_worker_passes_catalogue_object_not_user_command(self):
        bridge = Bridge()
        bridge._window = Mock()
        with patch('ui.web_app.launch_tool', return_value=True) as launch:
            bridge._run('orbdiff:0')
        self.assertIs(launch.call_args.args[1], CATEGORIES[0]['tools'][0])

    def test_ericzimmerman_command_menu_is_wired(self):
        cards = {t['id']: t for c in catalogue() for t in c['tools']}
        self.assertEqual(len(cards['ericzimmerman:0']['presets']), 1)
        self.assertEqual(len(cards['ericzimmerman:2']['presets']), 4)
        self.assertEqual(cards['ericzimmerman:2']['presets'][0]['labels']['es'],
                         'Log de Seguridad (inicios de sesión, borrado de logs…) → CSV')
        self.assertNotIn('presets', cards['ericzimmerman:3'])
        page = document()
        for marker in ('id="cmd-overlay"', 'openCommandMenu', 'command_dir',
                       'cmdTitle', 'cmdOut', 'Just open console', 'Solo abrir consola'):
            self.assertIn(marker, page)

    def test_command_dir_and_launch_validation(self):
        bridge = Bridge()
        path = bridge.command_dir('ericzimmerman:0')
        self.assertIn('AmcacheParser_', path)
        self.assertIn('Resultados', path)
        self.assertEqual(bridge.command_dir('nope'), '')
        self.assertFalse(bridge.launch('orbdiff:0', args='-x')['accepted'])
        self.assertFalse(bridge.launch('orbdiff:0', out_dir='C:\\out')['accepted'])
        self.assertFalse(bridge.launch('ericzimmerman:0', args=123)['accepted'])
        self.assertFalse(bridge.launch('ericzimmerman:0', out_dir=123)['accepted'])

    def test_command_line_is_forwarded_to_launcher(self):
        bridge = Bridge()
        with patch('ui.web_app.threading.Thread') as thread:
            self.assertTrue(bridge.launch('ericzimmerman:0', '-f x', 'C:\\out')['accepted'])
        self.assertEqual(thread.call_args.kwargs['args'],
                         ('ericzimmerman:0', '-f x', 'C:\\out'))
        with patch('ui.web_app.launch_tool', return_value=True) as launch, \
             patch('ui.web_app.workspace.record_source'):
            bridge._run('ericzimmerman:0', '-f x', 'C:\\out')
        self.assertEqual(launch.call_args.kwargs['args'], '-f x')
        self.assertEqual(launch.call_args.kwargs['out_dir'], 'C:\\out')
        self.assertIn('Results saved to:', launch.call_args.kwargs['done_text'])


class ToolInfoTests(unittest.TestCase):
    def test_info_links_and_english_status(self):
        from core.tool_info import to_english, tool_info
        info = tool_info({'name': 'X', 'url': 'https://github.com/Orbdiff/BAMReveal/releases/download/v1.3.1/BAMReveal.exe'})
        self.assertEqual(info['page'], 'https://github.com/Orbdiff/BAMReveal')
        self.assertEqual(info['version'], 'v1.3.1')
        latest = tool_info({'name': 'StegDetect', 'url': 'https://github.com/Inkenal/StegDetect/releases/latest/download/VigilsStegDetect.exe'})
        self.assertEqual(latest['page'], 'https://github.com/Inkenal/StegDetect')
        self.assertEqual(latest['source'], 'GitHub \u00b7 Inkenal/StegDetect')
        self.assertIsNone(latest['version'])
        nirsoft_pages = {
            'fulleventlogview': 'full_event_log_view.html',
            'networkusageview': 'network_usage_view.html',
            'browserdownloadsview': 'web_browser_downloads_view.html',
            'alternatestreamview': 'alternate_data_streams.html',
            'usbdeview': 'usb_devices_view.html',
            'opensavefilesview': 'open_save_files_view.html',
            'executedprogramslist': 'executed_programs_list.html',
            'taskschedulerview': 'task_scheduler_view.html',
            'jumplistsview': 'jump_lists_view.html',
            'winprefetchview': 'win_prefetch_view.html',
            'regscanner': 'regscanner.html',
            'shellbagsview': 'shell_bags_view.html',
            'lastactivityview': 'computer_activity_view.html',
            'browsinghistoryview': 'browsing_history_view.html',
        }
        for slug, page in nirsoft_pages.items():
            info = tool_info({'name': slug, 'url': f'https://www.nirsoft.net/utils/{slug}-x64.zip'})
            self.assertEqual(info['page'], f'https://www.nirsoft.net/utils/{page}')
        self.assertEqual(to_english('Foo se abrio correctamente.'), 'Foo opened successfully.')

    def test_tool_action_rejects_unknown_and_returns_link(self):
        bridge = Bridge()
        self.assertFalse(bridge.tool_action('nope', 'link')['ok'])
        tool_id = next(i for i, (_, t) in bridge._tools.items() if t.get('url'))
        self.assertTrue(bridge.tool_action(tool_id, 'link')['text'].startswith('http'))

    def test_both_download_actions_use_the_persistent_tool_folder(self):
        bridge = Bridge()
        tool_id = next(i for i, (_, t) in bridge._tools.items() if t.get('url'))
        target = r'C:\Users\me\Downloads\SSTool\Programs\Tool\Tool.exe'
        folder = r'C:\Users\me\Downloads\SSTool\Programs\Tool'
        with patch('ui.web_app._launcher.resolve_tool_path', return_value=target), \
                patch('ui.web_app._launcher._download_tool') as download, \
                patch('ui.web_app._launcher.tool_folder', return_value=folder), \
                patch('ui.web_app.workspace.record_source') as record:
            for action in ('download', 'downloads'):
                bridge._download_only(tool_id, action)
        self.assertEqual(download.call_count, 2)
        self.assertTrue(all(call.args[2] == target for call in download.call_args_list))
        self.assertEqual(record.call_count, 2)


class WorkspaceTests(unittest.TestCase):
    def test_programs_folder_created_documented_and_persisted(self):
        import os, tempfile
        from pathlib import Path
        from core import launcher, workspace
        from core.paths import APP_FOLDER
        with tempfile.TemporaryDirectory() as home, \
                patch.dict('os.environ', {'LOCALAPPDATA': home + '/la', 'USERPROFILE': home + '/up'}), \
                patch('core.workspace._release_logs'):
            os.makedirs(home + '/la'); os.makedirs(home + '/up/Downloads')
            root = workspace.prepare_tools_root()
            expected = os.path.join(home, 'up', 'Downloads', 'SSTool', 'Programs')
            self.assertEqual(os.path.normpath(root), os.path.normpath(expected))
            cat, tool = CATEGORIES[0], CATEGORIES[0]['tools'][0]
            path = launcher.resolve_tool_path(cat['id'], tool)
            self.assertEqual(os.path.normpath(os.path.dirname(path)),
                             os.path.normpath(os.path.join(root, tool['name'])))
            os.makedirs(os.path.dirname(path)); Path(path).write_bytes(b'MZ')
            workspace.record_source(cat['id'], tool)
            self.assertIn('Orbdiff/PrefetchView', Path(os.path.dirname(path), 'ORIGEN.txt').read_text(encoding='utf-8'))
            data = os.path.join(home, 'la', APP_FOLDER)
            os.makedirs(data, exist_ok=True)
            Path(data, 'probe.txt').write_text('', encoding='utf-8')
            workspace.cleanup_on_exit()
            # Downloaded programs are the user's: they must survive exit.
            self.assertTrue(os.path.isfile(path))
            self.assertTrue(os.path.isdir(root))
            self.assertFalse(os.path.exists(data))


class DownloadRootTests(unittest.TestCase):
    def test_download_base_defaults_to_downloads_sstool(self):
        import os, tempfile
        from core import launcher
        with tempfile.TemporaryDirectory() as home, \
                patch.dict('os.environ', {'USERPROFILE': home}), \
                patch('core.launcher.data_dir', return_value=home), \
                patch.object(launcher, '_DOWNLOAD_BASE', None):
            expected = os.path.join(home, 'Downloads', 'SSTool')
            self.assertEqual(os.path.normpath(launcher.download_base_directory()), os.path.normpath(expected))
            self.assertEqual(os.path.normpath(launcher.results_directory()),
                             os.path.normpath(os.path.join(expected, 'Resultados')))

    def test_download_base_can_be_changed_and_persists(self):
        import os, tempfile
        from pathlib import Path
        from core import launcher
        with tempfile.TemporaryDirectory() as home:
            chosen = Path(home, 'chosen'); chosen.mkdir()
            data = Path(home, 'data'); data.mkdir()
            with patch('core.launcher.data_dir', return_value=data), \
                    patch.object(launcher, '_DOWNLOAD_BASE', None):
                self.assertEqual(launcher.set_download_base(str(chosen)), str(chosen))
                self.assertEqual(Path(data, 'download-root.txt').read_text(encoding='utf-8'), str(chosen))
                launcher._DOWNLOAD_BASE = None
                self.assertEqual(launcher.download_base_directory(), str(chosen))
                self.assertEqual(launcher.results_directory(), os.path.join(str(chosen), 'Resultados'))
                self.assertEqual(launcher.tools_root_directory(), os.path.join(str(chosen), 'Programs'))

    def test_delete_downloads_removes_only_catalog_tool_folders(self):
        import tempfile
        from pathlib import Path
        bridge = Bridge()
        tool_id = next(iter(bridge._tools))
        with tempfile.TemporaryDirectory() as root:
            programs = Path(root, 'Programs'); programs.mkdir()
            folder = programs / 'Tool'; folder.mkdir()
            (folder / 'marker.txt').write_text('x', encoding='utf-8')
            keep = programs / 'keep'; keep.mkdir()
            with patch('ui.web_app._launcher.tools_root_directory', return_value=str(programs)), \
                    patch('ui.web_app._launcher.tool_folder', return_value=str(folder)):
                result = bridge.delete_downloads([tool_id, 'nope', '../escape'])
            self.assertEqual(result, {'ok': True, 'count': 1})
            self.assertFalse(folder.exists())
            self.assertTrue(keep.exists())

    def test_download_tools_rejects_invalid_selection_and_queues_valid_ids(self):
        bridge = Bridge()
        self.assertFalse(bridge.download_tools('orbdiff:0')['ok'])
        self.assertFalse(bridge.download_tools(['missing'])['ok'])
        tool_id = next(i for i, (_, t) in bridge._tools.items()
                       if (t.get('url') or t.get('mediafire_page')) and t.get('embedded_script') is None)
        with patch('ui.web_app.threading.Thread') as thread:
            result = bridge.download_tools([tool_id, 'missing'])
        self.assertTrue(result['ok'])
        self.assertEqual(result['ids'], [tool_id])
        thread.return_value.start.assert_called_once()
