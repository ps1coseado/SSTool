import io
import tempfile
import unittest
from unittest.mock import Mock, patch

from core.data import CATEGORIES
from core.launcher import _download_to_temp, _run_tool, _tool_command, launch_tool
from core.i18n import DEFAULT_LANGUAGE, category_label, tool_description


class GuiTests(unittest.TestCase):
    def test_download_reports_real_byte_progress_and_finishes_at_100(self):
        payload = b"MZ" + b"x" * 14

        class Response(io.BytesIO):
            headers = {"Content-Length": str(len(payload))}
            def __enter__(self):
                return self
            def __exit__(self, *_args):
                self.close()

        progress = []
        with tempfile.TemporaryDirectory() as directory, patch(
            "core.launcher.urllib.request.urlopen", return_value=Response(payload)
        ):
            path = _download_to_temp(
                "https://example.invalid/tool.exe", directory,
                on_progress=lambda current, total: progress.append((current, total)),
            )
            self.assertTrue(path)
        self.assertEqual(progress[0], (0, len(payload)))
        self.assertEqual(progress[-1], (len(payload), len(payload)))

    def test_direct_command_does_not_claim_admin_when_not_elevated(self):
        statuses = []
        with patch("core.launcher._run_tool", return_value=False):
            started = launch_tool(
                "scripts",
                {
                    "name": "Demo",
                    "cmd_command": 'powershell -Command "Write-Host ok"',
                },
                on_status=statuses.append,
            )
        self.assertTrue(started)
        self.assertEqual(statuses, ["Demo se abrio correctamente."])

    def test_inventory(self):
        self.assertEqual(sum(len(c["tools"]) for c in CATEGORIES), 168)
        by_category = {c["id"]: {t["name"]: t for t in c["tools"]} for c in CATEGORIES}
        for category, name in (("orbdiff", "Web Hollowing"),
                               ("nirsoft", "MarsPixelDumpAnalyzer"),
                               ("nirsoft", "PE-sieve")):
            self.assertTrue(by_category[category][name]["run_as_admin"])

    def test_requested_category_and_tool_order(self):
        self.assertEqual(CATEGORIES[0]["label"], "Orbdiff/Others")
        all_names = [tool["name"] for category in CATEGORIES for tool in category["tools"]]
        for removed in ("ConsoleHostHistory", "Eventvwr", "Siege"):
            self.assertNotIn(removed, all_names)
        script_names = [tool["name"] for tool in next(c for c in CATEGORIES if c['id'] == 'scripts')["tools"]]
        self.assertEqual(script_names[1], "Lilith Services Enabler")
        for removed in ("Lilith Script", "Signatures (Spokwn)", "Spokwn-Collect (Lilith)",
                        "IHateScreenSharing (Lilith)", "BAM Parser Script", "Prefetch Integrity",
                        "Nicc Services Checker", "PureIntent BAM", "SSITA Process Info",
                        "Streams (Spokwn)", "ShellSearch"):
            self.assertNotIn(removed, script_names)
        self.assertIn("Habibi Mod Analyzer", script_names)
        self.assertIn("Macro Catcher", script_names)
        for removed in ("Lilith DoomsDay Finder", "Real Doomsday Detector",
                        "VPN Detector", "Journal Deleted Detector", "Signatures",
                        "Pca-Files", "DoomsDayDetector", "AnyDesk (Spokwn)"):
            self.assertNotIn(removed, script_names)
        self.assertNotIn("Zeedoonvm1 Doomsday Detector", script_names)

    def test_updated_dependencies_are_desktop_runtimes(self):
        dependencies = {tool["name"]: tool for tool in next(c for c in CATEGORIES if c["id"] == "dependencies")["tools"]}
        self.assertIn("WindowsDesktop/10.0.5", dependencies[".NET 10.0"]["url"])
        self.assertIn("WindowsDesktop/9.0.14", dependencies[".NET 9.0"]["url"])

    def test_removed_buttons_have_no_native_command_or_browser_action(self):
        tools = {t["name"]: t for c in CATEGORIES for t in c["tools"]}
        for removed in ("Eventvwr", "ConsoleHostHistory", "Siege"):
            self.assertNotIn(removed, tools)
        for tool in tools.values():
            self.assertNotIn("native_command", tool)
        self.assertEqual(
            tools["VirusTotal"]["browser_url"],
            "https://www.virustotal.com/gui/home/upload",
        )

    def test_psico_checker_runs_the_requested_remote_script_as_admin(self):
        tools = {t["name"]: t for c in CATEGORIES for t in c["tools"]}
        checker = tools["PsicoChecker"]
        self.assertTrue(checker["run_as_admin"])
        self.assertNotIn("bundled", checker)
        self.assertEqual(
            checker["cmd_command"],
            'powershell -NoProfile -ExecutionPolicy Bypass -Command "iex (irm '
            "'https://raw.githubusercontent.com/Psicosiadov2/Script/main/PsicoChecker.ps1')\"",
        )

    def test_velociraptor_and_ftk_imager_install_as_admin(self):
        tools = {t["name"]: t for c in CATEGORIES if c["id"] == "nirsoft" for t in c["tools"]}
        velociraptor, ftk = tools["Velociraptor"], tools["FTK Imager"]
        self.assertTrue(velociraptor["run_as_admin"])
        self.assertTrue(velociraptor["gzip"])
        self.assertTrue(velociraptor["url"].endswith("velociraptor-v0.77.6-windows-amd64.exe.gz"))
        self.assertEqual(len(velociraptor["sha256"]), 64)
        self.assertEqual(len(velociraptor["installed_sha256"]), 64)
        self.assertNotEqual(velociraptor["sha256"], velociraptor["installed_sha256"])
        self.assertTrue(ftk["run_as_admin"])
        self.assertTrue(ftk["archive"])
        self.assertEqual(ftk["path"], "FTK Imager/Exterro_FTK_Imager_(x64).exe")
        self.assertIn("FTK%20Imager%208.3.0.27.zip", ftk["url"])
        self.assertEqual(ftk["info_page"], "https://www.exterro.com/digital-forensics-software/ftk-imager")

    def test_pj_cheat_scanner_is_removed(self):
        names = {t["name"] for c in CATEGORIES for t in c["tools"]}
        for removed in ("PJ Cheat Scanner Lite", "Luyten", "Jumplens"):
            self.assertNotIn(removed, names)

    def test_macro_tools_request_administrator(self):
        scripts = {tool["name"]: tool for c in CATEGORIES if c['id'] == 'scripts' for tool in c['tools']}
        others = {tool["name"]: tool for c in CATEGORIES if c['id'] == 'nirsoft' for tool in c['tools']}
        self.assertTrue(scripts["Macro Catcher"]["run_as_admin"])
        self.assertTrue(others["MacroScanner"]["run_as_admin"])
        self.assertEqual(
            others["MacroScanner"]["url"],
            "https://github.com/Lafferrr/MacroScanner/releases/download/MAW/MacroScanner.exe",
        )
        self.assertIn("catchmacro.ps1')\"", scripts["Macro Catcher"]["cmd_command"])

    def test_pe_sieve_and_moneta_run_in_elevated_console(self):
        tools = {t["name"]: t for c in CATEGORIES if c["id"] == "nirsoft" for t in c["tools"]}
        expected = {
            "PE-sieve": ("pe-sieve64.exe", "9f3ff2884a2c61006cd0a92b7572a815b8dc17012be7747a6abd6ca07c503a3b"),
            "Moneta": ("Moneta64.exe", "245e9253cb2cfb6b14ad0c00f42ce880d366797d8c3a194d832f4f796874c8b4"),
        }
        for name, (filename, digest) in expected.items():
            tool = tools[name]
            self.assertTrue(tool["console"])
            self.assertTrue(tool["run_as_admin"])
            self.assertEqual(tool["path"], filename)
            self.assertEqual(tool["sha256"], digest)
            command = _tool_command(f"C:\\tools\\{name}\\{filename}", tool)
            self.assertIn("/d /k", command)
            self.assertIn(filename, command)

    @patch("core.launcher._run_command_elevated")
    def test_admin_cmd_command_uses_cmd_with_literal_arguments(self, elevated):
        tool = {
            "cmd_command": "powershell -Command \"Write-Host ok\"",
            "run_as_admin": True,
        }
        self.assertTrue(_run_tool(None, tool))
        self.assertEqual(
            elevated.call_args.kwargs["raw_arguments"],
            '/d /k powershell -Command "Write-Host ok"',
        )

    def test_new_tools_use_stable_sources_and_admin(self):
        tools = {tool["name"]: tool for category in CATEGORIES for tool in category["tools"]}
        self.assertEqual(tools["VMAware"]["url"], "https://github.com/NotRequiem/VMAware/releases/download/v2.8.2/vmaware32.exe")
        self.assertTrue(tools["VMAware"]["run_as_admin"])

    def test_language_defaults_to_english_and_translates(self):
        self.assertEqual(DEFAULT_LANGUAGE, "en")
        self.assertEqual(category_label(CATEGORIES[0], "es"), "Orbdiff/Otros")
        vmaware = next(t for c in CATEGORIES for t in c["tools"] if t["name"] == "VMAware")
        self.assertIn("machine", tool_description(vmaware, "en"))
        self.assertIn("virtuales", tool_description(vmaware, "es"))


if __name__ == "__main__":
    unittest.main()
