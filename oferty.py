# Karty produktow jako uporzadkowane kopie ofert z aquaholm.pl (prosba klienta 28.11.2026):
# ta sama kolejnosc elementow co w sklepie klienta, pelny oryginalny opis (tylko formatowanie i literowki),
# wszystkie zdjecia galerii, filmy, rysunki techniczne, podobne produkty jak u klienta.
# Zrodlo: oferty_zrodlo.json (strony produktow aquaholm.pl pobrane 28.11.2026, parser: _src/wyciag.py),
# obrazy: _src/aq2811/raw -> img/o (WebP, bez powiekszania).
import json, os, re, html as H
from bs4 import BeautifulSoup, NavigableString, Tag

E = H.escape
Z = json.load(open('oferty_zrodlo.json', encoding='utf-8'))
O = {int(k): v for k, v in Z['oferty'].items()}
KOLEJNOSC = Z['kolejnosc_sklep']          # /sklep/ aquaholm.pl
KOL_WANNY = Z['kolejnosc_wanny']          # /kategoria-produktu/wanny/
KOL_BIEZNIE = Z['kolejnosc_bieznie']      # /kategoria-produktu/bieznie-elektryczne-do-biegania-i-chodzenia/
PERM = {v['url']: k for k, v in O.items()}
RAW = '_src/aq2811/raw/'
MAPA = json.load(open('_src/aq2811/raw_mapa.json', encoding='utf-8')) if os.path.exists('_src/aq2811/raw_mapa.json') else {}
OBR = json.load(open('img/o/obrazy.json', encoding='utf-8')) if os.path.exists('img/o/obrazy.json') else {}

# --- obrazy: WebP w natywnym rozmiarze (maks. 1600 px), miniatury galerii 160 px
def obraz(url, miniatura=False):
    k = url + ({True: '#t', False: '', 'm': '#m'}[miniatura])
    if k in OBR: return OBR[k]
    from PIL import Image
    src = RAW + MAPA[url]
    im = Image.open(src)
    if getattr(im, 'is_animated', False): im.seek(0)
    im = im.convert('RGBA') if im.mode in ('RGBA', 'LA', 'P') else im.convert('RGB')
    if im.mode == 'RGBA' and im.getextrema()[3][0] == 255: im = im.convert('RGB')
    w, h = im.size
    cel = {True: 160, False: min(w, 1600), 'm': min(w, 560)}[miniatura]
    if cel < w: im = im.resize((cel, round(h * cel / w)), Image.LANCZOS)
    n = os.path.splitext(MAPA[url])[0] + {True: '-t', False: '', 'm': '-m'}[miniatura] + '.webp'
    os.makedirs('img/o', exist_ok=True)
    im.save('img/o/' + n, 'WEBP', quality=84 if miniatura is False else 80, method=6)
    OBR[k] = (n, im.size[0], im.size[1])
    return OBR[k]

def zapisz_obrazy():
    json.dump(OBR, open('img/o/obrazy.json', 'w', encoding='utf-8'), indent=0)

# --- nazwy: oryginalny tytul klienta uporzadkowany (nazwa + dopisek z cechami)
DUZE = {'LED', 'RGB', 'USB', 'TFT', 'LCD', 'FM', 'TUV', 'CE', 'AC', 'UV', 'SB', 'PL', 'ENG', 'KM', 'II', 'RRSO', 'BLIK', 'LED,', 'RGB,'}
NAZWY_W = {'ANDROID': 'Android', 'AQUAHOLM': 'Aquaholm', 'APVSPORT': 'APVsport', 'BLUETOOTH': 'Bluetooth', 'KINOMAP': 'Kinomap',
           'ZWIFT': 'Zwift', 'FITSHOW': 'FitShow', 'PREMIUM': 'Premium', 'LINE': 'Line', 'FUTURA': 'Futura', 'PRESTIGE': 'Prestige',
           'TOP': 'Top', 'QUALITY': 'Quality', 'PRO': 'Pro', 'SAFE': 'Safe', 'PAYPO': 'PayPo', 'ROHS': 'RoHS', 'AMBIENTE': 'Ambiente'}
def zdanie(t):
    """WIELKIE LITERY -> zwykle zdanie, skroty i nazwy wlasne zostaja."""
    sl = re.split(r'(\s+|[,/()+])', t)
    wy = []
    for s in sl:
        g = re.sub(r'[^\wąćęłńóśźżĄĆĘŁŃÓŚŹŻ]', '', s)
        if not g: wy.append(s); continue
        if re.search(r'\d', g) or g in DUZE or g in ('V', 'W', 'Hz', 'HP', 'PE', 'A'): wy.append(s); continue
        if g.upper() in NAZWY_W: wy.append(s.replace(g, NAZWY_W[g.upper()])); continue
        wy.append(s.lower())
    t = ''.join(wy).strip()
    m = re.search(r'[a-ząćęłńóśźż]', t)
    if m and not re.match(r'^\W*\d', t[:m.start()]) and t[:m.start()].strip(' >–-') == '':
        t = t[:m.start()] + t[m.start()].upper() + t[m.start() + 1:]
    return t

def caps(t):
    lit = re.sub(r'[^A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]', '', t)
    return len(lit) >= 6 and sum(c.isupper() for c in lit) / len(lit) > .7

def jednostki(t):
    t = re.sub(r'(\d)\s*[xX×]\s*(\d)', r'\1 x \2', t)
    t = re.sub(r'(\d)(cm|mm|kg|KM|W|V|zł|km/h|l|Hz)(?![\wąćęłńóśźż])', r'\1 \2', t)
    t = re.sub(r'(\d)\s?szt\.', r'\1 szt.', t)
    return t

def nazwa_oferty(o):
    n = re.sub(r'\s+', ' ', o['nazwa']).strip()
    n = re.sub(r'\.*\s*Czas realizacji: \d+ dni', '', n).strip(' .')
    n = re.sub(r'^\d grupa\s+', '', n, flags=re.I)
    m = re.match(r'(.*?)\s+(\d{3})cm x (\d{2,3})cm x (\d{2})cm\s*(.*)$', n)
    if 'hydromasa' in n and m:                                      # wanny
        glowna, L, W, Hh, cechy = m.groups()
        glowna = glowna.replace('PREMIUM LINE', 'Premium Line')
        km = re.search(r'\b(\d{4}S)\b', glowna)
        if km: glowna = glowna.replace(' ' + km.group(1), '') + ' ' + km.group(1)
        cechy = zdanie(cechy.replace('NOWOŚĆ!', '').strip(' ,')).replace('dysze obrotowe bluetooth', 'dysze obrotowe, Bluetooth').replace('Dysze obrotowe bluetooth', 'Dysze obrotowe, Bluetooth')
        cechy = cechy.replace('Dysze obrotowe Bluetooth', 'Dysze obrotowe, Bluetooth')
        return f'{glowna} {L} x {W} x {Hh} cm', cechy[:1].lower() + cechy[1:] if not cechy.startswith(('Bluetooth', 'USB')) else cechy
    if o['id'] in (20739, 20530, 20522):
        return {20739: ('Mata wygłuszająca APVsport pod bieżnię', 'model APV8000 oraz inny sprzęt sportowy'),
                20530: ('Pas piersiowy telemetryczny do pomiaru tętna', ''),
                20522: ('Zestaw dodatków do bieżni APV8000', 'masażer, twister, 2 hantle, rama do robienia brzuszków z gąbkami, mata pod bieżnię, olej silikonowy')}[o['id']]
    m = re.search(r'model APV8000,? SERIA ([A-Z ]+?) (\d)KM, pas biegowy (\d+)x(\d+)cm', n)
    if m:                                                           # APV8000
        seria = zdanie(m.group(1)).title().replace('Line', 'Line')
        g = f'Elektryczna bieżnia do biegania i chodzenia APV8000 {seria} {m.group(2)} KM'
        if n.startswith('WERSJA KOMERCYJNA'): return n, ''   # klient 28.11 22:10: tytul 1:1 jak na aquaholm.pl
        return g, f'pas biegowy {m.group(3)} x {m.group(4)} cm'
    m = re.match(r'APVsport Bieżnia elektryczna do biegania i chodzenia (APV\d+(?: S)?), (.*)$', n)
    if m:
        reszta = jednostki(m.group(2)).replace('ANDROID', 'Android').replace('10.1 cala', '10,1 cala').replace(' PROMOCJA! –', ':').replace('wyposażenie masażer', 'wyposażenie: masażer')
        return f'Bieżnia elektryczna do biegania i chodzenia APVsport {m.group(1)}', reszta
    return n, ''

# --- opis: oryginalny HTML klienta -> uporzadkowane bloki
POPRAWKI = [('obciążęnie', 'obciążenie'), ('tą serię', 'tę serię'), ('facebooka', 'Facebooka'), ('m. in.', 'm.in.'), ('do bieżni do bieżni', 'do bieżni'),
            ('IPhonem', 'iPhone’em'), ('Koloroterapia powszechnie wykorzystuje się', 'Koloroterapię powszechnie wykorzystuje się'),
            ('odporny przed uszkodzeniami', 'odporny na uszkodzenia'), ('wykonana z stali', 'wykonana ze stali'), ('nie uwierające', 'nieuwierające')]
def tekst_popraw(t):
    t = t.replace('\xa0', ' ').replace('″', '″')
    for a, b in POPRAWKI: t = t.replace(a, b)
    t = jednostki(t)
    t = re.sub(r'(\d)\.(\d)(?=\s?(?:″|"|cala|cali))', r'\1,\2', t)
    t = re.sub(r',(?=[^\d\s])', ', ', t)
    t = re.sub(r'\s+([.,!?;:)])', r'\1', t)
    t = re.sub(r'\(\s+', '(', t)
    t = re.sub(r'[ \t]{2,}', ' ', t)
    return t

