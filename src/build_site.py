"""Vygeneruje statický web (site/*.html) po slovensky. Dáta a kód sú vložené priamo do stránok,
takže fungujú aj po otvorení zo súboru."""
import json, os, html

ROOT = os.path.join(os.path.dirname(__file__), "..")
SITE = os.path.join(ROOT, "site")
res = json.load(open(os.path.join(SITE, "data/results.json")))
nn = json.load(open(os.path.join(SITE, "model/nn_weights.json")))
read = lambda p: open(os.path.join(ROOT, p), encoding="utf-8").read()
code = lambda p: html.escape(read(p))
NB = " "


def pct(x):
    return "n/a" if x is None else "%.0f%s%%" % (x * 100, NB)


def dec(x, nd=1):
    return (("%." + str(nd) + "f") % x).replace(".", ",")


CSS = """
:root{--bg:#faf8f4;--fg:#1c2331;--mut:#5b6474;--card:#fff;--line:#e4e0d6;--acc:#0b6e8a;--buy:#c2561a;--rent:#0b6e8a;--warn:#fff4d6;--warnb:#e0b84c;--ok:#e6f3ee;--okb:#7fb8a2}
@media (prefers-color-scheme:dark){:root{--bg:#12161d;--fg:#e8ebf1;--mut:#9aa4b5;--card:#1a202a;--line:#2b3340;--acc:#5ec0dc;--buy:#f08a52;--rent:#5ec0dc;--warn:#33290f;--warnb:#8a6d1c;--ok:#16302a;--okb:#3d7a66}}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
a{color:var(--acc)}
header.nav{position:sticky;top:0;background:var(--card);border-bottom:1px solid var(--line);z-index:20}
header.nav div{max-width:1080px;margin:auto;padding:10px 20px;display:flex;gap:8px 22px;flex-wrap:wrap;align-items:center}
header.nav b{margin-right:auto;font-size:.95rem}header.nav a{text-decoration:none;color:var(--fg);padding:4px 2px;border-bottom:3px solid transparent}
header.nav a.on{border-color:var(--acc);font-weight:700}
nav.toc{position:sticky;top:53px;background:var(--bg);z-index:10;border-bottom:1px solid var(--line)}
nav.toc div{max-width:1080px;margin:auto;padding:8px 20px;display:flex;gap:8px;flex-wrap:wrap;align-items:center;font-size:.88rem}
nav.toc span{color:var(--mut);margin-right:4px}nav.toc a{text-decoration:none;background:var(--card);border:1px solid var(--line);border-radius:999px;padding:2px 12px;color:var(--fg)}
nav.toc a:hover{border-color:var(--acc)}
main{max-width:1080px;margin:auto;padding:22px 20px 90px}
section{scroll-margin-top:112px}h1{font-size:2.2rem;line-height:1.15;margin:.1em 0 .3em}h2{margin:2.2em 0 .5em;font-size:1.6rem}h2 small{display:block;font-size:.9rem;font-weight:400;color:var(--mut)}h3{margin:1.6em 0 .4em}
.hero{position:relative;border-radius:16px;overflow:hidden;color:#fff;padding:54px 30px 34px;margin-bottom:22px;background:#173a5e center/cover}
.hero:before{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,25,45,.25),rgba(10,25,45,.78))}.hero>*{position:relative}
.hero p{max-width:660px;font-size:1.1rem;margin:.4em 0 0}.hero .tag{display:inline-block;background:rgba(255,255,255,.2);border-radius:999px;padding:2px 12px;font-size:.85rem}
.split{display:grid;grid-template-columns:1fr 1fr;gap:0;min-height:300px;padding:0;align-items:end}
.split .half{background:center/cover;min-height:300px;position:relative;z-index:0}.split:before{display:none}.split .txt{position:absolute;left:0;right:0;bottom:0;padding:30px;background:linear-gradient(180deg,transparent,rgba(10,25,45,.85));z-index:1}
.strip{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:16px 0}@media(max-width:700px){.strip{grid-template-columns:1fr}.split{grid-template-columns:1fr}}
figure{margin:0;border-radius:12px;overflow:hidden;background:var(--card);border:1px solid var(--line)}figure img{display:block;width:100%;height:260px;object-fit:cover}figcaption{padding:8px 12px;font-size:.85rem;color:var(--mut)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;display:block;color:inherit;text-decoration:none}.card .n{font-size:2.2rem;font-weight:800;line-height:1.1}.card small{color:var(--mut)}
a.card:hover{border-color:var(--acc);transform:translateY(-2px)}a.card{transition:.15s}
.photo-card{padding:0;overflow:hidden}.photo-card img{width:100%;height:190px;object-fit:cover;display:block}.photo-card div{padding:14px 18px 18px}
.chart{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px;margin:12px 0}.chart canvas{max-height:360px}
.note{background:var(--warn);border:1px solid var(--warnb);border-radius:12px;padding:12px 16px;margin:16px 0}
.sum{background:var(--ok);border:1px solid var(--okb);border-radius:14px;padding:16px 20px;margin:18px 0}.sum b.h{display:block;font-size:1.05rem;margin-bottom:4px}
.read{color:var(--mut);font-size:.9rem;margin:-4px 0 10px}.read:before{content:"Ako to čítať: ";font-weight:700}
table{border-collapse:collapse;width:100%;font-size:.93rem;background:var(--card)}th,td{border:1px solid var(--line);padding:7px 10px;text-align:left;vertical-align:top}th{background:rgba(127,127,127,.09)}
.tw{overflow-x:auto}
details{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 16px;margin:12px 0}summary{cursor:pointer;font-weight:600}
pre{overflow:auto;font-size:.8rem;line-height:1.45;background:rgba(127,127,127,.09);padding:12px;border-radius:8px;max-height:540px}
label{display:block;font-size:.88rem;font-weight:600;margin-top:12px}label small{display:block;font-weight:400;color:var(--mut)}
input,select{width:100%;padding:9px;border:1px solid var(--line);border-radius:9px;background:var(--card);color:var(--fg);font-size:1rem}
fieldset{border:1px solid var(--line);border-radius:14px;padding:6px 18px 16px;margin:0 0 16px;background:var(--card)}legend{font-weight:800;padding:0 8px}
button.go{background:var(--acc);color:#fff;border:0;border-radius:12px;padding:14px 26px;font-size:1.05rem;cursor:pointer;width:100%;font-weight:700}
.verdict{font-size:1.5rem;font-weight:800;line-height:1.25}.bar{height:16px;background:var(--rent);border-radius:8px;overflow:hidden;margin:8px 0 2px}.bar i{display:block;height:100%;background:var(--buy)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:18px}@media(max-width:800px){.two{grid-template-columns:1fr}}
.adv{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:20px;align-items:start}@media(max-width:900px){.adv{grid-template-columns:1fr}}.adv .res{position:sticky;top:120px}
.cap{color:var(--mut);font-size:.86rem}ol.steps{padding-left:1.2em}ol.steps li{margin:.5em 0}
@media print{header.nav,nav.toc,footer,.btn,#wfh,.hero:before{display:none!important}.hero{background:none!important;color:var(--fg)!important;min-height:0!important;padding:0!important}.hero p,.hero h1{color:var(--fg)!important}main{max-width:none!important;padding:0 6mm!important}
h2,h3{break-after:avoid}tr,.chart,.card,.note,.sum{break-inside:avoid}details>summary{font-weight:700}a{color:inherit;text-decoration:none}body{font-size:11pt}.tw{overflow:visible!important}#wfstrip>div{white-space:normal!important}}
footer{margin-top:60px;padding-top:16px;border-top:1px solid var(--line);color:var(--mut);font-size:.86rem}
"""

NAV = [("index", "Úvod"), ("data", "Dáta"), ("sprava", "Správa a overenie"), ("advisor", "Poradca"), ("malaga", "Málaga (mesačný model)")]


def bg(img):
    return 'style="background-image:url(img/%s)"' % img


def fig(img, cap):
    return '<figure><img src="img/%s" alt="%s" loading="lazy"><figcaption>%s</figcaption></figure>' % (img, cap, cap)


def code_block(title, path):
    return "<details><summary>%s</summary><pre>%s</pre></details>" % (title, code(path))


GLOSAR = """<details><summary>Slovníček pojmov (kliknite pre rozbalenie)</summary><table>
<tr><th>Pojem</th><th>Význam</th></tr>
<tr><td><b>Horizont</b></td><td>Koľko rokov bývanie plánujete – po tomto čase byt predáte a porovnáme majetok oboch domácností.</td></tr>
<tr><td><b>Bod zvratu</b> (break-even)</td><td>Najkratší horizont, od ktorého je kúpa trvalo lepšia než prenájom.</td></tr>
<tr><td><b>LTV</b></td><td>Pomer úveru k cene nehnuteľnosti. LTV 80 % = 20 % ceny platíte z vlastných.</td></tr>
<tr><td><b>Hrubý výnos z prenájmu</b></td><td>Ročný nájom ÷ cena bytu. Pri 5 % a byte za 200 000 € je ročný nájom 10 000 €.</td></tr>
<tr><td><b>Fixná / variabilná hypotéka</b></td><td>Fixná má sadzbu pevnú; variabilná sleduje Euribor (trhovú sadzbu) a mení sa.</td></tr>
<tr><td><b>Euribor</b></td><td>Medzibanková sadzba v eurách – základ pre ceny variabilných hypoték.</td></tr>
<tr><td><b>MSCI World</b></td><td>Akciový index veľkých firiem z rozvinutých krajín; modelujeme ním „investovanie rozdielu“ (napr. cez ETF).</td></tr>
<tr><td><b>Reálne hodnoty</b></td><td>Prepočítané na peniaze východiskového roku (očistené o infláciu).</td></tr>
<tr><td><b>Výhoda kúpy</b></td><td>Majetok kupujúceho mínus majetok nájomníka na konci horizontu. Kladné číslo = kúpa vyhráva. Uvádza sa ako podiel kúpnej ceny.</td></tr></table></details>"""

