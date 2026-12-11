#!/usr/bin/env python3
"""Test pokrivenosti INDEX.md — provera da sve NN_*.py skripte imaju unos u INDEX.md i obrnuto.

Pokretanje: python test_index_pokrivenost.py
Rezultat: 0 = sve ok, 1 = ima problema
"""

import re
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).parent
INDEX_FILE = SCRIPTS_DIR / "INDEX.md"


def main():
    # 1. Ucitaj INDEX.md
    if not INDEX_FILE.exists():
        print("ERROR: INDEX.md ne postoji")
        return 1
    
    index_content = INDEX_FILE.read_text(encoding="utf-8")
    
    # 2. Izvuci sve skripte pominjane u INDEX.md (u backtick-ovima)
    # Pattern: `| `script_name.py` | ili `| `script1.py`, `script2.py` |
    script_pattern = r'`([^`]+\.py)`'
    mentioned_scripts = set(re.findall(script_pattern, index_content))
    
    # 3. Izvuci sve NN_*.py fajlove sa diska
    nn_scripts_on_disk = set()
    for f in SCRIPTS_DIR.glob("[0-9][0-9]_*.py"):
        nn_scripts_on_disk.add(f.name)
    
    # 4. Proveri: svaka NN_*.py skripta na disku mora biti u INDEX.md
    missing_in_index = nn_scripts_on_disk - mentioned_scripts
    if missing_in_index:
        print("ERROR: Sledecim NN_*.py skriptama nedostaje unos u INDEX.md:")
        for s in sorted(missing_in_index):
            print(f"  - {s}")
        return 1
    
    # 5. Proveri: svaka skripta pominjana u INDEX.md mora postojati na disku
    # (samo za one koje izgledaju kao NN_*.py)
    nn_pattern = re.compile(r'^[0-9][0-9]_.*\.py$')
    mentioned_nn_scripts = {s for s in mentioned_scripts if nn_pattern.match(s)}
    non_existent = mentioned_nn_scripts - nn_scripts_on_disk
    if non_existent:
        print("ERROR: INDEX.md pominje sledece NN_*.py skripte koje ne postoje:")
        for s in sorted(non_existent):
            print(f"  - {s}")
        return 1
    
    # 6. Izvestaj
    print(f"OK: Sve {len(nn_scripts_on_disk)} NN_*.py skripte imaju unos u INDEX.md")
    print(f"    INDEX.md pominje {len(mentioned_nn_scripts)} NN_*.py skripti, sve postoje na disku")
    return 0


if __name__ == "__main__":
    sys.exit(main())
