# Plik produktow dla Ceneo (format Ceneo XML, offers version="1").
# Dane czytane z gotowych stron ofert podgladu (nazwa, cena, dostepnosc, EAN, producent jak na stronie)
# oraz z produkty.json (zdjecia, opis). Skrypt niczego poza ceneo.xml nie zapisuje.
# Uzycie: python ceneo_xml.py [--z-brakiem] [--nowy-sklep]
#   --z-brakiem : dolacza tez produkty "Brak w magazynie"
#   --nowy-sklep: adresy ofert w strukturze nowego sklepu (https://treg.pl/<slug>/) - DOPIERO po uruchomieniu nowej strony.
# Domyslnie (tryb przejsciowy, do startu nowej strony): Ceneo sprawdza adresy ofert, a nowych adresow na zywym treg.pl
# jeszcze nie ma (404). Dlatego oferta trafia do pliku tylko wtedy, gdy ten sam produkt jest na zywym treg.pl
# (mapa NA_ZYWO ponizej), jest tam dostepny, ma te sama cene i jego strona odpowiada kodem 200 - wtedy url = adres
# z zywego treg.pl. Pozostale oferty sa pomijane (lista na koncu wydruku). Dane zywego sklepu: WooCommerce Store API.
import json, re, sys, time, html as H
from xml.sax.saxutils import escape, quoteattr

SKLEP = 'https://treg.pl/'                               # docelowe adresy ofert
ZDJ = 'https://wylinka-podglad.pl/treg-koncepcja/img/p/'  # zapas: webp z podgladu
# Zdjecia dla Ceneo w JPG/PNG: te same pierwsze zdjecia galerii co na podgladzie (zdjecia[n] = galeria[n-1]),
# w pelnym rozmiarze z serwera klienta (aquaholm.pl, ten sam wlasciciel), bo Ceneo nie gwarantuje obslugi WebP.
SRC = json.load(open('oferty_zrodlo.json', encoding='utf-8'))['oferty']
def zdjecia(p):
    g = SRC[str(p['id'])]['galeria']
    out = []
    for z in p['zdjecia']:
        if 0 < z['n'] <= len(g): out.append(re.sub(r'-\d+x\d+(\.(?:jpe?g|png))$', r'\1', g[z['n'] - 1][0], flags=re.I))
        else: out.append(ZDJ + z['d'][0])
    return out
WYJ = 'ceneo.xml'
Z_BRAKIEM = '--z-brakiem' in sys.argv
NOWY_SKLEP = '--nowy-sklep' in sys.argv

# slug podgladu -> ID produktu na zywym treg.pl (ten sam model, seria, moc i grupa; dopasowanie po nazwie i kodzie
# producenta, np. tq1gapv8000 = Top Quality 6 KM 1 grupa). Wanny na zywym treg.pl to inne oznaczenia modeli (T01-T14)
# i inne ceny, wiec ich nie laczymy. Pozycja wchodzi do pliku tylko po pozytywnej kontroli na zywo (cena, stan, HTTP 200).
NA_ZYWO = {
    'bieznia-apv8000-top-quality-6-km': 17472,
    'bieznia-apv8000-premium-line-6-km': 17468,
    'bieznia-apv8000-futura-prestige-6km': 16886,
    'bieznia-apv6000-s': 16091,
    'bieznia-apv6000-z-zestawem-dodatkow': 16071,
    'bieznia-apv5000-s': 16055,
    'bieznia-apv5000-z-zestawem-dodatkow': 16036,
    'pas-piersiowy-do-pomiaru-tetna': 19207,
}
UA = {'User-Agent': 'Mozilla/5.0 (compatible; treg-ceneo-feed)'}

def zywy_sklep():
    import requests
    out, page = {}, 1
    while True:
        r = requests.get(f'{SKLEP}wp-json/wc/store/v1/products?per_page=100&page={page}', headers=UA, timeout=60)
        r.raise_for_status()
        d = r.json()
        for x in d: out[x['id']] = x
        if len(d) < 100: return out
        page += 1; time.sleep(1)

