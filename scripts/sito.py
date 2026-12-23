"""Pagine statiche del sito per i motori di ricerca.

La versione web dell'app è disegnata da Flutter: i motori di ricerca non
riescono a leggerne i testi. Questo script, lanciato dopo `flutter build web`,
crea una pagina HTML leggera per ogni pianta e ogni fungo, l'elenco delle
categorie, la pagina «Le piante di Lorenzo», la sitemap e il robots.txt, e
arricchisce la pagina principale con un elenco di collegamenti.

    python3 scripts/sito.py app/build/web
    python3 scripts/sito.py app/build/web --base /anteprime/pr-12/ --anteprima

Legge solo app/assets/piante.json (generato da valida.py) e usa le foto già
copiate da Flutter in build/web/assets/assets/. Nessuna dipendenza esterna.
"""

import argparse
import html
import json
import re
from datetime import date
from pathlib import Path

DOMINIO = "https://piantalapp.it"
PLAY = "https://play.google.com/store/apps/details?id=it.piantalapp"
GITHUB = "https://github.com/pxcalleg/piantalapp"
RADICE = Path(__file__).resolve().parent.parent

# Le stesse etichette dell'app (app/lib/modello/etichette.dart).
LUCE = {
    "bassa": "Poca luce",
    "media_indiretta": "Luce indiretta",
    "intensa_indiretta": "Molta luce indiretta",
    "sole_diretto": "Sole diretto",
}
SOLE = {"no": "No, brucia le foglie", "solo_mattino": "Solo il sole del mattino", "si": "Sì"}
ESTERNO = {"no": "No", "estate": "Solo nella bella stagione", "tutto_anno": "Tutto l'anno"}
TERRARIUM = {
    "no": "No",
    "aperto": "Terrarium aperto",
    "chiuso": "Terrarium chiuso",
    "entrambi": "Terrarium aperto o chiuso",
}
GRUPPI = {
    "appartamento": "Da appartamento",
    "grasse": "Piante grasse",
    "orchidee": "Orchidee",
    "esterno": "Da esterno",
    "aromatiche": "Aromatiche",
    "alberi": "Alberi",
    "terrari": "Terrari",
}
COMMESTIBILITA = {
    "commestibile": "Commestibile",
    "commestibile_con_cautela": "Commestibile con cautela",
    "non_commestibile": "Non commestibile",
    "tossico": "Tossico",
    "mortale": "Mortale",
}
UMIDITA = {"bassa": "Bassa", "media": "Media", "alta": "Alta"}
TOSSICITA = {
    "non_tossica": "Non tossica",
    "lieve": "Lievemente tossica",
    "tossica": "Tossica",
    "sconosciuta": "Non nota",
}
PROPAGAZIONE = {
    "talea_fusto": "talea di fusto",
    "talea_foglia": "talea di foglia",
    "talea_in_acqua": "talea in acqua",
    "divisione": "divisione del cespo",
    "seme": "seme",
    "margotta": "margotta",
    "propaggine": "propaggine",
    "polloni": "polloni (piantine figlie)",
    "innesto": "innesto",
}
DIFFICOLTA = {1: "Facilissima", 2: "Facile", 3: "Media", 4: "Impegnativa", 5: "Per esperti"}
MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]
MESI_LUNGHI = [
    "gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno",
    "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre",
]

AVVISO_FUNGHI = (
    "Queste schede servono solo a conoscere i funghi, non a riconoscerli. "
    "Non usarle per decidere se un fungo raccolto si può mangiare: molti "
    "funghi mortali somigliano a quelli buoni. Prima di consumarli falli "
    "controllare, gratis, dall'Ispettorato micologico della tua ASL."
)

