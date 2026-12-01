"""Descarga, verifica y ejecuta las herramientas conectadas a cada tarjeta."""

import datetime
import gzip
import hashlib
import hmac
import http.client
import http.cookiejar
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
import zipfile
from html.parser import HTMLParser
from collections import namedtuple

from core import net
from core.config import PROGRAMS_ROOT
from core.diagnostics import get_logger
from core.paths import data_dir, windows_directory, writable_directory


DownloadSource = namedtuple("DownloadSource", "url data headers")
DownloadSource.__new__.__defaults__ = (None, None)


DOWNLOAD_TIMEOUT = 30
DOWNLOAD_MAX_SECONDS = 1800
MAX_DOWNLOAD_BYTES = 512 * 1024 * 1024
USER_AGENT = "SSTool+/1.0 (Windows tool launcher)"
MEDIAFIRE_BROWSER_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)
MEDIAFIRE_DOWNLOAD_LINK = "https://www.mediafire.com/download_link.php"
MAX_SCRIPT_BYTES = 8 * 1024 * 1024
MAX_SOURCE_PAGE_BYTES = 2 * 1024 * 1024
INSTALL_MARKER_SUFFIX = ".psicoseado-sstool.json"
INSTALL_MARKER_SCHEMA = 1
BUNDLED_TOOLS_DIR = "bundled_tools"
ZIMMERMAN_PRIMARY = "https://download.ericzimmermanstools.com/"
ZIMMERMAN_MIRROR = "https://f001.backblazeb2.com/file/EricZimmermanTools/"
ZIMMERMAN_INDEX_PAGES = (
    "https://tools.ericzimmermanstools.com",
    "https://ericzimmerman.github.io/index.md",
    "https://raw.githubusercontent.com/EricZimmerman/ericzimmerman.github.io/master/index.md",
)
ZIMMERMAN_HOSTS = ("download.ericzimmermanstools.com", "f001.backblazeb2.com")


class ToolDownloadError(RuntimeError):
    """Error controlado durante la descarga o validacion de una herramienta."""


# URLError y ssl.SSLError ya son OSError; HTTPException (IncompleteRead...) no lo es.
_RECOVERABLE = (OSError, ToolDownloadError, urllib.error.URLError, http.client.HTTPException, ValueError)


