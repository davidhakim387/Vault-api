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
        self.assertEqual(list(self.path.parent.glob(".vault-*.tmp")), [])

    def test_invalid_keys_are_rejected(self):
        for key in ("", "  ", None, 42):
            for operation in (self.vault.get, self.vault.delete,
                              lambda name: self.vault.put(name, 1)):
                with self.subTest(key=key, operation=operation):
                    with self.assertRaises(ValueError):
                        operation(key)
        self.assertFalse(self.path.exists())

    def test_corrupt_storage_is_not_overwritten(self):
        self.path.parent.mkdir(parents=True)
        for text in ("{broken", "[]"):
            with self.subTest(text=text):
                self.path.write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError):
                    self.vault.put("count", 1)
                self.assertEqual(self.path.read_text(encoding="utf-8"), text)


if __name__ == "__main__":
    unittest.main()