CSS = """
:root { --testo:#1f2a22; --tenue:#56635a; --sfondo:#f6f8f2; --carta:#fff; --verde:#3b7d50; --riga:#dde4d8; --avviso:#fff4e0; }
@media (prefers-color-scheme: dark) {
  :root { --testo:#e4ebe2; --tenue:#a9b6ab; --sfondo:#141a16; --carta:#1b231e; --verde:#8fcc9f; --riga:#2c362f; --avviso:#3a2e17; }
}
* { box-sizing: border-box; }
body { margin:0; background:var(--sfondo); color:var(--testo); font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; }
main { max-width:760px; margin:0 auto; padding:20px 16px 64px; }
a { color:var(--verde); }
.barra { display:flex; align-items:center; gap:10px; text-decoration:none; color:var(--testo); font-weight:700; font-size:1.1rem; }
.barra img { width:36px; height:36px; border-radius:10px; }
nav.briciole { font-size:.9rem; color:var(--tenue); margin:18px 0 6px; }
nav.briciole a { color:var(--tenue); }
h1 { font-size:1.9rem; line-height:1.2; margin:.2rem 0 .3rem; }
h2 { font-size:1.2rem; margin:2rem 0 .5rem; }
h3 { font-size:1rem; margin:1.2rem 0 .3rem; }
.sotto { color:var(--tenue); margin:0 0 1rem; }
figure { margin:1rem 0; }
figure img { width:100%; height:auto; max-height:520px; object-fit:cover; border-radius:16px; display:block; background:var(--riga); }
figcaption { font-size:.8rem; color:var(--tenue); margin-top:6px; }
.pillole { display:flex; flex-wrap:wrap; gap:8px; padding:0; list-style:none; margin:1rem 0; }
.pillole li { background:var(--carta); border:1px solid var(--riga); border-radius:999px; padding:4px 12px; font-size:.9rem; }
dl { margin:0; display:grid; grid-template-columns:minmax(120px,30%) 1fr; gap:6px 16px; }
dt { color:var(--tenue); }
dd { margin:0; }
dd.largo { grid-column:1 / -1; }
.nota { background:var(--avviso); border-radius:12px; padding:10px 14px; font-size:.95rem; }
.app { background:var(--carta); border:1px solid var(--riga); border-radius:16px; padding:16px 18px; margin:2rem 0; }
.app strong { display:block; font-size:1.05rem; margin-bottom:4px; }
.bottoni { display:flex; flex-wrap:wrap; gap:10px; margin-top:10px; }
.bottone { display:inline-block; background:var(--verde); color:#fff; text-decoration:none; padding:9px 16px; border-radius:999px; font-weight:600; }
@media (prefers-color-scheme: dark) { .bottone { color:#10261a; } }
.bottone.secondario { background:transparent; color:var(--verde); border:1px solid var(--verde); }
.griglia { display:grid; grid-template-columns:repeat(auto-fill,minmax(160px,1fr)); gap:12px; padding:0; list-style:none; }
.griglia a { display:block; text-decoration:none; color:var(--testo); background:var(--carta); border:1px solid var(--riga); border-radius:14px; overflow:hidden; height:100%; }
.griglia img { width:100%; height:auto; aspect-ratio:4/3; object-fit:cover; display:block; background:var(--riga); }
.griglia span { display:block; padding:8px 10px; font-weight:600; line-height:1.3; }
.griglia em { display:block; font-weight:400; font-size:.85rem; color:var(--tenue); }
ol.passi li { margin-bottom:4px; }
.lorenzo { border-top:1px solid var(--riga); padding-top:8px; }
.lorenzo .foto { display:flex; gap:8px; overflow-x:auto; }
.lorenzo .foto img { height:260px; width:auto; border-radius:12px; }
blockquote { margin:1rem 0; padding:4px 16px; border-left:4px solid var(--verde); font-style:italic; }
footer { margin-top:3rem; font-size:.85rem; color:var(--tenue); border-top:1px solid var(--riga); padding-top:12px; }
"""


def e(testo):
    return html.escape(str(testo), quote=True)


def mesi(lista):
    """Come descriviMesi dell'app: "mar-set" se consecutivi, altrimenti elenco."""
    if not lista:
        return "mai"
    m = sorted(set(lista))
    if len(m) == 12:
        return "gen-dic"
    prima = lambda x: 12 if x == 1 else x - 1
    dopo = lambda x: 1 if x == 12 else x + 1
    inizi = [x for x in m if prima(x) not in m]
    if len(inizi) == 1 and len(m) > 2:
        fine = next(x for x in m if dopo(x) not in m)
        return f"{MESI[inizi[0] - 1]}-{MESI[fine - 1]}"
    return ", ".join(MESI[x - 1] for x in m)


