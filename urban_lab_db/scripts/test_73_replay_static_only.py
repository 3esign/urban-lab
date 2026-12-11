"""Offline regresioni test za 73_replay_manifest.py: --mode static-only i backoff na 429.

Bez mreze: modul se ucitava iz fajla, _urlopen i _sleep se zamenjuju laznim;
koristi se mali vestacki manifest i vestacki nalazi (findings dir).
Proverava se:
  1. podela staticko/dinamicko (dinamicki = razlikuje_se/greska/permanentne iz nalaza),
  2. backoff na HTTP 429: ponovni pokusaj sa rastucim cekanjem (Retry-After ima prednost),
  3. posle max_pokusaja 429 ipak baca HTTPError (ne pada tiho, ne blokira beskrajno),
  4. kraj-kraj main() u static-only rezimu nad vestackim manifestom (bez mreze).

Pokretanje: python test_73_replay_static_only.py   (izlaz 0 = svi testovi prolaze)
"""
import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
import urllib.error
from email.message import Message
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

spec = importlib.util.spec_from_file_location("replay73", SCRIPTS / "73_replay_manifest.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

STATIC_LP = "urban_lab_db/raw/test/static_a.pdf"
DYN_LP = "urban_lab_db/raw/test/dyn_api.json"
DEAD_LP = "urban_lab_db/raw/test/dead_endpoint.json"
STATIC_BODY = b"hello-static"


def http_error(code, retry_after=None):
    h = Message()
    if retry_after is not None:
        h["Retry-After"] = str(retry_after)
    return urllib.error.HTTPError("https://api.test/x", code, "err", h, None)


class FakeResp:
    def __init__(self, data, status=200):
        self._d = data
        self.status = status

    def read(self):
        return self._d

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def napravi_ok_red(lp, url, body):
    return {"ok": True, "local_path": lp, "url": url, "city": "testgrad", "layer": "test",
            "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}


class TestStaticOnly(unittest.TestCase):
    def setUp(self):
        self._urlopen, self._sleep = m._urlopen, m._sleep
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.manifest = root / "manifest.jsonl"
        self.manifest.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in [
            napravi_ok_red(STATIC_LP, "https://static.test/a.pdf", STATIC_BODY),
            napravi_ok_red(DYN_LP, "https://api.test/data", b"{}"),
            napravi_ok_red(DEAD_LP, "https://dead.test/x", b"x"),
            {"ok": False, "local_path": "urban_lab_db/raw/test/ne_ok.json", "url": "https://x.test/n"},
        ]) + "\n", encoding="utf-8")
        self.findings = root / "findings"
        self.findings.mkdir()
        (self.findings / "replay_manifest.json").write_text(json.dumps({
            "rezultati": [
                {"local_path": DYN_LP, "status": "razlikuje_se"},
                {"local_path": DEAD_LP, "status": "greska_permanentna"},
                {"local_path": STATIC_LP, "status": "ok"},
            ],
            "permanentne": [{"local_path": DEAD_LP}],
        }), encoding="utf-8")
        (self.findings / "replay_permanentne.json").write_text(json.dumps({
            "permanentne": [{"local_path": DEAD_LP}], "rezultati": [],
        }), encoding="utf-8")
        (self.findings / "replay_retry.json").write_text(json.dumps({
            "rezultati": [{"local_path": DYN_LP, "status": "greska"}],
        }), encoding="utf-8")

    def tearDown(self):
        m._urlopen, m._sleep = self._urlopen, self._sleep
        self.tmp.cleanup()

    def test_podela_staderno_dinamicko(self):
        poslednji, tokovi = m.ucitaj_ciljeve(self.manifest)
        self.assertEqual(len(poslednji), 3)          # ne-ok red se preskace
        self.assertEqual(tokovi, [])
        din = m.ucitaj_dinamicki_skup(self.findings)
        self.assertEqual(din, {DYN_LP, DEAD_LP})     # ok ostaje van skupa
        staticni = [r for r in poslednji.values() if r["local_path"] not in din]
        self.assertEqual([r["local_path"] for r in staticni], [STATIC_LP])

    def test_backoff_429_pa_uspeh(self):
        pozivi = []
        def fake(req, timeout):
            pozivi.append(1)
            if len(pozivi) < 3:
                raise http_error(429)
            return FakeResp(b"ok-data", 200)
        cekanja = []
        m._urlopen, m._sleep = fake, cekanja.append
        status, data = m.fetch("https://api.test/x", None, 5, max_pokusaja=5)
        self.assertEqual((status, data), (200, b"ok-data"))
        self.assertEqual(len(pozivi), 3)             # 2x 429 + uspeh = 3 pokusaja, ne pad na 1.
        self.assertEqual(cekanja, [2.0, 4.0])        # eksponencijalni backoff 2s, 4s

    def test_backoff_retry_after_ima_prednost(self):
        pozivi = []
        def fake(req, timeout):
            pozivi.append(1)
            if len(pozivi) == 1:
                raise http_error(429, retry_after=7)
            return FakeResp(b"d", 200)
        cekanja = []
        m._urlopen, m._sleep = fake, cekanja.append
        m.fetch("https://api.test/x", None, 5, max_pokusaja=3)
        self.assertEqual(cekanja, [7.0])            # Retry-After 7 > eksponencijalnih 2

    def test_backoff_istek_baca_http_error(self):
        def fake(req, timeout):
            raise http_error(429)
        cekanja = []
        m._urlopen, m._sleep = fake, cekanja.append
        with self.assertRaises(urllib.error.HTTPError) as cm:
            m.fetch("https://api.test/x", None, 5, max_pokusaja=3)
        self.assertEqual(cm.exception.code, 429)
        self.assertEqual(cekanja, [2.0, 4.0])       # 3 pokusaja, 2 cekanja, pa bacanje

    def test_main_static_only_kraj_kraj_offline(self):
        m._urlopen = lambda req, timeout: FakeResp(STATIC_BODY, 200)
        m._sleep = lambda s: None
        out = Path(self.tmp.name) / "out"
        rep = Path(self.tmp.name) / "report.json"
        m.main(["--mode", "static-only", "--manifest", str(self.manifest),
                "--findings-dir", str(self.findings), "--out", str(out),
                "--report", str(rep), "--timeout", "5"])
        d = json.loads(rep.read_text(encoding="utf-8"))
        self.assertEqual(d["mode"], "static-only")
        self.assertEqual(d["preskoceno_dinamickih"], 2)
        self.assertEqual(d["ciljeva_provereno"], 1)
        self.assertEqual(len(d["rezultati"]), 1)
        r = d["rezultati"][0]
        self.assertEqual(r["local_path"], STATIC_LP)
        self.assertEqual(r["status"], "ok")
        self.assertTrue(r["sha_ok"] and r["bytes_ok"])
        self.assertTrue((out / STATIC_LP).exists())  # ponovljeno preuzimanje je stiglo u --out
        self.assertTrue(rep.with_suffix(".md").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