def adres_na_zywo(slug, cena, zywe, cache={}):
    # zwraca (url, None) albo (None, powod)
    import requests
    pid = NA_ZYWO.get(slug)
    if not pid: return None, 'brak tego produktu na zywym treg.pl'
    x = zywe.get(pid)
    if not x: return None, f'produkt {pid} zniknal z zywego treg.pl'
    if not (x.get('is_in_stock') and x.get('is_purchasable')): return None, f'na zywym treg.pl niedostepny ({pid})'
    zl = int(x['prices']['price']) / 10 ** x['prices']['currency_minor_unit']
    if abs(zl - float(cena)) > 0.005: return None, f'inna cena na zywym treg.pl ({zl:.2f} zl, {pid})'
    url = x['permalink']
    if url not in cache:
        r = requests.get(url, headers=UA, timeout=60, allow_redirects=True)
        s = r.content.decode('utf-8', 'replace')
        h1 = re.search(r'<h1[^>]*product_title[^>]*>(.*?)</h1>', s, re.S)
        prod = re.search(r'Producent\s*</td>\s*<td[^>]*>(.*?)</td>', s, re.S)
        cache[url] = (r.status_code, r.url, czysty(h1.group(1)) if h1 else '', czysty(prod.group(1)) if prod else '')
        time.sleep(0.6)
    st, kon, tytul, producent = cache[url]
    if st != 200: return None, f'strona na zywym treg.pl zwraca {st} ({url})'
    if not tytul: return None, f'brak tytulu produktu na stronie ({url})'
    # nazwa i producent dokladnie jak na stronie treg.pl, do ktorej prowadzi url (bez nazw z aquaholm.pl)
    return dict(url=kon, name=tytul, producent=producent), None

# Ceneo avail: 1 = dostepny (wysylka do 24 h), 3 = do 3 dni, 7 = do tygodnia, 14 = powyzej tygodnia, 90 = na zamowienie, 99 = brak informacji
def avail(txt, schema):
    if schema.endswith('InStock'): return '1'
    m = re.search(r'Czas realizacji:\s*(\d+)\s*dni', txt or '')
    if m:
        d = int(m.group(1))
        return '1' if d <= 1 else '3' if d <= 3 else '7' if d <= 7 else '14'
    if 'zamówienie' in (txt or ''): return '90'
    return None   # brak w magazynie

KAT = {'bieznia': 'Sport i rekreacja/Fitness/Bieżnie',
       'wanna': 'Dom i wnętrze/Łazienka/Wanny/Wanny z hydromasażem',
       'akcesorium': 'Sport i rekreacja/Fitness/Akcesoria do bieżni'}

def ean_ok(e):
    if not e or not re.fullmatch(r'\d{13}', e): return False
    s = sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(e[:12]))
    return (10 - s % 10) % 10 == int(e[12])

def czysty(t):
    t = H.unescape(re.sub(r'<[^>]+>', ' ', t or ''))
    return re.sub(r'\s+', ' ', t).strip()

def kod(sku, p):   # kod producenta tylko gdy sensowny (bez numeru wpisu i bez technicznych SKU wariantow APV8000-5-1-...)
    sku = H.unescape(sku or '').replace('×', 'x')
    if not sku or sku == str(p['id']) or re.fullmatch(r'APV8000(-\d+)+', sku): return ''
    return sku

# opis jak na stronie oferty: sam tekst (naglowki, akapity, listy, wiersze tabeli parametrow), bez promocji i dopiskow
from bs4 import BeautifulSoup
POMIN = re.compile(r'^(Czekasz|Zamów wannę z 30|\*wanny dostępne|Filmy?$|Galeria|Szanowny Kliencie|Przed dokonaniem zakupu|Zobacz|Zwiń)|\d[\d ]* zł', re.I)
MAX_OPIS = 6000
def opis_strony(s, p):
    d = BeautifulSoup(s, 'html.parser').select_one('div.opis')
    out = []
    if d:
        for e in d.find_all(['h3', 'p', 'li', 'tr']):
            if e.name in ('p', 'h3') and e.find_parent(['li', 'tr']): continue
            t = ': '.join(x.get_text(' ', strip=True) for x in e.find_all(['th', 'td'])) if e.name == 'tr' else e.get_text(' ', strip=True)
            t = re.sub(r'\s+', ' ', t).replace(' :', ':').strip()
            if t and not POMIN.search(t) and t not in out: out.append(t)
    if not out: out = [czysty(x) for x in p.get('opis') or []] + [czysty(x) for x in p.get('wyroznienia') or []]
    txt, n = [], 0
    for t in out:
        if n + len(t) > MAX_OPIS: break
        txt.append(t); n += len(t) + 1
    return '\n'.join(txt)