ASSUMP = """<div class="tw"><table><tr><th>Predpoklad</th><th>Hodnota (Španielsko / Málaga)</th><th>Zdroj / základ</th></tr>
<tr><td>LTV</td><td>80 %</td><td>Bežná prax bánk</td></tr>
<tr><td>Dane a poplatky pri kúpe</td><td>10 %</td><td>Daň z prevodu ITP 7 % + notár, register (Junta de Andalucía)</td></tr>
<tr><td>Náklady pri predaji</td><td>4 %</td><td>Provízia makléra, obecná plusvalía</td></tr>
<tr><td>Údržba + daň z nehnuteľnosti</td><td>1,2 % hodnoty ročne</td><td>IBI, poplatky spoločenstva, opravy</td></tr>
<tr><td>Splatnosť úveru</td><td>30 rokov</td><td>Zadanie projektu</td></tr>
<tr><td>Hrubý výnos z prenájmu v 1. roku</td><td>5,0 % (mesačný model); v dlhej histórii skutočný výnos z JST</td><td>Ponukové nájmy z portálov (idealista) – <b>nie oficiálne dáta</b>; preto robíme test citlivosti</td></tr>
<tr><td>Rast nájmu</td><td>Skutočný index HICP „skutočné nájomné za bývanie“</td><td>ECB / Eurostat</td></tr>
<tr><td>Sadzba hypotéky</td><td>Sadzba nových hypoték v čase kúpy (ECB MIR), fixná alebo Euribor 12M + marža; v dlhej histórii dlhodobá sadzba + 1,5 p. b.</td><td>ECB MIR, Euribor, JST</td></tr>
<tr><td>Investovanie</td><td>MSCI World v EUR + 2 % odhadované čisté dividendy (mesačný model); španielske akcie (JST) v dlhej histórii</td><td>Cenový index MSCI, <b>dividendy sú náš odhad</b></td></tr>
<tr><td>Daň zo ziskov z investícií</td><td>21 % pri speňažení (plochá aproximácia 19–30 %)</td><td>AEAT</td></tr>
<tr><td>Pravidlo férovosti</td><td colspan="2">Obe domácnosti míňajú na bývanie rovnako. Kto má bývanie lacnejšie, rozdiel investuje. Nájomník navyše hneď na začiatku investuje vlastné zdroje a poplatky, ktoré by išli do kúpy.</td></tr></table></div>"""

ZDROJE = """<ul>
<li><b>ECB Data Portal</b> (SDMX API): Euribor 12M, sadzby hypoték (od 2003), inflácia HICP a „skutočné nájomné“, kurz EUR/USD – <a href="https://data.ecb.europa.eu">data.ecb.europa.eu</a></li>
<li><b>MIVAU (Ministerio de Vivienda y Agenda Urbana)</b> – <i>valor tasado</i> priemerná hodnota tasovaného bytu v obci Málaga, štvrťročne od 2005-Q1 do 2026-Q2 – <a href="https://apps.fomento.gob.es/BoletinOnline2/sedal/35103500.XLS">tabuľka v Exceli</a></li>
<li><b>BIS</b> – ceny rezidenčných nehnuteľností (nominálny index; Španielsko od 1971) – <a href="https://data.bis.org/topics/RPP">data.bis.org</a></li>
<li><b>MSCI World</b> – cenový index v USD, denné údaje od 1972 (Yahoo Finance), prepočet na EUR podľa ECB; dividendy 2 % ročne sú <i>odhad</i></li>
<li><b>Jordà–Schularick–Taylor Macrohistory Database</b>, vydanie R6 (1870–2020) – <a href="https://www.macrohistory.net/database/">macrohistory.net</a>. Jordà, Knoll, Kuvshinov, Schularick, Taylor (2019): „The Rate of Return on Everything, 1870–2015“, <i>Quarterly Journal of Economics</i></li>
<li><b>Dane a náklady</b>: Junta de Andalucía (ITP), AEAT; hodnoty sú zjednodušené predpoklady (pozri tabuľku predpokladov na stránke Dáta a Správa), nie dáta.</li>
<li>Úplný zoznam sérií so začiatkami a slabinami: <a href="https://github.com/adibuj2804/rent-vs-buy/blob/main/data/SOURCES.md">data/SOURCES.md</a></li></ul>"""


# ------------------------------------------------------------------ pomocné bloky
def key_cards(city):
    d = res[city]["fixed"]
    ws = d["winshare"]
    return """<div class="grid">
<div class="card"><div class="n">%s</div><small>testovaných mesiacov nákupu, v ktorých kúpa po <b>5 rokoch</b> predbehla prenájom (%s mesiacov)</small></div>
<div class="card"><div class="n">%s</div><small>… po <b>10 rokoch</b> (%s mesiacov)</small></div>
<div class="card"><div class="n">%s</div><small>mesiacov, v ktorých kúpa <b>nikdy</b> nebola trvalo vpredu</small></div></div>
<p class="cap">Fixná hypotéka. Pri dlhých horizontoch ostáva málo mesiacov nákupu a tie sa silno prekrývajú – nejde o nezávislé pozorovania.</p>""" % (
        pct(ws.get("5")), d["n_starts"].get("5"), pct(ws.get("10")), d["n_starts"].get("10"), pct(d["never_wins_share"]))


def sens_table(city):
    s = res[city]["sensitivity"]
    r1 = "".join("<tr><td>%s %%</td><td>%s</td></tr>" % (dec(y * 100), pct(w)) for y, w in s["yield"])
    r2 = "".join("<tr><td>%s %%</td><td>%s</td></tr>" % (dec(c * 100), pct(w)) for c, w in s["buy_cost"])
    return """<div class="two"><div><h3>Čo ak je nájom vyšší či nižší?</h3><table><tr><th>Ročný nájom ÷ cena</th><th>Kúpa vyhráva (10 r., fixná)</th></tr>%s</table></div>
<div><h3>Čo ak sú náklady pri kúpe iné?</h3><table><tr><th>Dane a poplatky, %% ceny</th><th>Kúpa vyhráva (10 r., fixná)</th></tr>%s</table></div></div>
<p class="cap">Ostatné predpoklady sú rovnaké. Výška nájmu je najneistejší vstup (oficiálne dáta sú slabé), preto je prvý na stres-test.</p>""" % (r1, r2)


# ------------------------------------------------------------------ poradca
CALC_JS = r"""// ---- dáta a pravidlá (rovnaké ako src/model.py: SPAIN) ----
const A = {}; ANNUAL.forEach(r => A[r[0]] = {cpi: r[1], lt: r[2], g: r[3], ry: r[4], eq: r[5]});
const YMAX = Math.max(...ANNUAL.map(r => r[0]));
const SPN = {ltv: 0.8, buy: 0.10, sell: 0.04, upk: 0.012, term: 30, tax: 0.21};
const full = y => A[y] && [A[y].g, A[y].ry, A[y].eq, A[y].lt].every(v => v !== null);
const annuity = (r, n) => Math.abs(r) < 1e-12 ? 1 / n : r / (1 - Math.pow(1 + r, -n));
const geo = xs => Math.exp(xs.reduce((s, x) => s + Math.log(1 + x), 0) / xs.length) - 1;

// ---- jedna simulácia: obe stratégie po každom roku (zhodné so simulate() v model.py) ----
function sim(g, rg, eq, rate, ry0, H) {
  const p = SPN; let price = 1, rent = ry0, bal = p.ltv, left = p.term;
  let renter = (1 - p.ltv) + p.buy, rc = renter, bp = 0, bc = 0; const out = [];
  for (let t = 0; t < H; t++) {
    const pay = bal > 1e-12 ? annuity(rate[t], left) * bal : 0;
    bal = Math.max(bal - (pay - bal * rate[t]), 0); left = Math.max(left - 1, 1);
    const diff = pay + p.upk * price - rent;               // kto má bývanie drahšie, druhý rozdiel investuje
    renter *= 1 + eq[t]; bp *= 1 + eq[t];
    if (diff > 0) { renter += diff; rc += diff; } else { bp -= diff; bc -= diff; }
    price *= 1 + g[t]; rent *= 1 + rg[t];
    const rn = renter - p.tax * Math.max(renter - rc, 0), bn = bp - p.tax * Math.max(bp - bc, 0);
    out.push({buyer: price * (1 - p.sell) - bal + bn, renter: rn});
  }
  return out;
}

// ---- skutočný priebeh: dáta roku y+1 … y+H ----
function actual(y, H) {
  const g = [], eq = [], P = [1];
  for (let k = 1; k <= H; k++) { g.push(A[y + k].g); eq.push(A[y + k].eq); P.push(P[k - 1] * (1 + g[k - 1])); }
  const rp = P.map((p, k) => A[y + k].ry * p);               // nájom_k = výnos_k × cena_k
  const rg = g.map((_, k) => rp[k + 1] / rp[k] - 1);
  const rate = Array(H).fill(Math.max(A[y].lt / 100 + 0.015, 0.01));
  const out = sim(g, rg, eq, rate, A[y].ry, H);
  return out.map((o, k) => ({...o, defl: A[y + k + 1].cpi / A[y].cpi}));
}

// ---- odhady z dát <= y (model „odhad z histórie“; shrink > 0 = návrat k dlhodobému priemeru) ----
function knownInputs(y, shrink) {
  const ys = ANNUAL.map(r => r[0]).filter(v => v <= y);
  const est = list => {
    const g = [], r = [], e = [];
    for (let i = 1; i < list.length; i++) {
      const a = A[list[i - 1]], b = A[list[i]];
      g.push(b.g); r.push(b.ry / a.ry * (1 + b.g) - 1); e.push(b.eq);
    }
    return [geo(g), Math.max(geo(r), 0), geo(e)];
  };
  let [g, rg, eq] = est(ys.slice(-21));                    // posledných 20 rokov
  if (shrink) {
    const [g2, r2, e2] = est(ys.filter(v => A[v].g !== null && A[v].ry !== null && A[v].eq !== null));   // sadzba sa tu nevyžaduje
    g = (1 - shrink) * g + shrink * g2; rg = (1 - shrink) * rg + shrink * r2; eq = (1 - shrink) * eq + shrink * e2;
  }
  return {house_growth: g, rent_growth: rg, equity_return: eq, gross_yield: A[y].ry, mortgage_rate: Math.max(A[y].lt / 100 + 0.015, 0.01)};
}
function estimateAdv(inp, H) {
  const c = v => Array(H).fill(v);
  const o = sim(c(inp.house_growth), c(inp.rent_growth), c(inp.equity_return), c(inp.mortgage_rate), inp.gross_yield, H);
  return o[H - 1].buyer - o[H - 1].renter;
}
function netProb(inp, H) {                                 // neurónová sieť; vstupy orezané na tréningové rozsahy
  const R_ = W.ranges, cl = (k, v) => Math.min(Math.max(v, R_[k][0]), R_[k][1]);
  const x = [H, SPN.ltv, cl('gross_yield', inp.gross_yield), SPN.buy, cl('house_growth', inp.house_growth),
             cl('rent_growth', inp.rent_growth), cl('equity_return', inp.equity_return), cl('mortgage_rate', inp.mortgage_rate)];
  return predict(W, x).pBuyWins;
}
const eur = v => Math.round(v).toLocaleString('sk-SK') + ' €';
const pc = v => (v * 100).toFixed(0) + ' %';

// ---- A: majetok pre zvolený rok ----
document.getElementById('cgo').onclick = () => {
  const y = Math.round(+document.getElementById('cy').value), price = +document.getElementById('cp').value;
  let H = Math.round(+document.getElementById('ch').value);
  if (!(y >= 1950 && y + 1 <= YMAX) || !full(y)) { document.getElementById('cout').innerHTML = '<div class="note">Počiatočný rok musí byť medzi 1950 a ' + (YMAX - 1) + '.</div>'; return; }
  const warn = H > YMAX - y ? '<div class="note">Horizont bol skrátený na ' + (YMAX - y) + ' rokov (dáta končia rokom ' + YMAX + ').</div>' : '';
  H = Math.min(Math.max(H, 1), YMAX - y);
  const a = actual(y, H)[H - 1], d = a.defl;
  const inp = knownInputs(y, 0), e1 = estimateAdv(inp, H) > 0, e2 = estimateAdv(knownInputs(y, 0.5), H) > 0, pn = netProb(inp, H);
  const ans = b => b ? 'hypotéka' : 'podnájom', won = a.buyer > a.renter;
  document.getElementById('cout').innerHTML = `<div class="tw"><table><tr><th>Majetok po ${H} rokoch</th><th>Scenár A · podnájom</th><th>Scenár B · hypotéka</th><th>Rozdiel (B − A)</th></tr>
   <tr><td>v eurách roku ${y + H}</td><td>${eur(a.renter * price)}</td><td>${eur(a.buyer * price)}</td><td>${eur((a.buyer - a.renter) * price)}</td></tr>
   <tr><td>v eurách roku ${y} (bez inflácie)</td><td>${eur(a.renter / d * price)}</td><td>${eur(a.buyer / d * price)}</td><td>${eur((a.buyer - a.renter) / d * price)}</td></tr></table></div>
   <p class="verdict">Skutočne vyhral: ${ans(won)}</p>
   <p>Rada modelov, ktoré poznajú len dáta do roku ${y}: <b>odhad z histórie → ${ans(e1)}</b> · <b>s návratom k priemeru → ${ans(e2)}</b> · <b>neurónová sieť → ${ans(pn > 0.5)}</b> (P(hypotéka) = ${pc(pn)}).</p>${warn}`;
};

// ---- B: vyhodnotenie pre všetky počiatočné roky ----
document.getElementById('ego').onclick = () => {
  const rows = [];
  for (const H of [10, 20, 30]) {
    let n = 0, buy = 0, e1 = 0, e2 = 0, e3 = 0;
    for (let y = 1950; y + H <= YMAX; y++) {
      if (!full(y)) continue;
      const a = actual(y, H)[H - 1], won = a.buyer > a.renter, inp = knownInputs(y, 0);
      n++; buy += won; e1 += (estimateAdv(inp, H) > 0) === won; e2 += (estimateAdv(knownInputs(y, 0.5), H) > 0) === won; e3 += (netProb(inp, H) > 0.5) === won;
    }
    rows.push(`<tr><td><b>${H} rokov</b></td><td>${n}</td><td>${pc(buy / n)}</td><td>${pc(1 - buy / n)}</td><td><b>${pc(e1 / n)}</b></td><td><b>${pc(e2 / n)}</b></td><td>${pc(e3 / n)}</td></tr>`);
  }
  document.getElementById('eout').innerHTML = '<div class="tw"><table><tr><th>Horizont</th><th>Počiatočných rokov</th><th>Vždy hypotéka</th><th>Vždy podnájom</th><th>Odhad z histórie</th><th>S návratom k priemeru</th><th>Neurónová sieť</th></tr>' + rows.join('') + '</table></div>';
};
document.getElementById('cgo').click(); document.getElementById('ego').click();"""


