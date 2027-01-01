#!/usr/bin/python3
"""Lightweight project checks that can run without building an ISO."""

import py_compile
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def fail(message):
    print("FAIL:", message)
    return False


def main():
    ok = True

    python_files = [
        ROOT / "ramos/ramos_i18n.py",
        ROOT / "ramos/ramos-baslat",
        ROOT / "ramos/ramos-dil",
        ROOT / "ramos/ramos-hizli",
        ROOT / "ramos/ramos-magaza",
        ROOT / "tools/test7.py",
        ROOT / "tools/vm.py",
    ]
    for path in python_files:
        try:
            py_compile.compile(str(path), doraise=True)
        except py_compile.PyCompileError as error:
            ok = fail(str(error)) and ok

    sys.path.insert(0, str(ROOT / "ramos"))
    try:
        import ramos_i18n
        if len(ramos_i18n._A) != len(ramos_i18n._T["en"].split("|")):
            ok = fail("English translation key count does not match the key list") and ok
        for language, translation in ramos_i18n._T.items():
            if len(translation.split("|")) != len(ramos_i18n._A):
                ok = fail("Translation key count mismatch: %s" % language) and ok
    except Exception as error:
        ok = fail("Unable to load translations: %s" % error) and ok

    shell_files = [
        ROOT / "ramos/ramos-appimage",
        ROOT / ".github/workflows/release.yml",
        ROOT / ".github/workflows/test.yml",
        ROOT / ".github/workflows/yildizos.yml",
    ]
    for path in shell_files:
        if not path.exists():
            ok = fail("Missing file: %s" % path.relative_to(ROOT)) and ok

    bash_file = ROOT / "ramos/ramos-appimage"
    try:
        subprocess.run(["sh", "-n", str(bash_file)], check=True)
    except (FileNotFoundError, subprocess.CalledProcessError) as error:
        ok = fail("Shell syntax check failed: %s" % error) and ok

    if ok:
        print("RamOS project checks passed")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
