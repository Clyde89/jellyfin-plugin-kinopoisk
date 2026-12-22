"""Проверка сборки и выпуска на чистой машине GitHub без запуска публикации."""
from pathlib import Path
import unittest

WORKFLOWS = Path(__file__).resolve().parents[2] / ".github" / "workflows"


class HostedWorkflows(unittest.TestCase):
    def test_independent_jobs(self):
        for name in ("ci.yml", "release.yaml"):
            with self.subTest(name=name):
                source = (WORKFLOWS / name).read_text(encoding="utf-8")
                self.assertEqual(source.count("runs-on: ubuntu-24.04"), 1)
                for local in ("self-hosted", "RUNNER_WORKSPACE", "/externals/", "./kinopoisk-"):
                    self.assertNotIn(local, source)
                for action in ("checkout", "setup-dotnet", "upload-artifact"):
                    self.assertRegex(source, rf"uses: actions/{action}@[a-f0-9]{{40}}\b")
                self.assertIn("persist-credentials: false", source)
                self.assertIn("dotnet-version: '10.0.402'", source)

    def test_browser_and_artifacts(self):
        source = (WORKFLOWS / "ci.yml").read_text(encoding="utf-8")
        for check in ("contents: read", "actions/setup-node@", "node-version: '24'",
                      "npm run test:web", "install --with-deps chromium --only-shell",
                      "node tests/browser/recommendations.cjs", "artifacts/*.png",
                      "artifacts/kinopoisk-*-systemd.zip", "ffprobe -version"):
            self.assertIn(check, source)
        self.assertNotIn("contents: write", source)

    def test_release_scope_and_history(self):
        source = (WORKFLOWS / "release.yaml").read_text(encoding="utf-8")
        self.assertNotIn("pull_request", source)
        for check in ("- release/version.json", "if: github.ref == 'refs/heads/develop'",
                      "fetch-depth: 0", "body_path: release-notes.md", "git rev-parse",
                      "softprops/action-gh-release@", "tools/ci/release_control.py catalog"):
            self.assertIn(check, source)
