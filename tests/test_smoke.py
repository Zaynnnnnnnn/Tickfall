import importlib

import tickfall

PACKAGES = ["feed", "book", "log", "strategy", "oms", "exchange", "analytics", "profile"]


def test_version():
    assert tickfall.__version__ == "0.0.1"


def test_all_packages_import():
    for name in PACKAGES:
        importlib.import_module(f"tickfall.{name}")
