"""Integracion con el shell de Windows: instancia unica e identidad de proceso."""

import ctypes
import os
import sys

from core.config import APP_USER_MODEL_ID


ERROR_ALREADY_EXISTS = 183
SW_RESTORE = 9
_instance_mutex = None


def acquire_single_instance(name="Local\\Psicoseado.SSTool.SingleInstance"):
    """False si ya hay otra instancia abierta (se trae su ventana al frente).

    Dos instancias comparten el perfil de WebView2 y pueden bloquearlo o corromperlo.
    Si el mutex no se puede crear se permite continuar: nunca bloquea el arranque.
    """
    global _instance_mutex
    if not sys.platform.startswith("win"):
        return True
    try:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CreateMutexW.restype = ctypes.c_void_p
        kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_wchar_p]
        handle = kernel32.CreateMutexW(None, False, name)
        if not handle:
            return True
        if ctypes.get_last_error() == ERROR_ALREADY_EXISTS:
            _focus_existing_window()
            return False
        _instance_mutex = handle  # se libera al cerrar el proceso
    except (AttributeError, OSError):
        return True
    return True


def _focus_existing_window(title="SSTool+"):
    try:
        user32 = ctypes.windll.user32
        user32.FindWindowW.restype = ctypes.c_void_p
        user32.FindWindowW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
        user32.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]
        user32.SetForegroundWindow.argtypes = [ctypes.c_void_p]
        hwnd = user32.FindWindowW(None, title)
        if hwnd:
            user32.ShowWindow(hwnd, SW_RESTORE)
            user32.SetForegroundWindow(hwnd)
    except (AttributeError, OSError):
        pass


def configure_process_identity():
    """Asigna identidad estable para el icono y agrupacion en la taskbar."""
    if not sys.platform.startswith("win"):
        return
    try:
        set_app_id = ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID
        set_app_id.argtypes = [ctypes.c_wchar_p]
        set_app_id.restype = ctypes.c_long
        set_app_id(APP_USER_MODEL_ID)
    except (AttributeError, OSError):
        pass


def asset_path(filename):
    """Devuelve la ruta de un asset en codigo fuente o PyInstaller."""
    pyinstaller_root = getattr(sys, "_MEIPASS", None)
    base = pyinstaller_root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "assets", filename)