YT_TYT = {}
def tokeny(el, fmt, out):
    for c in el.children:
        if isinstance(c, NavigableString):
            if c.__class__.__name__ in ('Comment', 'Doctype'): continue
            s = str(c).replace('\n', ' ')
            if s: out.append(('t', s, frozenset(fmt)))
            continue
        if not isinstance(c, Tag): continue
        n = c.name
        if n == 'br': out.append(('br',)); continue
        if n == 'img':
            out.append(('img', c.get('src', ''), c.get('width'))); continue
        if n == 'iframe':
            m = re.search(r'embed/([\w-]{11})', c.get('src', ''))
            if m: out.append(('yt', m.group(1), c.get('title', ''))); continue
        if n in ('p', 'div') and out: out.append(('br',))
        f = set(fmt)
        if n in ('strong', 'b'): f.add('b')
        if n in ('del', 's'): f.add('del')
        if n in ('em', 'i'): f.add('i')
        st = c.get('style', '') or ''
        if re.search(r'color:\s*#(?:ff0000|e10000|f00\b)', st, re.I): f.add('red')
        if n == 'a' and c.get('href'): f = {x for x in f if not x.startswith('a=')}; f.add('a=' + c['href'])
        tokeny(c, f, out)
        if n in ('p', 'div'): out.append(('br',))

def linia_html(toks, sl_url):
    """tokeny tekstu jednej linii -> (html, tekst, cala_pogrubiona, czerwona)"""
    czesci = []; txt = ''; bold_txt = ''; red = False
    for _, s, f in toks:
        txt += s
        if 'b' in f: bold_txt += s
        if 'red' in f: red = True
        czesci.append((s, f))
    # sklej sasiednie fragmenty o tym samym formacie
    sc = []
    for s, f in czesci:
        if sc and sc[-1][1] == f: sc[-1] = (sc[-1][0] + s, f)
        else: sc.append((s, f))
    wy = ''
    for s, f in sc:
        s = tekst_popraw(s)
        h = E(s)
        if 'b' in f and s.strip(): h = re.sub(r'^(\s*)(.*?)(\s*)$', r'\1<strong>\2</strong>\3', h, flags=re.S)
        if 'del' in f and s.strip(): h = f'<del>{h}</del>'
        a = [x for x in f if x.startswith('a=')]
        if a:
            href = a[0][2:]
            if href in PERM and PERM[href] in sl_url:
                sl, nz = sl_url[PERM[href]]
                href = '../' + sl + '/'
                if 'aquaholm.pl' in s: h = E(nz)
            elif 'aquaholm.pl' in href: h = re.sub(r'\s*\|\s*aquaholm\.pl', '', h)
            h = f'<a href="{E(href)}">{h}</a>'
        wy += h
    wy = re.sub(r'</strong>(\s*)<strong>', r'\1', wy)
    wy = re.sub(r'\s+', ' ', wy).strip()
    t = re.sub(r'\s+', ' ', tekst_popraw(txt)).strip()
    cala_b = len(re.sub(r'\W', '', bold_txt)) >= max(1, len(re.sub(r'\W', '', txt)) - 1)
    return wy, t, cala_b, red

ZN_LISTY = re.compile(r'^\s*(?:<strong>\s*)?(?:&gt;|–|-|•|\d{1,2}\.)\s*(?:</strong>\s*)?')
def rownowaz(h):
    # usuwa niesparowane </strong>/</del> i domyka otwarte znaczniki
    wy = []; st = []
    for cz in re.split(r'(</?(?:strong|del)>)', h):
        m = re.match(r'<(/?)(strong|del)>$', cz)
        if not m: wy.append(cz); continue
        if not m.group(1):
            if m.group(2) in st: continue          # zagniezdzone to samo
            st.append(m.group(2)); wy.append(cz)
        elif st and st[-1] == m.group(2): st.pop(); wy.append(cz)
    wy += [f'</{t}>' for t in reversed(st)]
    h = ''.join(wy)
    h = re.sub(r'<(strong|del)>\s*</\1>', ' ', h)
    return re.sub(r'\s+', ' ', h).strip()

def nowosc(h):
    h = re.sub(r'\s*(?:–|-)?\s*(?:<strong>)?\s*NOWOŚĆ!\s*(?:</strong>)?', ' <span class="nw">Nowość</span>', h)
    h = re.sub(r'\s*(?:<strong>)?\s*GRATIS!?\s*(?:</strong>)?(?=\s|$|<)', lambda m: ' <strong>gratis</strong>' if 'strong' not in m.group(0) else ' <strong>gratis</strong>', h)
    return rownowaz(h.replace('<strong>gratis</strong></strong>', 'gratis</strong>'))

def kv(t):
    m = re.match(r'^([^:]{2,70}):\s*(.+)$', t)
    return (m.group(1).strip(), m.group(2).strip()) if m and not re.search(r'https?$', m.group(1)) else None

def pasek_ikon():
    # korzysci zakupu (tresc klienta), wlasne ikony w stylu treg: kwadrat z logo, grafit + niebieski/czerwony
    ik = [('<path d="M8 16 16 8"/><rect x="6" y="6.5" width="3.5" height="3.5"/><rect x="14.5" y="14" width="3.5" height="3.5"/>', 'Promocja'),
          ('<rect x="3.5" y="5.5" width="17" height="13"/><path d="M3.5 9.5h17"/><path d="M7 15h4"/><text x="16.4" y="16.4" text-anchor="middle" font-size="5.6" font-weight="800" fill="currentColor" stroke="none" font-family="Archivo,Arial,sans-serif">0%</text>', 'Zakupy na raty 0%, RRSO 0%'),
          ('<path d="M2.5 7h11v9h-11z"/><path d="M13.5 10h4l3 3v3h-7"/><rect x="4.5" y="15.5" width="3" height="3"/><rect x="15.5" y="15.5" width="3" height="3"/>', 'Darmowa dostawa'),
          ('<path d="M4 9.5 12 5l8 4.5v9L12 23l-8-4.5z" transform="translate(0 -2)"/><path d="M4 7.5 12 12l8-4.5M12 12v9"/>', 'Wygodna dostawa'),
          ('<rect x="3.5" y="5" width="17" height="15.5"/><path d="M3.5 9.5h17M8 3v4M16 3v4"/><text x="12" y="18.3" text-anchor="middle" font-size="6.6" font-weight="800" fill="currentColor" stroke="none" font-family="Archivo,Arial,sans-serif">30</text>', 'Kup teraz, zapłać za 30 dni z PayPo')]
    return '<ul class="ikony" aria-label="Korzyści zakupu">' + ''.join(
        f'<li><span class="ik"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="miter" aria-hidden="true">{sv}</svg></span><span>{E(t)}</span></li>' for sv, t in ik) + '</ul>'

