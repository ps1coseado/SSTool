<div align="center">
  <img src="docs/banner.png" alt="SSTool+ — forensic and screenshare tool launcher" width="100%">
</div>

<h1 align="center">SSTool+</h1>

<p align="center">
  <strong>The fast, searchable launcher for Windows forensic and screenshare tools.</strong><br>
  168 tools · 13 categories · one searchable GUI · English &amp; Español
</p>

<p align="center">
  <img alt="Windows 10/11 x64" src="https://img.shields.io/badge/Windows-10%20%7C%2011%20x64-0078D4?style=flat-square&logo=windows11&logoColor=white">
  <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="168 tools" src="https://img.shields.io/badge/tools-168-00c2b8?style=flat-square">
  <img alt="13 categories" src="https://img.shields.io/badge/categories-13-1f6feb?style=flat-square">
  <img alt="English and Spanish" src="https://img.shields.io/badge/UI-English%20%7C%20Espa%C3%B1ol-2ea043?style=flat-square">
  <img alt="MIT license" src="https://img.shields.io/badge/license-MIT-3da639?style=flat-square">
  <img alt="144 tests passing" src="https://img.shields.io/badge/tests-144%20passing-2ea043?style=flat-square&logo=githubactions&logoColor=white">
</p>

<p align="center">
  <a href="https://github.com/ps1coseado/Detected-Tool/releases"><img alt="Download SSTool+" src="https://img.shields.io/badge/Download-SSTool%2B.exe-00c2b8?style=for-the-badge&logo=windows&logoColor=white"></a>
  <a href="#tool-catalog"><img alt="Explore the tool catalog" src="https://img.shields.io/badge/Explore-168_tools-1f6feb?style=for-the-badge&logo=bookstack&logoColor=white"></a>
  <a href="#build-from-source"><img alt="Build from source" src="https://img.shields.io/badge/Build-BUILD_EXE.bat-6e40c9?style=for-the-badge&logo=python&logoColor=white"></a>
  <a href="https://discord.gg/bhD5sheFf4"><img alt="Join the Discord" src="https://img.shields.io/badge/Discord-Join-5865F2?style=for-the-badge&logo=discord&logoColor=white"></a>
</p>

SSTool+ is a Windows 10/11 x64 desktop launcher for forensic analysts, screenshare reviewers, and power users who need a large toolkit without a large setup. It puts **168 tools** from **13 categories** behind one dark, searchable interface, downloads each tool from the source defined in its catalog, verifies the payload when a hash is available, stores every tool in its own folder, and launches it with the right privileges.

It is a **launcher**, not a forensic suite: the tools are third-party projects with their own authors, licenses, and behavior. SSTool+ adds the catalog, download pipeline, integrity checks, bilingual interface, and a focused black-and-gray presentation around them.

> [!WARNING]
> Use SSTool+ only on systems you own or have **explicit written permission** to examine. Many tools run as Administrator, and some are dual-use utilities that antivirus engines may flag. You are responsible for complying with local law, authorization boundaries, and each upstream tool's license.

> **Idioma:** La interfaz está disponible en **English** y **Español**. Este README está en inglés; el selector de idioma está en **Settings → Language**.

---

## Table of contents

