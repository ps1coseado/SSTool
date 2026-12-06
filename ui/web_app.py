"""Local HTML frontend; the browser can dispatch only catalogued tools."""
import json
import os
import re
import shutil
import sys
import threading
import time
import webbrowser
from pathlib import Path

from core import webview_runtime
from core.data import CATEGORIES, tool_kind
from core.diagnostics import get_logger, setup_logging
from core.i18n import category_label, tool_description
from core import launcher as _launcher
from core.launcher import launch_tool
from core import workspace
from core.tool_info import AUTHOR_GITHUB, to_english, tool_info
from core.paths import data_dir
from core.windows_shell import asset_path

BACKGROUND_FILE = 'background.jpg'
INTRO_VIDEO_FILE = 'intro-ocean.mp4'
INTRO_POSTER_FILE = 'intro-ocean-poster.jpg'


CATEGORY_PAGES = {'nirsoft_utilities': 'https://www.nirsoft.net/'}

_CATALOGUE_BLOCK = re.compile(
    r"const catalogue=\[.*?\];\s*const categoryImages", re.S
)

_GITHUB_LOGO_SCRIPT = """
<script>
(() => {
  const author = document.querySelector('#author');
  if (!author) return;
  const url = 'https://github.com/ps1coseado';
  author.title = 'github.com/ps1coseado';
  author.setAttribute('aria-label', 'GitHub: ps1coseado');
  author.style.cursor = 'pointer';
  author.onclick = (event) => {
    if (event) event.preventDefault();
    const api = window.pywebview && window.pywebview.api;
    if (api && typeof api.open_link === 'function') {
      api.open_link('github');
    } else {
      window.open(url, '_blank', 'noopener');
    }
  };
})();
</script>
"""

_INTRO_SKIP_SCRIPT = """
<style id="oceanica-skip-intro">
#intro-frame{cursor:pointer}
#intro-frame .it-status{grid-template-columns:minmax(0,1fr);grid-template-areas:"log";row-gap:0}
#intro-frame #intro-bar,#intro-frame #intro-pct{display:none!important}
#intro-frame #intro-label .ld-ch{display:none!important}
#intro-frame #intro-label::before{
  content:'Click to skip....';
  display:inline-block;
  background:linear-gradient(90deg,#7fb6cc 0%,#eaf8ff 28%,#22d3ee 50%,#eaf8ff 72%,#7fb6cc 100%);
  background-size:220% 100%;
  -webkit-background-clip:text;
  background-clip:text;
  color:transparent;
  -webkit-text-fill-color:transparent;
  animation:oc-skip-shimmer 2.2s linear infinite,oc-skip-breathe 1.7s ease-in-out infinite;
  filter:drop-shadow(0 0 6px rgba(34,211,238,.28));
}
@keyframes oc-skip-shimmer{from{background-position:0% 50%}to{background-position:220% 50%}}
@keyframes oc-skip-breathe{0%,100%{opacity:.78}50%{opacity:1}}
#intro-frame:hover #intro-label::before{filter:drop-shadow(0 0 9px rgba(34,211,238,.55))}
#intro-frame:focus-visible{outline:1px solid rgba(34,211,238,.7);outline-offset:-4px}
html.low-effects #intro-label::before{
  animation:oc-skip-breathe 1.7s ease-in-out infinite;
  background:none;color:#eaf8ff;-webkit-text-fill-color:#eaf8ff;filter:none;
}
</style>
<script id="oceanica-skip-intro-js">
(() => {
  const frame = document.querySelector('#intro-frame');
  if (!frame) return;
  const skip = (event) => {
    if (event) { event.preventDefault(); event.stopPropagation(); }
    try { introPainted = true; } catch (error) {}
    try {
      if (typeof finishIntro === 'function') finishIntro();
    } catch (error) {}
  };
  frame.setAttribute('role', 'button');
  frame.setAttribute('tabindex', '0');
  frame.setAttribute('aria-label', 'Click to skip the intro');
  frame.addEventListener('click', skip);
  frame.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' || event.key === ' ' || event.key === 'Escape') skip(event);
  });
})();
</script>
"""