def opis_bloki(o, sl_url, alt):
    soup = BeautifulSoup(o['opis_html'], 'html.parser')
    toks = []
    tokeny(soup, set(), toks)
    toks.append(('br',))
    # podzial na bloki: linie tekstu, obrazy, filmy; granica akapitu = podwojny br albo element blokowy
    wiersze = []; biez = []
    for t in toks:
        if t[0] == 't': biez.append(t); continue
        if biez and ''.join(x[1] for x in biez).strip(): wiersze.append(('l', biez))
        biez = []
        if t[0] == 'br': wiersze.append(('br',))
        else: wiersze.append(t)
    # akapit = ciag linii bez pustej linii pomiedzy (podwojny br) i bez obrazow
    out = []; poprz = None; nr_l = 0; img_rzad = []; yt_n = 0; galeria = []
    def zamknij_img():
        nonlocal img_rzad
        if img_rzad:
            out.append(('img', img_rzad)); img_rzad = []
    pusty = 0
    for w in wiersze:
        if w[0] == 'br':
            zamknij_img()
            pusty += 1
            if pusty >= 2: nr_l = 0
            continue
        if w[0] == 'img':
            src = w[1]
            if 'promocja-2-' in src: zamknij_img(); out.append(('ikony',)); pusty = 0; continue
            if 'texland.pl' in src and 'promocja' in src: zamknij_img(); out.append(('promo',)); pusty = 0; continue
            if src not in MAPA: continue
            img_rzad.append((src, w[2])); pusty = 0; nr_l = 0; continue
        zamknij_img()
        if w[0] == 'yt':
            out.append(('yt', w[1], w[2])); pusty = 0; nr_l = 0; continue
        h, t, cb, red = linia_html(w[1], sl_url)
        if not t: continue
        if pusty >= 2 or poprz is None: nr_l = 0
        out.append(('l', h, t, cb, red, nr_l)); nr_l += 1; pusty = 0
        poprz = w
    zamknij_img()
    # klasyfikacja linii
    el = []
    for i, x in enumerate(out):
        if x[0] != 'l': el.append(x); continue
        _, h, t, cb, red, nr = x
        nast = out[i + 1] if i + 1 < len(out) else None
        nast_l = nast and nast[0] == 'l' and nast[5] > nr
        if ZN_LISTY.match(h) and not re.match(r'^\d+\s*[x×]', t):
            hh = ZN_LISTY.sub('', h, count=1).strip()
            tt = re.sub(r'^(?:>|–|-|•|\d{1,2}\.)\s*', '', t).strip()
            el.append(('li', nowosc(hh), tt, red, bool(re.match(r'^\d{1,2}\.', t)))); continue
        if nr == 0 and len(t) <= 120 and (cb or caps(t) or (nast_l and len(t) <= 40 and not re.search(r'[.!?:]$', t))) and not kv(t):
            hh = zdanie(E(re.sub(r'<[^>]+>', '', H.unescape(h)))) if caps(t) else re.sub(r'</?strong>', '', h)
            el.append(('h', hh.strip().rstrip(':').strip(), red)); continue
        if caps(t) and len(t) <= 90:
            hh = zdanie(re.sub(r'<[^>]+>', '', H.unescape(h)))
            el.append(('p', nowosc(f'<strong>{E(hh)}</strong>' if cb else E(hh)), t, red)); continue
        el.append(('p', nowosc(h), t, red))
    # skladanie HTML
    html = []; i = 0
    def wiersz_kv(t, h):
        a, b = kv(t)
        if caps(a) or (a.isupper() and len(a) >= 3): a = zdanie(a)
        if caps(b): b = zdanie(b)
        hb = h.split(':', 1)[1].strip() if ':' in h else E(b)
        hb = re.sub(r'^</strong>\s*', '', hb)
        if caps(re.sub(r'<[^>]+>', '', hb)): hb = E(b)
        hb = re.sub(r'^(<strong>)?\s*', r'\1', hb)
        if hb.count('<strong>') != hb.count('</strong>'): hb = re.sub(r'</?strong>', '', hb)
        a = a[:1].upper() + a[1:]
        return f'<tr><th scope="row">{E(a)}</th><td>{nowosc(hb)}</td></tr>'
    while i < len(el):
        x = el[i]
        if x[0] in ('li', 'p'):
            # ciag elementow tego samego typu
            j = i
            while j < len(el) and el[j][0] == x[0] and el[j][3] == x[3]: j += 1
            grp = el[i:j]
            red = x[3]
            kvs = [kv(re.sub(r'\s+', ' ', g[2])) for g in grp]
            if len(grp) >= 3 and all(kvs) and all(len(k[1]) <= 70 for k in kvs):
                blok = '<table class="par"><tbody>' + ''.join(wiersz_kv(g[2], g[1]) for g in grp) + '</tbody></table>'
            elif x[0] == 'li':
                tag = 'ol' if all(g[4] for g in grp) else 'ul'
                blok = f'<{tag} class="ol{" dl" if len(grp) >= 6 else ""}">' + ''.join(f'<li>{g[1]}</li>' for g in grp) + f'</{tag}>'
            else:
                # akapity, ale ciagi >=3 linii klucz: wartosc w srodku -> tabela
                blok = ''; k = 0
                while k < len(grp):
                    m = k
                    while m < len(grp) and kvs[m] and len(kvs[m][1]) <= 70: m += 1
                    if m - k >= 3:
                        blok += '<table class="par"><tbody>' + ''.join(wiersz_kv(g[2], g[1]) for g in grp[k:m]) + '</tbody></table>'; k = m
                    else:
                        blok += f'<p>{grp[k][1]}</p>'; k += 1
            if red: blok = f'<div class="wyr">{blok}</div>'
            html.append(blok); i = j; continue
        if x[0] == 'h':
            html.append(f'<h3{" class=\"red\"" if x[2] else ""}>{nowosc(x[1])}</h3>'); i += 1; continue
        if x[0] == 'ikony': html.append(pasek_ikon()); i += 1; continue
        if x[0] == 'promo': html.append('<p class="promo">Promocja</p>'); i += 1; continue
        if x[0] in ('yt', 'img'):
            # zdjecia, rysunki i filmy stojace obok siebie -> rowna siatka po 2 w rzedzie
            kom = []
            while i < len(el) and el[i][0] in ('yt', 'img'):
                y = el[i]
                if y[0] == 'yt':
                    yid, tyt = y[1], (zdanie(y[2]) if caps(y[2]) else y[2])
                    p = obraz_yt(yid)
                    kom.append(f'<figure class="mk mf"><button class="fa" type="button" data-yt="{yid}" aria-label="Odtwórz film: {E(tyt)}">'
                               f'<img src="../img/o/{p[0]}" width="{p[1]}" height="{p[2]}" loading="lazy" decoding="async" alt=""><span class="od" aria-hidden="true"></span></button></figure>')
                else:
                    for src, w in y[1]:
                        n, sw, sh = obraz(src)
                        kom.append(f'<figure class="mk"><button type="button" class="oi" data-lb="../img/o/{n}" aria-label="Powiększ zdjęcie">'
                                   f'<img src="../img/o/{n}" width="{sw}" height="{sh}" style="max-width:min(100%,{sw}px);max-height:min(100%,{sh}px)" loading="lazy" decoding="async" alt="{E(alt)}"></button></figure>')
                i += 1
            if len(kom) > 2:
                # pierwszy rzad widoczny, reszta po kliknieciu (bez "tasiemca")
                filmy = all('class="mk mf"' in x for x in kom[2:])
                kom = kom[:2] + [x.replace('<figure class="mk', '<figure class="ukr mk', 1) for x in kom[2:]]
                tekst = 'Zobacz więcej filmów' if filmy else 'Zobacz więcej zdjęć'
                html.append('<div class="siatka zw">' + ''.join(kom) + '</div>'
                            f'<button type="button" class="wiecej" data-wiecej="{tekst}" aria-expanded="false">{tekst} <span>(+{len(kom) - 2})</span></button>'); continue
            html.append(f'<div class="siatka{" jeden" if len(kom) == 1 else ""}">' + ''.join(kom) + '</div>'); continue
        i += 1
    return bez_powtorzen(scal_tabele(html))

KVP = r'<p>((?:(?!</?p>).)*?)</p>'
def _wiersz(inner):
    t = re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', inner))).strip()
    k = kv(t)
    if not k or len(k[1]) > 120: return None
    a = k[0][:1].upper() + k[0][1:]
    return f'<tr><th scope="row">{E(a)}</th><td>{E(k[1])}</td></tr>'
def _kv_p(b): return re.fullmatch(KVP, b.strip()) is not None and _wiersz(re.fullmatch(KVP, b.strip()).group(1)) is not None
def scal_tabele(bl):
    T0, T1 = '<table class="par"><tbody>', '</tbody></table>'
    wy = []
    for b in bl:
        if wy and ((wy[-1].endswith(T1) and (b.startswith(T0) or _kv_p(b))) or (_kv_p(wy[-1]) and b.startswith(T0))):
            wy[-1] += b
        else:
            wy.append(b)
    out = []
    for b in wy:
        while True:
            n = b
            b = re.sub(re.escape(T1) + r'\s*' + re.escape(T0), '', b)
            b = re.sub(re.escape(T1) + r'\s*' + KVP, lambda m: (_wiersz(m.group(1)) + T1) if _wiersz(m.group(1)) else m.group(0), b, count=1)
            b = re.sub(KVP + r'\s*' + re.escape(T0), lambda m: (T0 + _wiersz(m.group(1))) if _wiersz(m.group(1)) else m.group(0), b, count=1)
            if b == n: break
        out.append(b)
    return out

def _txt(b): return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', b))).strip()
def bez_powtorzen(bl):
    """akapit / lista powtorzona w obrebie jednej oferty -> zostaje pierwsze wystapienie;
    naglowek, pod ktorym nic nie zostalo, tez znika"""
    wy, byly, usun = [], set(), set()
    for i, b in enumerate(bl):
        if b.startswith(('<p', '<ul class="ol"', '<ol', '<div class="wyr">')) and len(_txt(b)) >= 40:
            k = _txt(b)
            if k in byly: usun.add(i); continue
            byly.add(k)
    for i, b in enumerate(bl):
        if i in usun: continue
        if b.startswith('<h3') and i + 1 in usun:
            nast = next((j for j in range(i + 1, len(bl)) if j not in usun), None)
            if nast is None or bl[nast].startswith('<h3'): continue
        wy.append(b)
    return wy

def opis_html(o, sl_url, alt):
    return '\n'.join(opis_bloki(o, sl_url, alt))

def obraz_yt(yid):
    for q in ('maxresdefault', 'hqdefault'):
        u = f'https://i.ytimg.com/vi/{yid}/{q}.jpg'
        if u in MAPA:
            k = u + '#yt'
            if k in OBR: return OBR[k]
            from PIL import Image
            im = Image.open(RAW + MAPA[u]).convert('RGB')
            w, h = im.size
            if q == 'hqdefault':                     # 480x360 z czarnymi pasami -> kadr 16:9
                im = im.crop((0, 45, 480, 315)); w, h = im.size
            if w > 960: im = im.resize((960, round(h * 960 / w)), Image.LANCZOS)
            n = f'yt-{yid}.webp'
            im.save('img/o/' + n, 'WEBP', quality=80, method=6)
            OBR[k] = (n, im.size[0], im.size[1]); return OBR[k]
    raise SystemExit('brak okladki ' + yid)