def cdata(t): return '<![CDATA[' + t.replace(']]>', ']]]]><![CDATA[>') + ']]>'

P = json.load(open('produkty.json', encoding='utf-8'))
oferty, pominiete, eany = [], [], {}
bez_zywego = []
ZYWE = None if NOWY_SKLEP else zywy_sklep()
for p in P:
    s = open(p['slug'] + '/index.html', encoding='utf-8').read()
    ld = [json.loads(m) for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)]
    pr = next(g for x in ld for g in x.get('@graph', [x]) if g.get('@type') == 'Product')
    d = re.search(r'<p class="dost[^"]*">(.*?)</p>', s, re.S)
    d = czysty(d.group(1)) if d else ''
    av = avail(d, pr['offers']['availability'])
    if av is None and not Z_BRAKIEM:
        pominiete.append((p['id'], p['slug'])); continue
    ean = pr.get('gtin13')
    # domyslnie nazwa i producent ze strony podgladu = strona nowego treg.pl (url w trybie --nowy-sklep)
    zyw = dict(url=SKLEP + p['slug'] + '/', name=czysty(pr['name']), producent=pr['brand']['name'])
    if not NOWY_SKLEP:
        zyw, powod = adres_na_zywo(p['slug'], pr['offers']['price'], ZYWE)
        if not zyw:
            bez_zywego.append((p['id'], p['slug'], powod)); continue
    oferty.append(dict(id=str(p['id']), url=zyw['url'], price=f"{float(pr['offers']['price']):.2f}",
                       avail=av or '99', stock=None if av else '0', cat=KAT[p['typ']], name=zyw['name'],
                       imgs=zdjecia(p), desc=opis_strony(s, p),
                       producent=zyw['producent'],
                       # Feed treg.pl bez EAN i kodu producenta: te dane na podgladzie sa przejete z aquaholm.pl i powoduja
                       # laczenie ofert treg.pl z aquaholm/apvsport w jedna karte Ceneo (decyzja klienta 01.12). Niczego nie zmyslamy.
                       kod='', ean=None))

# EAN powtorzony w kilku produktach = blad danych, nie wysylamy
from collections import Counter
ile = Counter(o['ean'] for o in oferty if o['ean'])
for o in oferty:
    if o['ean'] and ile[o['ean']] > 1: o['ean'] = None

L = ['<?xml version="1.0" encoding="UTF-8"?>',
     '<offers xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="1">',
     '<group name="other">']
for o in oferty:
    at = f'id={quoteattr(o["id"])} url={quoteattr(o["url"])} price="{o["price"]}" avail="{o["avail"]}" basket="0"'
    if o['stock'] is not None: at += f' stock="{o["stock"]}"'
    L.append(f'<o {at}>')
    L.append(f'<cat>{cdata(o["cat"])}</cat>')
    L.append(f'<name>{cdata(o["name"])}</name>')
    L.append('<imgs>' + f'<main url={quoteattr(o["imgs"][0])}/>' + ''.join(f'<i url={quoteattr(u)}/>' for u in o['imgs'][1:]) + '</imgs>')
    L.append(f'<desc>{cdata(o["desc"])}</desc>')
    a = [('Producent', o['producent'])] if o['producent'] else []
    if o['kod']: a.append(('Kod_producenta', o['kod']))
    if o['ean']: a.append(('EAN', o['ean']))
    L.append('<attrs>' + ''.join(f'<a name="{n}">{cdata(v)}</a>' for n, v in a) + '</attrs>')
    L.append('</o>')
L += ['</group>', '</offers>', '']
open(WYJ, 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
print(f'{WYJ}: {len(oferty)} ofert ({"nowy sklep" if NOWY_SKLEP else "tryb przejsciowy: adresy z zywego treg.pl"}), pominiete (brak w magazynie): {len(pominiete)}')
for i, sl in pominiete: print('  -', i, sl)
if bez_zywego:
    print(f'pominiete do startu nowej strony (brak dzialajacego odpowiednika na zywym treg.pl): {len(bez_zywego)}')
    for i, sl, pw in bez_zywego: print('  -', i, sl, '|', pw)
for o in oferty: print('  +', o['id'], o['price'], o['url'], '|', o['name'], '|', o['producent'])
