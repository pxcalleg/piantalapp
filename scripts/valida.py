#!/usr/bin/env python3
"""Valida le schede in dati/piante/, dati/funghi/ e dati/lorenzo/ contro i loro schemi e, con
--build, genera il pacchetto JSON letto dall'app (per l'app: --out app/assets/piante.json)."""
import argparse, json, sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schema" / "pianta.schema.json"
SCHEMA_FUNGO = ROOT / "schema" / "fungo.schema.json"
PIANTE = ROOT / "dati" / "piante"
FUNGHI = ROOT / "dati" / "funghi"
SCHEMA_LORENZO = ROOT / "schema" / "lorenzo.schema.json"
LORENZO = ROOT / "dati" / "lorenzo"
FOTO_LORENZO = ROOT / "app" / "assets" / "lorenzo"
REPO = "https://github.com/pxcalleg/piantalapp"
DIST = ROOT / "dist" / "piante.json"
CREDITI = ROOT / "app" / "assets" / "immagini" / "crediti.json"


def controlli_extra(scheda, file):
    errori = []
    if scheda.get("id") != file.stem:
        errori.append(f"id '{scheda.get('id')}' diverso dal nome file '{file.stem}'")
    for campo in ("primavera_estate", "autunno_inverno"):
        r = scheda.get("annaffiatura", {}).get(campo, {})
        if r and r["min"] > r["max"]:
            errori.append(f"annaffiatura.{campo}: min > max")
    t = scheda.get("temperatura", {})
    if t and not (t["min_c"] <= t["ideale_min_c"] <= t["ideale_max_c"]):
        errori.append("temperatura: serve min_c <= ideale_min_c <= ideale_max_c")
    luce = scheda.get("luce", {})
    if luce.get("ideale") in luce.get("tollera", []):
        errori.append("luce: il livello ideale non va ripetuto in 'tollera'")
    elencati = set(scheda.get("propagazione", []))
    spiegati = [g["metodo"] for g in scheda.get("come_si_propaga", [])]
    if len(spiegati) != len(set(spiegati)):
        errori.append("come_si_propaga: ogni metodo va spiegato una volta sola")
    if set(spiegati) != elencati:
        errori.append("come_si_propaga: serve una spiegazione per ogni metodo di 'propagazione', e solo per quelli")
    return errori


def controlli_fungo(scheda, file):
    if scheda.get("id") != file.stem:
        return [f"id '{scheda.get('id')}' diverso dal nome file '{file.stem}'"]
    return []


def controlli_lorenzo(scheda, file):
    errori = controlli_fungo(scheda, file)
    for foto in scheda.get("foto", []):
        if not (FOTO_LORENZO / foto).exists():
            errori.append(f"foto '{foto}' non trovata in app/assets/lorenzo/")
    scheda_botanica = scheda.get("scheda")
    if scheda_botanica and not (PIANTE / f"{scheda_botanica}.yaml").exists():
        errori.append(f"scheda '{scheda_botanica}' non trovata in dati/piante/")
    return errori


def immagini_lorenzo(scheda):
    """Le foto di Lorenzo, nello stesso formato di quelle da Commons."""
    return [{
        "file": foto,
        "autore": "Lorenzo Callegari",
        "licenza": "CC BY-SA 4.0",
        "url_licenza": "https://creativecommons.org/licenses/by-sa/4.0/",
        "pagina": f"{REPO}/blob/main/app/assets/lorenzo/{foto}",
        "anteprima": f"https://raw.githubusercontent.com/pxcalleg/piantalapp/main/app/assets/lorenzo/{foto}",
        "fonte": "",
    } for foto in scheda["foto"]]


def valida_cartella(cartella, schema, controlli):
    """Restituisce le schede valide e il numero di quelle con errori."""
    validator = Draft202012Validator(json.loads(schema.read_text(encoding="utf-8")))
    schede, falliti = [], 0
    for file in sorted(cartella.glob("*.yaml")):
        scheda = yaml.safe_load(file.read_text(encoding="utf-8"))
        errori = [f"{'/'.join(map(str, e.path)) or '(radice)'}: {e.message}"
                  for e in validator.iter_errors(scheda)]
        if not errori:
            errori = controlli(scheda, file)
        if errori:
            falliti += 1
            print(f"✗ {file.relative_to(ROOT / 'dati')}")
            for e in errori:
                print(f"    {e}")
        else:
            print(f"✓ {file.relative_to(ROOT / 'dati')}")
            schede.append(scheda)
    return schede, falliti


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true", help="genera il pacchetto JSON delle schede")
    ap.add_argument("--out", type=Path, default=DIST, help="dove scrivere il JSON (default: dist/piante.json)")
    args = ap.parse_args()

    schede, falliti = valida_cartella(PIANTE, SCHEMA, controlli_extra)
    funghi, falliti_funghi = valida_cartella(FUNGHI, SCHEMA_FUNGO, controlli_fungo)
    lorenzo, falliti_lorenzo = valida_cartella(LORENZO, SCHEMA_LORENZO, controlli_lorenzo)
    falliti += falliti_funghi + falliti_lorenzo
    print(f"\n{len(schede)} piante, {len(funghi)} funghi e {len(lorenzo)} piante di Lorenzo valide, "
          f"{falliti} schede con errori")
    if falliti:
        sys.exit(1)
    if args.build:
        # Le foto scaricate da scripts/immagini.py portano autore e licenza.
        crediti = json.loads(CREDITI.read_text(encoding="utf-8")) if CREDITI.exists() else {}
        for scheda in schede + funghi:
            scheda["immagini"] = crediti.get(scheda["id"], [])
        for scheda in lorenzo:
            scheda["immagini"] = immagini_lorenzo(scheda)
        out = args.out.resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({"schema_version": 1, "piante": schede, "funghi": funghi,
                                   "lorenzo": lorenzo},
                                  ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"Scritto {out}")


if __name__ == "__main__":
    main()
