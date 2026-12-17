# Ako upraviť text a vzhľad stránky

Stránka sa generuje z týchto súborov (všetko sú obyčajné súbory, ktoré môžete otvoriť v editore):

| Čo chcete zmeniť | Súbor |
|---|---|
| **Texty, poradie a štruktúra kapitol** (nadpisy, odseky, rámčeky „Čo tu uvidíte“, tabuľky s popismi) | `src/templates/obsah.html` |
| **Vzhľad** (farby, písmo, rozostupy, karty) | `src/templates/vzhlad.css` |
| Menu hore (názvy kapitol) | `SECTIONS` v `src/build_site.py` |
| Interaktívne nástroje a grafy (JavaScript) | `STORY_JS`, `HANDLERS_JS` v `src/build_site.py` |
| Čísla a tabuľky generované z dát | `story_page()` v `src/build_site.py` |

## Pravidlá
- V `obsah.html` je obyčajné HTML. Každá kapitola je jeden blok `<section id="..."> ... </section>`; kapitolu premiestnite alebo zmažte celý blok (a upravte `SECTIONS` v `build_site.py`, aby sedelo menu).
- Texty typu `__K1__`, `__ROWS__`, `__MROWS__` sú **zástupné značky**: pri generovaní sa nahradia číslom alebo tabuľkou z dát. Nemeňte ich názov; môžete ich presunúť inam alebo zmazať.
- Text okolo nich upravujte voľne. Čísla, ktoré sú napísané priamo (napr. „30 %“), si pri zmene pravidiel opravte ručne.

## Prebudovanie stránky
```bash
cd src
python3 build_site.py
```
Potrebné sú knižnice numpy a pandas (`pip install numpy pandas openpyxl`). Výsledok je `site/index.html`; otvorte ho v prehliadači (pre grafy treba internet kvôli Chart.js).
