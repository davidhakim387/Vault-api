import tempfile
import unittest
from pathlib import Path

from app import Vault


class VaultTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "nested" / "vault.json"
        self.vault = Vault(self.path)

    def test_missing_file_is_empty(self):
        self.assertEqual(self.vault.keys(), [])
        with self.assertRaises(KeyError):
            self.vault.get("missing")
        self.assertFalse(self.path.exists())

    def test_values_survive_reopening_and_can_be_replaced(self):
        value = {"city": "Balikpapan", "labels": ["local", "test"]}
        self.vault.put("profile", value)
        reopened = Vault(self.path)
        self.assertEqual(reopened.get("profile"), value)
        reopened.put("profile", None)
        self.assertIsNone(self.vault.get("profile"))

    def test_sorted_keys_and_delete(self):
        self.vault.put("zebra", 2)
        self.vault.put("apple", 1)
        self.assertEqual(self.vault.keys(), ["apple", "zebra"])
        self.vault.delete("apple")
        self.assertEqual(Vault(self.path).keys(), ["zebra"])
        before = self.path.read_bytes()
        with self.assertRaises(KeyError):
            self.vault.delete("missing")
        self.assertEqual(self.path.read_bytes(), before)

    def test_invalid_values_leave_existing_data_unchanged(self):
        self.vault.put("count", 7)
        before = self.path.read_bytes()
        for value in ({1, 2}, float("nan"), float("inf")):
            with self.subTest(value=value):
                with self.assertRaises((TypeError, ValueError)):
                    self.vault.put("invalid", value)
                self.assertEqual(self.path.read_bytes(), before)

    def test_nonfinite_storage_is_rejected_without_changes(self):
        self.path.parent.mkdir(parents=True)
        operations = (
            ("get", lambda: self.vault.get("value")),
            ("keys", self.vault.keys),
            ("put", lambda: self.vault.put("other", 1)),
            ("delete", lambda: self.vault.delete("value")),
        )
        for constant in ("NaN", "Infinity", "-Infinity"):
            for template in ('{"value": %s}', '{"value": [{"nested": %s}]}'):
                self.path.write_text(template % constant, encoding="utf-8")
                before = self.path.read_bytes()
                for name, operation in operations:
                    with self.subTest(constant=constant, template=template, operation=name):
                        with self.assertRaisesRegex(ValueError, "invalid JSON number"):
                            operation()
                        self.assertEqual(self.path.read_bytes(), before)

    def test_nonfinite_names_are_valid_strings(self):
        value = ["NaN", "Infinity", "-Infinity"]
        self.vault.put("NaN", value)
        self.assertEqual(Vault(self.path).get("NaN"), value)
        self.assertEqual(self.vault.keys(), ["NaN"])


if __name__ == "__main__":
    unittest.main()
