"""49 - F3n5: CIK BiH (izbori.ba) - stranica 'Pristup informacijama' (CategoryID=65) i dokumenti o ponovnoj upotrebi: Vodic, Odluka o visini naknade, Obrazac 2 (zahtjev za ponovnu upotrebu).
Server-renderovana stranica; naslovna je samo izbor jezika (JS/klik: 49_cdp_tekst_stranice.cjs). Upis kroz fetch_url -> manifest.jsonl."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common_net import fetch_url, RAW_DIR
B = "https://www.izbori.ba/"
STAVKE = [
 ("Default.aspx?CategoryID=65&Lang=3&Mod=4", "izbori_pristup_informacijama.html"),
 ("Documents/press/pristup_informacijama/vodic_za_pristup_informacijama-bos.pdf", "izbori_vodic_pristup_informacijama.pdf"),
 ("Documents/2025/06/02/odluka_o_visini_naknade_materijalnih_troskova-bhs.pdf", "izbori_odluka_naknada_zospi.pdf"),
 ("Documents/press/pristup_informacijama/vodic_obrasci/Obrazac_2__Zahtjev_za_ponovnu_upotrebu_dokumenata-bos.docx", "izbori_obrazac2_ponovna_upotreba.docx"),
]
for u, f in STAVKE:
    r = fetch_url(B + u, dest=RAW_DIR / "common" / "izbori_ba" / f, city="common", layer="izbori_pravo", source_name="CIK BiH - pristup informacijama / ponovna upotreba")
    print(f, "ok=", r.get("ok"), "bytes=", r.get("bytes"), r.get("error"))