def mesi_lunghi(lista):
    m = sorted(set(lista or []))
    if not m:
        return ""
    prima = lambda x: 12 if x == 1 else x - 1
    dopo = lambda x: 1 if x == 12 else x + 1
    inizi = [x for x in m if prima(x) not in m]
    if len(inizi) == 1 and 2 < len(m) < 12:
        fine = next(x for x in m if dopo(x) not in m)
        return f"da {MESI_LUNGHI[inizi[0] - 1]} a {MESI_LUNGHI[fine - 1]}"
    return ", ".join(MESI_LUNGHI[x - 1] for x in m)


def ogni(intervallo):
    if not intervallo:
        return ""
    a, b = intervallo.get("min"), intervallo.get("max")
    return f"ogni {a} giorni" if a == b else f"ogni {a}-{b} giorni"


def taglia(testo, n=158):
    testo = re.sub(r"\s+", " ", testo).strip()
    if len(testo) <= n:
        return testo
    return testo[: n - 1].rsplit(" ", 1)[0].rstrip(",;:.") + "…"


def nome(scheda):
    return (scheda.get("nomi_comuni", {}).get("it") or [scheda["id"]])[0]


def voci(righe):
    """Righe (etichetta, testo) in una lista di definizioni; etichetta vuota = nota."""
    out = []
    for et, val in righe:
        if val in (None, "", []):
            continue
        if et:
            out.append(f"<dt>{e(et)}</dt><dd>{e(val)}</dd>")
        else:
            out.append(f'<dd class="largo">{e(val)}</dd>')
    return f"<dl>{''.join(out)}</dl>" if out else ""


def sezione(titolo, corpo):
    return f"<section><h2>{e(titolo)}</h2>{corpo}</section>" if corpo else ""


class Sito:
    def __init__(self, uscita, base, anteprima):
        self.uscita = uscita
        self.base = base
        self.anteprima = anteprima
        self.dati = json.loads((RADICE / "app/assets/piante.json").read_text(encoding="utf-8"))
        self.pagine = []  # (percorso, data) per la sitemap

    # Indirizzi -------------------------------------------------------------
    def url(self, percorso=""):
        return self.base + percorso

    def assoluto(self, percorso=""):
        return DOMINIO + "/" + percorso

    def foto(self, cartella, file):
        return self.url(f"assets/assets/{cartella}/{file}")

    # Pezzi comuni ----------------------------------------------------------
    def pagina(self, percorso, titolo, descrizione, corpo, *, immagine=None, briciole=(), dati_strutturati=(), data=None):
        canonico = self.assoluto(percorso)
        img = DOMINIO + "/" + immagine if immagine else self.assoluto("condivisione.png")
        catena = [("PiantalAPP", "")] + list(briciole)
        ld = [
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1, "name": n, "item": self.assoluto(p)}
                    for i, (n, p) in enumerate(catena)
                ],
            },
            *dati_strutturati,
        ]
        nav = " › ".join(
            f'<a href="{e(self.url(p))}">{e(n)}</a>' if i < len(catena) - 1 else e(n)
            for i, (n, p) in enumerate(catena)
        )
        robots = '<meta name="robots" content="noindex">\n' if self.anteprima else ""
        testo = f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{robots}<title>{e(titolo)}</title>
<meta name="description" content="{e(descrizione)}">
<link rel="canonical" href="{e(canonico)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="PiantalAPP">
<meta property="og:locale" content="it_IT">
<meta property="og:title" content="{e(titolo)}">
<meta property="og:description" content="{e(descrizione)}">
<meta property="og:url" content="{e(canonico)}">
<meta property="og:image" content="{e(img)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#3B7D4F">
<link rel="icon" type="image/png" href="{e(self.url('favicon.png?v=2'))}">
<link rel="apple-touch-icon" href="{e(self.url('icons/apple-touch-icon.png'))}">
<style>{CSS}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<main>
<a class="barra" href="{e(self.url())}"><img src="{e(self.url('icons/Icon-192.png'))}" alt="">PiantalAPP</a>
<nav class="briciole" aria-label="Sei qui">{nav}</nav>
{corpo}
{self.invito()}
<footer>
<p>PiantalAPP è gratuita, senza pubblicità e open source. Testi e schede: <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.it">CC BY-SA 4.0</a>;
foto: autori e licenze indicati sotto ogni immagine.
<a href="{e(self.url('piante/'))}">Tutte le piante</a> ·
<a href="{e(self.url('funghi/'))}">Funghi</a> ·
<a href="{e(self.url('le-piante-di-lorenzo/'))}">Le piante di Lorenzo</a> ·
<a href="{e(self.url('privacy.html'))}">Privacy</a> ·
<a href="{GITHUB}">Codice su GitHub</a></p>
</footer>
</main>
</body>
</html>
"""
        destinazione = self.uscita / percorso / "index.html"
        destinazione.parent.mkdir(parents=True, exist_ok=True)
        destinazione.write_text(testo, encoding="utf-8")
        self.pagine.append((percorso, data))

    def invito(self):
        return f"""<aside class="app">
