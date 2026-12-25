"""Small in-memory translation layer. English intentionally resets every launch."""

DEFAULT_LANGUAGE = "en"

UI = {
    "en": {
        "contact": "Contact: Psicoseado",
        "empty": "This category does not contain tools yet.",
        "available": "Available in {seconds:.1f}s",
        "opening": "Opening...",
        "preparing": "Preparing {name}...",
        "already_running": "This operation is already in progress.",
        "unexpected": "The operation failed unexpectedly:\n{error}",
        "downloading": "Downloading and verifying {name}...",
    },
    "es": {
        "contact": "Contacto: Psicoseado",
        "empty": "Esta categoría todavía no contiene herramientas.",
        "available": "Disponible en {seconds:.1f}s",
        "opening": "Abriendo...",
        "preparing": "Preparando {name}...",
        "already_running": "Esta operación ya está en progreso.",
        "unexpected": "La operación falló de forma inesperada:\n{error}",
        "downloading": "Descargando y verificando {name}...",
    },
}

CATEGORY_ES = {
    "orbdiff": "Orbdiff/Otros",
    "spokwn": "MeowTonynoh",
    "redlotus": "Spokwn",
    "nirsoft_utilities": "NirSoft",
    "ericzimmerman": "Eric Zimmerman",
    "scripts": "Scripts",
    "nirsoft": "Otras herramientas",
    "dependencies": "Dependencias",
    "vigil": "Vigil",
    "dma_faker": "DMA & Faker",
    "sorted": "Sorted",
    "sysinternals": "Sysinternals",
    "websites": "Webs",
    "detect_ac": "Detect.ac",
}

