# Farsi trovare su Google

La versione web dell'app è disegnata da Flutter, che i motori di ricerca non
riescono a leggere. Per questo, a ogni pubblicazione del sito, il workflow
*App web* lancia `scripts/sito.py`, che aggiunge pagine HTML semplici:

| Indirizzo | Contenuto |
|---|---|
| `/piante/` | tutte le piante, divise per categoria |
| `/piante/<id>/` | la scheda di cura di ogni pianta, con foto e crediti |
| `/funghi/` e `/funghi/<id>/` | le schede dei funghi, con l'avviso sui sosia |
| `/le-piante-di-lorenzo/` | le piante di Lorenzo con le loro storie |
| `/sitemap.xml` | l'elenco di tutte le pagine per Google |
| `/robots.txt` | indica la sitemap ed esclude le anteprime |

La pagina principale ha titolo, descrizione, anteprima per i social
(`condivisione.png`) e i dati strutturati di schema.org che dicono a Google che
PiantalAPP è un'app gratuita su Google Play.

Le pagine si rigenerano da sole: una scheda nuova unita su `main` compare sul
sito e nella sitemap senza fare nulla. Nelle anteprime delle PR le pagine ci
sono ma con `noindex`, così Google non le indicizza.

Per provarle in locale, dopo `flutter build web`:

    python3 scripts/sito.py app/build/web

## Google Search Console (una volta sola)

1. Aprire https://search.google.com/search-console e scegliere
   *Aggiungi proprietà* › *Dominio*, scrivendo `piantalapp.it`.
2. Google mostra un record TXT: aggiungerlo nel pannello DNS del registrar
   (vedi `docs/DOMINIO.md`) e premere *Verifica*.
3. Nel menu *Sitemap* scrivere `sitemap.xml` e premere *Invia*.