CSS = '''
.siatka.zw .ukr{display:none}
.wiecej{display:flex;align-items:center;justify-content:center;gap:8px;width:100%;min-height:52px;margin-top:14px;border:2px solid var(--ink);background:#fff;color:var(--ink);font:700 1.02rem Archivo,Arial,sans-serif;cursor:pointer}
.wiecej:hover{background:var(--ink);color:#fff}.wiecej span{font-weight:600;opacity:.75}
.opis,.opis p,.opis li,.opis .par th,.opis .par td,.info-t th,.info-t td,.opis .wyr{font-size:1.05rem}
.opis strong{font-size:inherit}
.opis h3,.opis-s .info-h{font-size:clamp(20px,1.35vw,24px)!important;font-weight:800;font-stretch:100%;letter-spacing:0;line-height:1.25}
.opis .par th{font-weight:600}
.fk{list-style:none;margin:18px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.fk li{background:var(--g);padding:10px 12px;border-left:3px solid var(--aq);display:flex;flex-direction:column;gap:2px;min-width:0}
.bz .fk li{border-left-color:var(--apv)}
.fk span{font-size:.8rem;color:var(--mut);font-weight:600;text-transform:uppercase;letter-spacing:.04em}
.fk b{font-size:1rem;line-height:1.3;overflow-wrap:anywhere}
.war{margin-top:16px}.war-t{display:block;font-weight:700;font-size:.95rem}
.war-l{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}
.war-l a{display:flex;gap:10px;align-items:center;padding:6px;border:2px solid var(--line);color:var(--ink);text-decoration:none;background:#fff}
.war-l a[aria-current]{border-color:var(--ink)}.war-l a:hover{border-color:var(--mut)}
.war-l img{width:56px;height:56px;object-fit:contain;flex:none}
.war-l span{font-size:.92rem;line-height:1.3}.war-l small{display:block;color:var(--mut)}
.zakl2{position:sticky;top:var(--hh);z-index:20;background:#fff;border-bottom:1px solid var(--line);box-shadow:0 2px 10px rgba(0,0,0,.04)}
.zakl2 .wrap{display:flex;gap:clamp(16px,2.4vw,40px);overflow-x:auto;scrollbar-width:none}
.zakl2 a{flex:none;padding:15px 0 12px;font-weight:700;color:var(--mut);text-decoration:none;border-bottom:3px solid transparent}
.zakl2 a:hover,.zakl2 a.on{color:var(--ink);border-bottom-color:var(--aq)}
.bz~.zakl2 a.on,.zakl2 a.on{border-bottom-color:var(--ink)}
#opis,.opis h3[id],#korzysci,#info-d{scroll-margin-top:calc(var(--hh) + 64px)}
@media (max-width:900px){.zakl2{top:calc(var(--hh) + 63px)}#opis,.opis h3[id],#korzysci,#info-d{scroll-margin-top:calc(var(--hh) + 130px)}}
@media (max-width:560px){.fk{grid-template-columns:1fr 1fr}.war-l img{width:44px;height:44px}.odz{grid-template-columns:1fr}}
.kp .podt{display:block;margin-top:6px;font-size:clamp(17px,1.1vw,19px);color:var(--mut);line-height:1.4}
.gl2{min-width:0}
.gl2 .duze-w{position:relative;background:#fff;border:1px solid var(--line)}
.gl2 .duze{display:flex;align-items:center;justify-content:center;width:100%;min-height:clamp(260px,34vw,600px);border:0;padding:0;background:#fff;cursor:zoom-in}
.gl2 .duze img{display:block;width:auto;max-width:100%;height:auto;max-height:min(72vh,640px);object-fit:contain}
.gl2 .gp,.gl2 .gn{position:absolute;top:50%;transform:translateY(-50%);width:48px;height:48px;border:0;background:rgba(30,33,36,.78);color:#fff;font-size:26px;line-height:1;cursor:pointer;display:grid;place-items:center}
.gl2 .gp{left:8px}.gl2 .gn{right:8px}
.gl2 .gp:hover,.gl2 .gn:hover{background:#1e2124}
.gl2 .licz{position:absolute;right:10px;bottom:10px;background:rgba(255,255,255,.92);padding:3px 9px;font-size:.88rem;font-weight:700;color:var(--ink)}
.gl2 .mini2{display:flex;gap:8px;margin-top:10px;overflow-x:auto;scroll-snap-type:x proximity;padding-bottom:6px;scrollbar-width:thin}
.gl2 .mini2 button{flex:none;width:76px;height:76px;padding:3px;border:2px solid var(--line);background:#fff;cursor:pointer;scroll-snap-align:start}
.gl2 .mini2 button img{width:100%;height:100%;object-fit:contain}
.gl2 .mini2 button[aria-current="true"]{border-color:var(--ink)}
.zak .cena small{font-size:.9rem;color:var(--mut);font-weight:600;margin-left:6px}
.zak .ean{margin-top:12px;color:var(--mut);font-size:.95rem}
.odz{list-style:none;margin:16px 0 0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:6px}
.odz li{display:flex;align-items:center;gap:8px;padding:8px 12px;background:#f4fbf7;border:1px solid #c2ebd5;color:#1a6e3f;font-weight:700;font-size:.98rem}
.odz svg{flex:none}
.zak .meta{margin-top:18px;padding-top:14px;border-top:1px solid var(--line);font-size:.93rem;color:var(--mut);line-height:1.6}
.zak .meta a{color:var(--mut)}
.pods{padding:clamp(26px,3vw,48px) 0;background:var(--g)}
.pods h2{font-size:clamp(24px,1.8vw,32px)}
.pods .sg{display:flex;justify-content:space-between;align-items:end;gap:16px}
.ptor{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(240px,calc((100% - 3*20px)/4));gap:20px;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;margin-top:18px;padding-bottom:8px;scrollbar-width:thin}
.pk{scroll-snap-align:start;background:#fff;border:1px solid #dfe4e9;display:flex;flex-direction:column}
.pk .f{display:block;aspect-ratio:1;background:#fff}.pk .f img{width:100%;height:100%;object-fit:contain}
.pk .in{padding:12px 14px 14px;display:flex;flex-direction:column;flex:1;gap:6px}
.pk h3{font-size:1.08rem;line-height:1.35;font-weight:700;font-stretch:100%;letter-spacing:0}.pk h3 a{color:var(--ink);text-decoration:none}.pk h3 a:hover{text-decoration:underline}
.pk .cz{margin-top:auto;font-size:.88rem;color:var(--mut)}
.pk .c{font-weight:800;font-size:1.3rem}.pk .c s{font-weight:500;color:var(--mut);font-size:.9rem;margin-left:6px}
.pods .nav button{width:48px;height:48px}
.opis-s{padding:clamp(30px,4vw,64px) 0 clamp(50px,6vw,90px)}
.opis-s h2{font-size:clamp(26px,2vw,36px)}
.opis-s .info-h{margin-top:clamp(40px,4vw,64px);font-size:clamp(26px,2vw,36px)}.info-t{margin-top:14px;max-width:900px}
.opis{margin-top:10px}
.opis p,.opis li{text-align:justify;hyphens:auto;-webkit-hyphens:auto}
.siatka{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(14px,1.4vw,24px);margin-top:20px}
.siatka.jeden{grid-template-columns:minmax(0,1fr);max-width:calc(50% - 12px);margin-left:auto;margin-right:auto}
.siatka .mk{margin:0;aspect-ratio:16/10;background:#fff;border:1px solid var(--line);overflow:hidden;position:relative}
.siatka .oi{display:flex;align-items:center;justify-content:center;width:100%;height:100%;border:0;padding:0;background:#fff;cursor:zoom-in}
.siatka .oi img{width:auto;height:auto;object-fit:contain;transition:transform .45s ease}
.siatka .mf{background:#0b0e11}.siatka .fa{width:100%;height:100%;aspect-ratio:auto}
.siatka .fa img{transition:transform .45s ease,opacity .2s}
.siatka .fa iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
@media (hover:hover){.siatka .mk:hover .oi img{transform:scale(1.18)}.siatka .mk:hover .fa img{transform:scale(1.08)}}
@media (prefers-reduced-motion:reduce){.siatka img{transition:none}}
@media (max-width:640px){.siatka{grid-template-columns:minmax(0,1fr)}.siatka.jeden{max-width:none}}
.opis p,.opis li{line-height:1.65}
.opis p{margin-top:12px}
.opis h3{font-size:clamp(20px,1.35vw,25px);margin-top:clamp(32px,3vw,48px);padding-top:clamp(20px,2vw,28px);border-top:1px solid var(--line)}
.opis h3:first-child{margin-top:18px;border-top:0;padding-top:0}
.opis h3.red,.opis .wyr{color:#b3120e}
.opis .wyr{background:#fff4f3;border-left:4px solid #d7140f;padding:6px 18px 16px;margin-top:16px}
.opis .wyr p:first-child{margin-top:10px}
.opis .ol{margin:12px 0 0;padding-left:0;list-style:none}
.opis ol.ol{counter-reset:o}
.opis .ol li{position:relative;padding:7px 0 7px 28px;border-bottom:1px solid #eef1f4}
.opis .ol li:last-child{border-bottom:0}
.opis ul.ol li::before{content:"";position:absolute;left:4px;top:1.05em;width:8px;height:8px;background:var(--ink)}
.opis ol.ol li{counter-increment:o}.opis ol.ol li::before{content:counter(o) ".";position:absolute;left:0;top:7px;font-weight:800}
.opis .par{margin-top:14px;width:100%;max-width:none}
.opis .par th{width:42%}
.opis .nw{display:inline-block;margin-left:6px;padding:1px 7px;background:#d7140f;color:#fff;font-size:.74rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;vertical-align:.12em;border-radius:2px}
.opis .of-z{display:flex;flex-direction:column;align-items:center;gap:14px;margin-top:18px}
.opis .of-z.rz{flex-direction:row;flex-wrap:wrap;justify-content:center}
.opis .oi{display:block;width:100%;border:0;padding:0;background:none;cursor:zoom-in}
.opis .of-z.rz{flex-wrap:nowrap;align-items:flex-start}.opis .of-z.rz .oi{flex:1 1 0;min-width:0}
.opis .oi img{display:block;width:100%;height:auto;margin:0 auto}
.opis .film.of{width:100%;margin:18px 0 0}
.opis .film.of figcaption{color:var(--mut);font-size:.93rem;margin-top:8px}
.opis .promo{display:inline-block;margin-top:16px;padding:6px 16px;background:#d7140f;color:#fff;font-weight:800;letter-spacing:.08em;text-transform:uppercase}
.ikony{list-style:none;margin:6px 0 0;padding:0;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px}
.ikony li{position:relative;display:flex;align-items:center;gap:14px;padding:16px 16px 16px 14px;background:#fff;border:1px solid var(--line);border-top:3px solid var(--aq);font-weight:700;font-size:.95rem;line-height:1.3;text-align:left;color:var(--ink)}
.ikony li:nth-child(even){border-top-color:var(--apv)}
.ikony .ik{flex:none;position:relative;display:grid;place-items:center;width:52px;height:52px;background:var(--ink);color:#fff}
.ikony .ik::before{content:"";position:absolute;left:-6px;top:-6px;width:20px;height:20px;border:2.5px solid var(--aq);background:#fff;z-index:-1}
.ikony li:nth-child(even) .ik{background:var(--apv)}.ikony li:nth-child(even) .ik::before{border-color:var(--ink)}
.ikony li{z-index:0}
@media (max-width:1400px){.ikony{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:1100px){.ptor{grid-auto-columns:minmax(220px,calc((100% - 2*20px)/3))}}
@media (max-width:640px){.ptor{grid-auto-columns:84%}.opis .of-z.rz{flex-wrap:wrap}.ikony{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.ikony li{flex-direction:column;align-items:flex-start;gap:10px;padding:12px;font-size:.88rem}.ikony .ik{width:42px;height:42px}.ikony .ik svg{width:24px;height:24px}.gl2 .gp,.gl2 .gn{width:44px;height:44px}.gl2 .mini2 button{width:64px;height:64px}.opis .of-z.rz .oi{flex:1 1 100%}}
/* krotsza karta: zakup u gory, filmy na widoku, opis w sekcjach (telefon) / zakladkach (komputer) */
.kp{padding-bottom:clamp(20px,2.4vw,40px)}
.zak h1{font-size:clamp(26px,2vw,38px)}
.kp .podt{font-size:clamp(15px,.95vw,17px)}
.zak .cena{margin-top:14px}
.lf{display:inline-flex;align-items:center;gap:10px;margin-top:12px;font-weight:700;color:var(--ink);text-underline-offset:3px}
.lf .od{width:30px;height:30px;background:var(--apv);display:grid;place-items:center;flex:none}
.lf .od::before{content:"";margin-left:3px;border-style:solid;border-width:6px 0 6px 10px;border-color:transparent transparent transparent #fff}
.fk{grid-template-columns:1fr 1fr;gap:6px;margin-top:14px}
.fk li{padding:7px 10px;gap:1px}
.fk span{font-size:.72rem}.fk b{font-size:.98rem}
.zak .war{margin-top:12px}
.zak .kup{margin-top:14px}
.zak .odz{display:flex;flex-wrap:wrap;gap:6px 16px;margin-top:12px}
.zak .odz li{padding:0;background:none;border:0;font-size:.9rem;gap:6px}
.gl2 .gp,.gl2 .gn,.gl2 .licz{z-index:2}
.gl2 .gfilm{position:absolute;inset:0;z-index:1;background:#0b0e11}
.gl2 .gfilm[hidden]{display:none}
.gl2 .gfilm .fa{width:100%;height:100%;aspect-ratio:auto}
.gl2 .gfilm .fa img{object-fit:contain;opacity:1}
.gl2 .gfilm .od{left:50%;top:50%;bottom:auto;transform:translate(-50%,-50%);width:78px;height:78px}
.gl2 .gfilm .od::before{border-width:14px 0 14px 22px}
.gl2 .gfilm .et{position:absolute;left:12px;top:12px;background:#d7140f;color:#fff;font-weight:800;font-size:.85rem;letter-spacing:.08em;text-transform:uppercase;padding:5px 12px}
.gl2 .mini2 .mf{position:relative;background:#0b0e11}
.gl2 .mini2 .mf img{object-fit:cover}
.gl2 .mini2 .mf .od{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:28px;height:28px;background:var(--apv);display:grid;place-items:center}
.gl2 .mini2 .mf .od::before{content:"";margin-left:3px;border-style:solid;border-width:6px 0 6px 10px;border-color:transparent transparent transparent #fff}
.filmy{padding:clamp(22px,3vw,48px) 0;background:#0f1215;color:#fff}
.filmy h2{font-size:clamp(24px,1.8vw,32px);color:#fff}
.ft{display:grid;gap:clamp(10px,1.2vw,20px);margin-top:16px}
.ft .fm{margin:0;min-width:0}
.ft figcaption{margin-top:8px;font-size:.95rem;line-height:1.35;color:#c9d0d6}
.ikony-w{padding:0 0 clamp(18px,2vw,30px)}
.ikony-w .ikony{grid-template-columns:repeat(6,minmax(0,1fr));gap:10px;margin:0}
.ikony-w .ikony li{padding:10px 12px;gap:10px;font-size:.88rem}
.ikony-w .ikony .ik{width:40px;height:40px}.ikony-w .ikony .ik svg{width:24px;height:24px}
.ikony-w .ikony .ik::before{width:14px;height:14px;left:-4px;top:-4px;border-width:2px}
.filmy+.ikony-w{padding-top:clamp(18px,2vw,30px)}
.opis-s{padding:clamp(18px,2.6vw,44px) 0 clamp(30px,4vw,60px)}
.tabs{display:none}
details.sk{border-top:1px solid var(--line)}
details.sk:last-of-type{border-bottom:1px solid var(--line)}
details.sk>summary{list-style:none;display:flex;justify-content:space-between;align-items:center;gap:12px;min-height:56px;cursor:pointer;font:800 1.12rem Archivo,Arial,sans-serif;color:var(--ink)}
details.sk>summary::-webkit-details-marker{display:none}
details.sk>summary::after{content:"+";flex:none;display:grid;place-items:center;width:32px;height:32px;border:2px solid var(--ink);font-size:1.3rem;font-weight:600;line-height:1}
details.sk[open]>summary::after{content:"\\2212"}
details.sk>.opis{margin-top:0;padding-bottom:26px}
.opis h3[data-p]{margin-top:6px;border-top:0;padding-top:0}
.opis .info-h{margin-top:clamp(28px,3vw,44px)}
.opis h3[data-p].info-h{margin-top:6px}
@media (min-width:901px){
.zak{position:sticky;top:calc(var(--hh) + 18px)}
.js-tabs .tabs{display:flex;gap:clamp(18px,2.4vw,44px);border-bottom:2px solid var(--line);overflow-x:auto;scrollbar-width:none}
.tabs button{flex:none;padding:16px 0 13px;margin-bottom:-2px;border:0;border-bottom:3px solid transparent;background:none;font:800 1.12rem Archivo,Arial,sans-serif;color:var(--mut);cursor:pointer}
.tabs button:hover{color:var(--ink)}
.tabs button[aria-selected="true"]{color:var(--ink);border-bottom-color:var(--aq)}
.bz .tabs button[aria-selected="true"]{border-bottom-color:var(--apv)}
.js-tabs details.sk{border:0}
.js-tabs details.sk>summary{display:none}
.js-tabs details.sk:not([open]){display:none}
.js-tabs details.sk>.opis{padding-top:14px}
.opis p,.opis li,.opis h3,.opis .ol,.opis .wyr{max-width:78ch}
.ft3{grid-template-columns:repeat(3,minmax(0,1fr));grid-auto-flow:dense}.ft3 .f1{grid-column:span 2;grid-row:span 2}
.ft2{grid-template-columns:2fr 1fr;align-items:start}
.ft1 .f1{max-width:1000px}
.ft .fr{display:contents}
.ft .f1 figcaption{font-size:1.05rem}
.opis .ol.dl{columns:2;column-gap:56px;max-width:none}.opis .ol.dl li{break-inside:avoid}
.ft2{max-width:1500px}
.opis .siatka{max-width:1100px}.opis .siatka.jeden{max-width:540px;margin-left:0}
}
@media (min-width:901px) and (max-height:760px){.zak{position:static}}
@media (max-width:900px){
.kp .okr{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-bottom:10px;font-size:.88rem}
.pas b{white-space:nowrap;font-size:1.3rem}.pas .dok{white-space:nowrap;padding:0 18px;flex:1;justify-content:center}.pas .wrap{gap:14px}
.kp-g{display:flex;flex-direction:column;gap:0;width:100%;min-width:0}
.kp-g .gl2{width:100%;max-width:100%;min-width:0;align-self:stretch}
.kp-g .zak{display:contents}
.zak .marka{order:1;font-size:.92rem}
.zak h1{order:2;margin-top:4px}
.zak .cena{order:3;margin-top:10px}.zak .cena b{font-size:32px}
.zak .dost{order:4;margin-top:6px}
.zak .lf{display:none}
.kp-g .gl2{order:5;margin-top:14px}
.zak .kup{order:6}
.zak .fk{order:7}
.zak .war{order:8}
.zak .odz{order:9}
.gl2 .duze{min-height:240px}
.gl2 .mini2 button{width:58px;height:58px}
.ft{display:block}
.ft .fr{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;margin-top:14px;padding-bottom:6px;scrollbar-width:thin}
.ft .fr .fm{flex:0 0 64%;scroll-snap-align:start}
.ft .fr figcaption{font-size:.84rem}
.ft .fr .fa .od{width:40px;height:40px;left:10px;bottom:10px}
.ikony-w .ikony{grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
.ikony-w .ikony li{flex-direction:column;align-items:center;text-align:center;justify-content:flex-start;padding:9px 4px;gap:6px;font-size:.74rem;line-height:1.2}
.ikony-w .ikony .ik{width:34px;height:34px}.ikony-w .ikony .ik svg{width:20px;height:20px}
.ikony-w .ikony .ik::before{display:none}
}

.sug{margin-top:clamp(30px,3.4vw,56px);padding-top:clamp(22px,2.4vw,36px);border-top:1px solid var(--line)}
.sug h2{font-size:clamp(22px,1.6vw,30px)}
.sug-l{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(12px,1.4vw,24px);margin-top:16px;max-width:1100px}
.sk2{display:grid;grid-template-columns:150px minmax(0,1fr);gap:16px;align-items:center;background:#fff;border:1px solid var(--line);padding:12px}
.sk2[hidden]{display:none}
.sk2 .f{position:relative;display:block;aspect-ratio:1;background:#fff}.sk2 .f img{width:100%;height:100%;object-fit:contain}
.sk2 .pr{position:absolute;left:0;top:0;z-index:1;background:#d7140f;color:#fff;font-weight:800;font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;padding:3px 8px}
.sk2 h3{font-size:1.02rem;line-height:1.35;font-weight:700;font-stretch:100%;letter-spacing:0}.sk2 h3 a{color:var(--ink);text-decoration:none}.sk2 h3 a:hover{text-decoration:underline}
.sk2 .po{display:block;margin-top:4px;font-weight:500;font-size:.88rem;color:var(--mut)}
.sk2 .c{margin-top:8px}.sk2 .c b{font-size:1.3rem;font-weight:800}.sk2 .c s{margin-left:8px;color:var(--mut);font-size:.92rem}
.sk2 .dok{margin-top:10px;min-height:46px;width:100%;justify-content:center}
@media (max-width:760px){.sug-l{grid-template-columns:minmax(0,1fr)}.sk2{grid-template-columns:96px minmax(0,1fr);gap:12px;padding:10px}}

.zak .odz{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:12px}
.zak .odz li{padding:7px 10px;background:#f4fbf7;border:1px solid #c2ebd5;font-size:.88rem;line-height:1.25}
.raty{display:flex;align-items:center;justify-content:space-between;gap:14px;width:100%;max-width:420px;margin-top:12px;padding:9px 10px 9px 18px;border:1px solid #810000;border-radius:25px;background:#fff;cursor:pointer;font:inherit;color:var(--ink)}
.raty .rt small{font-size:.78rem;font-weight:600}.raty .rt b{font-size:1.06rem;color:#d3343b;font-weight:700}
.raty .rl{background:#d3343b;color:#fff;font-weight:800;font-size:.85rem;padding:5px 14px;border-radius:16px}
.raty:hover{box-shadow:0 0 0 2px #d3343b33}
.raty-d{border:0;padding:0;width:min(460px,calc(100vw - 24px));max-height:calc(100vh - 24px);background:#fff;color:var(--ink);box-shadow:0 20px 60px rgba(0,0,0,.35)}
.raty-d::backdrop{background:rgba(15,18,21,.55)}
.raty-d .rd-in{position:relative;padding:24px 22px 20px}
.raty-d h2{font-size:1.45rem}
.raty-d .rd-x{position:absolute;right:8px;top:8px;width:44px;height:44px;border:0;background:none;font-size:1.9rem;line-height:1;cursor:pointer;color:var(--ink)}
.raty-d .rd-c{margin-top:6px;color:var(--mut)}
.raty-d .rd-l{display:block;margin-top:16px;font-weight:700}
.raty-d select{display:block;width:100%;min-height:50px;margin-top:6px;padding:0 12px;border:2px solid var(--line);background:#fff;font:600 1rem Archivo,Arial,sans-serif}
.raty-d .rd-w,.raty-d .rd-s{display:flex;justify-content:space-between;align-items:baseline;gap:12px;margin-top:14px}
.raty-d .rd-w b{font-size:1.7rem;color:#d3343b}.raty-d .rd-s b{font-size:1.1rem}
.raty-d .rd-0{margin-top:10px;display:inline-block;background:#fdecec;color:#a3141a;font-weight:800;padding:4px 10px}
.raty-d .rd-b{width:100%;margin-top:16px;min-height:52px;opacity:.55;cursor:not-allowed}
.raty-d .rd-u{margin-top:12px;font-size:.86rem;color:var(--mut);line-height:1.45}
@media (max-width:900px){.zak .raty{order:6;max-width:none}}
#siat{grid-template-columns:repeat(4,minmax(0,1fr))}
@media (max-width:1100px){#siat{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:760px){#siat{grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}}
@media (max-width:480px){#siat{grid-template-columns:minmax(0,1fr)}}

.media-s{padding:clamp(24px,3vw,48px) 0;border-top:1px solid var(--line)}
.media-s h2{font-size:clamp(22px,1.6vw,30px);line-height:1.25}
.media-s .siatka{margin-top:18px}
.media-s .siatka .mk{aspect-ratio:16/10}
.media-s .wiecej{margin-top:16px}

.media-s .siatka .fm2{aspect-ratio:auto;overflow:visible;border:0;background:none}
.media-s .siatka .fm2 .fa{position:relative;display:block;width:100%;height:auto;aspect-ratio:16/10;background:#0b0e11;border:1px solid var(--line)}
.media-s .siatka .fm2 figcaption{margin-top:8px;font-size:.95rem;line-height:1.35;color:var(--mut)}

.ikony-w .ikony{grid-template-columns:repeat(5,minmax(0,1fr))}
@media (max-width:900px){.ikony-w .ikony{grid-template-columns:repeat(3,minmax(0,1fr))}}
.obok{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:clamp(20px,2.6vw,44px);align-items:start}
.obok .ob-f .siatka,.obok .ob-f .siatka.jeden{grid-template-columns:minmax(0,1fr);max-width:none;margin:16px 0 0}
@media (max-width:900px){.obok{display:block}}
.gl2 .gfilm .fa{position:absolute;inset:0}
.gl2 .gfilm .fa iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.gl2 .gfilm .fa img{width:100%;height:100%}
.lb .lbv{width:min(94vw,calc(78vh*16/9));aspect-ratio:16/9;background:#000}
.lb .lbv[hidden]{display:none}
.lb .lbv .fa{position:relative;width:100%;height:100%;display:block}
.lb .lbv .fa img{max-width:none;max-height:none;width:100%;height:100%;object-fit:contain;background:#000}
.lb .lbv .fa iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.lb .lbv .fa .od{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:78px;height:78px;background:var(--apv);display:grid;place-items:center}
.lb .lbv .fa .od::before{content:"";margin-left:6px;border-style:solid;border-width:14px 0 14px 22px;border-color:transparent transparent transparent #fff}

.opis p,.opis li,.opis h3,.opis .ol,.opis .wyr{max-width:none}
.opis .siatka{max-width:none}.opis .siatka.jeden{max-width:calc(50% - 12px);margin-left:auto;margin-right:auto}
.opis .ol.dl{columns:auto}
@media (max-width:640px){.opis .siatka.jeden{max-width:none}}
.obok .ob-f .siatka.jeden{max-width:none;margin:16px 0 0}

@media (min-width:901px){details.sk>.opis{padding-left:clamp(24px,2vw,40px);padding-right:clamp(24px,2vw,40px)}}

.pk .f{display:flex;align-items:center;justify-content:center;aspect-ratio:1;padding:10px}
.pk .f img{width:100%;height:100%;object-fit:contain}

.pk .f{display:block;box-sizing:border-box}.pk .f img{display:block;width:100%;height:100%;min-height:0;object-fit:contain}
.pk .f{overflow:hidden;min-height:0}

.op-g{display:flex;align-items:baseline;justify-content:space-between;gap:16px;padding-bottom:12px;border-bottom:1px solid var(--line)}
.op-h{font-size:clamp(24px,1.8vw,32px);margin:0}
.op-m{font-weight:700;color:#4a5560;font-size:1.05rem;white-space:nowrap}
.opz>.opis{margin-top:0;position:relative}
.opz>.opis{padding-top:14px}
.opz-t{position:relative}
.opz-t.po-g>h3:first-child{margin-top:clamp(32px,3vw,48px);padding-top:clamp(20px,2vw,28px);border-top:1px solid var(--line)}
.opz-t.zw{max-height:265px;overflow:hidden;cursor:pointer}
.opz-t.po-g.zw{max-height:330px}
.opz-t.zw::after{content:"";position:absolute;left:0;right:0;bottom:0;height:110px;background:linear-gradient(rgba(255,255,255,0),#fff 92%);pointer-events:none}
.op-b{display:flex;justify-content:center;margin-top:14px}
.rozw{display:inline-flex;align-items:center;gap:10px;min-height:46px;padding:0 26px;border:2px solid #16325c;border-radius:8px;background:#fff;color:#16325c;font:700 1rem Archivo,Arial,sans-serif;cursor:pointer}
.rozw:hover{background:#16325c;color:#fff}
.rozw.up svg{transform:rotate(180deg)}
.rozw[hidden]{display:none}

/* bloki tekst + zdjecia: stala kolumna zdjec po prawej, gora rowno z tekstem */
.obok{grid-template-columns:minmax(0,1fr) 440px;gap:32px;margin-top:16px}
@media (max-width:1199px){.obok{grid-template-columns:minmax(0,1fr) 360px;gap:24px}}
.obok .ob-t>:first-child,.obok .ob-t>:first-child>:first-child{margin-top:0}
.obok .ob-t .wyr{margin-top:16px;width:100%;box-sizing:border-box}
.obok .ob-t>.wyr:first-child{margin-top:0}
.obok .ob-f{display:flex;flex-direction:column;gap:12px}
.obok .ob-f .siatka,.obok .ob-f .siatka.jeden{display:flex;flex-direction:column;gap:12px;margin:0;max-width:none}
.obok .ob-f .mk{aspect-ratio:auto;border:1px solid var(--line);background:#fff;overflow:hidden}
.obok .ob-f .oi{display:block;height:auto;cursor:zoom-in}
.obok .ob-f .oi img{display:block;width:100%;height:auto;max-height:none!important;margin:0;transition:none}
.obok .ob-f .mk:hover .oi img{transform:none}
@media (max-width:900px){.obok{display:block}.obok .ob-f{margin-top:16px}}

/* caly opis i dolne sekcje w jednej kolumnie maks. 1140 px (jak kontener aquaholm.pl), te same krawedzie */
.opis-s>.wrap,.media-s>.wrap{width:min(var(--w),1140px)}
@media (min-width:901px){details.sk>.opis{padding-left:0;padding-right:0}}
.obok{grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:32px}
@media (max-width:1199px){.obok{grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:24px}}

.opis .siatka.jeden{max-width:none;margin-left:0;margin-right:0}
/* play na srodku kafla filmu */
.media-s .fa .od,.siatka .fa .od{left:50%;top:50%;bottom:auto;transform:translate(-50%,-50%);width:78px;height:78px}
.media-s .fa .od::before,.siatka .fa .od::before{border-width:14px 0 14px 22px;margin-left:6px}
.media-s .fa .od::after,.siatka .fa .od::after{width:30px;height:30px;left:-9px;top:-9px}
@media (max-width:640px){.media-s .fa .od,.siatka .fa .od{width:64px;height:64px}}

/* przycisk odtwarzania: zawsze na srodku miniatury filmu, bez dodatkowego kwadratu w rogu */
.fa .od,.ft .fr .fa .od,.fl .reszta .fa .od{left:50%;top:50%;right:auto;bottom:auto;transform:translate(-50%,-50%)}
.fa .od::after{display:none}

/* pasek promocji: jeden rowny rzad, wieksze ikony */
.opis .ikony,.ikony-w .ikony{grid-template-columns:repeat(5,minmax(0,1fr));gap:8px}
.opis .ikony li,.ikony-w .ikony li{flex-direction:column;align-items:center;justify-content:flex-start;text-align:center;padding:14px 6px 12px;gap:10px;font-size:.84rem;line-height:1.25}
.opis .ikony .ik,.ikony-w .ikony .ik{width:54px;height:54px}.opis .ikony .ik svg,.ikony-w .ikony .ik svg{width:30px;height:30px}
.ikony-w .ikony .ik::before{display:none}
@media (max-width:560px){.opis .ikony,.ikony-w .ikony{grid-template-columns:repeat(5,minmax(0,1fr));gap:4px}
.opis .ikony li,.ikony-w .ikony li{padding:9px 2px 8px;gap:6px;font-size:10.5px;line-height:1.2;hyphens:auto;-webkit-hyphens:auto;overflow-wrap:anywhere}
.opis .ikony .ik,.ikony-w .ikony .ik{width:36px;height:36px}.opis .ikony .ik svg,.ikony-w .ikony .ik svg{width:21px;height:21px}}

/* wybor koloru wanny (biala / czarna) od razu pod cena, nad przyciskiem koszyka - kazdy kolor to osobna oferta */
.zak .war{order:6;margin-top:14px}
.war-t{font-size:1rem}
.war-l a[aria-current]{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink)}

/* klient 28.11 22:38: zdjecia opisu jednego rozmiaru - pojedyncze zdjecie jak kafel siatki po 2 w rzedzie */
.opis .siatka.jeden{max-width:calc((100% - 32px) * .4);margin-left:0;margin-right:auto}
@media (max-width:640px){.opis .siatka.jeden{max-width:none}}
@media (hover:hover){.obok .ob-f .mk:hover .oi img{transform:scale(1.12)}.obok .ob-f .oi img{transition:transform .3s}}

/* ===== klient 30.11 12:08 (rozmowa) ===== */
/* zdjecia bez ramek, na bialym tle (jak ircsklep.pl) */
.gl2 .duze-w{border:0}
.siatka .mk,.obok .ob-f .mk,.media-s .siatka .fm2 .fa{border:0}
/* ramki promocji (jasnoczerwone) zbite, bez duzych odstepow miedzy pozycjami listy */
.opis .wyr{padding:10px 16px;margin-top:10px}
.opis .wyr p{margin-top:4px;line-height:1.5}.opis .wyr p:first-child{margin-top:0}
.opis .wyr .ol{margin-top:0}
.opis .wyr .ol li{padding:2px 0 2px 20px;border-bottom:0;line-height:1.5}
.opis .wyr ul.ol li::before{left:2px;top:.72em;width:6px;height:6px}
.obok .ob-t .wyr{margin-top:10px}.obok .ob-t>.wyr:first-child{margin-top:0}
/* zdjecie z boku na wysokosci tekstu: ta sama gorna i dolna krawedz co tekst, jednakowa wysokosc zdjec */
@media (min-width:901px){
.obok{align-items:stretch}
.obok .ob-f.ob1{position:relative;min-height:180px}
.obok .ob-f.ob1 .siatka{position:absolute;inset:0;display:block;margin:0;max-width:none!important;width:auto}
.obok .ob-f.ob1 .mk{height:100%;background:none}
.obok .ob-f.ob1 .oi{display:flex;align-items:center;justify-content:center;width:100%;height:100%;background:none}
.obok .ob-f.ob1 .oi img{width:auto!important;height:auto!important;max-width:100%!important;max-height:100%!important;min-width:0;min-height:0;flex:0 1 auto;object-fit:contain}
}
.obok.ob-n{margin-top:clamp(32px,3vw,48px);padding-top:clamp(20px,2vw,28px);border-top:1px solid var(--line)}
.obok.ob-n .ob-t h3{margin-top:0;padding-top:0;border-top:0}
/* zdjecia wsuwaja sie z boku przy przewijaniu */
.wj{opacity:0;transform:translateX(70px);transition:opacity .8s ease,transform .8s cubic-bezier(.2,.7,.2,1)}
.opis .siatka.jeden.wj{transform:translateX(-70px)}
.wj.wjv{opacity:1;transform:none}
.opis-s{overflow-x:clip}
/* filmy i Galeria zdjec w opisie */
.opis .media-s{margin-top:clamp(32px,3vw,48px);padding:clamp(20px,2vw,28px) 0 0;border-top:1px solid var(--line)}
.opis .media-s>h3{margin-top:0!important;padding-top:0!important;border-top:0!important}
.opis .media-s .siatka{margin-top:14px}
/* warianty serii biezni */
.ws-l{grid-template-columns:repeat(3,minmax(0,1fr))}
.ws-l a{flex-direction:column;align-items:stretch;text-align:center;gap:6px;padding:8px 6px 10px}
.ws-l img{width:100%;height:72px;object-fit:contain}
.ws-l span{font-size:.86rem;line-height:1.3}.ws-l b{display:block}.ws-l small{font-weight:700;color:var(--ink);margin-top:2px}
.war-l a{transition:background-color .2s,border-color .2s,box-shadow .2s}
.war-l a:hover{background:#eef4fa;border-color:#7d93a8;box-shadow:0 3px 12px rgba(16,40,70,.12)}
.war-l a[aria-current]{background:#f4f6f8}
/* dokup do biezni */
.dokup{margin-top:14px;padding:10px 12px;border:1px solid var(--line);background:#fff}
.dokup ul{list-style:none;margin:6px 0 0;padding:0}
.dokup li{display:grid;grid-template-columns:76px minmax(0,1fr) auto;gap:12px;align-items:center;padding:8px 0;border-top:1px solid var(--line)}
.dokup li:first-child{border-top:0}
.dokup img{width:76px;height:76px;object-fit:contain;background:#fff}
.dokup a{display:block;color:var(--ink);font-size:.88rem;line-height:1.3;text-decoration:none}.dokup a:hover{text-decoration:underline}
.dokup b{display:block;font-size:.92rem;margin-top:2px}
.dokup .dk{min-height:40px;padding:0 16px;border:2px solid var(--ink);background:#fff;color:var(--ink);font:700 .92rem Archivo,Arial,sans-serif;cursor:pointer}
.dokup .dk:hover{background:var(--ink);color:#fff}
@media (max-width:900px){.zak .dokup{order:6}.zak .wser{order:6}}
/* mniejsza czcionka i wezsza strona na laptopie, jak w typowych sklepach */
@media (min-width:901px){
:root{--w:min(calc(100vw - 64px),1280px)}
body{font-size:15px}
.kp .okr,.okr{font-size:.86rem}
.zak .marka{font-size:.9rem}
.zak h1{font-size:26px;line-height:1.22}
.zak .cena b{font-size:34px}
.zak .lf{font-size:1rem}
.zak .fk b{font-size:.92rem}
.zak .dok{font-size:1rem}
.pods h2,.sg h2{font-size:24px}
.pk h3,.pk h3 a{font-size:.95rem}
.pk .c{font-size:1.05rem}
.opis-s .op-h{font-size:24px}
.opis,.opis p,.opis li,.opis .par th,.opis .par td,.opis .wyr{font-size:15px}
.opis p,.opis li{line-height:1.6}
.opis h3,.opis h3.red,.opis-s .info-h{font-size:18px!important}
.opis .par th,.opis .par td{padding-top:9px;padding-bottom:9px}
.media-s .siatka .fm2 figcaption{font-size:.88rem}
.pas .n{font-size:1rem}.pas b{font-size:1.2rem}
}
/* klient 30.11 13:3x: zdjecie w Pakowaniu za male - wszystkie pojedyncze zdjecia z boku tej samej szerokosci (do 420 px), gora rowno z tekstem */
@media (min-width:901px){
.obok .ob-f.ob1{position:static;min-height:0}
.obok .ob-f.ob1 .siatka{position:static}
.obok .ob-f.ob1 .mk,.obok .ob-f.ob1 .oi{height:auto}
.obok .ob-f.ob1 .oi{display:block}
.obok .ob-f.ob1 .oi img{display:block;width:100%!important;max-width:420px!important;max-height:none!important;height:auto!important;margin:0 auto 0 0}
}
/* wyrazne powiekszenie po najechaniu: warstwa nad trescia (JS), bez dawnego delikatnego skalowania w ramce */
.js-zoom .opis .mk:hover .oi img,.js-zoom .opis .oi img{transform:none!important}
.js-zoom .opis .oi{cursor:zoom-in}
.zoomw{position:fixed;z-index:85;pointer-events:none;background:#fff;box-shadow:0 18px 50px rgba(0,0,0,.35),0 0 0 1px rgba(0,0,0,.06);opacity:0;transform:scale(.75);transition:opacity .2s ease,transform .25s cubic-bezier(.2,.7,.2,1)}
.zoomw img{display:block;width:100%;height:100%;object-fit:contain}
@media (prefers-reduced-motion:reduce){.zoomw{transition:none}}
/* szybkie przejscia do sekcji (klient 30.11 13:59) */
.zakl2 .wrap{width:min(var(--w),1140px);-webkit-overflow-scrolling:touch}
.zakl2 a{color:#4d5862;font-size:.95rem;white-space:nowrap}
.zakl2 a:hover,.zakl2 a.on{color:var(--ink);border-bottom-color:var(--ink)}
.zakl2 .wrap::-webkit-scrollbar{display:none}
/* html ma scroll-padding-top = naglowek + 56 px (pasek przejsc), tu tylko maly odstep */
.opis h3[id],.opis .media-s[id],#opis{scroll-margin-top:calc(var(--zh,56px) - 42px)!important}
/* klient 30.11 14:32: wszystkie odnosniki widoczne naraz (zawijane), bez przewijania paska */
.zakl2 .wrap{flex-wrap:wrap;overflow:visible;gap:2px 24px;padding:6px 0}
.zakl2 a{font-size:14px;padding:7px 0 6px;border-bottom-width:2px}
@media (max-width:900px){
.zakl2{position:static;box-shadow:none}
.zakl2 .wrap{gap:5px;padding:10px 0}
.zakl2 a{font-size:12.5px;line-height:1.2;padding:5px 9px;border:1px solid var(--line);border-radius:999px;white-space:normal;background:#fff}
.zakl2 a:hover,.zakl2 a.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.opis h3[id],.opis .media-s[id],#opis{scroll-margin-top:18px!important}
}
/* ===== 30.11 tip-top: jedna skala odstepow (8/12/16/24/32/48), ciemny tekst, kolory marek, mniej ramek ===== */
.zak .cena{margin-top:16px}.zak .dost{margin-top:8px}.zak .lf{margin-top:12px}
.zak .fk,.zak .war,.zak .kup,.zak .dokup{margin-top:16px}.zak .raty{margin-top:12px}
/* klient 30.11 21:25: "Zamow przez telefon" czarny jak Dodaj do koszyka, bezposrednio pod nim */
.zak .kup.kupt{display:grid;grid-template-columns:auto minmax(0,1fr);column-gap:10px;row-gap:8px}.zak .kup.kupt .ztel{grid-column:2}
.zak .kup.kupw{display:grid;grid-template-columns:minmax(0,1fr);row-gap:8px}
.zak .kup .ztel{display:flex;align-items:center;justify-content:center;gap:10px;margin:0;width:100%;text-decoration:none;white-space:normal;text-align:center;line-height:1.2;padding-top:6px;padding-bottom:6px}
.zak .kup .ztel svg{flex:none}.zak .kup .ztel>span{display:flex;flex-wrap:wrap;justify-content:center;column-gap:6px}.zak .kup .ztel>span>span{white-space:nowrap}
@media (max-width:600px){.zak .kup .ztel{padding-left:10px;padding-right:10px;gap:8px;font-size:.9rem}.zak .kup .ztel svg{width:18px;height:18px}}
.fk li,.bz .fk li{border-left:0;background:var(--g);padding:10px 12px}
.fk span{color:#3b4550;letter-spacing:.03em}
.kp .podt,.zak .cena small,.war-l small,.pk .cz,.media-s .siatka .fm2 figcaption{color:#3b4550}
.raty{border:1px solid var(--line);border-radius:2px;padding:8px 8px 8px 16px;max-width:none}
.raty .rt b{color:#b3120e}.raty .rl{border-radius:2px;background:#c4140f}
.raty:hover{box-shadow:none;border-color:var(--ink)}
.dokup{padding:16px;border:1px solid var(--line)}
.dokup .war-t{font-size:1rem;margin-bottom:4px}
.dokup li{padding:12px 0}
.dokup .dk{min-height:44px;border-radius:2px}
/* atuty pod galeria (komputer) / pod zakupem (telefon): wyrazne kafle z wlasnymi znakami */
.atuty{list-style:none;margin:24px 0 0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.atuty li{display:flex;align-items:center;gap:16px;min-height:96px;padding:16px 20px;background:var(--g);color:var(--ink)}
.atuty svg{flex:none;width:32px;height:32px;color:var(--aq)}
.bz .atuty svg{color:var(--apv)}
.atuty b{display:block;font-size:1.02rem;font-weight:800;line-height:1.25}
.atuty small{display:block;margin-top:4px;font-size:.88rem;line-height:1.35;color:#3b4550}
@media (min-width:901px){
.kp-l{position:sticky;top:calc(var(--hh) + 16px);align-self:start;min-width:0}
.kp-g .zak{position:sticky;top:calc(var(--hh) + 16px)}
}
@media (max-width:560px){.atuty{grid-template-columns:minmax(0,1fr)}.atuty li{align-items:center}}
@media (max-width:900px){.zak .kup,.zak .war,.zak .dokup,.zak .fk,.kp-g .atuty{width:100%;align-self:stretch}.kp-l{display:contents}.kp-g .atuty{order:10;margin-top:16px;gap:8px}.atuty li{min-height:0;padding:12px;gap:10px;align-items:flex-start}.atuty svg{width:24px;height:24px}.atuty b{font-size:.92rem}.atuty small{font-size:.8rem}}
/* ramki opisu klienta: spokojne tlo zamiast rozowych ramek z paskiem */
.opis .wyr{background:#f4f6f8;border-left:0;color:var(--ink);padding:12px 16px}
.opis .wyr strong{color:var(--ink)}
.opis .wyr p,.opis .wyr li{text-align:left}
/* pasek promocji: jednolite ikony bez kolorowych pudelek i pasow */
.ikony li,.ikony-w .ikony li{border:1px solid var(--line);border-top:1px solid var(--line);background:#fff}
.ikony .ik,.ikony li:nth-child(even) .ik{background:none;color:var(--aq)}
.bz .ikony .ik,.ikony-w.bz .ikony .ik,.ikony-w.bz .ikony li:nth-child(even) .ik{color:var(--apv)}
.ikony .ik::before{display:none}
/* Podobne produkty: wyrazne podswietlenie kafla po najechaniu (klient 30.11 16:09) */
.pk{transition:border-color .2s,box-shadow .2s}
.pk:hover,.pk:focus-within{border-color:var(--ink);box-shadow:0 8px 22px rgba(16,24,32,.14)}
.pk:hover h3 a{text-decoration:underline}
@media (prefers-reduced-motion:reduce){.pk{transition:none}}
/* karty sekcji opisu: Gratisy, Pas piersiowy / Zestaw promocyjny */
.kk{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);margin-top:clamp(32px,3vw,48px);background:#fff;border:1px solid var(--line)}
.kk-t{padding:32px;min-width:0}
.kk-hd,.kk-ih{display:flex;align-items:center;gap:12px;color:var(--apv)}
.kk-hd svg,.kk-ih svg{flex:none}
.opis .kk-hd h3,.opis .kk-ih h3{margin:0!important;padding:0!important;border:0!important;color:var(--ink);font-size:clamp(19px,1.3vw,22px)!important;line-height:1.25}
.opis .kk-t p{text-align:left;hyphens:manual;-webkit-hyphens:manual}
.opis .kk-t>p{margin-top:16px}
.kk-w{margin-top:16px;font-weight:400}
.opis .kk-l{list-style:none;margin:16px 0 0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 24px}
.opis .kk-l li{position:relative;padding:0 0 0 22px;text-align:left;line-height:1.45}
.opis .kk-l li::before{content:"";position:absolute;left:0;top:.42em;width:9px;height:9px;background:var(--apv)}
.kk-c{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 16px;margin:0}
.opis .kk-t>.kk-c{margin-top:24px;padding-top:20px;border-top:1px solid var(--line)}
.kk-ce{font-weight:700;color:var(--ink)}
.kk-cw{display:inline-flex;align-items:baseline;gap:12px}
.kk-cw del{color:#3b4550;font-size:1rem}
.kk-cw b{font-size:clamp(26px,2vw,32px);font-weight:800;line-height:1;color:#b3120e}
.opis .kk-u{margin-top:12px;font-size:.92rem;line-height:1.5;color:#3b4550}
.kk-fw{display:flex;align-items:center;justify-content:center;padding:24px;background:#fff;border-left:1px solid var(--line);min-width:0}
.kk-of .kk-fw{border-left:0;border-right:1px solid var(--line)}
.opis .kk-fw .mk{margin:0;width:100%;background:none}
.opis .kk-fw .oi{display:block;width:100%;cursor:zoom-in}
.opis .kk-fw .oi img{display:block;width:100%;height:auto;max-height:340px;object-fit:contain}
.kk-zak{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px 24px;margin-top:24px;padding-top:20px;border-top:1px solid var(--line)}
.kk-zak .kk-c{flex-direction:column;gap:6px}
.kk-b.dok{margin:0;min-height:52px;padding:0 28px;background:var(--apv);font-size:1rem}
.kk-b.dok:hover{background:var(--apvd)}
.opis-s:not(.bz) .kk-hd,.opis-s:not(.bz) .kk-ih{color:var(--aq)}
.kk-ih{align-items:flex-start}.kk-ih svg{width:30px;height:30px;margin-top:-2px}
.opis .kk-it p,.opis .kk-it p+p{font-size:16px;line-height:1.55;color:var(--ink)}
.opis-s:not(.bz) .opis .kk-l li::before{background:var(--aq)}
/* karty Skladanie / Pakowanie: duze zdjecie, znak, krotki tekst, rowne kadry */
.kk-siat{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));grid-template-rows:auto auto auto;gap:0 24px;margin-top:clamp(32px,3vw,48px)}
.kk-i{display:grid;grid-template-rows:subgrid;grid-row:span 3;background:#fff;min-width:0;align-content:start}
.kk-ih{padding:20px 0 0}
.kk-it{padding:10px 0 0}
.opis .kk-it p{margin:0;text-align:left;hyphens:manual;-webkit-hyphens:manual;line-height:1.55}
.opis .kk-it p+p{margin-top:4px}
.kk-if{display:grid;grid-template-columns:minmax(0,1fr);gap:0;align-self:start}
.kk-if2{grid-template-columns:repeat(2,minmax(0,1fr));gap:4px}
.opis .kk-if .mk{margin:0;aspect-ratio:16/10;overflow:hidden;background:#d8dee4}
.opis .kk-if .oi{display:block;width:100%;height:100%;cursor:zoom-in}
.opis .kk-if .oi img{display:block;width:100%;height:100%;object-fit:cover;max-height:none}
.kk-n1{grid-template-columns:minmax(0,1fr)}
.kk-n1 .kk-i{grid-template-columns:minmax(0,7fr) minmax(0,5fr);grid-template-rows:auto 1fr;grid-row:auto;column-gap:32px;align-items:start}
.kk-n1 .kk-ih{grid-column:2;grid-row:1;padding-top:0}.kk-n1 .kk-it{grid-column:2;grid-row:2}
.kk-n1 .kk-if{grid-column:1;grid-row:1/3}

@media (max-width:900px){
.kk{grid-template-columns:minmax(0,1fr)}
.kk-gr .kk-fw{order:-1;border-left:0;border-bottom:1px solid var(--line)}
.kk-of .kk-fw{border-right:0;border-bottom:1px solid var(--line)}
.kk-t{padding:20px}.kk-fw{padding:16px}
.opis .kk-l{grid-template-columns:minmax(0,1fr)}
.kk-zak{flex-direction:column;align-items:stretch}.kk-b.dok{width:100%}
.kk-siat,.kk-n1 .kk-i{grid-template-columns:minmax(0,1fr)}
.kk-siat{gap:16px}.kk-i{grid-row:auto;grid-template-rows:auto}
.kk-n1 .kk-ih,.kk-n1 .kk-it,.kk-n1 .kk-if{grid-column:1;grid-row:auto}

.kk-ih{padding:16px 0 0}.kk-it{padding:8px 0 0}
}
'''