PREDICT_JS = """// Dopredný prechod natrénovanej siete (8 vstupov -> 64 -> 64 -> 2 výstupy)
function predict(w, x) {
  let a = x.map((v, i) => (v - w.mu[i]) / w.sd[i]);           // štandardizácia vstupov
  w.layers.forEach((L, k) => {
    const out = L.b.slice();
    for (let j = 0; j < out.length; j++)
      for (let i = 0; i < a.length; i++) out[j] += a[i] * L.W[i][j];
    a = (k < w.layers.length - 1) ? out.map(v => Math.max(0, v)) : out;   // ReLU na skrytých vrstvách
  });
  return { pBuyWins: 1 / (1 + Math.exp(-a[0])),                // sigmoid -> pravdepodobnosť
           gap: a[1] * w.gapScale };                            // rozdiel majetku, podiel ceny
}"""




# ====================================================================== JEDNA VEDENÁ STRÁNKA
CSS += """
.lead{font-size:1.12rem;color:var(--mut);max-width:820px}
.what{background:var(--card);border-left:4px solid var(--acc);border-radius:8px;padding:10px 16px;margin:12px 0 18px}
.what b{color:var(--acc)}
h2 .no{display:inline-flex;width:36px;height:36px;border-radius:50%;background:var(--acc);color:#fff;align-items:center;justify-content:center;margin-right:10px;font-size:1.05rem;vertical-align:middle}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px;margin:14px 0}
.kpis .card .n{font-size:2rem}
.rules{display:grid;grid-template-columns:1fr 1fr;gap:18px}@media(max-width:800px){.rules{grid-template-columns:1fr}}
.rules .card{display:block}.rules h3{margin:0 0 6px}
tr.grp td{background:rgba(127,127,127,.12);font-weight:700}
header.nav a{font-size:.9rem}header.nav a.on{border-color:var(--acc);font-weight:700}
.tool{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;margin:16px 0}
.tool>b:first-child{display:block;font-size:1.05rem;margin-bottom:4px}
.row3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}@media(max-width:700px){.row3{grid-template-columns:1fr}}
"""

SECTIONS = [("vysledok", "1 · Výsledok"), ("strategie", "2 · Stratégie"), ("data", "3 · Dáta"), ("model", "4 · Model"),
            ("vyhodnotenie", "5 · Vyhodnotenie"), ("poradca", "6 · Poradca"), ("malaga", "7 · Málaga"), ("zdroje", "8 · Zdroje a kód")]


def page(title, body, script):
    links = "".join('<a href="#%s">%s</a>' % s for s in SECTIONS)
    return """<!doctype html><html lang="sk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title><style>__CSS__</style>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script></head><body>
<header class="nav"><div><b>Podnájom alebo hypotéka? · Málaga</b>__LINKS__</div></header><main>__BODY__
<footer>Vzdelávací projekt (UPJŠ, Dátová analýza a umelá inteligencia). Nejde o finančné poradenstvo.</footer></main>
<script id="results" type="application/json">__DATA__</script>
<script>
const R = JSON.parse(document.getElementById('results').textContent);
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const COL = {buy: css('--buy'), rent: css('--rent'), mut: css('--mut')};
Chart.defaults.color = css('--mut'); Chart.defaults.font.family = 'inherit';
function line(id, labels, sets, opts={}) {
  new Chart(document.getElementById(id), {type:'line', data:{labels, datasets: sets.map(s=>({pointRadius:0, borderWidth:2, tension:0.1, spanGaps:false, ...s}))},
    options:{responsive:true, animation:false, interaction:{mode:'index', intersect:false}, scales:{x:{ticks:{maxTicksLimit:10}}, y:{title:{display:!!opts.ytitle, text:opts.ytitle}}}, plugins:{title:{display:!!opts.title, text:opts.title}}}});
}
// zvýraznenie aktuálneho oddielu v hornom menu
const navLinks = [...document.querySelectorAll('header.nav a')];
const spy = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) navLinks.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id)); }), {rootMargin: '-20% 0px -70% 0px'});
document.querySelectorAll('main > section[id]').forEach(s => spy.observe(s));
__SCRIPT__
</script></body></html>""".replace("__TITLE__", title).replace("__CSS__", CSS).replace("__LINKS__", links) \
        .replace("__BODY__", body).replace("__DATA__", json.dumps(res)).replace("__SCRIPT__", script)


def photo(img, cap):
    return fig(img, cap)


