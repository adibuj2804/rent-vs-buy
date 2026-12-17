"""Vygeneruje statický web (site/*.html) po slovensky. Dáta a kód sú vložené priamo do stránok,
takže fungujú aj po otvorení zo súboru."""
import json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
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


CSS = open(os.path.join(HERE, "templates", "vzhlad.css"), encoding="utf-8").read()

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

    body = open(os.path.join(HERE, "templates", "obsah.html"), encoding="utf-8").read()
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