<strong>Tutte le schede, anche senza internet</strong>
Con l'app gratuita PiantalAPP hai oltre 120 piante sempre in tasca e puoi riconoscerne una da una foto.
<div class="bottoni">
<a class="bottone" href="{PLAY}">Scarica da Google Play</a>
<a class="bottone secondario" href="{e(self.url())}">Apri la versione web</a>
</div>
</aside>"""

    def figura(self, img, cartella, alt):
        if not img:
            return ""
        crediti = f'Foto: {e(img.get("autore", ""))}'
        if img.get("licenza"):
            lic = e(img["licenza"])
            crediti += f', <a href="{e(img["url_licenza"])}">{lic}</a>' if img.get("url_licenza") else f", {lic}"
        if img.get("pagina"):
            fonte = "Wikimedia Commons" if "wikimedia" in img["pagina"] else "fonte"
            crediti += f', via <a href="{e(img["pagina"])}">{fonte}</a>'
        return (
            f'<figure><img src="{e(self.foto(cartella, img["file"]))}" alt="{e(alt)}" width="960" height="720">'
            f"<figcaption>{crediti}</figcaption></figure>"
        )

    def scheda_griglia(self, percorso, titolo, sotto, img, cartella):
        src = f' src="{e(self.foto(cartella, img))}"' if img else ""
        return (
            f'<li><a href="{e(self.url(percorso))}"><img{src} alt="" loading="lazy" width="320" height="240">'
            f"<span>{e(titolo)}<em>{e(sotto)}</em></span></a></li>"
        )

    # Piante -----------------------------------------------------------------
    def piante(self):
        piante = sorted(self.dati["piante"], key=lambda p: nome(p).lower())
        for p in piante:
            self.pianta(p, [q for q in piante if q.get("gruppo") == p.get("gruppo") and q["id"] != p["id"]])

        blocchi = []
        for g, etichetta in GRUPPI.items():
            gruppo = [p for p in piante if p.get("gruppo") == g]
            if not gruppo:
                continue
            celle = "".join(
                self.scheda_griglia(f"piante/{p['id']}/", nome(p), p["nome_scientifico"],
                                    (p.get("immagini") or [{}])[0].get("file"), "immagini")
                for p in gruppo
            )
            blocchi.append(f'<section id="{g}"><h2>{e(etichetta)} ({len(gruppo)})</h2><ul class="griglia">{celle}</ul></section>')
        indice = " · ".join(f'<a href="#{g}">{e(n)}</a>' for g, n in GRUPPI.items())
        corpo = f"""<h1>Schede di cura di piante e fiori</h1>