- [Why SSTool+?](#why-sstool)
- [Screenshots](#screenshots)
- [What's new](#whats-new)
- [Tool catalog](#tool-catalog)
  - [Category summary](#category-summary)
  - [Full catalog](#full-catalog)
- [Quick start](#quick-start)
- [Using SSTool+](#using-sstool)
- [How it works](#how-it-works)
- [Security and integrity](#security-and-integrity)
- [Build from source](#build-from-source)
- [Project structure](#project-structure)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)
- [FAQ](#faq)
- [Contributing](#contributing)
- [Credits](#credits)
- [License](#license)
- [Disclaimer](#disclaimer)

---

## Why SSTool+?

| | | |
|:---|:---|:---|
| **168 tools, 13 categories**<br>Forensic parsers, NirSoft utilities, Eric Zimmerman tools, PowerShell scripts, runtimes, and 30 Other Tools. | **One-click pipeline**<br>Click a card and SSTool+ resolves the source, downloads, validates, stores, and launches the tool. | **Integrity first**<br>SHA-256 when configured, PE/script/JAR validation, safe ZIP extraction, and install markers. |
| **Fast, keyboard-first GUI**<br>Global search, category counters, tool metadata, and a low-cost no-animations mode. | **English &amp; Español**<br>Switch the whole interface and tool descriptions from Settings. English is the default. | **Built for Windows**<br>Windows 10/11 x64, UAC elevation, single-instance guard, WebView2 fallback, and rotating logs. |

### At a glance

| | |
|:---|:---|
| **Application** | SSTool+ |
| **Purpose** | Download, organize, and launch Windows forensic/screenshare tools |
| **Catalog** | 168 tools across 13 categories |
| **Other Tools** | 30 utilities, including 5 new additions |
| **Platform** | Windows 10 / 11 x64 |
| **Interface** | Black-and-gray dark theme, English/Español, tooltips, no-animations mode |
| **Runtime** | Python 3.12 + pywebview + Microsoft Edge WebView2 |
| **Build** | PyInstaller one-file executable with a UAC administrator manifest |
| **Default downloads** | `%USERPROFILE%\Downloads\SSTool\Programs\<Tool>` |
| **Default results** | `%USERPROFILE%\Downloads\SSTool\Resultados` |
| **License** | MIT for SSTool+'s original code; third-party tools keep their own licenses |
| **Author** | [Psicoseado](https://github.com/ps1coseado) |

---

## Screenshots

<p align="center">
  <img src="docs/screenshots/oceanica-main.jpg" alt="SSTool+ main window showing the Orbdiff/Others category, search bar, black-and-gray interface, and tool cards" width="100%">
</p>

<p align="center"><sub>The main window: black sidebar, global search, <b>Download all</b> / <b>Open folder</b>, category counters, and the tool grid.</sub></p>

| Intro | Settings |
|:---:|:---:|
| <img src="docs/screenshots/oceanica-intro.jpg" alt="SSTool+ intro with the Click to skip label" width="100%"> | <img src="docs/screenshots/oceanica-settings.jpg" alt="SSTool+ settings with no animations, tooltips, and language" width="100%"> |
| The animated ASCII koi intro with `> Click to skip....` | No Animations, Tooltips, and the English/Español selector |

<p align="center">
  <img src="docs/screenshots/oceanica-other-tools.jpg" alt="SSTool+ Other Tools category showing Disk Drill, Hollows Hunter, Magnet RAM Capture, Sakura Scanner, and JarSentinel" width="100%">
</p>

<p align="center"><sub><b>Other Tools (30)</b> — the five newest additions are visible in the final two rows: Disk Drill, Hollows Hunter, Magnet RAM Capture, Sakura Scanner, and JarSentinel.</sub></p>

---

## What's new

### Five new tools in Other Tools

| Tool | What it adds | Official page |
|:---|:---|:---|
| **Disk Drill** | Data recovery for deleted files and data lost to formatting, corruption, partition loss, or device failure. Supports multiple recovery methods and storage types. | [cleverfiles.com](https://www.cleverfiles.com/data-recovery-software.html) |
| **Hollows Hunter** | Scans running processes and recognizes/dumps potentially malicious implants: replaced or implanted PEs, shellcode, hooks, and in-memory patches. | [GitHub](https://github.com/hasherezade/hollows_hunter) |
| **Magnet RAM Capture** | Captures and exports physical memory for volatile evidence such as processes, network activity, credentials, and decrypted data. Opens the official Magnet Forensics page. | [magnetforensics.com](https://www.magnetforensics.com/resources/magnet-ram-capture/) |
| **Sakura Scanner** | Read-only forensic scanner for Minecraft screenshares. Confirms whether a file ran in the current instance using BAM, Prefetch, PCA, UserAssist, events, and memory from DPS/DiagTrack/PcaSvc/CSRSS. | [GitHub](https://github.com/ScaanSs/Sakura-Scanner) |
| **JarSentinel** | JD-GUI-style Java decompiler and cheat detector for Minecraft mods. Marks the exact class and line of each finding, decrypts strings by emulation, detects behavior-based automation, links classes, finds class tweakers, and verifies Modrinth/CurseForge origin. **Requires Java 21+.** | [GitHub](https://github.com/ScaanSs/JarSentinel) |

### Current build highlights

- **New black-and-gray workspace** — compact category sidebar, gray accent cards, tool metadata, global search, and a no-animations mode.
- **Skippable ASCII intro** — animated koi and `> Click to skip....`. Skip with a click, `Enter`, `Space`, or `Esc`.
- **New `<0)))><` icon** — the exact wide transparent logo, embedded in the executable at 7 icon sizes.
- **Java 21+ JAR pipeline** — SSTool+ finds a compatible Java installation and launches JAR tools with `javaw.exe -jar`; JarSentinel is the first tool using it.
- **GitHub brand link** — click the ASCII brand in the titlebar to open [github.com/ps1coseado](https://github.com/ps1coseado).
- **168 tools / 30 Other Tools** — the catalog now includes the five tools above, with permanent official pages for each.
- **No-animations mode** — Settings → **No Animations (Optimized Version)** disables the intro, background animation, mouse trail, and transitions to reduce CPU/GPU usage. The choice persists between sessions.
- **Global search** — `Ctrl+F` or `Ctrl+K` searches names, English/Spanish descriptions, and sources across all 168 tools.

---

## Tool catalog

### Category summary

| Category | Tools | Focus | Upstream |
|:---|---:|:---|:---|
| **Orbdiff/Others** | 17 | Forensic parsers and artifact utilities | [Orbdiff](https://github.com/Orbdiff) |
| **MeowTonynoh** | 6 | Screenshare anticheat and forensic tools | [MeowTonynoh](https://github.com/MeowTonynoh) |
| **Detect.ac** | 20 | Detect.ac utilities | [Detect.ac](https://detect.ac) |
| **Spokwn** | 11 | Windows artifact parsers | [Spokwn](https://github.com/spokwn) |
| **Vigil** | 4 | Vigil tools | [Vigil](https://github.com/vigilantism) |
| **DMA & Faker** | 13 | DMA and faker detection utilities | — |
| **NirSoft** | 19 | NirSoft utilities for logs, USB, registry, and history | [nirsoft.net](https://www.nirsoft.net) |
| **Eric Zimmerman** | 10 | Forensic parsers and explorers | [ericzimmerman.github.io](https://ericzimmerman.github.io/) |
| **Scripts** | 21 | Curated PowerShell/CMD helpers | — |
| **Sysinternals** | 6 | Sysinternals utilities | [Sysinternals](https://learn.microsoft.com/sysinternals/) |
| **Other Tools** | 26 | Additional utilities and runtimes | — |
| **Dependencies** | 4 | .NET Desktop Runtime, VC++, Java | — |
| **Websites** | 11 | Multi-purpose websites | — |
| **Total** | **168** | | |

### Full catalog

Legend: `BUNDLED` = packaged with SSTool+ · `SCRIPT` = PowerShell/CMD helper · `CONSOLE` = interactive command menu · `JAVA 21+` = requires Java 21 or newer · `OFFICIAL PAGE` = opens the vendor page instead of downloading a file.

<details>
<summary><strong>Orbdiff/Others</strong> — 14 tools</summary>

- [**PrefetchView++**](https://github.com/Orbdiff/PrefetchView) — Parses prefetch extracting file info
- [**BAMReveal**](https://github.com/Orbdiff/BAMReveal) — Parses BAM forensic artefact
- [**JournalParser**](https://github.com/Orbdiff/JournalParser) — Parses NTFS USNJournal entries
- [**Fileless**](https://github.com/Orbdiff/Fileless) — Detect fileless via eventlog + memdump
- [**JARParser**](https://github.com/Orbdiff/JARParser) — Parses JAR prefetch, DcomLaunch strings, etc
- [**PFTrace**](https://github.com/Orbdiff/PFTrace) — Rundll32/Regsvr32 prefetch analysis
- [**InjGen**](https://github.com/Orbdiff/InjGen) — Detects JNI/JVMTI memory injections
- [**DPS-Analyzer**](https://github.com/Orbdiff/DPS-Analyzer) — Analyzes DPS memory
- [**USBDetector**](https://github.com/Orbdiff/USBDetector) — Detects USB device history
- [**UserAssistView**](https://github.com/Orbdiff/UserAssistView) — Parser UserAssist artifact
- [**StringsParser**](https://github.com/Orbdiff/StringsParser) — Strings + YARA + signatures scanner
- [**Web Hollowing**](https://github.com/Orbdiff/WebHollowing) — this program was made to detect which domain or website a pc has accessed, even if the user is browsing in incognito mode, it is mainly intended for cases where web-based mouse configurators are being used, such as hub.atk.pro.
- **MFT-HardLink** `BUNDLED` — Detects hardlinks using the \$MFT
- **MFTParser** `BUNDLED` — Parses the \$MFT to CSV (for TLE)

</details>

<details>
<summary><strong>MeowTonynoh</strong> — 6 tools</summary>

- [**Meow Client Fucker**](https://github.com/MeowTonynoh/MeowClientFucker) — Forensic analysis tool for Minecraft screenshare anticheat. Detects cheat clients through RAM memory scanning (Javaw) and DNS cache analysis, with generic module detection that flags suspicious behavior independently from the client.
- [**Meow Resolver**](https://github.com/MeowTonynoh/MeowResolver) — A Windows forensic tool that detects and removes common bypass techniques, restrictions, and anti-forensic manipulations from the system registry, event logs, and file system.
- [**Meow Imports Checker**](https://github.com/MeowTonynoh/MeowImportsChecker) — Forensic analysis tool. Scans files for cheat client signatures, suspicious behavioral patterns, Strings, PE imports, obfuscation artifacts, and injection techniques — with integrated VirusTotal verification.
- [**Meow Mod Analyzer**](https://github.com/MeowTonynoh/MeowModAnalyzer) `SCRIPT` — CMD script to analyze Minecraft mods and identify potential cheat clients.
- [**Meow Doomsday Fucker**](https://github.com/MeowTonynoh/MeowDoomsdayFucker) — Doomsday detector
- [**Meow Novovare Fucker**](https://github.com/MeowTonynoh/MeowNovowareFucker) — Novoware detector

</details>

<details>
<summary><strong>Spokwn</strong> — 10 tools</summary>

- [**JournalTrace**](https://github.com/spokwn/JournalTrace) — Parses NTFS journal entries
- [**PcaSvcExecuted**](https://github.com/spokwn/pcasvc-executed) — Parses pcasvc with signatures + YARA
- [**ProcessParser**](https://github.com/spokwn/process-parser) — Strings of processes, signatures + YARA
- [**PathsParser**](https://github.com/spokwn/PathsParser) — Parses paths from .txt or .bin with signatures + YARA
- [**ActivitiesCache**](https://github.com/spokwn/ActivitiesCache-execution) — Execution via activitiescache.db + YARA
- [**BAMDeletedKeys**](https://github.com/spokwn/BamDeletedKeys) — Gathers BAM deleted keys
- [**PrefetchParser**](https://github.com/spokwn/prefetch-parser) — Parses prefetch with signatures + YARA
- [**KernelDumpTool**](https://github.com/spokwn/KernelLiveDumpTool) — Reads LiveKernel dumps, custom keywords
- [**BAMParser**](https://github.com/spokwn/BAM-parser) — BAM Artefact: signatures, paths + YARA
- **ReplaceParser** `BUNDLED` — Parses replaces

</details>

<details>
<summary><strong>NirSoft</strong> — 14 tools</summary>

- [**FullEventLogView**](https://www.nirsoft.net/utils/full_event_log_view.html) — View Windows event logs
- [**NetworkUsageView**](https://www.nirsoft.net/utils/network_usage_view.html) — Monitor network usage
- [**BrowserDownloadsView**](https://www.nirsoft.net/utils/web_browser_downloads_view.html) — View browser download history
- [**AlternateStreamView**](https://www.nirsoft.net/utils/alternate_data_streams.html) — View NTFS alternate data streams
- [**USBDeview**](https://www.nirsoft.net/utils/usb_devices_view.html) — Manage USB devices
- [**OpenSaveFilesView**](https://www.nirsoft.net/utils/open_save_files_view.html) — View Open/Save dialog history
- [**ExecutedProgramsList**](https://www.nirsoft.net/utils/executed_programs_list.html) — List executed programs
- [**TaskSchedulerView**](https://www.nirsoft.net/utils/task_scheduler_view.html) — View scheduled tasks
- [**JumpListsView**](https://www.nirsoft.net/utils/jump_lists_view.html) — View Windows Jump Lists
- [**WinPrefetchView**](https://www.nirsoft.net/utils/win_prefetch_view.html) — View Windows Prefetch files
- [**RegScanner**](https://www.nirsoft.net/utils/regscanner.html) — Advanced Registry scanner
- [**ShellBagsView**](https://www.nirsoft.net/utils/shell_bags_view.html) — View ShellBags entries
- [**LastActivityView**](https://www.nirsoft.net/utils/computer_activity_view.html) — View recent Windows activities and events
- [**BrowsingHistoryView**](https://www.nirsoft.net/utils/browsing_history_view.html) — View browsing history from multiple web browsers

</details>

<details>
<summary><strong>Eric Zimmerman</strong> — 10 tools</summary>

- [**AmcacheParser**](https://ericzimmerman.github.io/) `CONSOLE` — Parse Amcache.hve
- [**bstrings**](https://ericzimmerman.github.io/) `CONSOLE` — String extractor
- [**EvtxECmd**](https://ericzimmerman.github.io/) `CONSOLE` — Event log parser
- [**JumpListExplorer**](https://ericzimmerman.github.io/) — Jump List explorer (GUI)
- [**MFTECmd**](https://ericzimmerman.github.io/) `CONSOLE` — MFT parser
- [**PECmd**](https://ericzimmerman.github.io/) `CONSOLE` — Prefetch parser
- [**RegistryExplorer**](https://ericzimmerman.github.io/) — Registry viewer (GUI)
- [**ShellBagsExplorer**](https://ericzimmerman.github.io/) — ShellBags viewer (GUI)
- [**SrumECmd**](https://ericzimmerman.github.io/) `CONSOLE` — SRUM parser
- [**TimelineExplorer**](https://ericzimmerman.github.io/) — CSV timeline viewer (GUI)

</details>

<details>
<summary><strong>Scripts</strong> — 29 tools</summary>

- [**AguaScript**](https://github.com/AguaConGas17/Powershells) `SCRIPT` — Detects multiple threats against a Scheduled Task on a user's PC using a PowerShell script.
- [**Lilith Script**](https://github.com/inkenal/rbw-SS-ps) — Detects multiple threats against a SS on a users PC
- [**Lilith Services Enabler**](https://github.com/praiselily/lilith-ps) `SCRIPT` — Detects enabled and disabled services including their start up time and how they are running letting us enable them or disable them.
- [**Real Doomsday Detector**](https://github.com/reala1-staff/DoomsdayScannerModified) — Detects Doomsday Client on the user's PC.
- [**Lilith DoomsDay Finder**](https://github.com/praiselily/lilith-ps) — Fast runable script to detect DoomsDay client on a users PC
- **VPN Detector** `SCRIPT` — Detects active VPN/Proxy active on the users PC.
- [**RecordingKiller**](https://github.com/Orbdiff/powershell) `SCRIPT` — Kill recording processes (or atleast try to)
- [**Habibi Mod Analyzer**](https://github.com/HadronCollision/PowershellScripts) — Revisará los mods de la carpeta que le indique y te dirá si son mods verificados o no. También revisará strings sospechosas: ...
- [**Macro Catcher**](https://github.com/zeezyexe/macro-scanner) — Detects multiple mouse macro options and opened software
- **Journal Deleted Detector** `SCRIPT` — Detects deleted Journal
- [**SSITA Process Info**](https://github.com/ScreenShareITA/ScreenShare) — The following script allows you to check certain services and processes. You will be able to view their status, uptime, suspended threads, and other additional data: ...
- [**PureIntent BAM**](https://github.com/PureIntent/ScreenShare) — A script almost identical to RedLotusBam, but with additional information. You will be able to view the Bam Entries.
- [**P1AE Class Loader Dump**](https://github.com/p1aegg/powershell) — A PowerShell script that connects to the live `javaw.exe` and dumps all class loaders + the classes each one loaded. This is the discovery tool for class-level injection (cheats that load bytecode via custom class loaders).
- [**Yarp's Mod Analyzer**](https://github.com/YarpLetapStan/PowershellScripts) — Runs YarpLetapStan mod analyzer v6.0
- [**Nicc Services Checker**](https://github.com/NiccBlahh/ServiceChecker) — Run Nicc/Services-checker from GitHub
- [**Decrypt Blocker**](https://github.com/lea13245/decrypt-bitlocker) — Enumerates all system volumes (with letter, without letter and RAW).
- [**Prefetch Integrity**](https://github.com/bacanoicua/Screenshare) — Analyzes Prefetch Integrity for Bypass Attempts
- [**JVM Inspector**](https://github.com/MeowTonynoh/Tonynoh-PS1) — The following script its going to get the actual processes of Java/Javaw to inspect the CommandLine of each one of the proceses it finds
- [**Class Loader Dump**](https://github.com/p1aegg/powershell) — The following script is going to let you detect class that have been loaded outside the conventional carpets like the mods, librery, processed mods, etc.
- **Signatures** — The following script, will let you verify paths of archives that you save in a .txt file and it will tell you if it is that the archive is present in that route including if it haves a signature.
- [**BAM Parser Script**](https://github.com/spokwn/powershells) — BAM Parser but in a script made by spokwn
- [**PsicoChecker**](https://github.com/Psicosiadov2/Script) — Services, Registry, Eventlogs and basically a lot of stuff to help a ScreenSharer.
- **Pca-Files** `BUNDLED` `SCRIPT` — Analyzes PCA files
- **ShellSearch** `BUNDLED` `SCRIPT` — Searches for suspicious commands in PowerShell
- **CommonDirectories** `BUNDLED` `SCRIPT` — Scans the common directories
- [**Signed Scheduled Tasks (Lilith)**](https://github.com/praiselily/lilith-ps) — Scheduled tasks with signature checks
- [**SchedulesV2 (Lilith)**](https://github.com/praiselily/lilith-ps) — Suspicious or unsigned scheduled tasks
- [**Harddisk Converter (Lilith)**](https://github.com/praiselily/lilith-ps) — Converts \Device\HarddiskVolume paths in diskpaths.txt to C:\…
- [**IHateScreenSharing (Lilith)**](https://github.com/praiselily/lilith-ps) — Undoes anti-SS blocks: hosts, firewall, policies, Prefetch permissions…

</details>

<details>
<summary><strong>Other Tools</strong> — 30 tools</summary>

- **Jarabel** — Locate .jar files with detailed checks
- **Luyten** — Luyten Java decompiler
- [**Everything**](https://www.voidtools.com/) — Everything search engine
- [**System Informer**](https://github.com/winsiderss/si-builds) — A highly powerful, multipurpose tool that helps you monitor system resources, debug software, and detect malware. It makes accessing services and processes very easy, allowing us to dump and analyze them to look for cheats. The most commonly used services are: ...
- [**MacroScanner**](https://github.com/Lafferrr/MacroScanner) — Automated macro scanner for users doing SS.
- [**Browser Checker**](https://github.com/ricniclac2/msc-browser-scanner) — This tool lets you scan a users browser for malicious cheat client website visits / will tell you if they downloaded a cheat client from that website
- [**MarsPixelDumpAnalyzer**](https://github.com/zedoonvm1/MarsPixelDumpAnalyzer) — The tool allows you to analyze kernel live dumps and RAM dumps, generating output folders where you can investigate a wide range of potential bypass and evasion techniques, including: ...
- [**P1AE Scanner**](https://github.com/p1aegg/javaw) — A screenshare tool that scans the javaw.exe processes memory for known and unknown cheat strings
- [**VMAware**](https://github.com/NotRequiem/VMAware) — Virtual machine detector.
- **RedLotus Mod Analyzer** — Automatically detects the running javaw.exe process and scans the mods currently loaded in memory.
- **PJ Cheat Scanner Lite** — Strings Checker
- [**Velociraptor**](https://github.com/Velocidex/velociraptor) — Velociraptor is an endpoint visibility and collection tool. It collects host-based state information with Velociraptor Query Language (VQL) queries and supports digital forensics and incident response at scale.
- [**FTK Imager**](https://www.exterro.com/digital-forensics-software/ftk-imager) — Exterro FTK Imager is a free forensic imaging and preview tool. It creates exact copies of digital evidence, previews files and folders, captures RAM, and generates hash reports to preserve evidence integrity.
- **Java Library Analizer** — Lafferr Java Library Analyzer
- **Eventvwr Parser** `BUNDLED` — SS tool that reads the Windows events and shows them all together in one place, so you don't have to keep opening Event Viewer and filtering log by log like a maniac.
- **jd-gui** `BUNDLED` — Java decompiler
- **DiskPart+** `BUNDLED` — DiskPart+ logs everything that happens to a computer's disks: disks and USB drives that are plugged in and removed, virtual disks (VHD/VHDX/ISO) that are mounted and ejected, drive letters that are assigned or removed, partitions created or deleted, formatted disks, and programs or files used from other disks.
- **LogFileParser** `BUNDLED` — Analyzes the NTFS \$LogFile (the file system's transaction log) and shows which files and folders were created, renamed or deleted. It also shows the \$UsnJrnl records that are still stored inside the log.
- [**Jumplens**](https://github.com/diquu/jumplens) — Parses every Jump List on the PC (automatic/custom, ~RF*.TMP too) with a Microsoft-signed filter and CSV export
- [**Hayabusa**](https://github.com/Yamato-Security/hayabusa) — Threat hunting over event logs
- [**HxD**](https://mh-nexus.de/en/hxd/) — Hex editor (installer)
- [**MftParser**](https://github.com/PabloRelojeroo/MFTParser) — Parses the raw NTFS \$MFT and lists file names, paths, timestamps, attributes, alternate data streams, and deleted or timestomped entries.
- [**RegistryScanner**](https://github.com/Inkenal/RegistryScanner) — Vigil Registry Scanner is a Windows tool for inspecting registry persistence, execution history, and suspicious file references. It lets you review findings, check file signatures, and export results for further investigation.
- [**TaskParser**](https://github.com/Inkenal/TaskParser) — Vigils Task Parser is a Windows desktop tool for inspecting scheduled tasks and finding signs of suspicious activity or persistence. It shows task actions, arguments, triggers, signatures, and related registry entries in a searchable table.
- [**StegDetect**](https://github.com/Inkenal/StegDetect) — Vigils StegDetect is a Windows desktop tool that checks whether a file's contents match its extension and looks for signs of hidden data in supported images and audio files.
- [**Disk Drill**](https://www.cleverfiles.com/data-recovery-software.html) — Disk Drill data recovery software for PC can help recover deleted files and data lost due to formatting, device corruption, partition loss, etc. Supports any storage device. Multiple data recovery methods available.
- [**Hollows Hunter**](https://github.com/hasherezade/hollows_hunter) — Scans all running processes. Recognizes and dumps a variety of potentially malicious implants (replaced/implanted PEs, shellcodes, hooks, in-memory patches).
- [**Magnet RAM Capture**](https://www.magnetforensics.com/resources/magnet-ram-capture/) `OFFICIAL PAGE` — Capture and export physical memory to recover volatile evidence such as processes, network activity, credentials, and decrypted data.
- [**Sakura Scanner**](https://github.com/ScaanSs/Sakura-Scanner) — Forensic scanner for Minecraft screenshares: confirms whether a file (.exe, .dll, .jar...) ran in the current instance (since the last boot or Java session). It only counts real evidence: BAM, Prefetch, PCA, UserAssist, events and memory from DPS, DiagTrack, PcaSvc and CSRSS. No false positives. C++ / ImGui, read-only.
- [**JarSentinel**](https://github.com/ScaanSs/JarSentinel) `JAVA 21+` — JD-GUI-style Java decompiler and cheat detector for Minecraft mods. It marks the exact class and line of each finding, decrypts strings by emulation, detects behavior-based automation (Grim-style), links classes, finds class tweakers, and verifies the origin on Modrinth/CurseForge.

</details>

<details>
<summary><strong>Dependencies</strong> — 4 tools</summary>

- [**.NET 10.0**](https://dotnet.microsoft.com/download/dotnet) — The .NET Desktop Runtime enables you to run existing Windows desktop applications.
- [**.NET 9.0**](https://dotnet.microsoft.com/download/dotnet) — The .NET Desktop Runtime enables you to run existing Windows desktop applications.
- [**Microsoft Visual C++ v14**](https://learn.microsoft.com/cpp/windows/latest-supported-vc-redist) — runtime library and compiler toolset used by Microsoft to build, run, and execute C++ applications across Visual Studio versions
- [**Java**](https://www.java.com/en/download/) — Designed to run, develop, and manage robust, object-oriented applications on Microsoft Windows environments.

</details>


<p align="right"><a href="#tool-catalog">Back to catalog ↑</a></p>

> Descriptions are the same text shown in the app. Some upstream descriptions are short or end with a colon; they are preserved as published, with `...` added only where the original text is visibly incomplete.
>
> **Upstream note:** the RedLotus Mod Analyzer repository is currently unavailable, so its catalog entry has no source link.

---

## Quick start

### Option A — Use the executable

1. Open the [Releases page](https://github.com/ps1coseado/Detected-Tool/releases).
2. Download `SSTool+.exe` when a build is published.
3. Put it in a folder you can write to (not `Program Files`).
4. Double-click it and accept the UAC prompt.
5. Wait for the intro, or click / press `Enter`, `Space`, or `Esc` to skip it.
6. Pick a category, search for a tool, or press **Download all**.

> **No release published yet?** Use Option B. `BUILD_EXE.bat` produces `dist\SSTool+.exe` locally.

### Option B — Run from source

**Requirements:** Windows 10/11 x64, Python 3.12 x64, and an internet connection for tool downloads.

```bat
git clone https://github.com/ps1coseado/Detected-Tool.git SSTool+
cd SSTool+
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python main.py
```

`python main.py` relaunches itself with administrator rights through UAC. The app creates its data folder, prepares the local page, and opens the native WebView2 window.

> If WebView2 is missing, SSTool+ offers to install the official Microsoft runtime. If the native window still cannot start, it falls back to your default browser through a local bridge. Individual tool launches still work, but bulk downloads, folder controls, and other native-window actions may be unavailable.

---

## Using SSTool+

<p align="center">
  <img src="docs/screenshots/oceanica-search.jpg" alt="SSTool+ global search for magnet showing Magnet RAM Capture" width="85%">
</p>

<p align="center"><sub>Global search is not limited to the selected category: it searches every tool name, description, and source.</sub></p>

| Control | What it does |
|:---|:---|
| **Search** | Searches all 168 tools by name, English/Spanish description, and source. Shortcut: `Ctrl+F` or `Ctrl+K`. |
| **Download all** | Queues every visible tool that has a downloadable file source. In a category, that is the category; in search results, that is the matching set. Browser-only, bundled, and command-only entries are skipped. |
| **Open folder** | Opens `%USERPROFILE%\Downloads\SSTool\Programs` in Explorer. |
| **Settings** | Opens **No Animations**, **Tooltips**, and **Language** (English/Español). |
| **Tool card** | Downloads the tool if needed, validates it, and launches it. A five-second cooldown prevents accidental double launches. |
| **Tooltip** | Hover a card to see its description, source, version, and type. Tooltips can be disabled in Settings. |
| **Category row** | Shows the category name and tool count. The active row is highlighted. |
| **Window controls** | Minimize, maximize, and close from the titlebar. The window is resizable (minimum 900×540). |

### Keyboard shortcuts

| Shortcut | Action |
|:---|:---|
| `Ctrl+F` / `Ctrl+K` | Focus the global search box |
| `Esc` | Clear the search, or close the search box when it is empty |
| `Enter` / `Space` / `Esc` | Skip the intro |
| `←` / `→` / `Home` / `End` | Move between categories when the sidebar has focus |
| `Tab` | Move through the interface |

### What happens when you click a card

1. SSTool+ checks whether the tool is already installed and still matches its install marker.
2. If not, it resolves the official source and downloads the payload into the tool's own folder.
3. It validates the file type, checks SHA-256 when the catalog provides one, and writes an install marker.
4. It launches the tool elevated, or opens the appropriate console, JAR runtime, or official page.
5. Console tools save results under `Downloads\SSTool\Resultados` and open the result folder when the command finishes.

### Where files go

| Path | Contents |
|:---|:---|
| `%USERPROFILE%\Downloads\SSTool\Programs\<Tool>` | One persistent folder per downloaded tool |
| `%USERPROFILE%\Downloads\SSTool\Resultados` | Output from Eric Zimmerman console tools and other result-producing tools |
| `%LOCALAPPDATA%\PsicoseadoSSTool\sstool.log` | Rotating application log (fallback locations may be used on stripped Windows builds) |

---

## How it works

```mermaid
flowchart LR
    A[Pick a tool] --> B{Installed and verified?}
    B -- Yes --> F[Launch]
    B -- No --> C[Resolve official source]
    C --> D[Download with progress]
    D --> E[Validate + SHA-256 + install marker]
    E --> F
    F --> G{Launch type}
    G -- GUI --> H[Elevated window]
    G -- Console --> I[Command menu + Resultados]
    G -- Script --> J[PowerShell/CMD elevated]
    G -- JAR --> K[Java 21+]
    G -- Page --> L[Official web page]
```

SSTool+ is a thin, deliberate layer around tools that already exist:

- **Catalog** — `core/data.py` is the source of truth for names, descriptions, sources, hashes, runners, and bundled files.
- **Downloader** — `core/launcher.py` handles direct URLs, GitHub releases, MediaFire pages, ZIP/GZIP extraction, Eric Zimmerman packages, and Java JARs. Browser-only tools are routed to their vendor page instead of being downloaded.
- **Validation** — executables must start with the Windows `MZ` header, PowerShell scripts must be UTF-8 text under 8 MB, and JARs must contain `META-INF/MANIFEST.MF`.
- **Archives** — ZIP extraction rejects path traversal and symbolic links before extracting.
- **Provenance** — each completed install gets a `.psicoseado-sstool.json` marker containing the tool name, source, and SHA-256. A file without a valid marker is not treated as an SSTool+-managed install.
- **Launching** — GUI tools open elevated; console tools open an editable command menu; scripts open PowerShell/CMD elevated; JARs use `javaw.exe -jar`; browser-only tools open the vendor page.
- **Interface** — `ui/web_app.py` injects the live catalog, the GitHub logo handler, and the skip-intro script into `assets/interface-template.html`, then serves the page through pywebview/WebView2.

---

## Security and integrity

> [!CAUTION]
> SSTool+ runs as Administrator and launches third-party software. Downloading and running a tool is an explicit trust decision. Review the upstream project, its license, and its source before using it on a real case.

| Layer | What SSTool+ does |
|:---|:---|
| **Official sources** | Downloads come from the URLs defined in `core/data.py`, preferring official project pages and release assets. |
| **SHA-256** | Verifies the payload when the catalog provides a hash. Mismatches abort the install. |
| **Format checks** | PE `MZ` header for executables, UTF-8 and size limits for PowerShell, JAR manifest for Java tools. |
| **Safe archives** | Blocks ZIP path traversal and symlinks before extraction. |
| **Install markers** | Stores source + SHA-256 in a sidecar marker; a matching filename alone is not enough to reuse a file. |
| **Mark-of-the-Web** | Adds a Zone.Identifier mark to downloaded payloads when the filesystem supports it; extracted Zimmerman packages are explicitly unblocked so their executables can launch. |
| **Process safety** | Single-instance guard prevents two copies from fighting over the WebView2 profile. |
| **Logging** | Rotating `sstool.log` and native crash log for troubleshooting. |
| **Privacy** | No analytics or telemetry are built in. Network access happens when you download a tool, open an official page, or check a source. |

**What SSTool+ does not do:** it does not audit, sandbox, or guarantee third-party tools. A tool can be malicious, abandoned, or changed upstream. Remote scripts can change independently of this repository. Treat every download as untrusted until you have reviewed it.

For vulnerability reporting, see [SECURITY.md](SECURITY.md). For third-party licensing, see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

---

## Build from source

### One-command build

1. Install **Python 3.12 x64** from [python.org](https://www.python.org/downloads/windows/) with the **Python Launcher** enabled.
2. Clone the repository and enter it.
3. Run:

```bat
BUILD_EXE.bat
```

The script creates a separate `.build-venv-312` environment, installs the build requirements without using the global pip cache, runs the full test suite, and calls PyInstaller with `SSTool+.spec`.

The result is:

```text
dist\SSTool+.exe
```

The executable is a one-file PyInstaller build with `assets/` and `bundled_tools/` embedded, the `assets/stool_logo.ico` icon, `console=False`, and `uac_admin=True`.

### Manual build

```bat
py -3.12 -m venv .build-venv-312
.build-venv-312\Scripts\python.exe -m pip install --no-cache-dir -r requirements-build.txt
.build-venv-312\Scripts\python.exe -m unittest discover -s tests -v
.build-venv-312\Scripts\python.exe -m PyInstaller --noconfirm --clean SSTool+.spec
```

### Build notes

- `requirements.txt` contains the runtime dependencies; `requirements-build.txt` adds PyInstaller.
- `SSTool+.spec` bundles `assets/` and `bundled_tools/`, embeds `assets/stool_logo.ico`, and requests UAC elevation.
- The build expects `SSTool+.spec` and the third-party files in `bundled_tools/` to be present. If your checkout uses a strict `.gitignore`, confirm both are included before building.
- `dist/`, `build/`, and the built `.exe` are release artifacts, not source files. Do not commit downloaded tools, virtual environments, logs, credentials, or personal forensic data.
- The executable is not code-signed, so Windows SmartScreen may warn on first launch. Verify the file hash and source before running it.

---

## Project structure

```text
SSTool+/
├── main.py                     # Entry point, UAC, single-instance guard
├── core/
│   ├── data.py                 # 168-tool catalog and descriptions
│   ├── launcher.py             # Download, validate, install, launch
│   ├── config.py               # App identity and programs root
│   ├── i18n.py                 # English/Spanish labels and descriptions
│   ├── paths.py                # Writable data-folder fallbacks
│   ├── webview_runtime.py      # WebView2 detection/install/fallback
│   └── ...
├── ui/
│   ├── web_app.py              # pywebview bridge, catalogue injection, skip intro
│   └── ...
├── assets/
│   ├── interface-template.html # SSTool+ GUI template
│   └── stool_logo.ico           # Application / executable icon
├── bundled_tools/              # Third-party tools packaged with the build
├── tests/                      # 144 unit tests
├── docs/
│   ├── banner.png
│   └── screenshots/
├── BUILD_EXE.bat               # One-command Windows build
├── SSTool+.spec               # PyInstaller configuration
├── requirements.txt
├── requirements-build.txt
├── SECURITY.md
├── THIRD_PARTY_NOTICES.md
├── CONTRIBUTING.md
└── LICENSE
```

---

## Testing

SSTool+ currently has **144 passing unit tests**.

```bat
python -m unittest discover -s tests -v
```

The tests cover the catalog inventory and order, dependency links, download and extraction behavior, validation, install markers, UI generation, intro skip behavior, language switching, settings persistence, and launch routing. They do **not** execute every third-party tool or replace a real-world forensic validation.

---

## Troubleshooting

| Problem | What to try |
|:---|:---|
| **UAC prompt appears and the app closes** | Accept the prompt. SSTool+ needs Administrator rights for many tools. If you decline, it exits instead of running with reduced privileges. |
| **SmartScreen blocks `SSTool+.exe`** | The build is not code-signed. Verify the hash and source, then use **More info → Run anyway** only if you trust the build. |
| **WebView2 is missing** | Accept the prompt to install the official Microsoft runtime, install it manually, or let SSTool+ fall back to your browser. Tool launching still needs the desktop app. |
| **A download fails** | Check the upstream source, your connection, and antivirus. Retry the card; if it keeps failing, inspect `sstool.log`. Some temporary MediaFire/Discord links can expire. |
| **A console tool opens and closes** | Use the command menu and choose a preset, or run the command manually. Results are written under `Downloads\SSTool\Resultados`. |
| **JarSentinel does not start** | Install 64-bit Java 21+ and set `JAVA_HOME` if needed. SSTool+ searches `JAVA_HOME`, `PATH`, and common Adoptium/Java/Microsoft/Zulu/BellSoft/Corretto locations. |
| **Animations use too much CPU/GPU** | Settings → **No Animations**, or launch with `--safe` / `--browser`. `--safe` disables the intro and effects; `--browser` opens the UI in your default browser. |
| **The app is already running** | SSTool+ uses a single-instance guard and brings the existing window forward instead of opening a second copy. |
| **Where is the log?** | `%LOCALAPPDATA%\PsicoseadoSSTool\sstool.log` (or the fallback data folder on stripped Windows builds). |

---

## FAQ

**Is SSTool+ a forensic suite?**  
No. It is a launcher and download manager for third-party tools. The actual analysis is performed by the upstream tools.

**Does it include all 168 tools?**  
Most tools are downloaded on demand from their official sources. A small set is bundled inside the executable (`BUNDLED`), and a few scripts run remotely. The catalog marks the difference.

**Is it free?**  
SSTool+'s original code is MIT-licensed. Third-party tools keep their own licenses; some are free, some have restrictions, and some require registration or a vendor account.

**Does it work offline?**  
Bundled tools and tools you have already downloaded can run offline. New downloads need internet access.

**Does SSTool+ collect telemetry?**  
No analytics or telemetry are built in. It contacts the sources you choose to download from or open, plus GitHub when resolving release assets.

**Can I use it on Linux or macOS?**  
No. The launcher, elevation model, Windows tools, and WebView2 integration target Windows 10/11 x64.

**Why does it need Administrator rights?**  
Many forensic and screenshare tools need to inspect processes, memory, services, event logs, or protected folders. SSTool+ elevates the whole app so child tools inherit the required rights.

**Why is the executable unsigned?**  
It is a PyInstaller build without a commercial code-signing certificate. SmartScreen may warn. Verify the hash and build source before running it.

**Can I add a tool?**  
Yes. Add the entry to `core/data.py`, prefer a permanent official URL, include a SHA-256 when the publisher provides one, add or update tests, and follow [CONTRIBUTING.md](CONTRIBUTING.md).

**How do I update?**  
Download a newer release, or `git pull` and rebuild with `BUILD_EXE.bat`. Tool folders under `Downloads\SSTool` are persistent and are not removed by an app update.

---

## Contributing

Contributions are welcome through GitHub issues and pull requests.

1. Fork the repository and create a focused branch.
2. Do not commit executables, downloaded tools, virtual environments, logs, credentials, or personal forensic data.
3. Preserve existing tool names and descriptions unless the change explicitly updates them.
4. Prefer permanent official release URLs and include a SHA-256 value whenever the publisher provides one.
5. Run `python -m unittest discover -s tests -v` before opening a pull request.
6. Explain what changed, why it changed, and how it was tested.

Read [CONTRIBUTING.md](CONTRIBUTING.md) for the full guidelines and [SECURITY.md](SECURITY.md) for vulnerability reports.

---

## Credits

**SSTool+** is built by [Psicoseado](https://github.com/ps1coseado). The black-and-gray GUI, catalog, download pipeline, bilingual interface, and build tooling are part of this project.

**Tool authors and upstream projects:**

- [Orbdiff](https://github.com/Orbdiff) — forensic parsers and artifact utilities
- [MeowTonynoh](https://github.com/MeowTonynoh) — screenshare anticheat and forensic tools
- [Spokwn](https://github.com/spokwn) — Windows artifact parsers
- [NirSoft](https://www.nirsoft.net) — Windows utilities
- [Eric Zimmerman](https://ericzimmerman.github.io/) — forensic tools
- The authors of every script and utility in the **Scripts** and **Other Tools** categories, including the five new additions: CleverFiles, hasherezade, Magnet Forensics, ScaanSs, and the Sakura Scanner/JarSentinel projects.

**Runtime and build stack:** Python, pywebview, Microsoft Edge WebView2, pythonnet, PyInstaller, and the Python standard library. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for licensing details.

**Community:** [Discord](https://discord.gg/bhD5sheFf4)

---

## License

SSTool+'s original source code and assets are released under the [MIT License](LICENSE).

```text
MIT License

Copyright (c) 2026 Psicoseado
```

Third-party programs, installers, and scripts are **not** covered by the MIT license. They remain the property of their respective authors and are governed by their own licenses. This includes the files in `bundled_tools/` and everything downloaded after you select a tool. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

---

## Disclaimer

SSTool+ is provided **as is**, without warranty of any kind. The author is not responsible for data loss, system damage, missed evidence, false positives, licensing violations, or misuse.

Use it only on systems you own or have explicit permission to examine. You are responsible for:

- obtaining authorization before accessing a device or account;
- complying with local laws and workplace policies;
- reviewing each third-party tool's source, license, and behavior;
- preserving evidence correctly and documenting your actions;
- accepting the risks of running Administrator-level, dual-use software.

If you are unsure whether you are authorized, **stop and ask**.

---

<div align="center">
  <p><sub>Built with Python, pywebview, WebView2, and a lot of coffee. Made by <a href="https://github.com/ps1coseado">Psicoseado</a>.</sub></p>
  <p>
    <a href="https://github.com/ps1coseado/Detected-Tool">GitHub</a> ·
    <a href="https://discord.gg/bhD5sheFf4">Discord</a> ·
    <a href="#sstool">Back to top ↑</a>
  </p>
</div>