def story_page():
    import pandas as pd, shutil
    import walkforward as W
    P = os.path.join(ROOT, "data/processed")
    os.makedirs(os.path.join(SITE, "data"), exist_ok=True)
    for f in ("monthly_2003_2025.csv", "spain_annual_1870_2025.csv", "malaga_valor_tasado_quarterly.csv", "walkforward_spain.csv"):
        shutil.copy(os.path.join(P, f), os.path.join(SITE, "data", f))
    nbsp_ = lambda v: "{:,.0f}".format(v).replace(",", NB) + NB + "€"
    wf = {int(k): v for k, v in res["walkforward"]["summary"].items()}
    annual = pd.read_csv(os.path.join(P, "spain_annual_1870_2025.csv"))
    m_ = pd.read_csv(os.path.join(P, "monthly_2003_2025.csv"), index_col=0)
    mq = pd.read_csv(os.path.join(P, "malaga_valor_tasado_quarterly.csv"))
    net = W.load_net(os.path.join(SITE, "model/nn_weights.json"))
    today = {H: W.advice_today(annual, net, H) for H in (10, 20, 30)}
    p = lambda x: dec(x * 100, 0) + NB + "%"
    nm = lambda v, d=2: dec(float(v), d)
    E = res["ES"]["fixed"]
    mf = res["malaga_facts"]
    nn_m = nn["metrics"]
    d = res["defaults"]
    per = wf[10]["by_period"]

    # ---------- dáta: tabuľky
    def mrow(name, col, what, unit, src, note, dd=2):
        x = m_[col].dropna()
        return "<tr><td><b>%s</b><br><small><code>%s</code></small></td><td>%s<br><small>Jednotka: %s.%s</small></td><td>%s – %s<br><small>%s → %s</small></td><td>%s</td></tr>" % (
            name, col, what, unit, (" " + note) if note else "", x.index[0], x.index[-1], nm(x.iloc[0], dd), nm(x.iloc[-1], dd), src)
    monthly_rows = "".join([
        mrow("Ceny bytov v Málage", "hp_ma", "Priemerná hodnota tasovaného bytu v obci Málaga (bankové tasácie). <b>Hlavný rad pre Málagu.</b>", "€ za m²", "MIVAU (španielske ministerstvo bývania), tabuľka 35103500", "Nie sú to ceny z kúpnych zmlúv. Štvrťročné, medzi štvrťrokmi interpolované.", 0),
        mrow("Ceny bytov v Španielsku", "hp_es", "Index cien rezidenčných nehnuteľností v celom Španielsku.", "index, 2010 = 100", "BIS, dataset WS_SPP", "Štvrťročné, interpolované.", 1),
        mrow("Sadzba nových hypoték", "mir_es", "Priemerná sadzba nových úverov na kúpu bývania v Španielsku. S touto sadzbou „kupujeme“.", "% ročne", "ECB, dataset MIR", "Súvislý rad existuje od 2003.", 2),
        mrow("Euribor 12M", "euribor12m", "Medzibanková sadzba v eurách, základ variabilných hypoték.", "% ročne", "ECB, dataset FM", "", 2),
        mrow("Nájomné (HICP)", "hicp_rent_es", "Index nájomného, ktoré skutočne platia nájomníci v Španielsku.", "index, 2015 = 100", "ECB / Eurostat, dataset ICP", "Celoštátny, nie pre Málagu.", 1),
        mrow("Inflácia (HICP)", "hicp_es", "Index spotrebiteľských cien Španielska.", "index, 2015 = 100", "ECB / Eurostat, dataset ICP", "", 1),
        mrow("Akcie: MSCI World v eurách", "msci_eur_tr", "Svetový akciový index prepočítaný na eurá a zvýšený o odhadované dividendy 2 % ročne. Do neho „investujú“ obe domácnosti.", "body indexu", "MSCI cez Yahoo Finance + kurz ECB (EUR/USD)", "<b>Dividendy sú náš odhad.</b>", 0),
    ])
    jst_rows = "".join("<tr><td><b>%s</b><br><small><code>%s</code></small></td><td>%s</td><td>%s</td><td>%s</td></tr>" % r for r in [
        ("Rast cien bytov", "housing_capgain", "Ročná zmena cien bytov v Španielsku (0,05 = +5 %).", "1901–2020 JST, potom BIS", "JST (Jordà, Schularick, Taylor) / BIS"),
        ("Výnos z nájmu", "housing_rent_yd", "Ročný nájom ÷ cena bytu (0,03 = 3 %). Z neho vychádza nájom v prvom roku aj jeho ďalší vývoj.", "1900–2020 JST, potom vlastný výpočet", "JST / odvodené z HICP nájmov a cien BIS"),
        ("Výnos akcií", "eq_tr", "Celková ročná návratnosť akcií vrátane dividend.", "1900–2020 JST (španielske akcie), od 2021 MSCI World v EUR", "JST / MSCI"),
        ("Dlhodobá sadzba", "ltrate", "Výnos 10-ročných štátnych dlhopisov Španielska, % ročne. Sadzba hypotéky v dlhej histórii = tento výnos + 1,5 p. b.", "1870–2020 JST, potom ECB", "JST / ECB"),
        ("Inflácia (CPI)", "cpi", "Index spotrebiteľských cien; slúži na prepočet na peniaze roku nákupu.", "1870–2020 JST, potom HICP", "JST / ECB"),
    ])
    prev = annual[annual.year >= 1950]
    prev_rows = "".join("<tr%s><td>%d</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
        ' style="background:var(--warn)"' if r.source == "extension" else "", r.year, nm(r.housing_capgain * 100, 1) + " %", nm(r.housing_rent_yd * 100, 1) + " %",
        nm(r.eq_tr * 100, 1) + " %", nm(r.ltrate, 2) + " %", nm(r.cpi, 1), "predĺženie" if r.source == "extension" else "JST") for r in prev.itertuples())
    ans = lambda s: "podnájom" if s.startswith("pren") else s
    inp = today[10]["inputs"]
    trows = "".join("<tr><td>%d rokov</td><td><b>%s</b> (%+.0f %% ceny)</td><td><b>%s</b> (P(hypotéka) = %s)</td></tr>" % (
        H, ans(t["estimate_answer"]), t["estimate_adv"] * 100, ans(t["net_answer"]), p(t["net_p_buy"])) for H, t in today.items())
    rows = "".join("<tr><td><b>%d rokov</b></td><td>%d (%d–%d)</td><td>%s</td><td>%s</td><td><b>%s</b></td><td><b>%s</b></td><td>%s</td></tr>" % (
        H, v["n_years"], v["first"], v["last"], p(v["always_buy"]), p(v["always_rent"]), p(v["estimate"]), p(v["mean_reversion"]), p(v["net"])) for H, v in wf.items())
    perrows = "".join("<tr><td>%d rokov</td><td>%s</td><td>%d</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
        H, k, dd["n"], p(dd["buy_won"]), p(dd["estimate"]), p(dd["mean_reversion"])) for H, v in wf.items() for k, dd in v["by_period"].items())
    sens = res["walkforward"]["lookback_sensitivity"]
    sens_rows = "".join("<tr><td>%s rokov</td>%s</tr>" % (L, "".join("<td>%s</td>" % p(v[H]) for H in ("10", "20", "30"))) for L, v in sens.items())
    ann = [[int(r.year)] + [None if pd.isna(v) else round(float(v), 6) for v in (r.cpi, r.ltrate, r.housing_capgain, r.housing_rent_yd, r.eq_tr)] for r in annual.itertuples()]
    mq_rows = "".join("<tr><td>%s</td><td>%s</td></tr>" % (r.period, nm(r.total, 0)) for r in mq.iloc[[0, 1, 2, 3, -4, -3, -2, -1]].itertuples())
    nat = res["ES_national"]["fixed"]["winshare"]

    body = r"""
<div class="hero" __BG__><span class="tag">Dátová analýza · Málaga (Španielsko)</span><h1>Podnájom alebo hypotéka?</h1>
<p>Dvaja ľudia, ten istý byt, rovnaké peniaze. Jeden si vezme hypotéku, druhý si byt prenajíma a rozdiel investuje. Kto bude po rokoch bohatší? Overujeme to na skutočných dátach od roku 1950.</p></div>

<section id="vysledok"><h2><span class="no">1</span>Výsledok v skratke</h2>
<p class="lead">Stránka ide v poradí zadania: <b>stratégie → dáta → model → vyhodnotenie</b> a nakoniec si môžete model vyskúšať sami. V každom oddiele je hore krátko napísané, čo sa v ňom dozviete.</p>
<div class="kpis">
<div class="card"><div class="n">__K1__</div><small><b>Dlhá história 1950–2025.</b> Hypotéka vyhrala v tomto podiele počiatočných rokov (horizont 10 rokov). O víťazovi rozhodla doba: v 50.–70. rokoch vyhrala v __K1B__ rokov, od 80. rokov len zriedka (__K1C__).</small></div>
<div class="card"><div class="n">__K2__</div><small><b>Málaga 2005–2025.</b> V takto veľkom podiele nákupných mesiacov bola kúpa po 10 rokoch lepšia než prenájom (po 5 rokoch __K2B__). Vysoké náklady pri kúpe a silný rast akcií hrali proti kúpe.</small></div>
<div class="card"><div class="n">__K3__</div><small><b>Model-poradca.</b> V tomto podiele rokov poradil správne pri horizonte 10 rokov (stále tipovanie jednej odpovede: __K3B__). Je to len mierne lepšie než hádanie – a pri 30 rokoch horšie. Pozri kapitolu 5.</small></div></div>
<h3>Kde je ktorá časť zadania</h3>
<div class="tw"><table><tr><th>Zadanie</th><th>Kde to je</th></tr>
<tr><td><b>1 · Stratégie</b> – presný návod pre podnájom aj hypotéku</td><td><a href="#strategie">Kapitola 2</a></td></tr>
<tr><td><b>2 · Dáta</b> od roku 1950, zdroje, odhady chýbajúcich dát</td><td><a href="#data">Kapitola 3</a></td></tr>
<tr><td><b>3 · Model</b> – poradca odpovie „podnájom“ alebo „hypotéka“</td><td><a href="#model">Kapitola 4</a> a <a href="#poradca">6</a></td></tr>
<tr><td><b>4 · Vyhodnotenie</b> – podiel rokov, v ktorých mal model pravdu</td><td><a href="#vyhodnotenie">Kapitola 5</a></td></tr>
<tr><td><b>5 · Jeden balík</b> – spustiteľné bez inštalácie</td><td>Celá stránka: dáta, kód aj výpočty sú v nej, nič sa neinštaluje</td></tr></table></div>
<div class="note"><b>Ku Málage a Španielsku:</b> oficiálne ceny pre samotnú Málagu existujú až od roku 2005. Preto <b>dlhá história od roku 1950 používa celé Španielsko ako zástupcu Málagy</b>; mesačný model od roku 2005 je skutočne pre Málagu (kapitola 7).</div></section>

<section id="strategie"><h2><span class="no">2</span>Stratégie <small>presný návod, čo robí človek s každým eurom</small></h2>
<div class="what"><b>Čo tu uvidíte:</b> dva životy popísané tak presne, že každý, kto návod dodrží, dostane rovnakú sumu. Dole si môžete zvoliť počiatočný rok a výpočet si pozrieť.</div>
<p>Dvaja ľudia začínajú 1. januára roku <b>XY</b> s rovnakými úsporami a rovnakým príjmom, ktorý stačí na oba spôsoby. Bývajú v byte rovnakej hodnoty (cena = 1,0; výsledky sú násobky ceny). Po <b>H</b> rokoch (10, 20 alebo 30) porovnáme, kto má väčší majetok. Krok výpočtu je <b>jeden rok</b>.</p>
<div class="rules">
<div class="card"><h3>Scenár A · podnájom</h3><ol class="steps">
<li><b>Začiatok:</b> 30 % ceny bytu (akontácia 20 % + 10 % dane a poplatky, ktoré by pri kúpe zaplatil) investuje do akcií.</li>
<li><b>Každý rok:</b> zaplatí nájom. V 1. roku je nájom výnos z nájmu × cena, potom sa vyvíja podľa dát.</li>
<li>Čo ušetrí oproti kupujúcemu, <b>na konci roka investuje</b> do akcií.</li>
<li><b>Na konci roka H:</b> predá akcie a zaplatí 21 % z ich zisku. <b>Majetok A = akcie po dani.</b></li></ol></div>
<div class="card"><h3>Scenár B · hypotéka</h3><ol class="steps">
<li><b>Začiatok:</b> kúpi byt za 1,0. Z vlastných zaplatí 20 % akontácie a 10 % daní a poplatkov, <b>úver 0,8 na 30 rokov</b> (anuitná ročná splátka, sadzba = dlhodobá sadzba dlhopisov v roku XY + 1,5 p. b., fixná).</li>
<li><b>Každý rok:</b> zaplatí splátku a údržbu 1,2 % z hodnoty bytu.</li>
<li>Ak má bývanie lacnejšie než nájomník, rozdiel <b>na konci roka investuje</b> do tých istých akcií.</li>
<li><b>Na konci roka H:</b> predá byt (−4 % náklady), splatí zvyšok úveru, pripočíta akcie po dani. <b>Majetok B = predaj − zostatok + akcie.</b></li></ol></div></div>
<p><b>Spoločné pravidlá.</b> Obaja majú na bývanie rovnaký rozpočet; kto míňa menej, rozdiel investuje (preto o víťazovi nerozhoduje príjem). Ceny bytov, nájmy, výnosy akcií a sadzby sú <b>skutočné dáta</b> od roku XY (kapitola 3). Výsledok je jedno číslo: <b>výhoda = B − A</b>, nominálne aj reálne (v peniazoch roku XY, po odpočítaní inflácie).</p>
<details><summary>Všetky čísla a pravidlá v tabuľke (dane, poplatky, sadzby)</summary>__ASSUMP__</details>
<div class="tool"><b>Vyskúšajte: majetok v oboch scenároch pre zvolený rok</b>
<p class="cap">Napríklad nákup v roku 1990. Zmeňte rok, horizont alebo cenu a stlačte Vypočítať. Rovnaký výpočet sme nezávisle zopakovali v Pythone a čísla sa zhodujú.</p>
<div class="row3"><label>Počiatočný rok XY (1950–2015)<input id="cy" type="number" min="1950" max="2015" value="1990"></label>
<label>Horizont H (roky, 1–30)<input id="ch" type="number" min="1" max="30" value="10"></label>
<label>Cena bytu (€)<input id="cp" type="number" value="250000"></label></div>
<p><button class="go" id="cgo">Vypočítať</button></p><div id="cout"></div></div></section>

<section id="data"><h2><span class="no">3</span>Dáta <small>aké, odkiaľ, čo v nich je a čo sme museli odhadnúť</small></h2>
<div class="what"><b>Čo tu uvidíte:</b> dve skupiny dát – mesačné rady 2003–2025 pre Málagu a ročný rad Španielska od roku 1870 pre dlhú históriu od 1950 – so zdrojom, jednotkou a slabinami každého radu.</div>
<h3>3.1 Mesačné rady 2003–2025 <small class="cap">pre mesačný model Málagy; 276 mesiacov</small></h3>
<div class="tw"><table><tr><th>Rad</th><th>Čo obsahuje</th><th>Obdobie</th><th>Zdroj</th></tr>__MROWS__</table></div>
<div class="two"><div class="chart"><canvas id="d1"></canvas></div><div class="chart"><canvas id="d2"></canvas></div></div>
<p class="read">Vľavo oficiálna cena bytu v Málage v €/m² (vrchol 2007, pád takmer o polovicu do 2014, potom oživenie). Vpravo sadzby: Euribor a priemerná sadzba nových hypoték.</p>
<h3>3.2 Ročný rad Španielska 1870–2025 <small class="cap">pre dlhú históriu od roku 1950</small></h3>
<p>Základom je akademická databáza <b>Jordà–Schularick–Taylor Macrohistory Database</b> (vydanie R6): ročné ceny bytov, nájmy, výnosy akcií, sadzby a inflácia pre 18 krajín od roku 1870. My berieme Španielsko. Databáza končí rokom 2020, preto sme roky <b>2021–2025 doplnili</b> z ECB, BIS a MSCI (v tabuľke nižšie žlto).</p>
<div class="tw"><table><tr><th>Rad</th><th>Čo obsahuje</th><th>Obdobie a zdroj dát</th><th>Zdroj</th></tr>__JROWS__</table></div>
<div class="two"><div class="chart"><canvas id="d3"></canvas></div><div class="chart"><canvas id="d4"></canvas></div></div>
<p class="read">Vľavo ročný rast cien bytov, výnos akcií a výnos 10-ročných dlhopisov 1950–2025 (vidno infláciu a vysoké sadzby 70.–80. rokov). Vpravo výnos z nájmu: klesol z 3 % na 1,5 %, lebo byty zdraželi oveľa viac než nájmy.</p>
<h3>3.3 Čo sme museli odhadnúť</h3>
<div class="tw"><table><tr><th>Čo</th><th>Prečo chýba</th><th>Ako sme to odhadli</th></tr>
<tr><td>Ceny bytov v Málage pred rokom 2005</td><td>MIVAU zverejňuje rad od 2005-Q1</td><td>Pre dlhú históriu používame celoštátne španielske ceny (JST, BIS) ako zástupcu Málagy.</td></tr>
<tr><td>Ceny bytov v Španielsku 1950–1970</td><td>Úrovne cien existujú od roku 1971</td><td>JST ich dopočítava z nájmov a nákladov; rad je „skákavý“ (napr. +45 % a potom −23 %). Berte ako orientačné.</td></tr>
<tr><td>Výnos z nájmu v Málage</td><td>Oficiálny lokálny rad (SERPAVI) sa nedá stiahnuť (chránený reCAPTCHA)</td><td>Predpoklad 5 % z portálov. Kontrola: údaj SERPAVI 2023 (8,9 €/m²) dáva výnos 4,7 %. Citlivosť výsledku na túto hodnotu je v kapitole 7.</td></tr>
<tr><td>Dividendy akcií (MSCI World)</td><td>Index celkovej návratnosti sme zadarmo nezískali</td><td>Cenový index + 2 % ročne (konštanta <code>MSCI_NET_DIVIDEND_YIELD</code> v kóde).</td></tr>
<tr><td>Sadzba hypotéky 1950–2002</td><td>Rad sadzieb hypoték existuje od 2003</td><td>Dlhodobý výnos štátnych dlhopisov + 1,5 percentuálneho bodu.</td></tr>
<tr><td>Roky 2021–2025 v ročnom rade</td><td>JST končí rokom 2020</td><td>Ceny z BIS, nájmy z HICP, akcie z MSCI World v EUR, sadzba z ECB (skript <code>extend_spain.py</code>). V roku 2021 sa mení index akcií (španielske → svetové).</td></tr>
<tr><td>Dane a poplatky</td><td>Sú to pravidlá, nie dáta</td><td>Dnešné pravidlá platia pre celé obdobie (kúpa 10 %, predaj 4 %, údržba 1,2 % ročne, daň z ziskov 21 %). Spätne to nie je presné.</td></tr></table></div>
<details><summary>Ako sme dáta upravili (postup)</summary><ol class="steps"><li><b>Stiahnutie:</b> ECB (API SDMX), BIS, Yahoo Finance, Excel MIVAU a súbor databázy JST; uložené v <code>data/raw</code>.</li>
<li><b>Zarovnanie na mesiace.</b> Všetko sa spojí podľa mesiaca; spoločný koniec je 2025-12 (tam končí HICP).</li>
<li><b>Štvrťročné rady</b> (BIS, MIVAU): hodnota štvrťroka platí pre posledný mesiac štvrťroka, medzi nimi lineárna interpolácia v logaritmoch.</li>
<li><b>MSCI:</b> posledná denná hodnota mesiaca, prepočet na EUR kurzom ECB, +2 % ročne za dividendy.</li>
<li><b>Ročný rad:</b> JST pre Španielsko; roky 2021–2025 doplnené skriptom <code>extend_spain.py</code>.</li>
<li><b>Reálne hodnoty:</b> výsledky dlhej histórie sa delia indexom CPI, takže sú v peniazoch roku nákupu.</li></ol></details>
<details><summary>Celá ročná tabuľka 1950–2025</summary><div class="tw" style="max-height:420px;overflow:auto"><table><tr><th>Rok</th><th>Rast cien bytov</th><th>Výnos z nájmu</th><th>Výnos akcií</th><th>Dlhodobá sadzba</th><th>CPI</th><th>Zdroj</th></tr>__PROWS__</table></div></details>
<details><summary>Ukážka: ceny v Málage po štvrťrokoch (__NQ__ riadkov)</summary><div class="tw"><table><tr><th>Štvrťrok</th><th>Valor tasado, €/m²</th></tr>__MQROWS__</table></div></details>
<details><summary>Dáta na stiahnutie</summary><ul><li><a href="data/monthly_2003_2025.csv" download>monthly_2003_2025.csv</a> – mesačná tabuľka (rady z 3.1)</li>
<li><a href="data/spain_annual_1870_2025.csv" download>spain_annual_1870_2025.csv</a> – ročná tabuľka (stĺpec <code>source</code> = JST / extension)</li>
<li><a href="data/malaga_valor_tasado_quarterly.csv" download>malaga_valor_tasado_quarterly.csv</a> – štvrťročné ceny v Málage</li>
<li><a href="data/walkforward_spain.csv" download>walkforward_spain.csv</a> – výsledky vyhodnotenia (kapitola 5) pre každý rok a horizont</li></ul></details></section>

<section id="model"><h2><span class="no">4</span>Model <small>ako poradca dospeje k odpovedi</small></h2>
<div class="what"><b>Čo tu uvidíte:</b> aké vstupy model berie, ako z nich vypočíta odpoveď „podnájom“ alebo „hypotéka“, a aké tri verzie modelu sme vyskúšali.</div>
<p>Za poradcom príde človek v roku XY a chce vedieť, čo je pre neho lepšie. Model smie použiť <b>iba dáta známe do roku XY</b>.</p>
<ol class="steps"><li><b>Odhad budúcnosti z minulosti.</b> Z posledných 20 rokov dát odhadne priemerný rast cien bytov, rast nájmov a výnos akcií. Výnos z nájmu a dlhodobú sadzbu berie z roku XY.</li>
<li><b>Simulácia.</b> Zo stratégií z kapitoly 2 vypočíta majetok A aj B po H rokoch, ako keby tie odhady platili každý rok.</li>
<li><b>Odpoveď.</b> Ak je B &gt; A, odpovie „hypotéka“, inak „podnájom“.</li></ol>
<div class="tw"><table><tr><th>Vstup modelu</th><th>Čo to je</th><th>Odkiaľ sa berie</th></tr>
<tr><td>Horizont H</td><td>Koľko rokov človek plánuje bývať</td><td>zadáva človek</td></tr>
<tr><td>Rast cien bytov</td><td>Očakávaná ročná zmena cien</td><td>priemer za posledných 20 rokov</td></tr>
<tr><td>Rast nájmov</td><td>Očakávaná ročná zmena nájmu</td><td>priemer za posledných 20 rokov</td></tr>
<tr><td>Výnos akcií</td><td>Očakávaný ročný výnos investície</td><td>priemer za posledných 20 rokov</td></tr>
<tr><td>Výnos z nájmu</td><td>Nájom ÷ cena v roku XY</td><td>posledná známa hodnota</td></tr>
<tr><td>Sadzba hypotéky</td><td>Úroková sadzba úveru</td><td>dlhodobá sadzba v roku XY + 1,5 p. b.</td></tr></table></div>
<h3>Tri verzie modelu</h3>
<div class="tw"><table><tr><th>Verzia</th><th>Ako rozhoduje</th></tr>
<tr><td><b>1 · Odhad z histórie</b><br><small>základný model</small></td><td>Postup vyššie: priemer za posledných 20 rokov (typ B zo zadania: malé odhady + simulácia).</td></tr>
<tr><td><b>2 · S návratom k priemeru</b></td><td>To isté, ale polovica odhadu sa nahradí dlhodobým priemerom zo všetkých rokov do XY. <b>Túto verziu sme pridali až po prvom behu</b>, keď sme videli, že priemer posledných 20 rokov zlyháva po boome; hodnotí sa preto menej prísne.</td></tr>
<tr><td><b>3 · Neurónová sieť</b></td><td>Osem vstupov (tie isté odhady, horizont, akontácia, náklady) → dve skryté vrstvy po 64 neurónoch → pravdepodobnosť, že vyhrá hypotéka. Sieť sa učila napodobniť presný výpočet na __NTR__ simulovaných scenároch (rozsahy vstupov pokrývajú aj vysokú infláciu). Na __NTE__ neviditeľných scenároch sa s presným modelom zhoduje v __AGR__ % prípadov. <b>Nie je to nezávislá predpoveď</b>, len rýchla náhrada výpočtu; tu je rovnako dobrá ako odhady, ktoré dostane.</td></tr></table></div>
<details id="caldet"><summary>Neurónová sieť podrobnejšie (kalibrácia a kód)</summary>
<p>Presnosť na neviditeľných scenároch <b>__ACC__ %</b> (stále tipovanie väčšinovej odpovede: __BASE__ %), Brierovo skóre __BRIER__. Šum v simulovaných cenách používa historickú volatilitu (byty __SDH__ % ročne, akcie __SDE__ %).</p>
<div class="chart"><canvas id="cal"></canvas></div><p class="read">Ak bodky sledujú diagonálu, sieť je kalibrovaná: keď tvrdí 70 %, kúpa naozaj vyhrá v asi 70 % prípadov.</p>
<pre>__JS__</pre>__C_TRAIN__</details>
<h3>Čo by model poradil dnes <small class="cap">koniec roku 2025, celé Španielsko</small></h3>
<p>Odhady z posledných 20 rokov: rast cien __HG__ %, rast nájmov __RG__ %, výnos akcií __EQ__ % ročne, výnos z nájmu __YL__ %, sadzba hypotéky __MR__ %.</p>
<div class="tw"><table><tr><th>Horizont</th><th>Verzia 1: odhad z histórie</th><th>Verzia 3: neurónová sieť</th></tr>__TROWS__</table></div>
<p class="cap">Výnos z nájmu 1,5 % (celoštátne dáta JST) je oveľa nižší než 5 %, s ktorými pracuje Málaga (ponukové nájmy). Preto vychádza „podnájom“. Pre vlastnú situáciu použite <a href="#poradca">Poradcu (kapitola 6)</a>.</p></section>

<section id="vyhodnotenie"><h2><span class="no">5</span>Vyhodnotenie na histórii <small>pre každý počiatočný rok: odpoveď modelu vs. skutočný víťaz</small></h2>
<div class="what"><b>Čo tu uvidíte:</b> ako dobré rady by model dával v minulosti. Pre každý počiatočný rok XY (od 1950, kým celé obdobie leží v dátach) vypočítame, kto <b>skutočne</b> skončil bohatší, a porovnáme to s odpoveďou, ktorú by model dal <b>len z dát do roku XY</b>.</div>
<h3>Podiel rokov, v ktorých mal model pravdu</h3>
<div class="tw"><table><tr><th>Horizont</th><th>Počiatočné roky</th><th>Vždy hypotéka</th><th>Vždy podnájom</th><th>1 · Odhad z histórie</th><th>2 · S návratom k priemeru</th><th>3 · Neurónová sieť</th></tr>__ROWS__</table></div>
<p><b>Ako to čítať:</b> pri horizonte 10 rokov by model 1 poradil správne v __E10__ rokov z __N10__ (stále tipovanie jednej odpovede: __B10__). Pri 20 rokoch je to __E20__ (__B20__), pri 30 rokoch iba __E30__, kým „vždy hypotéka“ má __B30__. <b>Model je teda len mierne lepší než hádanie a pri 30 rokoch horší.</b> Zlyháva presne tam, kde sa mení doba: po inflácii 70. rokov a po boome 80.–90. rokov odhad z posledných 20 rokov zmenu prehliada.</p>
<div class="two"><div><label>Horizont: <select id="wfh"><option>10</option><option>20</option><option>30</option></select></label></div><div></div></div>
<div class="chart"><canvas id="wfbar"></canvas></div>
<p class="read">Stĺpce ukazujú, o koľko bola hypotéka lepšia (oranžová) alebo horšia (modrá) než podnájom, reálne a ako podiel ceny bytu, podľa počiatočného roku.</p>
<div id="wfstrip"></div>
<p class="cap">Pod grafom: skutočný víťaz a odpovede modelov pre každý rok (oranžová = hypotéka, modrá = podnájom, ✕ = model sa mýlil).</p>
<div class="note"><b>Čo číslo hovorí a čo nie.</b> Roky sa prekrývajú (okno z roku 1960 a 1961 má 9 spoločných rokov), takže nejde o desiatky nezávislých pozorovaní, ale skôr o niekoľko období. Rozdiely typu 55 % vs. 50 % nie sú štatisticky významné. Neurónová sieť dostáva tie isté odhadnuté vstupy ako model 1, preto dopadla podobne.</div>
<div class="tool"><b>Pozrite si jeden rok podrobne</b><p class="cap">Čo model v danom roku poznal, čo poradil a čo sa naozaj stalo.</p>
<div class="row3"><label>Počiatočný rok XY (1950–2015)<input id="yy" type="number" min="1950" max="2015" value="1975"></label><label>Horizont H (roky, 1–30)<input id="yh" type="number" min="1" max="30" value="10"></label><div></div></div>
<p><button class="go" id="ygo">Zobraziť</button></p><div id="yout"></div></div>
<div class="tool"><b>Zopakujte celé vyhodnotenie vo vašom prehliadači</b><p class="cap">Rovnaký výpočet ako v tabuľke vyššie (tá je z Pythonu), spustený teraz v JavaScripte. Čísla sa musia zhodovať.</p>
<p><button class="go" id="ego">Spustiť vyhodnotenie</button></p><div id="eout"></div></div>
<details><summary>Rozpis podľa obdobia nákupu a citlivosť na dĺžku okna</summary>
<div class="tw"><table><tr><th>Horizont</th><th>Obdobie nákupu</th><th>Rokov</th><th>Hypotéka vyhrala</th><th>Verzia 1</th><th>Verzia 2</th></tr>__PERROWS__</table></div>
<p class="cap">Okno odhadu (počet rokov histórie, z ktorých sa odhaduje) bolo zvolené vopred na 20. Ostatné sú len pre úplnosť; podiel správnych rokov pre verziu 1:</p>
<div class="tw"><table><tr><th>Okno odhadu</th><th>Horizont 10</th><th>Horizont 20</th><th>Horizont 30</th></tr>__SENSROWS__</table></div></details></section>

<section id="poradca"><h2><span class="no">6</span>Poradca <small>vyskúšajte model na vlastnej situácii</small></h2>
<div class="what"><b>Čo tu uvidíte:</b> formulár, do ktorého zadáte svoju situáciu. Neurónová sieť (kapitola 4, verzia 3) odhadne pravdepodobnosť, že hypotéka vás po zvolenom čase nechá bohatším než podnájom. Predvyplnené hodnoty sú historické priemery Málagy 2006–2025, nie predpoveď.</div>
<div class="adv"><div>
<fieldset><legend>1 · Vaša situácia</legend>
<label>Čistý mesačný príjem (€)<small>Slúži len na kontrolu splátky; predpokladáme, že príjem stačí na oba spôsoby.</small><input id="inc" type="number" value="3200"></label>
<label>Cena nehnuteľnosti (€)<input id="price" type="number" value="280000"></label>
<label>Úspory na akontáciu a poplatky (€)<small>Z nich sa platia aj dane a poplatky pri kúpe.</small><input id="dep" type="number" value="70000"></label>
<label>Ako dlho tam plánujete bývať? (roky, 2–30)<input id="yrs" type="number" value="10" min="2" max="30"></label>
<label>Kupujúci do 35 rokov? <small>Andalúzia: znížená daň z prevodu.</small><select id="u35"><option value="0">Nie</option><option value="1">Áno</option></select></label></fieldset>
<fieldset><legend>2 · Hypotéka</legend>
<label>Úroková sadzba (% ročne, fixná)<small>Predvyplnené: posledná sadzba nových hypoték podľa ECB.</small><input id="rate" type="number" step="0.05" value="__RATE__"></label></fieldset>
<fieldset><legend>3 · Čo očakávate od trhu</legend>
<label>Rast cien bytov (% ročne)<input id="hg" type="number" step="0.1" value="__HGM__"></label>
<label>Rast nájmov (% ročne)<input id="rg" type="number" step="0.1" value="__RGM__"></label>
<label>Výnos z investovania (% ročne)<small>Predvyplnené: MSCI World 2006–2025 s odhadom dividend.</small><input id="eq" type="number" step="0.1" value="__EQM__"></label>
<label>Hrubý výnos z prenájmu (ročný nájom ÷ cena, %)<small>Najneistejší vstup; ponukové nájmy z portálov bývajú vyššie než skutočné.</small><input id="yld" type="number" step="0.1" value="5.0"></label></fieldset>
<button class="go" id="go">Odhadnúť výsledok</button></div>
<div class="res"><div id="out" class="card"><b>Výsledok sa zobrazí tu.</b><br><small>Upravte vstupy a stlačte „Odhadnúť výsledok“.</small></div></div></div>
<p class="cap">Obmedzenia: poradca nepozná vašu osobnú daňovú situáciu, riziko straty práce ani iné využitie peňazí. Vstupy mimo tréningových rozsahov (akontácia pod 10 % alebo nad 50 %, horizont nad 30 rokov) sa orežú a zobrazí sa upozornenie. Presnosť takýchto rád na histórii je v kapitole 5.</p></section>

<section id="malaga"><h2><span class="no">7</span>Málaga podrobne <small>mesačný model 2005–2025 s oficiálnymi cenami</small></h2>
<div class="what"><b>Čo tu uvidíte:</b> to isté porovnanie, ale pre samotnú Málagu a po mesiacoch: pre každý mesiac nákupu od marca 2005 sme vypočítali, kto bol po 3 až 20 rokoch bohatší. Tu sú k dispozícii skutočné mesačné sadzby hypoték, nájmy aj výnosy akcií.</div>
<div class="strip">__PHOTOS__</div>
__SCOPE__
__CARDS__
<h3>Čo sa dialo na trhu</h3><div class="chart"><canvas id="c1"></canvas></div>
<p class="read">Všetky rady sú prepočítané tak, aby prvý mesiac = 100.</p>
<div class="chart"><canvas id="c4"></canvas></div><p class="read">Priemerná tasovaná hodnota bytu v obci Málaga v eurách na m² (oficiálny rad MIVAU).</p>
<h3>Kedy sa kúpa oplatí <small class="cap">podľa počtu rokov bývania</small></h3>
<div class="chart"><canvas id="c2"></canvas></div><p class="read">Stĺpec ukazuje, v koľkých percentách testovaných mesiacov nákupu bola kúpa po danom počte rokov lepšia než prenájom. Nad 50 % = kúpa vyhráva častejšie.</p>
<div class="chart"><canvas id="c3"></canvas></div><p class="read">Výhoda kúpy po 10 rokoch podľa mesiaca nákupu. Kladná hodnota = kupujúci skončil bohatší; jednotka je podiel kúpnej ceny (0,5 = 50 % ceny).</p>
<h3>Citlivosť <small class="cap">čo sa stane, keď zmeníme najneistejšie vstupy</small></h3>__SENS__</section>

<section id="zdroje"><h2><span class="no">8</span>Zdroje, obmedzenia a kód</h2>
<h3>Zdroje dát</h3>__ZDROJE__
<h3>Obmedzenia</h3><ul>
<li>Pre samotnú Málagu máme oficiálne ceny až od roku 2005; dlhá história (1950–2025) je celé Španielsko.</li>
<li>Ceny pre Málagu sú tasovacie hodnoty (nie ceny z kúpnych zmlúv). Rast nájmov je celoštátny index; výnos z nájmu 5 % je predpoklad z portálov a je to najväčšia neistota (kapitola 7, citlivosť).</li>
<li>Celková návratnosť akcií je odhad (cenový index + 2 % dividendy); od roku 2021 sa v dlhej histórii mení index akcií.</li>
<li>Dnešné dane a poplatky sú aplikované spätne; španielske údaje o bývaní pred rokom 1971 sú dopočítané.</li>
<li>Okná na dlhé horizonty sa silno prekrývajú, preto je málo nezávislých pozorovaní. Model je mierne lepší než hádanie, nie spoľahlivý.</li>
<li>Vzdelávací projekt, nie finančné poradenstvo.</li></ul>
<h3>Kód</h3>
<p>Všetko je v tejto stránke aj v <a href="https://github.com/adibuj2804/rent-vs-buy">repozitári</a>. Rovnaký výpočet v Pythone je aj ako notebook pre Google Colab (voliteľné): <a href="https://colab.research.google.com/github/adibuj2804/rent-vs-buy/blob/main/notebooks/podnajom_alebo_hypoteka.ipynb">otvoriť v Colabe</a> · <a href="podnajom_alebo_hypoteka.ipynb" download>stiahnuť</a>.</p>
__CODE__</section>
"""
    # ---------- Málaga: úvodné bloky
    zhr = ("Pri hypotéke s fixnou sadzbou bola kúpa lepšia než prenájom s investovaním v <b>%s</b> testovaných mesiacov pri 5-ročnom horizonte a len v <b>%s</b> pri 10-ročnom. "
           "Nákupné náklady okolo 10 %% ceny sa vracajú dlho a investície do svetových akcií v rokoch 2005–2025 rástli rýchlejšie než byty. "
           "Výsledok je veľmi citlivý na výšku nájmu (pri výnose %s %% vyhráva kúpa v %s, pri %s %% v %s).") % (
        pct(E["winshare"]["5"]), pct(E["winshare"]["10"]), dec(res["ES"]["sensitivity"]["yield"][0][0] * 100), pct(res["ES"]["sensitivity"]["yield"][0][1]),
        dec(res["ES"]["sensitivity"]["yield"][3][0] * 100), pct(res["ES"]["sensitivity"]["yield"][3][1]))
    scope = ('<div class="sum"><b class="h">V skratke</b>' + zhr + '</div>') + """<div class="sum"><b class="h">Aké dáta sú oficiálne pre Málagu</b>
<ul><li><b>Ceny:</b> oficiálny rad ministerstva (MIVAU) <i>valor tasado</i> – priemerná hodnota tasovaného bytu v obci Málaga, štvrťročne od 2005-Q1 (%s €/m²) do %s (%s €/m²). Sú to hodnoty z bankových tasácií, nie ceny z kúpnych zmlúv.</li>
<li><b>Prepad a oživenie:</b> od vrcholu (%s, %s €/m²) po dno (%s, %s €/m²) ceny klesli o <b>%s %%</b>; dnes sú o %s %% nad vrcholom z roku 2007.</li>
<li><b>Nájmy:</b> oficiálny lokálny rad (SERPAVI) sa automaticky stiahnuť nedá. Preto rast nájmov je celoštátny index HICP a <b>počiatočný výnos 5 %% je predpoklad</b>; kontrola so SERPAVI 2023 dáva %s %%.</li>
<li><b>Porovnanie s celoštátnym indexom:</b> s cenami celého Španielska (BIS) by kúpa vyhrala v %s mesiacov po 5 rokoch a v %s po 10 rokoch – záver sa nemení.</li></ul></div>""" % (
        dec(mf["first"][1], 0), mf["last_quarter"][0].replace("-", " "), dec(mf["last_quarter"][1], 0), mf["peak"][0], dec(mf["peak"][1], 0), mf["trough"][0], dec(mf["trough"][1], 0),
        dec(abs(mf["peak_to_trough"]) * 100, 0), dec((mf["last_quarter"][1] / mf["peak"][1] - 1) * 100, 0), dec(mf["implied_yield_2023"] * 100), pct(nat["5"]), pct(nat["10"]))
    photos = fig("ma-katedrala.jpg", "Katedrála v Málage") + fig("ma-malagueta.jpg", "Pláž La Malagueta") + fig("ma-pobrezie.jpg", "Pobrežie pri Málage")
    code_all = "".join([
        code_block("model.py – výpočet oboch stratégií", "src/model.py"),
        code_block("walkforward.py – modely-poradcovia a vyhodnotenie na histórii", "src/walkforward.py"),
        code_block("build_data.py – surové dáta → čisté mesačné tabuľky", "src/build_data.py"),
        code_block("extend_spain.py – predĺženie ročného radu na roky 2021–2025", "src/extend_spain.py"),
        code_block("load_malaga.py – ceny pre Málagu z Excelu ministerstva (MIVAU)", "src/load_malaga.py"),
        code_block("train_nn.py – simulácia, označovanie a trénovanie siete (numpy)", "src/train_nn.py"),
        "<details><summary>Výpočet a model v prehliadači (JavaScript; beží na tejto stránke)</summary><pre>" + html.escape(PREDICT_JS + "\n\n" + CALC_JS + HANDLERS_JS) + "</pre></details>"])
    rep = {
        "__BG__": bg("ma-katedrala.jpg"), "__ASSUMP__": ASSUMP, "__MROWS__": monthly_rows, "__JROWS__": jst_rows, "__PROWS__": prev_rows,
        "__MQROWS__": mq_rows, "__NQ__": str(len(mq)), "__ROWS__": rows, "__PERROWS__": perrows, "__SENSROWS__": sens_rows, "__TROWS__": trows,
        "__K1__": p(wf[10]["always_buy"]), "__K1B__": p(per["1950-79"]["buy_won"]), "__K1C__": p(per["1980-99"]["buy_won"]),
        "__K2__": pct(E["winshare"]["10"]), "__K2B__": pct(E["winshare"]["5"]),
        "__K3__": p(wf[10]["estimate"]), "__K3B__": p(wf[10]["always_buy"]),
        "__E10__": p(wf[10]["estimate"]), "__E20__": p(wf[20]["estimate"]), "__E30__": p(wf[30]["estimate"]), "__N10__": str(wf[10]["n_years"]),
        "__B10__": p(wf[10]["always_buy"]), "__B20__": p(wf[20]["always_buy"]), "__B30__": p(wf[30]["always_buy"]),
        "__HG__": dec(inp["house_growth"] * 100), "__RG__": dec(inp["rent_growth"] * 100), "__EQ__": dec(inp["equity_return"] * 100),
        "__YL__": dec(inp["gross_yield"] * 100), "__MR__": dec(inp["mortgage_rate"] * 100),
        "__NTR__": "{:,}".format(nn_m["n_train"]).replace(",", NB), "__NTE__": "{:,}".format(nn_m["n_test"]).replace(",", NB),
        "__ACC__": dec(nn_m["holdout_accuracy"] * 100), "__BASE__": dec(nn_m["majority_baseline"] * 100), "__BRIER__": dec(nn_m["brier"], 3),
        "__AGR__": dec(nn_m["agreement_with_exact"] * 100), "__SDH__": dec(nn_m["sd_house"] * 100), "__SDE__": dec(nn_m["sd_equity"] * 100),
        "__RATE__": "%.2f" % (d["mortgage_rate_ES"] * 100), "__HGM__": "%.1f" % (d["house_growth_ES"] * 100),
        "__RGM__": "%.1f" % (d["rent_growth_ES"] * 100), "__EQM__": "%.1f" % (d["equity_return"] * 100),
        "__PHOTOS__": photos, "__SCOPE__": scope, "__CARDS__": key_cards("ES"), "__SENS__": sens_table("ES"), "__ZDROJE__": ZDROJE, "__CODE__": code_all,
        "__JS__": html.escape(PREDICT_JS), "__C_TRAIN__": code_block("train_nn.py – trénovanie (numpy)", "src/train_nn.py"),
    }
    for k, v in rep.items():
        body = body.replace(k, v)
    script = ("const ANNUAL = " + json.dumps(ann) + ";\nconst W = " + json.dumps(nn) + ";\nconst D = " + json.dumps(d) + ";\n" + PREDICT_JS + "\n" + STORY_JS)
    return page("Podnájom alebo hypotéka? Málaga", body, script)