<p class="sotto">{len(piante)} piante da appartamento, da balcone e da giardino, con luce, annaffiatura, concimazione, rinvaso, propagazione e tossicità per cani e gatti.</p>
<p>{indice}</p>
{''.join(blocchi)}"""
        self.pagina(
            "piante/",
            "Come curare piante e fiori: tutte le schede · PiantalAPP",
            f"Schede gratuite per curare {len(piante)} piante da appartamento, piante grasse, orchidee, "
            "aromatiche e piante da giardino: luce, acqua, concime, rinvaso e propagazione.",
            corpo,
            briciole=[("Piante", "piante/")],
        )

    def pianta(self, p, simili):
        n = nome(p)
        lu, an, co = p.get("luce", {}), p.get("annaffiatura", {}), p.get("concimazione", {})
        am, te, to = p.get("ambiente", {}), p.get("temperatura", {}), p.get("tossicita", {})
        altri = [*(p.get("nomi_comuni", {}).get("it") or [])[1:], *p.get("sinonimi", [])]
        sotto = " · ".join(
            x for x in [
                f"<i>{e(p['nome_scientifico'])}</i>",
                f"Famiglia {e(p['famiglia'])}" if p.get("famiglia") else "",
                f"Detta anche {e(', '.join(altri))}" if altri else "",
            ] if x
        )
        pillole = [
            LUCE.get(lu.get("ideale"), ""),
            f"Estate: acqua {ogni(an.get('primavera_estate'))}" if an.get("primavera_estate") else "",
            f"Minima {te['min_c']} °C" if te.get("min_c") is not None else "",
            DIFFICOLTA.get(p.get("difficolta"), ""),
            f"Animali: {TOSSICITA.get(to.get('animali'), '').lower()}" if to.get("animali") else "",
        ]
        temp_ideale = ""
        if te.get("ideale_min_c") is not None and te.get("ideale_max_c") is not None:
            temp_ideale = f"{te['ideale_min_c']}-{te['ideale_max_c']} °C"

        prop = ""
        if p.get("come_si_propaga"):
            parti = []
            for m in p["come_si_propaga"]:
                passi = "".join(f"<li>{e(x)}</li>" for x in m.get("passi", []))
                info = voci([
                    ("Quando", m.get("quando")),
                    ("Tempi", m.get("tempo")),
                    ("Difficoltà", m.get("difficolta")),
                ])
                nota = f"<p>{e(m['note'])}</p>" if m.get("note") else ""
                titolo = PROPAGAZIONE.get(m["metodo"], m["metodo"])
                parti.append(f"<h3>Per {e(titolo)}</h3>{info}<ol class=\"passi\">{passi}</ol>{nota}")
            prop = "".join(parti)
        elif p.get("propagazione"):
            prop = f"<p>Per {e(', '.join(PROPAGAZIONE.get(x, x) for x in p['propagazione']))}.</p>"

        problemi = "".join(
            f"<h3>{e(x['sintomo'])}</h3>" + voci([("Causa", x.get("causa")), ("Rimedio", x.get("rimedio"))])
            for x in p.get("problemi_comuni", [])
        )
        img = (p.get("immagini") or [None])[0]
        bozza = (
            '<p class="nota">Scheda in bozza, non ancora controllata da un esperto. '
            f'Hai un consiglio o una correzione? <a href="{GITHUB}/blob/main/CONTRIBUTING.md">Contribuisci</a>.</p>'
            if p.get("stato") == "bozza" else ""
        )
        gruppo = p.get("gruppo")
        altre = ""
        if simili:
            celle = "".join(
                self.scheda_griglia(f"piante/{q['id']}/", nome(q), q["nome_scientifico"],
                                    (q.get("immagini") or [{}])[0].get("file"), "immagini")
                for q in simili[:8]
            )
            altre = f'<section><h2>Altre piante: {e(GRUPPI.get(gruppo, ""))}</h2><ul class="griglia">{celle}</ul></section>'

        corpo = f"""<article>
