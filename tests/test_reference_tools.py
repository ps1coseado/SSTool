import unittest
import urllib.error
from unittest.mock import patch

from core.data import CATEGORIES, tool_kind
from core.launcher import (
    DownloadSource,
    _download_tool_payload,
    _is_console_tool,
    _tool_command,
    launch_tool,
)
from ui.web_app import catalogue, document


def all_tools():
    return {tool["name"]: tool for category in CATEGORIES for tool in category["tools"]}


class ReferenceToolsTests(unittest.TestCase):
    def test_meow_doomsday_and_novovare_match_the_reference(self):
        tools = all_tools()
        doomsday = tools["Meow Doomsday Fucker"]
        novovare = tools["Meow Novovare Fucker"]

        self.assertEqual(
            doomsday["url"],
            "https://github.com/MeowTonynoh/MeowDoomsdayFucker/releases/download/V.1.6/MeowDoomsdayFucker.exe",
        )
        self.assertEqual(
            novovare["url"],
            "https://github.com/MeowTonynoh/MeowNovowareFucker/releases/download/V2/MeowNovowareFucker.exe",
        )
        self.assertEqual(len(doomsday["sha256"]), 64)
        self.assertEqual(len(novovare["sha256"]), 64)
        self.assertEqual(doomsday["path"], "MeowDoomsdayFucker.exe")
        self.assertEqual(novovare["path"], "MeowNovowareFucker.exe")
        self.assertFalse(doomsday.get("console"))
        self.assertTrue(novovare["console"])
        self.assertTrue(_is_console_tool(novovare))
        command = _tool_command(r"C:\tools\MeowNovovareFucker.exe", novovare)
        self.assertIn("/k", command)
        self.assertIn("Meow Novovare Fucker", command)

    def test_lilith_scripts_run_in_memory_like_the_reference(self):
        tools = all_tools()
        expected = {
            "Signed Scheduled Tasks (Lilith)": (
                "https://raw.githubusercontent.com/praiselily/lilith-ps/main/Signed-Scheduled-Tasks"
            ),
            "SchedulesV2 (Lilith)": (
                "https://raw.githubusercontent.com/praiselily/lilith-ps/main/SchedulesV2.ps1"
            ),
            "Harddisk Converter (Lilith)": (
                "https://raw.githubusercontent.com/praiselily/lilith-ps/main/HarddiskConverter.ps1"
            ),
        }
        for name, url in expected.items():
            tool = tools[name]
            self.assertEqual(tool_kind(tool), "ps1")
            self.assertNotIn("path", tool)
            self.assertEqual(
                tool["cmd_command"],
                'powershell -NoProfile -ExecutionPolicy Bypass -Command "irm '
                f"'{url}' | iex\"",
            )
            command = _tool_command(None, tool)
            self.assertIn("/d /k powershell -NoProfile -ExecutionPolicy Bypass", command)
            self.assertIn(url, command)
            self.assertEqual(tool["info_page"], "https://github.com/praiselily/lilith-ps")
        self.assertNotIn("IHateScreenSharing (Lilith)", tools)

    def test_removed_jumplens_is_absent(self):
        self.assertNotIn("Jumplens", all_tools())

    def test_hayabusa_extracts_the_full_package_and_keeps_its_presets(self):
        tool = all_tools()["Hayabusa"]
        self.assertEqual(tool["path"], "Hayabusa/hayabusa-4.5.2-win-x64.exe")
        self.assertEqual(tool["archive_entry"], "hayabusa-4.5.2-win-x64.exe")
        self.assertTrue(tool["archive"])
        self.assertEqual(
            tool["url"],
            "https://github.com/Yamato-Security/hayabusa/releases/download/v4.5.2/hayabusa-4.5.2-win-x64.zip",
        )
        self.assertEqual(
            tool["sha256"],
            "eeac5b15f40647ad478f1c2d33d41cc671eff61c718cefef1583b872fbdc4c0c",
        )
        self.assertEqual(len(tool["presets"]), 2)
        self.assertEqual(
            tool["presets"][0]["args"],
            r'dfir-timeline -l -w -C -o "{out}\timeline.csv" -H "{out}\resumen.html"',
        )
        self.assertEqual(
            tool["presets"][1]["args"],
            r'logon-summary -l -C -o "{out}\logon-summary"',
        )
        self.assertTrue(_is_console_tool(tool))

    def test_hxd_uses_the_official_installer_with_a_verified_fallback(self):
        tool = all_tools()["HxD"]
        self.assertEqual(tool["path"], "HxD/HxDSetup.exe")
        self.assertEqual(tool["url"], "https://mh-nexus.de/downloads/HxDSetup.zip")
        self.assertTrue(tool["archive"])
        self.assertEqual(tool["archive_entry"], "HxDSetup.exe")
        self.assertEqual(len(tool["sha256"]), 64)
        self.assertEqual(len(tool["installed_sha256"]), 64)
        self.assertIn(
            "https://web.archive.org/web/20250922054933id_/"
            "https://mh-nexus.de/downloads/HxDSetup.zip",
            tool["fallback_urls"],
        )
        self.assertFalse(_is_console_tool(tool))
        self.assertEqual(
            _tool_command(r"C:\tools\HxDSetup.exe", tool),
            [r"C:\tools\HxDSetup.exe"],
        )

    def test_catalogue_exposes_hayabusa_presets_and_the_lilith_warning(self):
        cards = {tool["id"]: tool for category in catalogue() for tool in category["tools"]}
        hayabusa = cards["nirsoft:new9"]
        self.assertEqual(len(hayabusa["presets"]), 2)
        self.assertEqual(
            hayabusa["presets"][0]["labels"]["es"],
            "Timeline de alertas de los logs de este PC → CSV + informe HTML",
        )
        self.assertEqual(
            cards["scripts:ref3"]["warning"],
            {"en": "Adds a Defender exclusion.", "es": "Añade una exclusión en Defender."},
        )
        page = document()
        self.assertIn("tool-warning", page)
        self.assertIn("Adds a Defender exclusion.", page)

    def test_launch_wiring_for_the_new_tools(self):
        tools = all_tools()
        lilith = tools["Signed Scheduled Tasks (Lilith)"]
        with patch("core.launcher._download_tool") as download, patch(
            "core.launcher._run_tool", return_value=False
        ) as run:
            self.assertTrue(launch_tool("scripts", lilith))
        download.assert_not_called()
        run.assert_called_once_with(None, lilith)

        for name, category, expected_path in (
            ("Hayabusa", "nirsoft", r"C:\tools\Hayabusa\hayabusa-4.5.2-win-x64.exe"),
            ("HxD", "nirsoft", r"C:\tools\HxD\HxDSetup.exe"),
            ("Meow Novovare Fucker", "spokwn", r"C:\tools\MeowNovowareFucker.exe"),
        ):
            tool = tools[name]
            with patch("core.launcher._is_valid_install", return_value=False), patch(
                "core.launcher._download_tool", return_value=expected_path
            ) as download, patch("core.launcher._run_tool", return_value=False) as run:
                preset_args = (
                    tool["presets"][0]["args"] if tool.get("presets") else None
                )
                self.assertTrue(
                    launch_tool(
                        category,
                        tool,
                        args=preset_args,
                        out_dir=r"C:\out" if tool.get("presets") else None,
                    )
                )
            download.assert_called_once()
            run.assert_called_once()
            self.assertEqual(run.call_args.args[0], expected_path)

    def test_download_falls_back_to_the_next_url(self):
        tool = {
            "fallback_urls": ["https://fallback.example/file.zip"],
            "sha256": "a" * 64,
        }
        source = DownloadSource("https://primary.example/file.zip")
        with patch(
            "core.launcher._download_to_temp",
            side_effect=[urllib.error.URLError("primary down"), "fallback.tmp"],
        ) as download:
            result = _download_tool_payload(tool, source, "C:\\temp")
        self.assertEqual(result, "fallback.tmp")
        self.assertEqual(
            [call.args[0] for call in download.call_args_list],
            ["https://primary.example/file.zip", "https://fallback.example/file.zip"],
        )


if __name__ == "__main__":
    unittest.main()
