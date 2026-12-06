# SSTool+

**A fast, searchable launcher for Windows forensic and screenshare tools.**

**184 tools · 13 categories · English & Español · one clean interface**

[![Windows 10/11 x64](https://img.shields.io/badge/Windows-10%20%7C%2011%20x64-0078D4?style=flat-square&logo=windows11&logoColor=white)](https://github.com/ps1coseado/SSTool)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![184 tools](https://img.shields.io/badge/tools-184-00c2b8?style=flat-square)](https://github.com/ps1coseado/SSTool)
[![13 categories](https://img.shields.io/badge/categories-13-1f6feb?style=flat-square)](https://github.com/ps1coseado/SSTool)
[![166 tests](https://img.shields.io/badge/tests-166%20passing-2ea043?style=flat-square)](https://github.com/ps1coseado/SSTool)
[![MIT](https://img.shields.io/badge/license-MIT-3da639?style=flat-square)](LICENSE)

[**Download**](https://github.com/ps1coseado/SSTool/releases) · [**Build from source**](#build-from-source) · [**Discord**](https://discord.gg/bhD5sheFf4)

> [!WARNING]
> SSTool+ launches Administrator-level, dual-use software. Use it only on systems you own or have **explicit written permission** to examine. You are responsible for authorization, local law, and each upstream tool's license.

---

## What it is

SSTool+ is a launcher, not a forensic suite. It gives you one catalog for tools made by Orbdiff, Spokwn, MeowTonynoh, Inkenal, Turkicc, sorted, NirSoft, Eric Zimmerman, Microsoft Sysinternals, and other authors.

Pick a tool and SSTool+ resolves its source, downloads it, validates it when a hash is available, stores it in its own folder, and launches it with the right privileges. Console tools get editable command presets. Browser-only entries open their official page.

## Highlights

- **184 tools across 13 categories** — forensic parsers, screenshare utilities, scripts, runtimes, memory tools, and download pages.
- **Instant search** across names, English/Spanish descriptions, and sources.
- **Bilingual UI** — English and Español, switchable from Settings.
- **11 secondary colours** — Blue, Red, Grey, White, Green, Yellow, Orange, Violet, Pink, Cyan, and Turquoise.
- **New typography** — Manrope for the interface, Instrument Serif for branding, JetBrains Mono for console output.
- **Clean titlebar** — no logo image; the app keeps only the SSTool+ wordmark.
- **Integrity checks** — SHA-256 when configured, PE/script/JAR validation, safe ZIP extraction, and install markers.
- **No telemetry** — only the downloads and pages you choose.

## Categories

| Category | Tools | Focus |
|:---|---:|:---|
| Orbdiff/Others | 17 | Forensic parsers and artifact utilities |
| MeowTonynoh | 6 | Screenshare anticheat tools |
| Spokwn | 11 | Windows artifact parsers |
| Vigil | 4 | Registry, tasks, steganography, memory |
| Turkicc | 11 | Fakers, DMA, Minecraft, and steganography |
| Sorted | 3 | StormSS and anti-cheat utilities |
| NirSoft | 19 | Windows utilities and history viewers |
| Eric Zimmerman | 10 | Forensic parsers and explorers |
| Scripts | 41 | PowerShell helpers and detectors |
| Sysinternals | 6 | Microsoft utilities and memory acquisition |
| Other Tools | 36 | Additional utilities, decompilers, and recovery tools |
| Dependencies | 4 | .NET, Visual C++, and Java runtimes |
| Websites | 16 | Official download and analysis pages |
| **Total** | **184** | |

Scaan tools are kept in **Other Tools**. DetectAC is intentionally not included.

## Quick start

### Use the executable

1. Open [Releases](https://github.com/ps1coseado/SSTool/releases).
2. Download `SSTool+.exe`.
3. Put it in a writable folder and run it.
4. Accept the UAC prompt.
5. Skip the intro and choose a category, search, or open Settings.

If no release is published yet, build from source below.

### Run from source

**Requirements:** Windows 10/11 x64, Python 3.12 x64 with Tcl/Tk, and internet access for tool downloads.

```bat
git clone https://github.com/ps1coseado/SSTool.git
cd SSTool
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python main.py
```

The app requests Administrator rights through UAC. If WebView2 is missing, it offers to install the official Microsoft runtime or falls back to your browser.

## Build from source

```bat
py -3.12 -m venv .build-venv-312
.build-venv-312\Scripts\python.exe -m pip install --no-cache-dir -r requirements-build.txt
.build-venv-312\Scripts\python.exe -m unittest discover -s tests -v
.build-venv-312\Scripts\python.exe -m PyInstaller --noconfirm --clean SSTool+.spec
```

Output: `dist\SSTool+.exe`.

The build is a PyInstaller one-file executable with a UAC administrator manifest and **no custom icon resource**. It is not code-signed, so SmartScreen may warn on first launch.

> This repository contains source code only. Build scripts (`.bat`), compiled executables, virtual environments, and third-party binaries are intentionally not published. The app downloads tools from their official sources. If you want to use the bundled EXE entries offline, place them in `bundled_tools/`.

## How it works

- `core/data.py` is the main catalog: names, descriptions, sources, hashes, runners, and bundled entries.
- `core/extra_tools.py` adds the newer categories and reference tools.
- `core/launcher.py` handles downloads, GitHub releases, MediaFire pages, ZIP/GZIP extraction, validation, install markers, and launching.
- `ui/web_app.py` injects the live catalog into `assets/interface-template.html` and serves it through WebView2.
- `assets/interface-template.html` contains the interface, embedded fonts, category images, themes, and the secondary-colour setting.
- `bundled_tools/` holds the PowerShell helpers included with the source. Third-party EXEs are not committed.

### Where files go

| Path | Contents |
|:---|:---|
| `%USERPROFILE%\Downloads\SSTool\Programs\<Tool>` | One persistent folder per downloaded tool |
| `%USERPROFILE%\Downloads\SSTool\Resultados` | Output from console and result-producing tools |
| `%LOCALAPPDATA%\PsicoseadoSSTool\sstool.log` | Rotating application log |

## Project structure

```text
SSTool/
├── main.py                     # Entry point, UAC, single-instance guard
├── core/
│   ├── data.py                 # Main tool catalog
│   ├── extra_tools.py          # New categories and additional tools
│   ├── launcher.py             # Download, validate, install, launch
│   ├── i18n.py                 # English/Spanish labels and descriptions
│   └── ...
├── ui/
│   ├── web_app.py              # WebView2 bridge and catalog injection
│   └── ...
├── assets/
│   ├── interface-template.html # Interface, fonts, images, themes
│   └── ...
├── bundled_tools/              # Bundled PowerShell helpers (no third-party EXEs)
├── tests/                      # 166 unit tests
├── SSTool+.spec                # PyInstaller configuration
├── requirements.txt
├── requirements-build.txt
├── SECURITY.md
├── THIRD_PARTY_NOTICES.md
├── CONTRIBUTING.md
└── LICENSE
```

## Tests

```bat
python -m unittest discover -s tests -v
```

The suite covers catalog inventory, category order and counts, download and extraction behavior, validation, install markers, UI generation, settings persistence, language switching, and launch routing. Current status: **166 passing**.

## Security

SSTool+ is a thin layer around third-party software. It does not sandbox or audit the tools it launches. Remote scripts can change independently of this repository.

- Prefer official release URLs.
- Verify hashes when the publisher provides them.
- Review a tool's source and license before running it on a real case.
- Do not publish credentials, private logs, or personal forensic data in issues.
- Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md).

## Credits

Built by [Psicoseado](https://github.com/ps1coseado). Thanks to Orbdiff, Spokwn, MeowTonynoh, Inkenal, Turkicc, sorted, NirSoft, Eric Zimmerman, Microsoft Sysinternals, Scaan, and every other upstream author included in the catalog.

Tools and scripts remain the property of their respective authors and keep their own licenses. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## License

SSTool+'s original source code and assets are released under the [MIT License](LICENSE). Third-party tools, installers, and scripts are not covered by MIT.

---

<p align="center"><sub>Windows 10/11 x64 · Python 3.12 · WebView2 · PyInstaller</sub></p>