HANDLERS_JS = r"""
// ---- 2: majetok pre zvolený rok ----
$('cgo').onclick = () => {
  const y = Math.round(+$('cy').value), price = +$('cp').value;
  let H = Math.round(+$('ch').value);
  if (!(y >= 1950 && y + 1 <= YMAX) || !full(y)) { $('cout').innerHTML = '<div class="note">Počiatočný rok musí byť medzi 1950 a ' + (YMAX - 1) + '.</div>'; return; }
  const warn = H > YMAX - y ? '<div class="note">Horizont bol skrátený na ' + (YMAX - y) + ' rokov (dáta končia rokom ' + YMAX + ').</div>' : '';
  H = Math.min(Math.max(H, 1), YMAX - y);
  const a = actual(y, H)[H - 1], d = a.defl, g = [];
  for (let k = 1; k <= H; k++) g.push(A[y + k].g);
  const won = a.buyer > a.renter;
  $('cout').innerHTML = `<p class="cap">Vstupy z dát: rast cien bytov ${(geo(g) * 100).toFixed(1)} % ročne (priemer ${y + 1}–${y + H}), sadzba hypotéky ${(Math.max(A[y].lt / 100 + 0.015, 0.01) * 100).toFixed(1)} %, výnos z nájmu v roku ${y} ${(A[y].ry * 100).toFixed(1)} %.</p>
   <div class="tw"><table><tr><th>Majetok po ${H} rokoch</th><th>Scenár A · podnájom</th><th>Scenár B · hypotéka</th><th>Rozdiel (B − A)</th></tr>
   <tr><td>v eurách roku ${y + H}</td><td>${eur(a.renter * price)}</td><td>${eur(a.buyer * price)}</td><td>${eur((a.buyer - a.renter) * price)}</td></tr>
   <tr><td>v eurách roku ${y} (bez inflácie)</td><td>${eur(a.renter / d * price)}</td><td>${eur(a.buyer / d * price)}</td><td>${eur((a.buyer - a.renter) / d * price)}</td></tr></table></div>
   <p class="verdict">Skutočne vyhral: ${won ? 'hypotéka' : 'podnájom'}</p>${warn}`;
};

// ---- 5: jeden rok podrobne ----
$('ygo').onclick = () => {
  const y = Math.round(+$('yy').value);
  let H = Math.round(+$('yh').value);
  if (!(y >= 1950 && y + 1 <= YMAX) || !full(y)) { $('yout').innerHTML = '<div class="note">Počiatočný rok musí byť medzi 1950 a ' + (YMAX - 1) + '.</div>'; return; }
  H = Math.min(Math.max(H, 1), YMAX - y);
  const a = actual(y, H)[H - 1], won = a.buyer > a.renter;
  const i1 = knownInputs(y, 0), i2 = knownInputs(y, 0.5);
  const e1 = estimateAdv(i1, H) > 0, e2 = estimateAdv(i2, H) > 0, pn = netProb(i1, H);
  const ans = b => b ? 'hypotéka' : 'podnájom', mark = b => b === won ? '✔ správne' : '✘ nesprávne';
  const f = v => (v * 100).toFixed(1) + ' %';
  $('yout').innerHTML = `<p>Model v roku ${y} poznal len dáta do roku ${y}. Z posledných 20 rokov odhadol: rast cien ${f(i1.house_growth)}, rast nájmov ${f(i1.rent_growth)}, výnos akcií ${f(i1.equity_return)} ročne; výnos z nájmu ${f(i1.gross_yield)}, sadzba hypotéky ${f(i1.mortgage_rate)}.</p>
   <div class="tw"><table><tr><th>Kto</th><th>Odpoveď pre horizont ${H} rokov</th><th></th></tr>
   <tr><td>Skutočnosť (dáta ${y + 1}–${y + H})</td><td><b>${ans(won)}</b></td><td></td></tr>
   <tr><td>1 · Odhad z histórie</td><td>${ans(e1)}</td><td>${mark(e1)}</td></tr>
   <tr><td>2 · S návratom k priemeru</td><td>${ans(e2)}</td><td>${mark(e2)}</td></tr>
   <tr><td>3 · Neurónová sieť</td><td>${ans(pn > 0.5)} (P(hypotéka) = ${pc(pn)})</td><td>${mark(pn > 0.5)}</td></tr></table></div>`;
};

// ---- 5: celé vyhodnotenie ----
$('ego').onclick = () => {
  const rows = [];
  for (const H of [10, 20, 30]) {
    let n = 0, buy = 0, e1 = 0, e2 = 0, e3 = 0;
    for (let y = 1950; y + H <= YMAX; y++) {
      if (!full(y)) continue;
      const a = actual(y, H)[H - 1], won = a.buyer > a.renter, inp = knownInputs(y, 0);
      n++; buy += won; e1 += (estimateAdv(inp, H) > 0) === won; e2 += (estimateAdv(knownInputs(y, 0.5), H) > 0) === won; e3 += (netProb(inp, H) > 0.5) === won;
    }
    rows.push(`<tr><td><b>${H} rokov</b></td><td>${n}</td><td>${pc(buy / n)}</td><td>${pc(1 - buy / n)}</td><td><b>${pc(e1 / n)}</b></td><td><b>${pc(e2 / n)}</b></td><td>${pc(e3 / n)}</td></tr>`);
  }
  $('eout').innerHTML = '<div class="tw"><table><tr><th>Horizont</th><th>Počiatočných rokov</th><th>Vždy hypotéka</th><th>Vždy podnájom</th><th>1 · Odhad z histórie</th><th>2 · S návratom k priemeru</th><th>3 · Neurónová sieť</th></tr>' + rows.join('') + '</table></div>';
};
$('cgo').click();
"""