<h1>{e(n)}: come si cura</h1>
<p class="sotto">{sotto}</p>
{self.figura(img, "immagini", f"{n} ({p['nome_scientifico']})")}
<ul class="pillole">{''.join(f'<li>{e(x)}</li>' for x in pillole if x)}</ul>
{f"<p>{e(p['descrizione'])}</p>" if p.get('descrizione') else ''}
{bozza}
{sezione("Dove tenerla", voci([
    ("In casa", "Sì" if am.get("interno") else "No"),
    ("All'aperto", ESTERNO.get(am.get("esterno"), am.get("esterno"))),
    ("Terrarium", TERRARIUM.get(am.get("terrarium"), am.get("terrarium"))),
    ("", am.get("note")),
]))}
{sezione("Luce ed esposizione", voci([
    ("Ideale", LUCE.get(lu.get("ideale"), lu.get("ideale"))),
    ("Tollera", ", ".join(LUCE.get(x, x).lower() for x in lu.get("tollera", []))),
    ("Sole diretto", SOLE.get(lu.get("sole_diretto"), lu.get("sole_diretto"))),
    ("Finestre", ", ".join(lu.get("esposizione", []))),
    ("", lu.get("note")),
]))}
{sezione("Annaffiatura", voci([
    ("Quando", an.get("quando")),
    ("Primavera ed estate", f"Indicativamente {ogni(an.get('primavera_estate'))}" if an.get("primavera_estate") else ""),
    ("Autunno e inverno", f"Indicativamente {ogni(an.get('autunno_inverno'))}" if an.get("autunno_inverno") else ""),
    ("Come", an.get("metodo")),
    ("Acqua", an.get("acqua")),
    ("Troppa acqua", an.get("segnali_troppa")),
    ("Poca acqua", an.get("segnali_poca")),
    ("Umidità dell'aria", UMIDITA.get(p.get("umidita"), p.get("umidita"))),
]))}
{sezione("Concimazione", voci([
    ("Periodo", mesi_lunghi(co.get("mesi")) or ("mai" if "mesi" in co else "")),
    ("Frequenza", ogni(co.get("frequenza_giorni"))),
    ("Tipo", co.get("tipo")),
    ("", co.get("note")),
]))}
{sezione("Temperatura", voci([
    ("Ideale", temp_ideale),
    ("Minima", f"{te['min_c']} °C" if te.get("min_c") is not None else ""),
    ("", te.get("note")),
]))}
{sezione("Terreno e rinvaso", voci([("Terreno", p.get("terreno")), ("Rinvaso", p.get("rinvaso"))]))}
{sezione("Come si propaga", prop)}
{sezione("Tossicità", voci([
    ("Per cani e gatti", TOSSICITA.get(to.get("animali"), to.get("animali"))),
    ("Per le persone", TOSSICITA.get(to.get("persone"), to.get("persone"))),
    ("", to.get("note")),
]))}
{sezione("Problemi comuni", problemi)}
{sezione("Fonti e autori", voci([
    *[("", f) for f in p.get("fonti", [])],
    ("Autori", ", ".join(p.get("autori", []))),
    ("Aggiornata", p.get("aggiornato")),
    ("Licenza", "CC BY-SA 4.0"),
]))}
</article>
{altre}"""
        descr = p.get("descrizione") or ""
        extra = []
        if lu.get("ideale"):
            extra.append(LUCE[lu["ideale"]].lower() if lu["ideale"] in LUCE else lu["ideale"])
        if an.get("primavera_estate"):
            extra.append(f"acqua {ogni(an['primavera_estate'])} in estate")
        descrizione = taglia(f"Come curare {n} ({p['nome_scientifico']}): {', '.join(extra)}. {descr}")
        ld = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": f"{n}: come si cura",
            "about": {"@type": "Thing", "name": n, "alternateName": p["nome_scientifico"]},
            "inLanguage": "it",
            "dateModified": p.get("aggiornato"),
            "author": {"@type": "Organization", "name": "PiantalAPP", "url": DOMINIO + "/"},
            "publisher": {"@type": "Organization", "name": "PiantalAPP", "logo": {"@type": "ImageObject", "url": self.assoluto("icons/Icon-512.png")}},
            "license": "https://creativecommons.org/licenses/by-sa/4.0/",
            "mainEntityOfPage": self.assoluto(f"piante/{p['id']}/"),
        }
        if img:
            ld["image"] = self.assoluto(f"assets/assets/immagini/{img['file']}")
        self.pagina(
            f"piante/{p['id']}/",
            f"{n} ({p['nome_scientifico']}): cura, luce e annaffiatura · PiantalAPP",
            descrizione,
            corpo,
            immagine=f"assets/assets/immagini/{img['file']}" if img else None,
            briciole=[("Piante", "piante/"), (n, f"piante/{p['id']}/")],
            dati_strutturati=[ld],
            data=p.get("aggiornato"),
        )

    # Funghi -----------------------------------------------------------------
    def funghi(self):
        funghi = sorted(self.dati.get("funghi", []), key=lambda f: nome(f).lower())
        avviso = f'<p class="nota"><strong>Attenzione: rischio di avvelenamento.</strong> {e(AVVISO_FUNGHI)}</p>'
        for f in funghi:
            n = nome(f)
            c = f.get("caratteristiche", {})
            img = (f.get("immagini") or [None])[0]
            altri = [*(f.get("nomi_comuni", {}).get("it") or [])[1:], *f.get("sinonimi", [])]
            sotto = " · ".join(x for x in [
                f"<i>{e(f['nome_scientifico'])}</i>",
                f"Famiglia {e(f['famiglia'])}" if f.get("famiglia") else "",
                f"Detto anche {e(', '.join(altri))}" if altri else "",
            ] if x)
            sosia = "".join(
                f"<h3>{e(s['nome'])} <i>({e(s.get('nome_scientifico', ''))})</i></h3>"
                + voci([("Commestibilità", COMMESTIBILITA.get(s.get("commestibilita"), s.get("commestibilita"))),
                        ("Differenze", s.get("differenze"))])
                for s in f.get("sosia", [])
            )
            comm = COMMESTIBILITA.get(f.get("commestibilita"), f.get("commestibilita"))
            corpo = f"""<article>
