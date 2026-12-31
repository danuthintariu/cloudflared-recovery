"""Verify repository and translation invariants without importing HA."""
import importlib.util
import json
from pathlib import Path
import unittest

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO / "custom_components" / "cloudflared_recovery"

def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def keys(item, prefix=""):
    result = set()
    for key, value in item.items():
        path = prefix + key
        if isinstance(value, dict):
            result.update(keys(value, path + "."))
        else:
            result.add(path)
    return result

class MetadataTests(unittest.TestCase):
    def test_version(self):
        manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["version"], load("const").VERSION)
        self.assertEqual(manifest["domain"], load("const").DOMAIN)
        for key in ("documentation", "issue_tracker", "codeowners"):
            self.assertTrue(manifest[key])

    def test_translations(self):
        en, ro = (json.loads((ROOT / "translations" / (lang + ".json")).read_text(encoding="utf-8"))
                  for lang in ("en", "ro"))
        self.assertEqual(keys(en), keys(ro))
        for lang in (en, ro):
            for platform, expected in {
                "sensor": ("status", "last_check", "next_check", "recovery_status", "starts", "reboot"),
                "binary_sensor": ("host_internet", "supervisor_internet"),
                "button": ("refresh", "notify"),
                "switch": ("enabled", "notifications"),
            }.items():
                self.assertEqual(set(lang["entity"][platform]), set(expected))
                for key in expected:
                    self.assertTrue(lang["entity"][platform][key]["name"])
            self.assertEqual(set(lang["entity"]["sensor"]["status"]["state"]), set(load("const").APP_STATES))
            for step in (lang["config"]["step"]["user"], lang["options"]["step"]["init"]):
                self.assertEqual(set(step["data"]), set(step["data_description"]))

    def test_default_entity_ids(self):
        ids = load("const").DEFAULT_ENTITY_IDS
        expected = {
            "status", "last_check", "next_check", "recovery_status", "starts",
            "reboot", "host_internet", "supervisor_internet", "enabled",
            "notifications", "refresh", "notify",
        }
        self.assertEqual(set(ids), expected)
        self.assertEqual(len(set(ids.values())), len(expected))
        for entity_id in ids.values():
            self.assertRegex(entity_id, r"^(sensor|binary_sensor|switch|button)\.cloudflared_recovery_[a-z0-9_]+$")
            for name in ("README.md", "README.ro.md"):
                self.assertIn(entity_id, (REPO / name).read_text(encoding="utf-8"))
        self.assertEqual(ids["status"], "sensor.cloudflared_recovery_status")
        entity = (ROOT / "entity.py").read_text(encoding="utf-8")
        self.assertIn('entry.entry_id + "_" + key', entity)
        self.assertIn("self.entity_id = DEFAULT_ENTITY_IDS[key]", entity)

    def test_language(self):
        effective = load("language").effective_language
        for choice, server, expected in (
            ("system", "ro", "ro"), ("system", "en", "en"),
            ("system", "de", "en"), ("en", "ro", "en"), ("ro", "en", "ro"),
        ):
            self.assertEqual(effective(choice, server), expected)

if __name__ == "__main__":
    unittest.main()