CALC_CORE = CALC_JS.split("// ---- A: majetok")[0]
STORY_JS = r"""
const $ = id => document.getElementById(id);

// ---------- výpočty a nástroje v kapitolách 2 a 5 ----------
(function () {
""" + CALC_CORE + """
""" + HANDLERS_JS + r"""
})();

// ---------- 3: grafy dát ----------
(function () {
  const S = R.series, L = R.series_long;
  line('d1', S.months, [{label:'Valor tasado, Málaga (€/m²)', data:S.hp_ma_eur_m2, borderColor:COL.buy}], {ytitle:'€/m²'});
  line('d2', S.months, [{label:'Euribor 12M (%)', data:S.euribor, borderColor:COL.rent}, {label:'Sadzba nových hypoték (%)', data:S.mir_es, borderColor:COL.buy}], {ytitle:'% ročne'});
  line('d3', L.years, [{label:'Rast cien bytov', data:L.housing_capgain.map(v=>v*100), borderColor:COL.buy}, {label:'Výnos akcií', data:L.eq_tr.map(v=>v*100), borderColor:COL.rent}, {label:'Výnos 10-r. dlhopisov', data:L.ltrate, borderColor:COL.mut, borderDash:[5,4]}], {ytitle:'% ročne'});
  line('d4', L.years, [{label:'Výnos z nájmu', data:L.rent_yield.map(v=>v*100), borderColor:COL.buy}], {ytitle:'% ceny bytu ročne'});
})();

// ---------- 4: kalibrácia siete (vytvorí sa po rozbalení) ----------
(function () {
  let done = false;
  $('caldet').addEventListener('toggle', () => {
    if (!$('caldet').open || done) return; done = true;
    new Chart($('cal'), {type:'line', data:{labels:W.calibration.map(c=>c.predicted.toFixed(2)), datasets:[
      {label:'Skutočná početnosť', data:W.calibration.map(c=>c.observed), borderColor:COL.buy, pointRadius:4},
      {label:'Dokonalá kalibrácia', data:W.calibration.map(c=>c.predicted), borderColor:COL.mut, borderDash:[5,4], pointRadius:0}]},
      options:{animation:false, scales:{x:{title:{display:true,text:'Predpovedaná pravdepodobnosť, že vyhrá kúpa'}},y:{min:0,max:1}}}});
  });
})();

// ---------- 5: graf a pás vyhodnotenia ----------
(function () {
  const WF = R.walkforward.rows; let chart;
  function drawWF(H) {
    const rows = WF[H];
    const cell = (buy, ok) => `<i style="display:inline-block;width:11px;height:11px;margin:1px;background:${buy?COL.buy:COL.rent};font-size:9px;line-height:11px;color:#fff;text-align:center;font-style:normal">${ok?'':'✕'}</i>`;
    const lines = [['Skutočnosť', r=>[r[1], true]], ['1 · Odhad z histórie', r=>[r[2], r[2]===r[1]]], ['2 · S návratom k priemeru', r=>[r[5], r[5]===r[1]]], ['3 · Neurónová sieť', r=>[r[3], r[3]===r[1]]]];
    $('wfstrip').innerHTML = '<div class="tw" style="overflow-x:auto;white-space:nowrap"><div class="cap">' + rows[0][0] + ' → ' + rows[rows.length-1][0] + ' (rok nákupu)</div>' +
      lines.map(([n,f]) => '<div><span style="display:inline-block;width:170px;font-size:.85rem">'+n+'</span>' + rows.map(r => { const [b, ok] = f(r); return cell(b, ok); }).join('') + '</div>').join('') + '</div>';
    if (chart) chart.destroy();
    chart = new Chart($('wfbar'), {type:'bar', data:{labels:rows.map(r=>r[0]), datasets:[{label:'Výhoda hypotéky (reálne)', data:rows.map(r=>r[6]), backgroundColor:rows.map(r=>r[6]>0?COL.buy:COL.rent)}]},
      options:{animation:false, plugins:{legend:{display:false}}, scales:{y:{title:{display:true,text:'Hypotéka − podnájom, podiel ceny'}}, x:{ticks:{maxTicksLimit:14}}}}});
  }
  $('wfh').onchange = e => drawWF(e.target.value);
  drawWF('10');
})();

// ---------- 6: poradca ----------
(function () {
  const eur = v => Math.round(v).toLocaleString('sk-SK') + ' €';
  $('go').onclick = () => {
    const price = +$('price').value, dep = +$('dep').value, inc = +$('inc').value;
    const warn = [];
    const buyCost = $('u35').value === '1' ? 0.065 : 0.10;
    let ltv = 1 - (dep - buyCost * price) / price;          // úspory pokryjú akontáciu A náklady pri kúpe; zvyšok ceny je úver
    if (ltv > 0.9) { warn.push('Vaše úspory sú pod 10 % akontácie plus poplatky; LTV bolo obmedzené na 90 %.'); ltv = 0.9; }
    if (ltv < 0.5) { warn.push('Akontácia presahuje 50 % ceny; LTV bolo obmedzené na 50 % (tréningový rozsah).'); ltv = 0.5; }
    const yrs = Math.min(30, Math.max(2, Math.round(+$('yrs').value)));
    const x = [yrs, ltv, +$('yld').value / 100, buyCost, +$('hg').value / 100, +$('rg').value / 100, +$('eq').value / 100, +$('rate').value / 100];
    const r = predict(W, x);
    const i = x[7] / 12, n = 30 * 12;
    const pay = price * ltv * (i / (1 - Math.pow(1 + i, -n)));
    const dsti = pay / inc;
    if (dsti > 0.40) warn.push('Splátka tvorí ' + (dsti * 100).toFixed(0) + ' % čistého príjmu. Projekt predpokladá dostatočný príjem, no overte si dostupnosť úveru.');
    const p = r.pBuyWins, gap = r.gap * price;
    const verdict = p > 0.6 ? 'Hypotéka vás pravdepodobne nechá bohatším' : p < 0.4 ? 'Podnájom a investovanie vás pravdepodobne nechá bohatším' : 'Príliš tesné na rozhodnutie';
    $('out').innerHTML = `<div class="verdict">${verdict}</div>
     <p>Pravdepodobnosť, že po ${yrs} rokoch vyhrá hypotéka: <b>${(p * 100).toFixed(0)} %</b></p>
     <div class="bar"><i style="width:${p * 100}%"></i></div><p class="cap">Oranžová = hypotéka, modrá = podnájom a investovanie</p>
     <p>Očakávaný rozdiel majetku (kupujúci − nájomník): <b>${gap >= 0 ? '+' : '−'}${eur(Math.abs(gap))}</b> (nominálne, na konci).</p>
     <p class="cap">Úver: ${eur(price * ltv)} pri LTV ${(ltv * 100).toFixed(0)} %, mesačná splátka ≈ ${eur(pay)} (${(dsti * 100).toFixed(0)} % čistého príjmu).</p>
     ${warn.map(w => '<div class="note">' + w + '</div>').join('')}`;
  };
})();

// ---------- 7: Málaga ----------
(function () {
  const S = R.series, E = R.ES;
  line('c1', S.months, [
    {label:'Ceny bytov v Málage (MIVAU)', data:S.hp_ma, borderColor:COL.buy},
    {label:'Nájomné (HICP)', data:S.rent_es, borderColor:COL.rent},
    {label:'MSCI World v EUR (odhad s dividendami)', data:S.msci, borderColor:COL.mut, borderDash:[5,4]}], {ytitle:'Index, prvý mesiac = 100'});
  line('c4', S.months, [{label:'Valor tasado, Málaga (€/m²)', data:S.hp_ma_eur_m2, borderColor:COL.buy}], {ytitle:'€/m²'});
  const hs = Object.keys(E.fixed.winshare);
  new Chart($('c2'), {type:'bar', data:{labels:hs.map(h=>h+' r.'), datasets:[
    {label:'Fixná hypotéka', data:hs.map(h=>E.fixed.winshare[h]*100), backgroundColor:COL.buy},
    {label:'Variabilná (Euribor)', data:hs.map(h=>E.variable.winshare[h]*100), backgroundColor:COL.rent}]},
    options:{animation:false, scales:{y:{min:0,max:100,title:{display:true,text:'% mesiacov nákupu, v ktorých vyhráva kúpa'}}}}});
  const b10 = E.fixed.by_start['10'], v10 = E.variable.by_start['10'];
  line('c3', b10.map(x=>x[0]), [
    {label:'Fixná', data:b10.map(x=>x[1]), borderColor:COL.buy},
    {label:'Variabilná', data:v10.map(x=>x[1]), borderColor:COL.rent}], {ytitle:'Kupujúci − nájomník, podiel ceny'});
})();
"""


open(os.path.join(SITE, "index.html"), "w", encoding="utf-8").write(story_page())
print("zapísané index.html")