class _MediaFireDownloadParser(HTMLParser):
    """Extrae enlaces y tokens de descarga de una pagina MediaFire."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.download_url = None
        self.deferred_tokens = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if (
            tag.lower() == "a"
            and not self.download_url
            and attributes.get("id") == "downloadButton"
            and attributes.get("href")
        ):
            self.download_url = attributes["href"]
        token = attributes.get("data-security-token")
        if token:
            self.deferred_tokens.append(token)


def _base_dir():
    """Carpeta persistente junto al script o al ejecutable compilado."""
    if getattr(sys, "frozen", False) or "__compiled__" in globals():
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def downloads_directory():
    """Devuelve la carpeta Descargas del usuario en Windows y otros sistemas."""
    user_profile = os.environ.get("USERPROFILE")
    if user_profile:
        return os.path.join(user_profile, "Downloads")
    return os.path.join(os.path.expanduser("~"), "Downloads")


_DOWNLOAD_BASE = None


def _download_root_config():
    return os.path.join(str(data_dir()), "download-root.txt")


def _load_download_base():
    """Recupera la raiz elegida por el usuario, si sigue siendo escribible."""
    global _DOWNLOAD_BASE
    if _DOWNLOAD_BASE:
        return _DOWNLOAD_BASE
    try:
        with open(_download_root_config(), "r", encoding="utf-8") as handle:
            value = handle.read().strip()
    except OSError:
        value = ""
    if value and os.path.isdir(value) and writable_directory(value):
        _DOWNLOAD_BASE = os.path.abspath(value)
    return _DOWNLOAD_BASE


def download_base_directory():
    """Raiz visible de descargas: Descargas\\SSTool por defecto."""
    return _load_download_base() or os.path.join(downloads_directory(), "SSTool")


def set_download_base(path):
    """Cambia la raiz de programas/resultados y la conserva entre arranques."""
    global _DOWNLOAD_BASE
    value = os.path.abspath(os.path.expanduser(str(path or "").strip()))
    if not value or not writable_directory(value):
        raise OSError("La carpeta elegida no es escribible.")
    _DOWNLOAD_BASE = value
    _ROOT_CACHE.clear()
    try:
        with open(_download_root_config(), "w", encoding="utf-8") as handle:
            handle.write(value)
    except OSError as exc:  # noqa: BLE001 - la app sigue funcionando en esta sesion
        get_logger().warning("No se pudo guardar la raiz de descargas: %s", exc)
    return value


def results_directory():
    """Carpeta de resultados usada por las herramientas de Eric Zimmerman."""
    return os.path.join(download_base_directory(), "Resultados")


def new_output_directory(tool):
    """Crea una ruta de resultados con el mismo formato que la app original."""
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    name = str(tool.get("name") or "Herramienta").replace(" ", "_")
    name = re.sub(r'[\\/:*?"<>|]+', "_", name).strip("._") or "Herramienta"
    return os.path.join(results_directory(), f"{name}_{stamp}")


_ROOT_CACHE = {}


def tools_root_directory():
    """Carpeta visible de programas: Descargas\\SSTool\\Programs.

    Cada herramienta vive en su propia carpeta, sin depender de la categoria.
    Si Descargas no es escribible se usa una carpeta dentro de los datos de la app.
    """
    primary = os.path.join(download_base_directory(), PROGRAMS_ROOT)
    cached = _ROOT_CACHE.get(primary)
    if cached and os.path.isdir(cached):
        return cached
    if writable_directory(primary):
        chosen = primary
    else:
        try:
            chosen = os.path.join(str(data_dir()), PROGRAMS_ROOT)
            os.makedirs(chosen, exist_ok=True)
        except OSError:
            chosen = primary
        get_logger().warning("Descargas no escribible; se usa %s", chosen)
    _ROOT_CACHE[primary] = chosen
    return chosen


def ensure_tools_root():
    root = tools_root_directory()
    os.makedirs(root, exist_ok=True)
    return root


def _safe_folder_name(text):
    name = str(text or "Herramienta").strip()
    name = re.sub(r'[\\/:*?"<>|]+', "_", name).strip(" .")
    return name or "Herramienta"


def _tool_location(tool):
    """Carpeta propia de la herramienta y ruta relativa dentro de ella.

    Los paquetes que ya incluyen su carpeta (Hayabusa/, FTK Imager/, HxD/)
    conservan ese nombre; las herramientas de un solo archivo usan su nombre.
    """
    raw = str(tool.get("path") or "").replace("\\", "/").strip("/")
    parts = [p for p in raw.split("/") if p not in ("", ".", "..")]
    if len(parts) > 1:
        return _safe_folder_name(parts[0]), parts[1:]
    return _safe_folder_name(tool.get("name")), parts


def tool_folder(tool):
    """Carpeta visible y persistente de una herramienta (sin la categoria)."""
    folder, _relative = _tool_location(tool)
    return os.path.join(tools_root_directory(), folder)


def resolve_tool_path(category_id, tool):
    """Ruta absoluta del ejecutable/script en Descargas\\SSTool\\Programs.

    La categoria no forma parte de la ruta: cada herramienta tiene su propia
    carpeta visible y persistente.
    """
    if not tool.get("path"):
        return None
    folder, relative = _tool_location(tool)
    return os.path.join(tools_root_directory(), folder, *relative)


def bundled_tool_path(name):
    """Ruta de un archivo incluido con SSTool+ (codigo fuente o PyInstaller)."""
    root = getattr(sys, "_MEIPASS", None) or os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
    return os.path.join(root, BUNDLED_TOOLS_DIR, name)


def _uses_bundled(tool):
    """True si la herramienta se instala desde bundled_tools/ (sin enlace de descarga)."""
    return bool(tool.get("bundled")) and not (tool.get("url") or tool.get("mediafire_page"))


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as file_handle:
        for chunk in iter(lambda: file_handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _embedded_sha256(tool):
    script = tool.get("embedded_script")
    if script is None:
        return None
    return hashlib.sha256(script.encode("utf-8")).hexdigest()


def _installed_sha256(tool):
    embedded_hash = _embedded_sha256(tool)
    if embedded_hash:
        return embedded_hash
    if tool.get("archive") or tool.get("gzip"):
        # El hash publicado corresponde al paquete comprimido, no al EXE extraido.
        return tool.get("installed_sha256")
    return tool.get("sha256")


def _install_source(tool):
    embedded_hash = _embedded_sha256(tool)
    if embedded_hash:
        return f"embedded:{embedded_hash}"
    if _uses_bundled(tool):
        return f"bundled:{tool['bundled']}:{tool.get('sha256', '')}"
    return tool.get("mediafire_page") or tool.get("url") or ""


def _install_marker_path(path):
    return f"{path}{INSTALL_MARKER_SUFFIX}"


def _is_valid_install(path, tool):
    if tool.get("always_download"):
        return False
    if not path or not os.path.isfile(path):
        return False

    # Un archivo local solo se reutiliza si este launcher dejo su manifiesto de
    # procedencia al completar una descarga anterior. La mera coincidencia del
    # nombre o incluso del hash publico no convierte un archivo preexistente en
    # una instalacion propiedad de PsicoseadoSSTool.
    try:
        with open(_install_marker_path(path), "r", encoding="utf-8") as marker_file:
            marker = json.load(marker_file)
        if marker.get("schema") != INSTALL_MARKER_SCHEMA:
            return False
        if marker.get("tool") != tool.get("name"):
            return False
        if marker.get("source") != _install_source(tool):
            return False
        marker_hash = marker.get("sha256", "")
        actual_hash = _sha256(path)
    except (AttributeError, OSError, TypeError, ValueError):
        return False

    if not marker_hash or not hmac.compare_digest(
        actual_hash.lower(), str(marker_hash).lower()
    ):
        return False

    expected = _installed_sha256(tool)
    return not expected or hmac.compare_digest(actual_hash.lower(), expected.lower())


def _validate_executable(path):
    if not os.path.isfile(path):
        raise ToolDownloadError("el ejecutable esperado no se encontro despues de la descarga")
    with open(path, "rb") as file_handle:
        if file_handle.read(2) != b"MZ":
            raise ToolDownloadError("el archivo descargado no es un ejecutable valido de Windows")


def _validate_powershell_script(path):
    if not os.path.isfile(path):
        raise ToolDownloadError("el script esperado no se encontro despues de la descarga")
    if os.path.getsize(path) > MAX_SCRIPT_BYTES:
        raise ToolDownloadError("el script supera el limite de seguridad de 8 MB")
    with open(path, "rb") as file_handle:
        raw_script = file_handle.read()
    if b"\x00" in raw_script:
        raise ToolDownloadError("el script descargado contiene datos binarios inesperados")
    try:
        raw_script.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ToolDownloadError("el script descargado no tiene codificacion UTF-8 valida") from exc


def _validate_jar(path):
    if not os.path.isfile(path):
        raise ToolDownloadError("el JAR esperado no se encontro despues de la descarga")
    try:
        with zipfile.ZipFile(path) as archive:
            if "META-INF/MANIFEST.MF" not in archive.namelist():
                raise ToolDownloadError("el JAR descargado no contiene un manifiesto valido")
    except zipfile.BadZipFile as exc:
        raise ToolDownloadError("el archivo descargado no es un JAR valido") from exc


def _validate_payload(path, tool):
    if tool.get("runner") == "powershell":
        _validate_powershell_script(path)
    elif tool.get("runner") == "java" or str(tool.get("path") or "").lower().endswith(".jar"):
        _validate_jar(path)
    else:
        _validate_executable(path)


def _write_install_marker(path, tool):
    """Registra que PsicoseadoSSTool descargo y valido esta instalacion."""
    marker_path = _install_marker_path(path)
    temp_path = f"{marker_path}.tmp"
    marker = {
        "schema": INSTALL_MARKER_SCHEMA,
        "tool": tool.get("name", ""),
        "source": _install_source(tool),
        "sha256": _sha256(path),
    }
    try:
        with open(temp_path, "w", encoding="utf-8", newline="\n") as marker_file:
            json.dump(marker, marker_file, ensure_ascii=False, sort_keys=True)
            marker_file.write("\n")
        os.replace(temp_path, marker_path)
    finally:
        try:
            os.remove(temp_path)
        except OSError:
            pass


def _mark_as_downloaded(path):
    """Conserva las protecciones de Windows (Mark of the Web) cuando sea posible."""
    if not sys.platform.startswith("win"):
        return
    try:
        with open(f"{path}:Zone.Identifier", "w", encoding="ascii") as zone_file:
            zone_file.write("[ZoneTransfer]\nZoneId=3\n")
    except OSError:
        # Algunos sistemas de archivos no admiten alternate data streams.
        pass


class _IncompleteDownload(ToolDownloadError):
    """Descarga cortada: se reintenta una vez antes de rendirse."""


def _download_to_temp(url, target_dir, expected_sha256=None, on_progress=None, data=None, headers=None):
    def attempt():
        return _download_once(url, target_dir, expected_sha256, on_progress, data, headers)

    try:
        return attempt()
    except _IncompleteDownload:
        pass
    except Exception as exc:  # noqa: BLE001
        if not net.is_transient(exc):
            raise
    time.sleep(net.RETRY_DELAY)
    return attempt()


def _download_once(url, target_dir, expected_sha256=None, on_progress=None, data=None, headers=None):
    os.makedirs(target_dir, exist_ok=True)
    file_descriptor, temp_path = tempfile.mkstemp(prefix=".sstool-download-", dir=target_dir)
    os.close(file_descriptor)

    digest = hashlib.sha256()
    downloaded = 0
    started = time.monotonic()
    try:
        hostname = (urllib.parse.urlparse(url).hostname or "").lower()
        request_headers = dict(headers or {})
        request_headers.setdefault("User-Agent", USER_AGENT)
        request_headers.setdefault("Accept", "*/*")
        if data is not None:
            request_headers.setdefault(
                "Content-Type", "application/x-www-form-urlencoded"
            )
        if hostname in ZIMMERMAN_HOSTS:
            request_headers = {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
                ),
                "Accept": "application/zip,application/octet-stream,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
                "Referer": "https://ericzimmerman.github.io/",
            }
        encoded_data = urllib.parse.urlencode(data).encode("utf-8") if data else None
        request = urllib.request.Request(url, data=encoded_data, headers=request_headers)
        with net.open_url(request, DOWNLOAD_TIMEOUT) as response:
            content_length = response.headers.get("Content-Length")
            try:
                total_bytes = int(content_length) if content_length else None
            except ValueError:
                total_bytes = None
            if total_bytes and total_bytes > MAX_DOWNLOAD_BYTES:
                raise ToolDownloadError("la descarga supera el limite de 512 MB")

            if on_progress:
                on_progress(0, total_bytes)

            with open(temp_path, "wb") as output:
                while True:
                    if time.monotonic() - started > DOWNLOAD_MAX_SECONDS:
                        raise ToolDownloadError("la descarga excedio 30 minutos; vuelve a intentarlo")
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    downloaded += len(chunk)
                    if downloaded > MAX_DOWNLOAD_BYTES:
                        raise ToolDownloadError("la descarga supera el limite de 512 MB")
                    output.write(chunk)
                    digest.update(chunk)
                    if on_progress:
                        on_progress(downloaded, total_bytes)

        if downloaded == 0:
            raise ToolDownloadError("el servidor devolvio un archivo vacio")
        if total_bytes is not None and downloaded != total_bytes:
            raise _IncompleteDownload("descarga incompleta; vuelve a pulsar el boton para reintentar")

        if on_progress:
            on_progress(downloaded, downloaded)

        actual_sha256 = digest.hexdigest()
        if expected_sha256 and not hmac.compare_digest(
            actual_sha256.lower(), expected_sha256.lower()
        ):
            raise ToolDownloadError(
                "la verificacion SHA-256 fallo; el archivo no se abrira por seguridad"
            )
        return temp_path
    except Exception:
        try:
            os.remove(temp_path)
        except OSError:
            pass
        raise


def _read_small_page(url, agent=USER_AGENT):
    request = urllib.request.Request(url, headers={"User-Agent": agent})
    with net.open_url(request, DOWNLOAD_TIMEOUT) as response:
        raw_page = response.read(MAX_SOURCE_PAGE_BYTES + 1)
        if len(raw_page) > MAX_SOURCE_PAGE_BYTES:
            raise ToolDownloadError("la pagina de descarga supera el limite permitido")
        charset = response.headers.get_content_charset() or "utf-8"
    return raw_page.decode(charset, errors="replace")


def _mediafire_headers(referer=None):
    headers = {
        "User-Agent": MEDIAFIRE_BROWSER_UA,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Upgrade-Insecure-Requests": "1",
    }
    if referer:
        headers["Referer"] = referer
    return headers


def _mediafire_cookie_opener():
    return urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
    )


def _read_mediafire_page(opener, url, referer=None):
    request = urllib.request.Request(url, headers=_mediafire_headers(referer))
    with opener.open(request, timeout=DOWNLOAD_TIMEOUT) as response:
        raw_page = response.read(MAX_SOURCE_PAGE_BYTES + 1)
        if len(raw_page) > MAX_SOURCE_PAGE_BYTES:
            raise ToolDownloadError("la pagina de descarga supera el limite permitido")
        charset = response.headers.get_content_charset() or "utf-8"
        final_url = response.geturl() or url
    return final_url, raw_page.decode(charset, errors="replace")


def _mediafire_parser(page):
    parser = _MediaFireDownloadParser()
    parser.feed(page)
    return parser


def _mediafire_security_redirect(page):
    match = re.search(
        r"window\.location\.href\s*=\s*(['\"])([^'\"]*security_token[^'\"]*)\1",
        page,
        re.IGNORECASE,
    )
    if not match:
        return None
    return match.group(2).replace("\\/", "/")


def _mediafire_deferred_token(page):
    tokens = [token for token in _mediafire_parser(page).deferred_tokens if len(token) >= 64]
    return max(tokens, key=len) if tokens else None


def _mediafire_form_data(page):
    """Datos que el navegador envia al enlace final (p. ej. el consentimiento de malware)."""
    for key, pattern in (
        ("pass", r"\{\s*pass\s*:\s*['\"]([^'\"]+)['\"]"),
        ("malware_consent", r"\{\s*malware_consent\s*:\s*['\"]([^'\"]+)['\"]"),
    ):
        match = re.search(pattern, page)
        if match:
            return {key: match.group(1)}
    return {}


def _validate_mediafire_download_url(download_url):
    resolved_url = urllib.parse.urljoin("https://www.mediafire.com/", download_url)
    parsed_url = urllib.parse.urlparse(resolved_url)
    hostname = (parsed_url.hostname or "").lower()
    if parsed_url.scheme != "https" or not (
        hostname == "mediafire.com" or hostname.endswith(".mediafire.com")
    ):
        raise ToolDownloadError("MediaFire devolvio un dominio de descarga inesperado")
    if parsed_url.path.lower().endswith("download_repair.php"):
        raise ToolDownloadError("MediaFire no devolvio un enlace de descarga valido")
    return resolved_url


def _mediafire_post_download_link(opener, token, referer):
    data = urllib.parse.urlencode({"security_token": token}).encode("utf-8")
    headers = _mediafire_headers(referer)
    headers.update({
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "X-Requested-With": "XMLHttpRequest",
        "Origin": "https://www.mediafire.com",
    })
    request = urllib.request.Request(MEDIAFIRE_DOWNLOAD_LINK, data=data, headers=headers)
    try:
        with opener.open(request, timeout=DOWNLOAD_TIMEOUT) as response:
            body = response.read(MAX_SOURCE_PAGE_BYTES + 1)
    except urllib.error.HTTPError as exc:
        # MediaFire devuelve JSON incluso en errores 400; se conserva el detalle.
        body = exc.read(MAX_SOURCE_PAGE_BYTES + 1)
    if len(body) > MAX_SOURCE_PAGE_BYTES:
        raise ToolDownloadError("MediaFire devolvio una respuesta de descarga no valida")
    try:
        payload = json.loads(body.decode("utf-8", errors="replace"))
    except ValueError as exc:
        raise ToolDownloadError("MediaFire devolvio una respuesta de descarga no valida") from exc
    if not isinstance(payload, dict):
        raise ToolDownloadError("MediaFire devolvio una respuesta de descarga no valida")
    return payload


def _resolve_mediafire_advisory(opener, page_url, page):
    """Resuelve la pagina de aviso de malware con descarga diferida de MediaFire."""
    token_page_url, token_page = page_url, page
    redirect = _mediafire_security_redirect(page)
    if redirect:
        redirect_url = urllib.parse.urljoin(page_url, redirect)
        token_page_url, token_page = _read_mediafire_page(opener, redirect_url, referer=page_url)
    token = _mediafire_deferred_token(token_page)
    if not token:
        raise ToolDownloadError("MediaFire no devolvio un enlace de descarga valido")
    form_data = _mediafire_form_data(token_page)

    payload = {}
    for attempt in range(3):
        payload = _mediafire_post_download_link(opener, token, token_page_url)
        status = str(payload.get("status", "")).lower()
        result = str(payload.get("result", "success")).lower()
        download_url = payload.get("download_url")
        if result == "success" and status == "success" and download_url:
            return DownloadSource(
                _validate_mediafire_download_url(download_url),
                form_data or None,
                {"Referer": token_page_url},
            )
        if status != "delay" or attempt == 2:
            break
        try:
            delay = max(1, min(int(payload.get("retry_after", 2)), 10))
        except (TypeError, ValueError):
            delay = 2
        time.sleep(delay)

    detail = payload.get("error_message") or payload.get("reason") or ""
    suffix = f" ({detail})" if detail else ""
    raise ToolDownloadError("MediaFire no devolvio un enlace de descarga valido" + suffix)


def _resolve_mediafire_request(page_url):
    opener = _mediafire_cookie_opener()
    final_url, page = _read_mediafire_page(opener, page_url)
    parser = _mediafire_parser(page)
    if parser.download_url:
        return DownloadSource(
            _validate_mediafire_download_url(
                urllib.parse.urljoin(final_url, parser.download_url)
            )
        )
    return _resolve_mediafire_advisory(opener, final_url, page)


def _resolve_mediafire_url(page_url):
    return _resolve_mediafire_request(page_url).url


def _resolve_download_url(tool):
    page_url = tool.get("mediafire_page")
    fallback_url = tool.get("url")
    if page_url:
        try:
            return _resolve_mediafire_request(page_url)
        except _RECOVERABLE:
            if fallback_url:
                return DownloadSource(fallback_url)
            raise
    return DownloadSource(fallback_url) if fallback_url else None


def _download_tool_payload(tool, source, target_dir, on_progress=None):
    """Descarga el archivo principal y, si falla, prueba los enlaces alternativos."""
    candidates = [(source.url, source.data, source.headers)]
    for fallback_url in tool.get("fallback_urls") or []:
        if fallback_url and fallback_url != source.url:
            candidates.append((fallback_url, None, None))
    last_error = None
    for index, (url, data, headers) in enumerate(candidates):
        try:
            return _download_to_temp(
                url,
                target_dir,
                tool.get("sha256"),
                on_progress=on_progress,
                data=data,
                headers=headers,
            )
        except _RECOVERABLE as exc:
            last_error = exc
            if index == len(candidates) - 1:
                raise
            get_logger().warning(
                "Descarga fallida desde %s; probando enlace alternativo: %s", url, exc
            )
    raise last_error


def _decompress_gzip(source_path, target_dir):
    """Descomprime un .exe.gz en un temporal verificable y limita el tamano extraido."""
    file_descriptor, output_path = tempfile.mkstemp(prefix=".sstool-gzip-", dir=target_dir)
    try:
        with os.fdopen(file_descriptor, "wb") as output:
            extracted = 0
            try:
                with gzip.open(source_path, "rb") as source:
                    while True:
                        chunk = source.read(1024 * 1024)
                        if not chunk:
                            break
                        extracted += len(chunk)
                        if extracted > MAX_DOWNLOAD_BYTES:
                            raise ToolDownloadError(
                                "el archivo descomprimido supera el limite de 512 MB"
                            )
                        output.write(chunk)
            except (gzip.BadGzipFile, EOFError, OSError) as exc:
                raise ToolDownloadError("el archivo descargado no es un GZIP valido") from exc
        if extracted == 0:
            raise ToolDownloadError("el servidor devolvio un archivo vacio")
        return output_path
    except Exception:
        try:
            os.remove(output_path)
        except OSError:
            pass
        raise


def _safe_extract_archive(archive_path, target_dir):
    target_root = os.path.realpath(target_dir)
    try:
        with zipfile.ZipFile(archive_path) as archive:
            for member in archive.infolist():
                member_path = os.path.realpath(os.path.join(target_root, member.filename))
                try:
                    common_root = os.path.commonpath([target_root, member_path])
                except ValueError as exc:
                    raise ToolDownloadError("el ZIP contiene una ruta insegura") from exc
                if common_root != target_root:
                    raise ToolDownloadError("el ZIP contiene una ruta insegura")

                file_type = (member.external_attr >> 16) & 0o170000
                if file_type == stat.S_IFLNK:
                    raise ToolDownloadError("el ZIP contiene un enlace simbolico inseguro")

            archive.extractall(target_root)
    except zipfile.BadZipFile as exc:
        raise ToolDownloadError("el archivo descargado no es un ZIP valido") from exc


def _is_zimmerman(tool):
    """True para paquetes descargados del sitio oficial de Eric Zimmerman."""
    host = (urllib.parse.urlparse(tool.get("url") or "").hostname or "").lower()
    return host == "download.ericzimmermanstools.com"


def _package_root(full_path, tool):
    """Carpeta raiz del paquete (primer componente de tool['path'])."""
    parts = [p for p in tool.get("path", "").replace("\\", "/").split("/") if p]
    root = full_path
    for _ in range(max(len(parts) - 1, 0)):
        root = os.path.dirname(root)
    return root


def _normalized_name(text):
    return "".join(ch for ch in text.lower() if ch.isalnum())


def _find_executable(search_root, file_name, tool_name=""):
    """Busca el .exe por su nombre dentro de lo extraido, sin importar la estructura del ZIP."""
    if not os.path.isdir(search_root):
        return None
    wanted = file_name.lower()
    wanted_stem = _normalized_name(os.path.splitext(file_name)[0])
    tool_stem = _normalized_name(tool_name)
    exact, loose = [], []
    for current, directories, files in os.walk(search_root):
        directories.sort()
        depth = os.path.relpath(current, search_root).count(os.sep)
        for name in sorted(files):
            if not name.lower().endswith(".exe"):
                continue
            candidate = os.path.join(current, name)
            if name.lower() == wanted:
                exact.append((depth, candidate))
            elif _normalized_name(os.path.splitext(name)[0]) in (wanted_stem, tool_stem):
                loose.append((depth, candidate))
    for group in (exact, loose):
        if group:
            return min(group)[1]
    return None


def _unblock_tree(root):
    """Quita Mark of the Web de EXE/DLL para que Windows no bloquee el lanzamiento."""
    if not sys.platform.startswith("win"):
        return
    for current, _directories, files in os.walk(root):
        for name in files:
            if name.lower().endswith((".exe", ".dll")):
                try:
                    os.remove(os.path.join(current, name) + ":Zone.Identifier")
                except OSError:
                    pass


def _zimmerman_urls(tool):
    url = tool["url"]
    urls = [url]
    if url.startswith(ZIMMERMAN_PRIMARY):
        urls.append(ZIMMERMAN_MIRROR + url[len(ZIMMERMAN_PRIMARY):])
    return urls


def _discover_zimmerman_urls(tool):
    """Lee las paginas oficiales y devuelve los enlaces vigentes del mismo ZIP."""
    url = tool["url"]
    wanted = url.rsplit("/", 1)[1].lower()
    want_net9 = "/net9/" in url
    found = []
    for page in ZIMMERMAN_INDEX_PAGES:
        try:
            text = _read_small_page(page, "Mozilla/5.0")
        except (OSError, ToolDownloadError, urllib.error.URLError, ValueError):
            continue
        for match in re.finditer(r"https://[^\s\"'<>()\[\]|]+?\.zip", text, re.I):
            link = match.group(0)
            if link.startswith(ZIMMERMAN_MIRROR):
                link = ZIMMERMAN_PRIMARY + link[len(ZIMMERMAN_MIRROR):]
            if link.rsplit("/", 1)[-1].lower() != wanted:
                continue
            if ("/net9/" in link) != want_net9 or link in found:
                continue
            found.append(link)
    return found


def _download_zimmerman_zip(tool, target_dir, on_progress=None):
    from core import zimmerman_fetch

    zip_name = tool["url"].rsplit("/", 1)[1]
    category_dir = os.path.dirname(target_dir)
    try:
        return zimmerman_fetch.fetch_zip(
            _zimmerman_urls(tool),
            zip_name,
            target_dir,
            python_download=lambda url: _download_to_temp(
                url, target_dir, tool.get("sha256"), on_progress=on_progress
            ),
            discover=lambda: _discover_zimmerman_urls(tool),
            manual_dir=os.path.join(category_dir, "_manual_zips"),
            log_path=os.path.join(category_dir, "ultimo_error_descarga.log"),
        )
    except zimmerman_fetch.FetchError as exc:
        raise ToolDownloadError(str(exc)) from exc


def _install_bundled(tool, full_path):
    """Copia a tools/<categoria>/ el archivo incluido con SSTool+ tras verificar su SHA-256."""
    source = bundled_tool_path(tool["bundled"])
    if not os.path.isfile(source):
        raise ToolDownloadError(
            "el archivo incluido con SSTool+ no se encontro; vuelve a descargar o reinstalar SSTool+"
        )
    expected = tool.get("sha256")
    if expected and not hmac.compare_digest(_sha256(source).lower(), expected.lower()):
        raise ToolDownloadError(
            "la verificacion SHA-256 fallo; el archivo no se abrira por seguridad"
        )
    target_dir = os.path.dirname(full_path)
    os.makedirs(target_dir, exist_ok=True)
    file_descriptor, temp_path = tempfile.mkstemp(prefix=".sstool-bundled-", dir=target_dir)
    try:
        with os.fdopen(file_descriptor, "wb") as target_file, open(source, "rb") as source_file:
            shutil.copyfileobj(source_file, target_file, 1024 * 1024)
        _validate_payload(temp_path, tool)
        os.replace(temp_path, full_path)
        temp_path = None
        _write_install_marker(full_path, tool)
        return full_path
    finally:
        if temp_path:
            try:
                os.remove(temp_path)
            except OSError:
                pass


def _download_tool(category_id, tool, full_path, on_progress=None):
    if not full_path:
        raise ToolDownloadError("esta herramienta no tiene una ruta de instalacion configurada")

    target_dir = os.path.dirname(full_path)
    os.makedirs(target_dir, exist_ok=True)
    if tool.get("archive_entry"):
        # ZIPs may contain an application subfolder. Extract at the package root,
        # not beside the nested EXE, and keep each tool's DLLs isolated.
        target_dir = full_path
        for _ in tool["archive_entry"].replace("\\", "/").split("/"):
            target_dir = os.path.dirname(target_dir)
    zimmerman = _is_zimmerman(tool)
    if zimmerman:
        target_dir = _package_root(full_path, tool)
    embedded_script = tool.get("embedded_script")
    if embedded_script is not None:
        os.makedirs(target_dir, exist_ok=True)
        file_descriptor, temp_path = tempfile.mkstemp(prefix=".sstool-script-", dir=target_dir)
        try:
            with os.fdopen(file_descriptor, "wb") as script_file:
                script_file.write(embedded_script.encode("utf-8"))
            _validate_payload(temp_path, tool)
            os.replace(temp_path, full_path)
            temp_path = None
            _write_install_marker(full_path, tool)
            return full_path
        finally:
            if temp_path:
                try:
                    os.remove(temp_path)
                except OSError:
                    pass

    if _uses_bundled(tool):
        return _install_bundled(tool, full_path)

    source = _resolve_download_url(tool)
    if not source or not source.url:
        raise ToolDownloadError("esta herramienta todavia no tiene enlace de descarga")
    url = source.url
    if zimmerman:
        temp_path = _download_zimmerman_zip(tool, target_dir, on_progress)
    else:
        temp_path = _download_tool_payload(
            tool, source, target_dir, on_progress=on_progress
        )
    try:
        validated = False
        if tool.get("archive"):
            if zimmerman:
                # Los paquetes se reinstalan limpios: nada de DLL viejas mezcladas.
                try:
                    os.remove(full_path)
                except OSError:
                    pass
            else:
                try:
                    os.remove(full_path)
                except FileNotFoundError:
                    pass
            _safe_extract_archive(temp_path, target_dir)
            if zimmerman and not os.path.isfile(full_path):
                found = _find_executable(
                    target_dir, os.path.basename(full_path), tool.get("name", "")
                )
                if not found:
                    raise ToolDownloadError(
                        f"{os.path.basename(full_path)} no esta dentro del ZIP oficial descargado"
                    )
                full_path = found
        else:
            if tool.get("gzip") or urllib.parse.urlparse(url).path.lower().endswith(".gz"):
                decompressed_path = _decompress_gzip(temp_path, target_dir)
                try:
                    os.remove(temp_path)
                except OSError:
                    pass
                temp_path = decompressed_path
            # Validate the temporary file before replacing a working copy: an
            # always_download tool must never lose its last good version when an
            # update download is corrupt or truncated.
            _validate_payload(temp_path, tool)
            expected_installed = _installed_sha256(tool)
            if expected_installed and not hmac.compare_digest(
                _sha256(temp_path).lower(), expected_installed.lower()
            ):
                raise ToolDownloadError(
                    "el ejecutable instalado no coincide con el hash esperado"
                )
            os.replace(temp_path, full_path)
            temp_path = None
            validated = True

        if not validated:
            try:
                _validate_payload(full_path, tool)
                expected_installed = _installed_sha256(tool)
                if expected_installed and not hmac.compare_digest(
                    _sha256(full_path).lower(), expected_installed.lower()
                ):
                    raise ToolDownloadError(
                        "el ejecutable instalado no coincide con el hash esperado"
                    )
            except (OSError, ToolDownloadError):
                try:
                    os.remove(full_path)
                except OSError:
                    pass
                raise
        if zimmerman:
            _unblock_tree(target_dir)
        else:
            _mark_as_downloaded(full_path)
        _write_install_marker(full_path, tool)
        return full_path
    finally:
        if temp_path:
            try:
                os.remove(temp_path)
            except OSError:
                pass


def _previous_install(full_path, tool):
    """Copia ya instalada y verificada por este launcher.

    Zimmerman packages may live inside an extracted folder; single-file tools
    (including latest-release downloads) are the installed file itself. Both
    are only reused when this launcher wrote their install marker.
    """
    if not full_path:
        return None
    if _is_zimmerman(tool):
        candidate = full_path
        if not os.path.isfile(candidate):
            candidate = _find_executable(
                _package_root(full_path, tool), os.path.basename(full_path), tool.get("name", "")
            )
    elif not tool.get("archive") and not _uses_bundled(tool):
        candidate = full_path
    else:
        return None
    if candidate and _is_valid_install(candidate, dict(tool, always_download=False)):
        return candidate
    return None


def _which(name):
    try:
        return shutil.which(name)
    except Exception:  # noqa: BLE001 - PATH corrupto o entorno atipico
        return None


def _powershell_executable():
    candidate = os.path.join(
        windows_directory(), "System32", "WindowsPowerShell", "v1.0", "powershell.exe"
    )
    if os.path.isfile(candidate):
        return candidate
    return _which("powershell") or _which("pwsh") or "powershell.exe"


def _cmd_executable():
    candidate = os.path.join(windows_directory(), "System32", "cmd.exe")
    return candidate if os.path.isfile(candidate) else (_which("cmd") or "cmd.exe")


def _java_version(executable):
    kwargs = {}
    if sys.platform.startswith("win"):
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        result = subprocess.run(
            [executable, "-version"],
            capture_output=True,
            text=True,
            timeout=5,
            **kwargs,
        )
    except (OSError, subprocess.SubprocessError):
        return 0
    output = f"{result.stdout or ''}\n{result.stderr or ''}"
    match = re.search(r'version\s+"?(\d+)(?:\.(\d+))?', output, re.I)
    if not match:
        return 0
    major = int(match.group(1))
    if major == 1 and match.group(2):
        major = int(match.group(2))
    return major


def _java_candidates():
    candidates = []
    java_home = os.environ.get("JAVA_HOME")
    if java_home:
        candidates.append(os.path.join(java_home, "bin", "java.exe"))
        candidates.append(os.path.join(java_home, "bin", "java"))
    for name in ("java.exe", "java"):
        found = _which(name)
        if found:
            candidates.append(found)
    if sys.platform.startswith("win"):
        program_files = os.environ.get("ProgramFiles", r"C:\Program Files")
        program_files_x86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
        roots = [
            os.path.join(program_files, "Eclipse Adoptium"),
            os.path.join(program_files, "Java"),
            os.path.join(program_files, "Microsoft"),
            os.path.join(program_files, "Zulu"),
            os.path.join(program_files, "BellSoft"),
            os.path.join(program_files, "Amazon Corretto"),
            os.path.join(program_files_x86, "Java"),
        ]
        for root in roots:
            try:
                entries = sorted(os.listdir(root), reverse=True)
            except OSError:
                continue
            for entry in entries:
                candidates.append(os.path.join(root, entry, "bin", "java.exe"))
    seen = set()
    unique = []
    for candidate in candidates:
        if not candidate or not os.path.isfile(candidate):
            continue
        key = os.path.normcase(os.path.abspath(candidate))
        if key in seen:
            continue
        seen.add(key)
        unique.append(candidate)
    return unique


def _java_executable():
    """Javaw de un Java 21+; JarSentinel esta compilado para Java 21."""
    best = None
    best_major = 0
    for candidate in _java_candidates():
        major = _java_version(candidate)
        if major > best_major:
            best, best_major = candidate, major
    if not best or best_major < 21:
        return None
    javaw = os.path.join(os.path.dirname(best), "javaw.exe")
    return javaw if os.path.isfile(javaw) else best


def _is_console_tool(tool):
    """Herramientas que se abren en una consola con una linea de comandos."""
    return bool(
        tool
        and (
            tool.get("runner") == "zimmerman_cli"
            or tool.get("presets")
            or tool.get("console")
        )
    )


def _zimmerman_launch_line(full_path, tool, args=None, out_dir=None, done_text=None):
    """Linea literal de cmd.exe, igual que la app original de Eric Zimmerman."""
    title = re.sub(r'[&|<>^"%]', "", str(tool.get("name") or ""))
    line = f'title {title} & "{full_path}"'
    if args:
        line += f" {args}"
    if out_dir:
        label = done_text or "Results saved to:"
        line += (
            f' & echo. & echo [SSTool+] {label} "{out_dir}"'
            f' & start "" "{out_dir}"'
        )
    return line


def _zimmerman_command(full_path, tool, args=None, out_dir=None, done_text=None):
    line = _zimmerman_launch_line(full_path, tool, args, out_dir, done_text)
    return f'{subprocess.list2cmdline([_cmd_executable()])} /d /k "{line}"'


def _tool_command(full_path, tool, args=None, out_dir=None, done_text=None):
    if tool and tool.get("runner") == "java":
        java = _java_executable()
        if not java:
            raise ToolDownloadError(
                "Java 21 o superior no esta instalado. Instala un JDK/JRE 21+ y vuelve a intentarlo."
            )
        return [java, "-jar", full_path]
    if _is_console_tool(tool):
        return _zimmerman_command(full_path, tool, args, out_dir, done_text)
    if tool and tool.get("cmd_command"):
        # Mantiene literalmente las comillas del comando solicitado. Pasarlo
        # como lista haria que subprocess volviera a escapar el -Command de
        # PowerShell antes de entregarlo a cmd.exe.
        return (
            f"{subprocess.list2cmdline([_cmd_executable()])} "
            f"/d /k {tool['cmd_command']}"
        )
    if tool and tool.get("runner") == "powershell":
        powershell_command = [
            _powershell_executable(),
            "-NoLogo",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            full_path,
        ]
        return [
            _cmd_executable(),
            "/d",
            "/k",
            subprocess.list2cmdline(powershell_command),
        ]
    return [full_path]


def _run_tool(full_path, tool=None, args=None, out_dir=None, done_text=None):
    working_directory = os.path.dirname(full_path) if full_path else _base_dir()
    console_tool = _is_console_tool(tool)
    if console_tool and out_dir:
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError:
            get_logger().warning(
                "No se pudo crear la carpeta de resultados %s", out_dir, exc_info=True
            )
    command = _tool_command(full_path, tool, args, out_dir, done_text)
    if tool and tool.get("run_as_admin") and sys.platform.startswith("win"):
        if console_tool:
            # Se entrega a cmd.exe como texto literal: conserva las comillas
            # internas y abre la consola normal de Windows con UAC.
            line = _zimmerman_launch_line(full_path, tool, args, out_dir, done_text)
            _run_command_elevated(
                _cmd_executable(),
                [],
                working_directory,
                raw_arguments=f'/d /k "{line}"',
            )
        elif isinstance(command, str) and tool.get("cmd_command"):
            _run_command_elevated(
                _cmd_executable(),
                [],
                working_directory,
                raw_arguments=f"/d /k {tool['cmd_command']}",
            )
        elif tool.get("runner") == "powershell" and isinstance(command, list) and len(command) == 4:
            # command = [cmd, /d, /k, "powershell ... -File <ruta>"]. Se entrega a cmd.exe como
            # texto literal: pasar la ultima parte como argumento la volveria a escapar con \"
            # y cmd.exe no entiende ese escape (fallaria con rutas con espacios).
            _run_command_elevated(
                command[0],
                [],
                working_directory,
                raw_arguments=f'{command[1]} {command[2]} "{command[3]}"',
            )
        else:
            _run_command_elevated(command[0], command[1:], working_directory)
        return True
    popen_kwargs = {"cwd": working_directory}
    needs_console = tool and (
        tool.get("runner") == "powershell" or tool.get("cmd_command") or console_tool
    )
    if needs_console and sys.platform.startswith("win"):
        popen_kwargs["creationflags"] = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
    try:
        subprocess.Popen(command, **popen_kwargs)
        return False
    except OSError as exc:
        if not sys.platform.startswith("win") or getattr(exc, "winerror", None) != 740:
            raise
        if console_tool:
            line = _zimmerman_launch_line(full_path, tool, args, out_dir, done_text)
            _run_command_elevated(
                _cmd_executable(),
                [],
                working_directory,
                raw_arguments=f'/d /k "{line}"',
            )
        elif isinstance(command, str) and tool and tool.get("cmd_command"):
            _run_command_elevated(
                _cmd_executable(),
                [],
                working_directory,
                raw_arguments=f"/d /k {tool['cmd_command']}",
            )
        else:
            _run_command_elevated(command[0], command[1:], working_directory)
        return True


def _run_tool_elevated(full_path):
    """Solicita elevacion mediante el UAC oficial de Windows."""
    _run_command_elevated(full_path, [], os.path.dirname(full_path))


def _run_command_elevated(
    executable, arguments, working_directory, raw_arguments=None
):
    """Ejecuta un comando mediante el verbo oficial runas de Windows."""
    import ctypes

    shell_execute = ctypes.windll.shell32.ShellExecuteW
    shell_execute.argtypes = [
        ctypes.c_void_p,
        ctypes.c_wchar_p,
        ctypes.c_wchar_p,
        ctypes.c_wchar_p,
        ctypes.c_wchar_p,
        ctypes.c_int,
    ]
    shell_execute.restype = ctypes.c_void_p
    result = shell_execute(
        None,
        "runas",
        executable,
        raw_arguments
        if raw_arguments is not None
        else (subprocess.list2cmdline(arguments) if arguments else None),
        working_directory,
        1,
    )
    result_code = int(result or 0)
    if result_code <= 32:
        raise ToolDownloadError(
            f"Windows no pudo iniciar el archivo (ShellExecute: {result_code}). "
            "Comprueba el aviso UAC, las dependencias y el historial de proteccion de Windows."
        )


def launch_tool(
    category_id,
    tool,
    on_missing=None,
    on_error=None,
    on_status=None,
    on_progress=None,
    args=None,
    out_dir=None,
    done_text=None,
):
    """Descarga la herramienta si hace falta y despues la abre automaticamente."""
    name = tool.get("name", "Herramienta")
    full_path = resolve_tool_path(category_id, tool)
    direct_command = tool.get("cmd_command")
    browser_url = tool.get("browser_url")
    configured = bool(
        direct_command
        or browser_url
        or (full_path and (tool.get("url") or tool.get("embedded_script") is not None or _uses_bundled(tool)))
    )

    def run(path):
        if args is None and out_dir is None:
            return _run_tool(path, tool)
        return _run_tool(path, tool, args=args, out_dir=out_dir, done_text=done_text)

    try:
        if browser_url:
            opened = webbrowser.open_new_tab(browser_url)
            if not opened:
                raise ToolDownloadError("Windows no pudo abrir el navegador predeterminado")
            if on_status:
                on_status(f"{name} se abrio en el navegador.")
            return True

        if direct_command:
            elevated = run(None)
            if on_status:
                if elevated:
                    on_status(f"{name} solicito permisos de administrador mediante UAC.")
                else:
                    on_status(f"{name} se abrio correctamente.")
            return True

        if _is_valid_install(full_path, tool):
            elevated = run(full_path)
            if on_status:
                if elevated:
                    on_status(f"{name} solicito permisos de administrador mediante UAC.")
                else:
                    on_status(f"{name} se abrio correctamente.")
            return True

        if configured:
            if on_status:
                on_status(f"Descargando y verificando {name}...")
            try:
                full_path = _download_tool(
                    category_id, tool, full_path, on_progress=on_progress
                )
            except _RECOVERABLE:
                previous = _previous_install(full_path, tool)
                if not previous:
                    raise
                full_path = previous
                if on_status:
                    on_status(f"No se pudo actualizar {name}; se abre la copia ya descargada.")
            elevated = run(full_path)
            if on_status:
                if elevated:
                    on_status(
                        f"{name} se descargo y solicito permisos de administrador mediante UAC."
                    )
                else:
                    on_status(f"{name} se descargo y se abrio correctamente.")
            return True

        if tool.get("url"):
            webbrowser.open(tool["url"])
            return True

        if on_missing:
            expected = full_path or "(sin path configurado)"
            on_missing(
                f"'{name}' todavia no tiene funcion configurada.\n"
                f"Ruta esperada:\n{expected}"
            )
        return False
    except Exception as exc:  # noqa: BLE001 - nada debe tumbar el hilo de la herramienta
        get_logger().error("Fallo al iniciar %s", name, exc_info=True)
        detail = str(exc) if isinstance(exc, ToolDownloadError) else net.describe_error(exc)
        if on_error:
            on_error(f"No se pudo descargar o iniciar {name}:\n{detail}")
        return False


def open_tools_folder(category_id=None):
    """Abre la carpeta visible de programas descargados (sin carpetas de categoria)."""
    target = ensure_tools_root()
    os.makedirs(target, exist_ok=True)

    if sys.platform.startswith("win"):
        os.startfile(target)  # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        subprocess.Popen(["open", target])
    else:
        subprocess.Popen(["xdg-open", target])
