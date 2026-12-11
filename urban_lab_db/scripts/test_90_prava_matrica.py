"""Offline regresioni test za 90_prava_izvora_matrica.py: podela izvora u grupe A/B/C.

Bez mreze: modul se ucitava iz fajla; koriste se pravi registar prava_izvora.json i
generisani PRAVA_IZVORA_MATRICA.json (samo citanje). Proverava se:
  1. odluka o grupi ide ISKLJUCIVO po tekstu polja licenca/uslovi — funkcija
     grupa_izvora() nema parametar status (status: potvrdjeno NE znaci otvoreno),
  2. prvo pravilo odozgo nadole: C (sva prava zadrzana / bez licence / -NC / 370-404
     ograniceno / samo citanje), pa B (CC BY / ODbL / otvorena dozvola / ponovna
     upotreba uz izvor), pa A (CC0 / javno dobro); nerazvrstano -> C,
  3. pinned izvori iz stvarnog registra: Paragraf/IPP FBiH/Katastar FBiH/Ookla u C,
     Eurostat/OSM u B, OpenAlex u A,
  4. svaki izvor ima tacno jednu grupu i zbir grupa je jednak broju izvora (49).

Pokretanje: python test_90_prava_matrica.py   (izlaz 0 = svi testovi prolaze)
"""
import importlib.util
import inspect
import json
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

spec = importlib.util.spec_from_file_location("matrica90", SCRIPTS / "90_prava_izvora_matrica.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class TestPraviloPodele(unittest.TestCase):
    def test_status_se_ne_koristi_za_odluku(self):
        # grupa_izvora mora raditi samo na tekstu licenca/uslovi — bez polja status
        params = list(inspect.signature(m.grupa_izvora).parameters)
        self.assertEqual(params, ["licenca", "uslovi"])

    def test_c_prvo_pravilo(self):
        self.assertEqual(m.grupa_izvora("sva prava zadrzana (Paragraf Lex d.o.o.); samo za citanje",
                                         "bez kopiranja")[0], "C")
        self.assertEqual(m.grupa_izvora("CC BY-NC-SA 4.0", "nekomercijalno")[0], "C")
        self.assertEqual(m.grupa_izvora("nema licence na nivou kataloga; 370/404 ograniceno",
                                         "na zahtjev")[0], "C")
        self.assertEqual(m.grupa_izvora("nepotvrdjeno", "jos nije citano")[0], "C")
        # 'bez ogranicenja' i 'ne ogranicenje' NISU restrikcija
        self.assertNotEqual(m.grupa_izvora("Otvorena dozvola RH", "bez ogranicenja, dozvoljeno zabraniti nije")[0], "C")

    def test_b_otvoreno_uz_uslove(self):
        self.assertEqual(m.grupa_izvora("ODbL", "navesti izvor; share-alike")[0], "B")
        self.assertEqual(m.grupa_izvora("CC BY 4.0", "navesti izvor i naznaciti izmene")[0], "B")
        self.assertEqual(m.grupa_izvora("Otvorena dozvola (OD)", "ponovna upotreba uz izvor")[0], "B")
        # CC BY-NC je C, ne B (prvo pravilo odozgo nadole pobedjuje)
        self.assertEqual(m.grupa_izvora("CC BY-NC-SA 4.0", "")[0], "C")

    def test_a_otvoreno_bez_uslova(self):
        self.assertEqual(m.grupa_izvora("CC0 (podaci); API pod posebnim uslovima usluge",
                                         "atribucija nije obavezna")[0], "A")
        # 'atribucija nije obavezna' ne sme da povuce u B pre CC0
        self.assertEqual(m.grupa_izvora("CC0", "atribucija nije obavezna, bez ikakvih uslova")[0], "A")

    def test_nerazvrstano_podrazumevano_c(self):
        self.assertEqual(m.grupa_izvora("", "")[0], "C")
        self.assertEqual(m.grupa_izvora(None, None)[0], "C")

    def test_vraca_i_pravilo(self):
        g, pravilo = m.grupa_izvora("sva prava zadrzana", "")
        self.assertEqual(g, "C")
        self.assertIn("sva prava zadrzana", pravilo)


class TestMatricaNaDisku(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.izvestaj = json.loads((m.ANALYSIS_DIR / "PRAVA_IZVORA_MATRICA.json").read_text(encoding="utf-8"))
        cls.po_hostu = {(z.get("host") or "").split(";")[0].strip(): z for z in cls.izvestaj["matrica"]}

    def test_pinned_izvori(self):
        pin = {
            "demo.paragraf.rs": "C",               # Paragraf: sva prava zadrzana
            "metapodaci.ippfbih.gov.ba": "C",       # IPP FBiH: 370/404 ograniceno
            "www.katastar.ba": "C",                 # Katastar FBiH: sva prava zadrzana
            "ookla-open-data.s3.amazonaws.com": "C",  # Ookla: CC BY-NC-SA
            "ec.europa.eu": "B",                   # Eurostat: CC BY 4.0
            "download.geofabrik.de": "B",           # OSM/Geofabrik: ODbL
            "api.openalex.org": "A",                # OpenAlex: CC0
        }
        for host, grupa in pin.items():
            z = self.po_hostu.get(host)
            self.assertIsNotNone(z, "nema izvora za host " + host)
            self.assertEqual(z["grupa"], grupa, f"{host}: grupa {z['grupa']} != {grupa} ({z['pravilo']})")

    def test_potvrdjeno_ne_znaci_otvoreno(self):
        # Paragraf je status=potvrdjeno, ali mora biti u C — status ne odredjuje grupu
        z = self.po_hostu["demo.paragraf.rs"]
        self.assertEqual(z["status"], "potvrdjeno")
        self.assertEqual(z["grupa"], "C")

    def test_svaki_izvor_tacno_jedna_grupa(self):
        for z in self.izvestaj["matrica"]:
            self.assertIn(z.get("grupa"), ("A", "B", "C"), z.get("host"))
            self.assertTrue(z.get("pravilo"), z.get("host"))

    def test_zbir_grupa(self):
        gb = self.izvestaj["grupe_broj"]
        self.assertEqual(gb["A"] + gb["B"] + gb["C"], self.izvestaj["izvora_ukupno"])
        self.assertEqual(self.izvestaj["izvora_ukupno"], 49)

    def test_md_postoji_i_ima_tri_sekcije(self):
        md = (m.ANALYSIS_DIR / "PRAVA_IZVORA_MATRICA.md").read_text(encoding="utf-8")
        self.assertIn("C_CEKA_SEMIRA", md)
        self.assertIn("B_OTVORENO_UZ_USLOVE", md)
        self.assertIn("A_OTVORENO_BEZ_USLOVA", md)
        self.assertIn("status` se ne koristi", md)


if __name__ == "__main__":
    unittest.main(verbosity=2)
