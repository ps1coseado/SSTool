# Third-party notices

SSTool+ is a launcher. The MIT license in this repository applies only
to the original source code and assets owned by Psicoseado.

Programs, installers and scripts downloaded after the user selects a tool are
separate works owned and licensed by their respective authors. They are not
included in the source archive or relicensed under MIT. Users and distributors
are responsible for checking the applicable license and download integrity.

Exception: the programs and scripts in `bundled_tools/` (CommonDirectories,
DiskPart+, EventvwrParser, jd-gui, MFT-HardLink, MFTParser, ReplaceParser) are
packaged inside the SSTool+ executable and copied to their own folder under
`Downloads\SSTool\Programs` when the user selects them, after their SHA-256 is
verified. They are also separate works owned and licensed by their respective
authors and are not relicensed under MIT.

The application uses these Python packages at runtime or build time:

- pywebview
- pythonnet
- clr-loader
- certifi
- PyInstaller

Their own licenses remain in effect.
