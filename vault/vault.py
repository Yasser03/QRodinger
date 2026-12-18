#!/usr/bin/env python3
"""Compatibility entry point for the QRodinger Vault reference tool.

Customer opening guides refer to ``vault.py encrypt|decrypt ...``; the
implementation now lives in ``src/qrodinger/vault.py`` (installed as the
``qrodinger-vault`` command). This wrapper keeps the old path working
from a plain checkout.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from qrodinger.vault import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
