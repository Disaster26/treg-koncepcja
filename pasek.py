# Pasek korzysci w kartach list (klient WA 03.12 19:19-19:44): "Darmowa wysylka, Raty 0%, PayPo 30 dni, BLIK - w 1 rzedzie" pod kafelkami.
# Wspolny dla sklep.py (listy kategorii) i build.py (polecane na glownej, strony miast).
# Lekko: ikony jako CSS mask (data URI raz w stylu strony), w karcie tylko <i class> + tekst: bez SVG w kartach, obrazow, JS i zapytan.
from html import escape as E
from urllib.parse import quote

ZN_ATK = {
    'wysylka': '<path d="M2 6h12v10H2z"/><path d="M14 9h4.5l3.5 3.5V16h-8"/><rect x="4.5" y="16.5" width="4" height="4"/><rect x="15.5" y="16.5" width="4" height="4"/>',
    'raty': '<path d="M3 3h18v18H3z"/><path d="M8 16 16 8"/><rect x="7" y="7" width="2.6" height="2.6"/><rect x="14.4" y="14.4" width="2.6" height="2.6"/>',
    'paypo': '<path d="M3 5h18v16H3z"/><path d="M3 10h18M8 3v4M16 3v4"/><rect x="13" y="13.5" width="4" height="4"/>',
    'blik': '<path d="M6 2h12v20H6z"/><path d="M10 18.5h4"/><rect x="8.6" y="9" width="1.8" height="1.8"/><rect x="11.1" y="9" width="1.8" height="1.8"/><rect x="13.6" y="9" width="1.8" height="1.8"/>',
}
ATK_LI = [('wysylka', 'Darmowa', 'wysyłka', 'Darmowa wysyłka'), ('raty', 'Raty', '0%', 'Raty 0%, RRSO 0%'),
          ('paypo', 'PayPo', '30 dni', 'Zapłać za 30 dni PayPo'), ('blik', 'BLIK', '', 'Płatność BLIK')]
ATK_KARTA = '<ul class="at-c" aria-label="Darmowa wysyłka, raty 0%, PayPo 30 dni, BLIK">' + ''.join(
    f'<li title="{E(o)}"><i class="i-{z}"></i><span>{E(a)}{"<br>" + E(b) if b else ""}</span></li>' for z, a, b, o in ATK_LI) + '</ul>'

def maska(d, sw='1.9', lc='square'):
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23000' stroke-width='{sw}' "
           f"stroke-linecap='{lc}' stroke-linejoin='{'miter' if lc == 'square' else 'round'}'>{d.replace(chr(34), chr(39))}</svg>")
    return 'url("data:image/svg+xml,' + quote(svg, safe="/:=' ,.%-") + '")'

CSS_IKONY = (''.join(f'.at-c .i-{z}{{--m:{maska(ZN_ATK[z])}}}' for z, *_ in ATK_LI)
             + '.at-c i,.chipy i{display:block;flex:none;background:currentColor;-webkit-mask:var(--m) center/contain no-repeat;mask:var(--m) center/contain no-repeat}'
             + '.at-c i{width:18px;height:18px;color:var(--aq)}.chipy i{width:13px;height:13px}')
CSS_BAZA = ('.at-c{list-style:none;margin:10px 0 2px;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4px}'
            '.at-c li{display:flex;flex-direction:column;align-items:center;gap:3px;margin:0;padding:5px 2px;background:#f4f6f8;font-size:11px;font-weight:700;line-height:1.2;color:var(--ink);text-align:center;white-space:nowrap;min-width:0}'
            '.at-c li::before{content:none}.at-c span{max-width:100%}'
            '@media (min-width:641px) and (max-width:1100px){.at-c{gap:3px}.at-c li{font-size:10px;padding:4px 0;letter-spacing:-.01em}}')
