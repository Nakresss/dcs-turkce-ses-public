"""yamala.py testleri: geçici sahte DCS klasöründe çalışır, oyuna dokunmaz.

Kullanım: python araclar/menu_yamasi/test_yamala.py
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yamala as y  # noqa: E402

BASLIK = (b"", b"Content-Type: text/plain; charset=UTF-8\n")
CSV = ('"alan";"msgid";"msgstr"\n"dcs";"Inbound";"Yaklaşıyorum"\n"speeches";"roger";"anlaşıldı"\n'
       '"F-16C";"Wheel chocks";"Teker Takozları"\n"ucak";"Engage";"Angaje Ol"\n"ucak";"Inbound";"Yaklaşıyorum"\n')


def mo(*kayit):
    return y.mo_yaz([BASLIK, *kayit])


class YamaTesti(unittest.TestCase):
    def setUp(self):
        gecici = tempfile.TemporaryDirectory()
        self.addCleanup(gecici.cleanup)
        self.kok = Path(gecici.name)
        self.dcs = self.kok / "DCS"
        self.kay = self.kok / "kaynak"
        self.kay.mkdir()
        (self.kay / "telsiz_tr.csv").write_text(CSV, encoding="utf-8-sig")
        (self.dcs / "bin").mkdir(parents=True)
        (self.dcs / "bin/DCS.exe").write_bytes(b"")
        self.orj = {
            "l10n/en/LC_MESSAGES/dcs.mo": mo((b"Inbound", b"Inbound"), (b"Options", b"Options")),
            "l10n/en/LC_MESSAGES/speeches.mo": mo((b"roger", b"roger")),
            "Mods/aircraft/F-16C/l10n/en/LC_MESSAGES/messages.mo": mo((b"Engage", b"Engage"), (b"MFD", b"MFD")),
            "Mods/aircraft/UH-1H/l10n/en/LC_MESSAGES/messages.mo": mo((b"Engage", b"Engage"), (b"Gunner", b"Gunner")),
        }
        for rel, v in self.orj.items():
            (self.dcs / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.dcs / rel).write_bytes(v)
        (self.dcs / "Mods/aircraft/FA-18C").mkdir()
        self.gorev = mock.Mock(return_value=False)
        for hedef, deger in (("dil_kodu", lambda: ("en", None)), ("dcs_calisiyor_mu", lambda: False),
                             ("gorev_var_mi", self.gorev), ("kaynak_klasor", lambda: self.kay)):
            p = mock.patch.object(y, hedef, deger)
            p.start()
            self.addCleanup(p.stop)
        p = mock.patch.dict(os.environ, {"TURKCEMENUYAMASI_KOK": str(self.kok / "durum")})
        p.start()
        self.addCleanup(p.stop)
        self.cikti = []

    def oku(self, rel):
        return dict(y.mo_oku((self.dcs / rel).read_bytes()))

    def dosyalar(self):
        return {str(f.relative_to(self.dcs)).replace("\\", "/"): f.read_bytes()
                for f in self.dcs.rglob("*") if f.is_file()}

    def yukle(self):
        y.yukle(str(self.dcs), self.cikti.append)

    def test_yukle_ve_geri_al(self):
        once = self.dosyalar()
        self.yukle()
        f16 = self.oku("Mods/aircraft/F-16C/l10n/en/LC_MESSAGES/messages.mo")
        uh1 = self.oku("Mods/aircraft/UH-1H/l10n/en/LC_MESSAGES/messages.mo")
        self.assertEqual(f16[b"Wheel chocks"].decode(), "Teker Takozları")
        self.assertEqual((f16[b"Engage"], f16[b"MFD"]), (b"Engage", b"MFD"))  # F-16C yalnız kendi alanını alır
        self.assertEqual((uh1[b"Engage"], uh1[b"Gunner"]), (b"Angaje Ol", b"Gunner"))
        self.assertEqual(self.oku("l10n/en/LC_MESSAGES/dcs.mo")[b"Options"], b"Options")
        self.assertEqual(set(self.dosyalar()), set(once))  # FA-18C dahil yeni dosya yok
        y.geri_al(str(self.dcs), self.cikti.append)
        self.assertEqual(self.dosyalar(), once)

    def test_f16_yoksa_atlanir(self):
        rel = "Mods/aircraft/F-16C/l10n/en/LC_MESSAGES/messages.mo"
        (self.dcs / rel).unlink()
        self.yukle()
        self.assertFalse((self.dcs / rel).exists())

    def test_guncelleme_ve_yeni_modul(self):
        self.yukle()
        yeni = mo((b"Inbound", b"Inbound"), (b"Yeni", b"Yeni"))
        (self.dcs / "l10n/en/LC_MESSAGES/dcs.mo").write_bytes(yeni)
        hornet = self.dcs / "Mods/aircraft/FA-18C/l10n/en/LC_MESSAGES/messages.mo"
        hornet.parent.mkdir(parents=True)
        hornet.write_bytes(mo((b"Engage", b"Engage")))
        y.otomatik(str(self.dcs), self.cikti.append)
        self.assertEqual(dict(y.mo_oku(hornet.read_bytes()))[b"Engage"], b"Angaje Ol")
        self.assertEqual(self.oku("l10n/en/LC_MESSAGES/dcs.mo")[b"Inbound"].decode(), "Yaklaşıyorum")
        y.geri_al(str(self.dcs), self.cikti.append)
        self.assertEqual((self.dcs / "l10n/en/LC_MESSAGES/dcs.mo").read_bytes(), yeni)

    def test_kaldirilan_modul(self):
        self.yukle()
        (self.dcs / "Mods/aircraft/UH-1H/l10n/en/LC_MESSAGES/messages.mo").unlink()
        y.otomatik(str(self.dcs), self.cikti.append)
        self.assertIn("yama yerinde", self.cikti[-1])
        y.durum(str(self.dcs), self.cikti.append)
        y.geri_al(str(self.dcs), self.cikti.append)

    def test_acik_gorev_kopyasi_yenilenir(self):
        self.gorev.return_value = True
        with mock.patch.object(y, "program_kopyasi") as kopya:
            self.yukle()
        kopya.assert_called_once()

    def test_kotu_alan(self):
        for kotu in ("../x", "a/b", "a\\b", "C:x", ""):
            (self.kay / "telsiz_tr.csv").write_text(f'alan;msgid;msgstr\n"{kotu}";a;b\n', encoding="utf-8-sig")
            with self.assertRaises(ValueError, msg=kotu):
                y.ceviri_oku()


if __name__ == "__main__":
    unittest.main()
