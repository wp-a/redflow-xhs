"""Tests for the optional automation pipeline."""

import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest import mock


MODULE_PATH = (
    Path(__file__).resolve().parents[1]
    / "extras"
    / "automation"
    / "scripts"
    / "main_publish.py"
)
SPEC = importlib.util.spec_from_file_location("redflow_automation_main_publish", MODULE_PATH)
AUTOMATION = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(AUTOMATION)


class TestAutomationPipeline(unittest.TestCase):

    def test_render_json_draft_uses_redflow_cli(self):
        draft = {
            "id": "demo",
            "title": "Demo title",
            "body": "Demo body",
            "cover_text": "Demo subtitle",
            "hashtags": ["#AI"],
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            temp_render_dir = Path(tmpdir)
            expected_output = [str(temp_render_dir / "demo" / "cover.png")]

            with mock.patch.object(AUTOMATION, "TEMP_RENDER_DIR", temp_render_dir), \
                    mock.patch.object(AUTOMATION, "run_step") as run_step, \
                    mock.patch.object(
                        AUTOMATION,
                        "list_rendered_images",
                        return_value=expected_output,
                    ):
                render_dir, images = AUTOMATION.render_json_draft(
                    draft,
                    theme="default",
                    render_mode="separator",
                )

        self.assertEqual(images, expected_output)
        self.assertEqual(render_dir, temp_render_dir / "demo")

        cmd = run_step.call_args.args[1]
        self.assertEqual(
            cmd[:4],
            [AUTOMATION.PYTHON_EXE, "-m", "redflow.cli", "render"],
        )
        self.assertIn("--output-dir", cmd)
        self.assertIn("--theme", cmd)
        self.assertIn("--mode", cmd)

    def test_publish_rendered_images_uses_redflow_publish_module(self):
        draft = {
            "id": "demo",
            "title": "Demo title",
            "body": "Demo body",
            "hashtags": ["#AI", "#OpenAI"],
        }

        with mock.patch.object(AUTOMATION, "run_step") as run_step:
            AUTOMATION.publish_rendered_images(
                draft,
                images=["/tmp/cover.png", "/tmp/card_1.png"],
                publish_mode="api",
                dry_run=True,
            )

        cmd = run_step.call_args.args[1]
        self.assertEqual(
            cmd[:3],
            [AUTOMATION.PYTHON_EXE, "-m", "redflow.publish"],
        )
        self.assertIn("--hashtags", cmd)
        self.assertIn("#AI", cmd)
        self.assertIn("#OpenAI", cmd)
        self.assertIn("--api-mode", cmd)
        self.assertIn("--dry-run", cmd)


if __name__ == "__main__":
    unittest.main()