TOOL_DESC_ES = {
    "Yarp's Mod Analyzer": 'Ejecuta el analizador de mods v6.0 de YarpLetapStan',
    'Nicc Services Checker': 'Ejecuta Nicc/Services-checker desde GitHub',
    'Decrypt Blocker': 'Enumera todos los volúmenes del sistema (con letra, sin letra y RAW).',
    'Prefetch Integrity': 'Analiza la integridad de Prefetch en busca de intentos de bypass',
    'JVM Inspector': 'Obtiene los procesos Java/Javaw activos e inspecciona la línea de comandos de cada uno',
    'Class Loader Dump': 'Detecta clases cargadas fuera de las carpetas convencionales (mods, librerías, mods procesados, etc.)',
    'Signatures': 'Verifica rutas de archivos guardadas en un .txt e indica si el archivo existe en esa ruta y si tiene firma',
    'BAM Parser Script': 'BAM Parser en formato script, creado por spokwn',
    'PJ Cheat Scanner Lite': 'Comprobador de strings',
    'Velociraptor': 'Herramienta de visibilidad y recolección de endpoints. Recopila información del estado del host mediante consultas VQL (Velociraptor Query Language) y permite realizar análisis forense y respuesta a incidentes a escala.',
    'FTK Imager': 'Herramienta gratuita de imágenes forenses y vista previa de Exterro. Crea copias exactas de evidencia digital, previsualiza archivos y carpetas, captura la RAM y genera informes hash para preservar la integridad de la evidencia.',
    'Java Library Analizer': 'Analizador de librerías Java de Lafferr',
    'Web Hollowing': 'Detecta dominios o sitios web visitados en el PC, incluso en modo incógnito; orientado a configuradores web de ratones como hub.atk.pro.',
    'MarsPixelDumpAnalyzer': 'Analiza volcados de kernel y RAM y genera carpetas de resultados para investigar posibles técnicas de bypass y evasión:',
    'Browser Checker': 'Analiza el navegador en busca de visitas a sitios de clientes cheat e indica si se descargó un cliente desde ellos.',

    "PrefetchView++": "Analiza Prefetch y extrae información de archivos",
    "BAMReveal": "Analiza el artefacto forense BAM",
    "JournalParser": "Analiza entradas del USN Journal de NTFS",
    "Fileless": "Detecta actividad fileless mediante registros de eventos y volcados de memoria",
    "JARParser": "Analiza Prefetch de JAR, cadenas de DcomLaunch y más",
    "PFTrace": "Análisis Prefetch de Rundll32 y Regsvr32",
    "InjGen": "Detecta inyecciones de memoria JNI/JVMTI",
    "DPS-Analyzer": "Analiza la memoria de DPS",
    "USBDetector": "Detecta el historial de dispositivos USB",
    "UserAssistView": "Analiza el artefacto UserAssist",
    "StringsParser": "Escáner de cadenas, YARA y firmas",
    "USB Deview": "Administra dispositivos USB.",
    "BrowserDownloadsView": "Muestra el historial de descargas de navegadores",
    "P1AE Scanner": "Herramienta de screenshare que analiza la memoria de javaw.exe en busca de cadenas de cheats conocidas y desconocidas",
    "RedLotus Mod Analyzer": "Detecta automáticamente javaw.exe y analiza los mods cargados actualmente en memoria.",
    "VMAware": "Detector de máquinas virtuales.",
    "Journal Deleted Detector": "Detecta la eliminación del Journal",
    "Meow Client Fucker": "Herramienta forense para screenshares de Minecraft. Detecta clientes cheat mediante RAM de Javaw, caché DNS y módulos sospechosos.",
    "Meow Resolver": "Herramienta forense de Windows que detecta y elimina bypasses, restricciones y manipulaciones antiforenses.",
    "Meow Imports Checker": "Analiza firmas de clientes cheat, patrones sospechosos, cadenas, imports PE, ofuscación e inyección, con VirusTotal.",
    "Meow Mod Analyzer": "Script CMD para analizar mods de Minecraft e identificar posibles clientes cheat.",
    "Meow Doomsday Fucker": "Detector de Doomsday",
    "Meow Novovare Fucker": "Detector de Novoware",
    "JournalTrace": "Analiza entradas del Journal de NTFS",
    "KernelDumpTool": "Lee volcados LiveKernel con palabras clave personalizadas",
    "AguaScript": "Detecta múltiples amenazas contra tareas programadas mediante PowerShell.",
    "Lilith Script": "Detecta múltiples amenazas contra una screenshare en el PC del usuario",
    "Lilith Services Enabler": "Detecta servicios habilitados y deshabilitados, su inicio y ejecución, y permite administrarlos.",
    "Real Doomsday Detector": "Detecta el cliente Doomsday en el PC del usuario.",
    "Lilith DoomsDay Finder": "Script rápido para detectar el cliente DoomsDay en un PC",
    "Signed Scheduled Tasks (Lilith)": "Tareas programadas con comprobación de firmas",
    "SchedulesV2 (Lilith)": "Tareas programadas sospechosas o sin firmar",
    "Harddisk Converter (Lilith)": r"Pasa rutas \Device\HarddiskVolume de diskpaths.txt a C:\…",
    "IHateScreenSharing (Lilith)": "Deshace bloqueos anti-SS: hosts, firewall, políticas, permisos de Prefetch…",
    "VPN Detector": "Detecta VPN o proxy activos en el PC del usuario.",
    "RecordingKiller": "Intenta detener procesos de grabación",
    "Habibi Mod Analyzer": "Revisa mods y cadenas sospechosas e indica si los mods están verificados.",
    "Macro Catcher": "Detecta múltiples opciones de macros del ratón y software abierto",
    "Jarabel": "Localiza archivos .jar y realiza comprobaciones detalladas",
    "Luyten": "Descompilador de Java Luyten",
    "Everything": "Motor de búsqueda Everything",
    "Sytem Informer": "Herramienta multipropósito para monitorizar recursos, depurar software, detectar malware y analizar servicios y procesos.",
    "MacroScanner": "Escáner automático de macros para usuarios durante una screenshare.",
    ".NET 10.0": "El runtime de escritorio .NET permite ejecutar aplicaciones de escritorio de Windows existentes.",
    ".NET 9.0": "El runtime de escritorio .NET permite ejecutar aplicaciones de escritorio de Windows existentes.",
    "Microsoft Visual C++ v14": "Biblioteca runtime y herramientas de compilación para crear y ejecutar aplicaciones C++.",
    "Java": "Diseñado para ejecutar, desarrollar y administrar aplicaciones robustas orientadas a objetos en Windows.",

    "Eventvwr Parser": "Herramienta para SS que lee los eventos de Windows y te los muestra todos juntos en un solo lugar, así no tenés que andar abriendo el visor de eventos y filtrando log por log como un enfermo.",
    "PsicoChecker": "Servicios, registro, registros de eventos y básicamente un montón de cosas para ayudar a quien hace la screenshare.",
    "jd-gui": "Descompilador de Java",
    "DiskPart+": "DiskPart+ registra todo lo que les pasa a los discos de un equipo: discos y USB que entran y salen, discos virtuales (VHD/VHDX/ISO) que se montan y expulsan, letras que se asignan o se quitan, particiones creadas o borradas, discos formateados, y programas o archivos usados desde otros discos.",
    "MFT-HardLink": "Detecta hardlinks usando el $MFT",
    "MFTParser": "Parsea el $MFT a CSV (para TLE)",
    "ReplaceParser": "Parsea los replaces",
    "Pca-Files": "Analiza archivos de PCA",
    "LogFileParser": "Analiza el $LogFile de NTFS (el registro de transacciones del sistema de archivos) y muestra qué archivos y carpetas se crearon, renombraron o borraron. También muestra los registros del $UsnJrnl que siguen guardados dentro del log.",
    "ShellSearch": "Busca comandos sospechosos en PowerShell",
    "CommonDirectories": "Escanea los directorios comunes",
    "Jumplens": "Parsea todas las Jump Lists del PC (automatic/custom, también ~RF*.TMP) con filtro de firma de Microsoft y CSV",
    "Hayabusa": "Threat hunting sobre event logs",
    "HxD": "Editor hexadecimal (instalador)",

    "AmcacheParser": "Parsea Amcache.hve",
    "bstrings": "Extractor de strings",
    "EvtxECmd": "Parser de registros de eventos",
    "JumpListExplorer": "Explorador de Jump Lists (GUI)",
    "MFTECmd": "Parser del MFT",
    "PECmd": "Parser de Prefetch",
    "RegistryExplorer": "Visor del registro (GUI)",
    "ShellBagsExplorer": "Visor de ShellBags (GUI)",
    "SrumECmd": "Parser de SRUM",
    "TimelineExplorer": "Visor de timelines CSV (GUI)",

    "Disk Drill": "El software de recuperación de datos Disk Drill para PC ayuda a recuperar archivos eliminados y datos perdidos por formateo, corrupción del dispositivo, pérdida de particiones, etc. Compatible con cualquier dispositivo de almacenamiento y con múltiples métodos de recuperación.",
    "Hollows Hunter": "Analiza todos los procesos en ejecución. Reconoce y vuelca una variedad de implantes potencialmente maliciosos (PE reemplazados o inyectados, shellcodes, hooks y parches en memoria).",
    "Magnet RAM Capture": "Captura y exporta la memoria física para recuperar evidencia volátil como procesos, actividad de red, credenciales y datos descifrados.",
    "Sakura Scanner": "Escáner forense para screenshares de Minecraft: confirma si un archivo (.exe, .dll, .jar...) se ejecutó en la instancia actual (desde el último arranque o la sesión de Java). Solo cuenta pruebas reales: BAM, Prefetch, PCA, UserAssist, eventos y memoria de DPS, DiagTrack, PcaSvc y CSRSS. Sin falsos positivos. C++ / ImGui, solo lectura.",
    "JarSentinel": "Decompilador Java estilo JD-GUI y detector de cheats para mods de Minecraft. Marca la clase y línea exacta de cada hallazgo, descifra strings por emulación, detecta automatizaciones por comportamiento (estilo Grim), enlaza clases, encuentra class tweakers y verifica el origen en Modrinth/CurseForge.",
}


def tr(key, language=DEFAULT_LANGUAGE, **values):
    language = language if language in UI else DEFAULT_LANGUAGE
    return UI[language].get(key, UI[DEFAULT_LANGUAGE].get(key, key)).format(**values)


def category_label(category, language=DEFAULT_LANGUAGE):
    if language == "es":
        return CATEGORY_ES.get(category["id"], category["label"])
    return category["label"]


def tool_description(tool, language=DEFAULT_LANGUAGE):
    if language == "es":
        return tool.get("desc_es") or TOOL_DESC_ES.get(tool["name"], tool["desc"])
    return tool["desc"]