<h1>{e(n)} ({e(f['nome_scientifico'])})</h1>
<p class="sotto">{sotto}</p>
{avviso}
{self.figura(img, "immagini", f"{n} ({f['nome_scientifico']})")}
{f"<p>{e(f['descrizione'])}</p>" if f.get('descrizione') else ''}
{sezione("Commestibilità", voci([("", comm), ("", f.get("note_commestibilita"))]))}
{sezione("Dove e quando", voci([("Habitat", f.get("habitat")), ("Stagione", mesi_lunghi(f.get("stagione")))]))}
{sezione("Come è fatto", voci([
    ("Cappello", c.get("cappello")),
    ("Sotto il cappello", c.get("sotto_il_cappello")),
    ("Gambo", c.get("gambo")),
    ("Carne", c.get("carne")),
    ("Sporata", c.get("sporata")),
]))}
{sezione("Con cosa si può confondere", sosia)}
{sezione("Curiosità", voci([("", f.get("curiosita"))]))}
{sezione("Fonti e autori", voci([
    *[("", x) for x in f.get("fonti", [])],
    ("Autori", ", ".join(f.get("autori", []))),
    ("Aggiornata", f.get("aggiornato")),
    ("Licenza", "CC BY-SA 4.0"),
]))}
</article>"""
            self.pagina(
                f"funghi/{f['id']}/",
                f"{n} ({f['nome_scientifico']}): habitat, stagione e sosia · PiantalAPP",
                taglia(f"{n} ({f['nome_scientifico']}): {f.get('descrizione', '')} Dove cresce, quando, come è fatto e con cosa si confonde."),
                corpo,
                immagine=f"assets/assets/immagini/{img['file']}" if img else None,
                briciole=[("Funghi", "funghi/"), (n, f"funghi/{f['id']}/")],
                data=f.get("aggiornato"),
            )
        celle = "".join(
            self.scheda_griglia(f"funghi/{f['id']}/", nome(f), f["nome_scientifico"],
                                (f.get("immagini") or [{}])[0].get("file"), "immagini")
            for f in funghi
        )
        self.pagina(
            "funghi/",
            "Funghi d'Italia: schede di porcino, ovolo, chiodino e altri · PiantalAPP",
            "Schede divulgative sui funghi italiani più conosciuti: habitat, stagione, aspetto, "
            "commestibilità e i sosia pericolosi con cui si possono confondere.",
            f"<h1>Funghi</h1><p class=\"sotto\">{len(funghi)} specie, con habitat, stagione e sosia pericolosi.</p>{avviso}<ul class=\"griglia\">{celle}</ul>",
            briciole=[("Funghi", "funghi/")],
        )

    # Le piante di Lorenzo ---------------------------------------------------
    def lorenzo(self):
        schede = self.dati.get("lorenzo", [])
        botaniche = {p["id"] for p in self.dati["piante"]}
        parti = []
        for l in schede:
            foto = "".join(
                f'<img src="{e(self.foto("lorenzo", i["file"]))}" alt="{e(l["nome"])}, foto {k + 1}" loading="lazy">'
                for k, i in enumerate(l.get("immagini", []))
            )
            risalto = f"<blockquote>{e(l['in_risalto'])}</blockquote>" if l.get("in_risalto") else ""
            link = (
                f'<p><a href="{e(self.url("piante/" + l["scheda"] + "/"))}">Come si cura: la scheda completa</a></p>'
                if l.get("scheda") in botaniche else ""
            )
            parti.append(f"""<section class="lorenzo" id="{e(l['id'])}">
<h2>{e(l['nome'])}</h2>
<p class="sotto"><i>{e(l.get('nome_scientifico', ''))}</i>{' · ' + e(l['etichetta']) if l.get('etichetta') else ''}</p>
<div class="foto">{foto}</div>
<p>{e(l.get('racconto', ''))}</p>
{risalto}
{link}
</section>""")
        corpo = f"""<h1>Le piante di Lorenzo</h1>