_SAFE_MODE_SCRIPT = (
    "<script>window.SSToolSafeMode=true;"
    "document.documentElement.classList.add('low-effects');"
    "try{applyMotionMode()}catch(e){}try{finishIntro()}catch(e){}</script>"
)


def _info(category_id, tool):
    info = tool_info(tool)
    if category_id in CATEGORY_PAGES:
        info['page'] = CATEGORY_PAGES[category_id]
    return info


def _card(category_id, tool, index):
    card = dict(id=tool.get("id", f"{category_id}:{index}"), name=tool['name'],
                kind=tool_kind(tool), info=_info(category_id, tool),
                descriptions={l: tool_description(tool, l) for l in ('en', 'es')})
    if tool.get('presets'):
        card['presets'] = [
            dict(labels=dict(preset['labels']), args=preset['args'])
            for preset in tool['presets']
        ]
    if tool.get('warning'):
        card['warning'] = dict(tool['warning'])
    if tool.get('browser_url'):
        card['web'] = True
    return card


def catalogue():
    return [dict(id=c['id'], labels={l: category_label(c, l) for l in ('en', 'es')},
                 tools=[_card(c['id'], t, i) for i, t in enumerate(c['tools'])])
            for c in CATEGORIES]


def document(background=BACKGROUND_FILE, safe=False):
    """HTML final. La plantilla es autosuficiente: catálogo, estilos y animaciones propios.

    ``background`` se conserva por compatibilidad con llamadas antiguas; la GUI
    actual trae su propio fondo ASCII y no necesita que se inyecte nada.
    """
    page = Path(asset_path('interface-template.html')).read_text(encoding='utf-8')
    catalogue_json = json.dumps(
        catalogue(), ensure_ascii=True
    ).replace('</', '<\\/')
    page, replaced = _CATALOGUE_BLOCK.subn(
        lambda _match: f"const catalogue={catalogue_json};const categoryImages",
        page,
        count=1,
    )
    if replaced != 1:
        raise RuntimeError(
            'No se encontro el catalogo embebido en interface-template.html'
        )
    tail = ''
    if 'id="oceanica-skip-intro"' not in page:
        tail += _INTRO_SKIP_SCRIPT
    if "api.open_link('github')" not in page:
        tail += _GITHUB_LOGO_SCRIPT
    if safe:
        # Modo seguro tras un arranque fallido: sin intro ni efectos pesados.
        tail += _SAFE_MODE_SCRIPT
    return page.replace('</body>', tail + '</body>', 1)


