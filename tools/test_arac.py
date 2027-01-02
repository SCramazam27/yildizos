#!/usr/bin/python3
"""ramos-arac'in arayuzsuz islevleri icin standart kutuphane testleri."""
import hashlib
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
ARAC = KOK / "ramos" / "ramos-arac"


def calistir(*args):
    return subprocess.run([sys.executable, str(ARAC), *map(str, args)],
                          capture_output=True, text=True)


def sha256(yol):
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for blok in iter(lambda: f.read(65536), b""):
            h.update(blok)
    return h.hexdigest()


class RamosAracTest(unittest.TestCase):
    def test_yedekle_ve_geri_yukle(self):
        with tempfile.TemporaryDirectory() as gecici:
            kok = Path(gecici)
            kaynak = kok / "kaynak"
            (kaynak / "Documents").mkdir(parents=True)
            (kaynak / ".cache").mkdir()
            (kaynak / "Documents" / "not.txt").write_text("RamOS 9.0", encoding="utf-8")
            (kaynak / ".cache" / "gecici").write_text("atla", encoding="utf-8")
            (kaynak / "baglanti").symlink_to("Documents/not.txt")
            yedek = kok / "yedek"
            sonu = calistir("yedekle", yedek, "--kaynak", kaynak)
            self.assertEqual(sonu.returncode, 0, sonu.stderr)
            arsivler = list(yedek.glob("ramos-yedek-*.tar"))
            self.assertEqual(len(arsivler), 1)
            arsiv = arsivler[0]
            self.assertTrue(Path(str(arsiv) + ".sha256").is_file())
            with tarfile.open(arsiv) as t:
                adlar = t.getnames()
            self.assertIn("home/Documents/not.txt", adlar)
            self.assertNotIn("home/.cache/gecici", adlar)

            hedef = kok / "geri"
            sonu = calistir("geri-yukle", arsiv, hedef)
            self.assertEqual(sonu.returncode, 0, sonu.stderr)
            self.assertEqual((hedef / "Documents" / "not.txt").read_text(encoding="utf-8"), "RamOS 9.0")
            self.assertFalse((hedef / ".cache").exists())
            self.assertTrue((hedef / "baglanti").is_symlink())
            self.assertEqual((hedef / "baglanti").read_text(encoding="utf-8"), "RamOS 9.0")

    def test_degistirilmis_arsiv_rededilir(self):
        with tempfile.TemporaryDirectory() as gecici:
            kok = Path(gecici)
            kaynak = kok / "kaynak"
            kaynak.mkdir()
            (kaynak / "dosya").write_text("orijinal", encoding="utf-8")
            yedek = kok / "yedek"
            self.assertEqual(calistir("yedekle", yedek, "--kaynak", kaynak).returncode, 0)
            arsiv = next(yedek.glob("*.tar"))
            with open(arsiv, "ab") as f:
                f.write(b"degisti")
            sonu = calistir("geri-yukle", arsiv, kok / "geri")
            self.assertNotEqual(sonu.returncode, 0)
            self.assertIn("SHA-256", sonu.stderr)
            self.assertFalse((kok / "geri" / "dosya").exists())

    def test_yol_disina_cikma_rededilir(self):
        with tempfile.TemporaryDirectory() as gecici:
            kok = Path(gecici)
            arsiv = kok / "kotu.tar"
            with tarfile.open(arsiv, "w") as t:
                uye = tarfile.TarInfo("home/../disari")
                veri = b"kotu"
                uye.size = len(veri)
                import io
                t.addfile(uye, io.BytesIO(veri))
            Path(str(arsiv) + ".sha256").write_text("%s  %s\n" % (sha256(arsiv), arsiv.name))
            sonu = calistir("geri-yukle", arsiv, kok / "geri")
            self.assertNotEqual(sonu.returncode, 0)
            self.assertFalse((kok / "disari").exists())

    def test_tani_json(self):
        sonu = calistir("tani", "--json")
        self.assertEqual(sonu.returncode, 0, sonu.stderr)
        bilgi = json.loads(sonu.stdout)
        self.assertIn("kernel", bilgi)
        self.assertIn("version", bilgi)
        self.assertIn("failed_units", bilgi)

    def test_kaynak_icinde_yedek_rededilir(self):
        with tempfile.TemporaryDirectory() as gecici:
            kaynak = Path(gecici)
            sonu = calistir("yedekle", kaynak / "yedek", "--kaynak", kaynak)
            self.assertNotEqual(sonu.returncode, 0)
            self.assertIn("icinde", sonu.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
