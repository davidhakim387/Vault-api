"""A small, file-backed JSON vault. Values are stored in plaintext."""

import json
import tempfile
from pathlib import Path


class Vault:
    """Store named JSON values with atomic, single-writer updates."""

    def __init__(self, path):
        self.path = Path(path)

    @staticmethod
    def _validate_key(key):
        if not isinstance(key, str) or not key.strip():
            raise ValueError("key must be a nonblank string")

    @staticmethod
    def _reject_constant(value):
        raise ValueError("invalid JSON number: " + value)

    def _read(self):
        try:
            text = self.path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return {}
        data = json.loads(text, parse_constant=self._reject_constant)
        if not isinstance(data, dict):
            raise ValueError("vault must contain a JSON object")
        return data

    def _write(self, data):
        text = json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.path.parent,
                prefix=".vault-", suffix=".tmp", delete=False,
            ) as handle:
                temporary = Path(handle.name)
                handle.write(text)
            temporary.replace(self.path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def put(self, key, value):
        """Create or replace a value; reject values JSON cannot represent."""
        self._validate_key(key)
        data = self._read()
        data[key] = value
        self._write(data)

    def get(self, key):
        """Read a value, raising KeyError when absent."""
        self._validate_key(key)
        return self._read()[key]

    def delete(self, key):
        """Remove a value, raising KeyError when absent."""
        self._validate_key(key)
        data = self._read()
        del data[key]
        self._write(data)

    def keys(self):
        """Return stored names in sorted order."""
        return sorted(self._read())