class Bridge:
    def __init__(self):
        self._window = None
        self._lock = threading.Lock()
        self._busy = set()
        self._until = {}
        self._slots = threading.Semaphore(2)
        self._events = {}
        self._event_lock = threading.Lock()
        self._tools = {t.get("id", f"{c['id']}:{i}"): (t.get("storage_category", c['id']), t) for c in CATEGORIES for i, t in enumerate(c['tools'])}
        self._infos = {t.get('id', f"{c['id']}:{i}"): _info(c['id'], t) for c in CATEGORIES for i, t in enumerate(c['tools'])}
        self._maximized = False
        self._fullscreen = False
        self._lang = 'en'

    def set_language(self, lang):
        self._lang = 'es' if lang == 'es' else 'en'
        return self._lang

    def _msg(self, en, es):
        return es if self._lang == 'es' else en

    def _emit(self, payload):
        if payload.get('kind') == 'status' and self._lang == 'en':
            payload = dict(payload, message=to_english(payload['message']))
        # Workers must never wait for the renderer (especially while minimized).
        # Coalesce progress: memory stays bounded even if the UI stops polling.
        with self._event_lock:
            key = (payload['id'], payload['kind'])
            self._events.pop(key, None)
            self._events[key] = payload

    def poll_events(self):
        with self._event_lock:
            events = list(self._events.values())
            self._events.clear()
        return events

    def command_dir(self, tool_id):
        """Ruta de resultados que mostrara el menu de comandos de una herramienta."""
        if not isinstance(tool_id, str) or tool_id not in self._tools:
            return ''
        return _launcher.new_output_directory(self._tools[tool_id][1])

    def current_root(self):
        """Raiz visible actual para programas y resultados."""
        return {
            'base': _launcher.download_base_directory(),
            'programs': _launcher.tools_root_directory(),
            'results': _launcher.results_directory(),
        }

    def choose_root(self):
        """Selector nativo de carpeta para cambiar la raiz de descargas."""
        import webview
        if self._window is None:
            return {'ok': False, 'error': self._msg('The desktop window is not ready.', 'La ventana de escritorio no esta lista.')}
        try:
            selected = self._window.create_file_dialog(
                webview.FOLDER_DIALOG,
                directory=_launcher.download_base_directory(),
            )
        except Exception as exc:  # noqa: BLE001 - dialogo nativo
            return {'ok': False, 'error': str(exc)}
        if not selected:
            return {'ok': False, 'cancelled': True}
        path = selected[0] if isinstance(selected, (list, tuple)) else selected
        try:
            path = _launcher.set_download_base(path)
        except OSError as exc:
            return {'ok': False, 'error': str(exc)}
        return {'ok': True, 'path': path}

    def open_programs_folder(self):
        """Abre en el explorador la carpeta de programas descargados."""
        try:
            path = _launcher.ensure_tools_root()
            if sys.platform == 'win32':
                os.startfile(path)  # noqa: S606 - ruta local controlada
            else:
                webbrowser.open(Path(path).as_uri())
        except Exception as exc:  # noqa: BLE001
            return {'ok': False, 'error': str(exc)}
        return {'ok': True, 'path': path}

    def download_tools(self, tool_ids):
        """Encola descargas verificadas para varias herramientas."""
        if not isinstance(tool_ids, (list, tuple)):
            return {'ok': False, 'error': self._msg('Invalid selection', 'Seleccion no valida')}
        queued = []
        for tool_id in tool_ids:
            if not isinstance(tool_id, str) or tool_id not in self._tools:
                continue
            _cid, tool = self._tools[tool_id]
            if not (tool.get('url') or tool.get('mediafire_page')) or tool.get('embedded_script') is not None:
                continue
            with self._lock:
                if tool_id in self._busy:
                    continue
                self._busy.add(tool_id)
            queued.append(tool_id)
        if not queued:
            return {'ok': False, 'error': self._msg('There is nothing to download.', 'No hay nada que descargar.')}
        threading.Thread(target=self._download_many, args=(queued,), daemon=True).start()
        return {'ok': True, 'count': len(queued), 'ids': list(queued)}

    def _download_many(self, tool_ids):
        for tool_id in tool_ids:
            try:
                self._download_only(tool_id, 'download')
            except Exception:  # noqa: BLE001 - cada descarga reporta su propio error
                get_logger().error('Descarga multiple fallida: %s', tool_id, exc_info=True)
                with self._lock:
                    self._busy.discard(tool_id)
                self._emit(dict(kind='done', id=tool_id, ok=False))

    def delete_downloads(self, tool_ids):
        """Borra solo las carpetas de herramientas descargadas del catalogo."""
        if not isinstance(tool_ids, (list, tuple)):
            return {'ok': False, 'error': self._msg('Invalid selection', 'Seleccion no valida')}
        root = os.path.abspath(_launcher.tools_root_directory())
        removed = 0
        for tool_id in tool_ids:
            if not isinstance(tool_id, str) or tool_id not in self._tools:
                continue
            with self._lock:
                if tool_id in self._busy:
                    continue
            _cid, tool = self._tools[tool_id]
            folder = os.path.abspath(_launcher.tool_folder(tool))
            if folder == root or not folder.startswith(root + os.sep):
                continue
            if os.path.isdir(folder):
                shutil.rmtree(folder, ignore_errors=True)
                removed += 1
        return {'ok': True, 'count': removed}

    def launch(self, tool_id, args=None, out_dir=None):
        if not isinstance(tool_id, str) or tool_id not in self._tools:
            return {'accepted': False, 'error': 'Unknown tool'}
        if args is not None and not isinstance(args, str):
            return {'accepted': False, 'error': 'Invalid command'}
        if out_dir is not None and not isinstance(out_dir, str):
            return {'accepted': False, 'error': 'Invalid output folder'}
        if (args is not None or out_dir is not None) and not self._tools[tool_id][1].get('presets'):
            return {'accepted': False, 'error': 'This tool does not accept a command line'}
        with self._lock:
            if len(self._busy) >= 2:
                return {'accepted': False, 'error': 'Two tools are already opening. Please wait.'}
            if tool_id in self._busy or time.monotonic() < self._until.get(tool_id, 0):
                return {'accepted': False, 'error': 'Please wait'}
            self._busy.add(tool_id)
            self._until[tool_id] = time.monotonic() + 5
        try:
            threading.Thread(target=self._run, args=(tool_id, args, out_dir), daemon=True).start()
        except Exception:
            with self._lock:
                self._busy.discard(tool_id)
                self._until.pop(tool_id, None)
            return {'accepted': False, 'error': 'Unable to start the tool. Please retry.'}
        return {'accepted': True}

    def _run(self, tool_id, args=None, out_dir=None):
        cid, tool = self._tools[tool_id]
        last = [0.0]
        ok = False
        def status(message):
            self._emit(dict(kind='status', id=tool_id, message=str(message)))
        def progress(done, total):
            now = time.monotonic()
            if now - last[0] < .08 and done != total:
                return
            last[0] = now
            self._emit(dict(kind='progress', id=tool_id, name=tool['name'],
                            downloaded_bytes=done, total_bytes=total,
                            percent=min(100, done * 100 / total) if total else None))
        try:
            with self._slots:
                ok = launch_tool(cid, tool, on_missing=status, on_error=status,
                                 on_status=status, on_progress=progress,
                                 args=args, out_dir=out_dir,
                                 done_text=self._msg('Results saved to:',
                                                     'Resultados guardados en:'))
                if ok:
                    workspace.record_source(cid, tool)
        except Exception as exc:
            status(str(exc))
            ok = False
        finally:
            with self._lock:
                self._busy.discard(tool_id)
            self._emit(dict(kind='done', id=tool_id, ok=ok))

    def tool_action(self, tool_id, action):
        """Acciones del menu contextual. Solo opera sobre herramientas del catalogo."""
        if not isinstance(tool_id, str) or tool_id not in self._tools:
            return {'ok': False, 'error': self._msg('Unknown tool', 'Herramienta desconocida')}
        cid, tool = self._tools[tool_id]
        info = self._infos[tool_id]
        if action == 'page':
            if not info['page']:
                return {'ok': False, 'error': self._msg('No official page for this tool', 'Esta herramienta no tiene página oficial')}
            return {'ok': bool(webbrowser.open_new_tab(info['page']))}
        if action == 'link':
            if not info['link']:
                return {'ok': False, 'error': self._msg('No download link for this tool', 'Esta herramienta no tiene enlace de descarga')}
            return {'ok': True, 'text': info['link']}
        if action == 'copy':  # respaldo si el portapapeles del WebView no esta disponible
            if not info['link'] or sys.platform != 'win32':
                return {'ok': False}
            try:
                import subprocess
                subprocess.run(['clip'], input=info['link'].encode('utf-8'), check=True, timeout=5,
                               creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
                return {'ok': True}
            except Exception:  # noqa: BLE001
                return {'ok': False}
        if action not in ('downloads', 'download'):
            return {'ok': False, 'error': 'Unknown action'}
        if not (tool.get('url') or tool.get('mediafire_page')) or tool.get('embedded_script') is not None:
            return {'ok': False, 'error': self._msg('Nothing to download for this tool', 'No hay nada que descargar para esta herramienta')}
        with self._lock:
            if tool_id in self._busy:
                return {'ok': False, 'error': self._msg('Please wait', 'Espera un momento')}
            self._busy.add(tool_id)
        threading.Thread(target=self._download_only, args=(tool_id, action), daemon=True).start()
        return {'ok': True}

    def _download_only(self, tool_id, action):
        cid, tool = self._tools[tool_id]
        name, ok = tool['name'], False
        last = [0.0]

        def progress(done, total):
            now = time.monotonic()
            if now - last[0] < .08 and done != total:
                return
            last[0] = now
            self._emit(dict(kind='progress', id=tool_id, name=name, downloaded_bytes=done, total_bytes=total,
                            percent=min(100, done * 100 / total) if total else None))
        try:
            with self._slots:
                self._emit(dict(kind='status', id=tool_id, message=self._msg(f'Downloading {name}...', f'Descargando {name}...')))
                # The download action (and its legacy "downloads" alias) keeps
                # exactly one verified copy in the tool's own folder: no
                # category folders and no flat duplicates directly in Downloads.
                path = _launcher.resolve_tool_path(cid, tool)
                _launcher._download_tool(cid, tool, path, on_progress=progress)
                workspace.record_source(cid, tool)
                where = _launcher.tool_folder(tool)
            ok = True
            self._emit(dict(kind='status', id=tool_id, message=self._msg(f'{name} saved to: {where}', f'{name} guardado en: {where}')))
        except Exception as exc:  # noqa: BLE001
            get_logger().error('Descarga manual fallida: %s', name, exc_info=True)
            detail = str(exc) if isinstance(exc, _launcher.ToolDownloadError) else _launcher.net.describe_error(exc)
            self._emit(dict(kind='status', id=tool_id, message=self._msg(f'Could not download {name}:\n', f'No se pudo descargar {name}:\n') + detail))
        finally:
            with self._lock:
                self._busy.discard(tool_id)
            self._emit(dict(kind='done', id=tool_id, ok=ok))

    def window_control(self, action):
        if self._window is None:
            return False
        if action == 'minimize':
            self._window.minimize()
        elif action == 'maximize':
            if self._fullscreen:
                self._window.toggle_fullscreen()
                self._fullscreen = False
                return True
            if self._maximized:
                self._window.restore()
            else:
                self._window.maximize()
            self._maximized = not self._maximized
        elif action == 'fullscreen':
            self._window.toggle_fullscreen()
            self._fullscreen = not self._fullscreen
        elif action == 'exit-fullscreen':
            if self._fullscreen:
                self._window.toggle_fullscreen()
                self._fullscreen = False
        elif action == 'close':
            self._window.destroy()
        else:
            return False
        return True

    def open_link(self, target):
        urls = {'github': AUTHOR_GITHUB, 'discord': 'https://discord.gg/bhD5sheFf4'}
        if target not in urls:
            return False
        return webbrowser.open_new_tab(urls[target])


def _write_atomic(path, text):
    """Escribe y reemplaza de golpe: un cierre brusco nunca deja la pagina a medias."""
    temp = path.with_name(f'{path.name}.{os.getpid()}.tmp')
    try:
        temp.write_text(text, encoding='utf-8')
        os.replace(temp, path)
    finally:
        try:
            temp.unlink()
        except OSError:
            pass


def _copy_if_changed(source, target):
    try:
        if target.exists() and target.stat().st_size == source.stat().st_size:
            return True
        shutil.copyfile(source, target)
        return True
    except OSError:
        get_logger().warning('No se pudo copiar el fondo a %s', target, exc_info=True)
        return False


def _prepare_page(folder, safe):
    """Deja interface.html, background.jpg y el video del intro juntos en una carpeta escribible."""
    background = folder / BACKGROUND_FILE
    _copy_if_changed(Path(asset_path(BACKGROUND_FILE)), background)
    for name in (INTRO_VIDEO_FILE, INTRO_POSTER_FILE):
        source = Path(asset_path(name))
        if source.is_file():
            _copy_if_changed(source, folder / name)
    page = folder / 'interface.html'
    html_text = document(safe=safe)
    try:
        _write_atomic(page, html_text)
    except OSError:
        # Archivo bloqueado (antivirus, instancia anterior): usa un nombre unico.
        page = folder / f'interface-{os.getpid()}.html'
        _write_atomic(page, html_text)
    return page, background, html_text


def _begin_start(folder, force_safe):
    """Marca el arranque como 'en curso'. Si la marca ya existia, el arranque anterior
    no llego a cargar la interfaz: se activa el modo seguro y se limpia el perfil."""
    flag = folder / 'starting.flag'
    crashed = flag.exists()
    try:
        flag.write_text(str(time.time()), encoding='utf-8')
    except OSError:
        pass
    if crashed:
        get_logger().warning('El arranque anterior no termino; modo seguro y perfil limpio')
        shutil.rmtree(folder / 'WebView2', ignore_errors=True)
    return (crashed or force_safe), flag


def _clear_flag(flag):
    try:
        flag.unlink()
    except OSError:
        pass


def _run_webview(bridge, page, folder, safe, flag):
    import webview
    # WebView2 must use a writable profile, never the onefile extraction folder.
    profile = folder / 'WebView2'
    profile.mkdir(parents=True, exist_ok=True)
    if safe:
        extra = '--disable-gpu --disable-gpu-compositing'
        current = os.environ.get('WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS', '')
        if extra not in current:
            os.environ['WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS'] = (current + ' ' + extra).strip()
    bridge._fullscreen = False
    webview.settings['DRAG_REGION_SELECTOR'] = '.pywebview-drag-region'
    webview.settings['DRAG_REGION_DIRECT_TARGET_ONLY'] = True
    bridge._window = webview.create_window(
        'SSTool+', url=page.as_uri(), js_api=bridge,
        width=1180, height=820, min_size=(760, 540), frameless=True,
        easy_drag=False, resizable=True, fullscreen=False, background_color='#02080f')

    def remove_native_frame():
        if sys.platform != 'win32':
            return
        try:
            native = bridge._window.native
            # Fullscreen/restore can reset WinForms' border; reapply on transitions.
            from System import Action
            from System.Windows.Forms import FormBorderStyle
            borderless = getattr(FormBorderStyle, 'None')

            def enforce(*_):
                try:
                    if native.FormBorderStyle != borderless:
                        native.FormBorderStyle = borderless
                except Exception:  # noqa: BLE001 - un evento de ventana nunca debe lanzar
                    pass

            def install():
                # El icono del ejecutable (assets/SSToolPlus.ico) lo incrusta PyInstaller con SSTool+.spec.
                enforce()
                native.StyleChanged += enforce
                native.SizeChanged += enforce
            native.Invoke(Action(install))
        except Exception:  # noqa: BLE001
            get_logger().error('No se pudo quitar el marco nativo', exc_info=True)

    def on_loaded():
        bridge._loaded = True
        _clear_flag(flag)

    bridge._window.events.shown += remove_native_frame
    bridge._window.events.loaded += on_loaded
    webview.start(gui='edgechromium', debug=False, storage_path=str(profile))


def _tell_user(message):
    get_logger().warning(message)
    if sys.platform.startswith('win'):
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(None, message, 'SSTool+', 0x40)
        except (AttributeError, OSError):
            pass


def _run_browser(bridge, html_text, background, flag):
    from ui.web_server import BrowserServer
    server = BrowserServer(bridge, html_text, background,
                           intro_video=asset_path(INTRO_VIDEO_FILE),
                           intro_poster=asset_path(INTRO_POSTER_FILE))
    _clear_flag(flag)
    server.run(on_open_failed=lambda url: _tell_user(
        'SSTool+ could not open your browser automatically. Open this address manually:\n' + url))


def run(argv=None):
    try:
        _run(argv)
    finally:
        if '--keep-data' not in (sys.argv[1:] if argv is None else argv):
            workspace.cleanup_on_exit()


def _run(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    log = setup_logging()
    workspace.prepare_tools_root()
    folder = data_dir()
    safe, flag = _begin_start(folder, '--safe' in argv or os.environ.get('SSTOOL_SAFE') == '1')
    page, background, html_text = _prepare_page(folder, safe)
    bridge = Bridge()
    bridge._loaded = False
    mode = 'browser' if ('--browser' in argv or os.environ.get('SSTOOL_BROWSER') == '1') \
        else webview_runtime.ensure_runtime()
    if mode == 'webview':
        try:
            _run_webview(bridge, page, folder, safe, flag)
            _clear_flag(flag)
            return
        except Exception:  # noqa: BLE001 - falta pythonnet/WebView2, perfil danado, etc.
            log.error('La ventana nativa fallo', exc_info=True)
            if bridge._loaded:
                raise  # ya se uso la app: no abrir un navegador inesperadamente
        log.warning('Cambiando al modo navegador')
    _run_browser(bridge, html_text, background, flag)