<p class="sotto">Le piante di casa di Lorenzo Callegari, l'autore di PiantalAPP, con le loro storie.
Foto di Lorenzo Callegari, licenza <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.it">CC BY-SA 4.0</a>.</p>
{''.join(parti)}"""
        self.pagina(
            "le-piante-di-lorenzo/",
            "Le piante di Lorenzo: storie e foto · PiantalAPP",
            "Le piante di casa dell'autore di PiantalAPP, con le loro storie e le foto: "
            "vriesea, anthurium, pothos, agave, aloe, falangio e altre.",
            corpo,
            briciole=[("Le piante di Lorenzo", "le-piante-di-lorenzo/")],
        )

    # Pagina principale, sitemap, robots --------------------------------------
    def principale(self):
        """Mette nella pagina dell'app l'elenco delle schede, letto dai motori di ricerca."""
        indice = self.uscita / "index.html"
        testo = indice.read_text(encoding="utf-8")
        piante = sorted(self.dati["piante"], key=lambda p: nome(p).lower())
        funghi = sorted(self.dati.get("funghi", []), key=lambda f: nome(f).lower())
        elenco = "\n".join(
            f'      <li><a href="{e(self.url("piante/" + p["id"] + "/"))}">{e(nome(p))} ({e(p["nome_scientifico"])})</a></li>'
            for p in piante
        )
        elenco_funghi = "\n".join(
            f'      <li><a href="{e(self.url("funghi/" + f["id"] + "/"))}">{e(nome(f))} ({e(f["nome_scientifico"])})</a></li>'
            for f in funghi
        )
        blocco = f"""<noscript>
    <main style="max-width:760px;margin:0 auto;padding:16px;font-family:system-ui,sans-serif">
    <h1>PiantalAPP: come curare piante e fiori</h1>
    <p>App gratuita, senza pubblicità e open source con le schede di cura di {len(piante)} piante
    (luce, annaffiatura, concime, rinvaso, propagazione, tossicità per cani e gatti),
    il riconoscimento delle piante da una foto e le schede dei funghi.
    <a href="{PLAY}">Scaricala da Google Play</a>.</p>
    <h2><a href="{e(self.url('piante/'))}">Tutte le piante</a></h2>
    <ul>
{elenco}
    </ul>
    <h2><a href="{e(self.url('funghi/'))}">Funghi</a></h2>
    <ul>
{elenco_funghi}
    </ul>
    <p><a href="{e(self.url('le-piante-di-lorenzo/'))}">Le piante di Lorenzo</a> ·
    <a href="{e(self.url('privacy.html'))}">Privacy</a></p>
    </main>
  </noscript>"""
        segnaposto = "<!-- elenco-schede -->"
        if segnaposto not in testo:
            raise SystemExit(f"Manca {segnaposto} in index.html")
        testo = testo.replace(segnaposto, blocco)
        if self.anteprima:
            testo = re.sub(r'\s*<link rel="canonical"[^>]*>', "", testo)
            testo = testo.replace("<head>", '<head>\n  <meta name="robots" content="noindex">', 1)
        indice.write_text(testo, encoding="utf-8")

    def mappa(self):
        oggi = date.today().isoformat()
        righe = [("", oggi), ("privacy.html", None)] + self.pagine
        voci_xml = "\n".join(
            f"  <url><loc>{e(self.assoluto(p))}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>"
            for p, d in righe
        )
        (self.uscita / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{voci_xml}\n</urlset>\n",
            encoding="utf-8",
        )
        (self.uscita / "robots.txt").write_text(
            "User-agent: *\nDisallow: /anteprime/\n\n" f"Sitemap: {DOMINIO}/sitemap.xml\n",
            encoding="utf-8",
        )

    def costruisci(self):
        self.piante()
        self.funghi()
        self.lorenzo()
        self.principale()
        if not self.anteprima:
            self.mappa()
        print(f"Create {len(self.pagine)} pagine in {self.uscita}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("uscita", type=Path, help="cartella di flutter build web (app/build/web)")
    ap.add_argument("--base", default="/", help="percorso del sito, come --base-href di Flutter")
    ap.add_argument("--anteprima", action="store_true", help="pagine con noindex, senza sitemap né robots.txt")
    a = ap.parse_args()
    if not a.base.startswith("/") or not a.base.endswith("/"):
        raise SystemExit("--base deve iniziare e finire con /")
    Sito(a.uscita, a.base, a.anteprima).costruisci()


if __name__ == "__main__":
    main()
