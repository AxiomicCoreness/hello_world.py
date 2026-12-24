# Windows symlink recovery

## `mklink` argument order

```bat
mklink Link Target
```

Example for the unitary module:

```bat
mklink tools\pbc_obc\unitary_scaling_square.py C:\full\path\to\canonical\unitary_scaling_square.py
```

Requires **elevated cmd** or **Settings → System → For developers → Developer Mode**.
Without elevation, `mklink` fails with privilege errors (often WinError 1314).

## Hard link (no elevation, same volume)

```bat
mklink /H Link Target
```

Works for **files** on the **same volume** without Developer Mode. Not valid across drives.

```bat
mklink /H tools\pbc_obc\unitary_scaling_square.py tools\pbc_obc\_canonical_uss.py
```

(Prefer copying the canonical body first, then hard-linking the import path.)

## `core.symlinks=false` text stubs

If Git checked out with `core.symlinks=false`, a “symlink” path is a **plain text file** whose contents are the target path string. Importing that path as Python fails.

Fix options:

1. Replace the stub with a real link (`mklink` or `mklink /H`), or
2. Import the canonical module directly:

```python
from tools.pbc_obc.unitary_scaling_square import unitary_step, phi_inv
```

Do not `import pbc_obc.unitary_scaling_square` until the stub is gone.

Re-enable links for future checkouts:

```bat
git config core.symlinks true
git checkout -- tools/pbc_obc/unitary_scaling_square.py
```

## Diagnose

```bat
python scripts\debug_windows_symlinks.py
python scripts\verify_tree.py
```

Expect **WARN** (not FAIL) for privilege/reparse noise; **HARD** only for root-escape.
