# Vault-api

A tiny local Python API for named JSON values. No dependencies or HTTP server.

## Usage

Requires Python 3.8+.

```python
from app import Vault

vault = Vault("data/vault.json")
vault.put("profile", {"city": "Balikpapan"})
print(vault.get("profile"))
print(vault.keys())
vault.delete("profile")
```

- `put(key, value)` creates or replaces a JSON value.
- `get(key)` and `delete(key)` raise `KeyError` for missing names.
- `keys()` returns names in sorted order.
- Keys must be nonblank strings. Invalid keys raise `ValueError`.
- Invalid JSON values are rejected before writing. Malformed storage is not overwritten.

## Tests

```sh
TZ=UTC python -m unittest -v
```

Tests use temporary directories and require no external services.

## Limits

Files are **plaintext**, not encrypted secret storage. This is not a HashiCorp Vault client. Updates use a temporary file and atomic replacement, but provide no locking or power-loss durability guarantee. Use one writer per file. Keep stored files out of version control; the example uses the ignored `data/` directory.

Maintained by Fitri Turner · Balikpapan.
