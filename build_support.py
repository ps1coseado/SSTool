"""Validate the Windows build runtime before PyInstaller starts."""
import struct
import sys


def main():
    if sys.platform != 'win32' or sys.version_info[:2] != (3, 12):
        print('Error de preparacion: Usa Python 3.12 para Windows.', file=sys.stderr)
        return 1
    if struct.calcsize('P') != 8:
        print('Error de preparacion: Usa Python de 64 bits.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
