# Opinie kupujacych z Ceneo (sklepy tej samej firmy TREG): bieznie z apvsport.pl, wanny z aquaholm.pl.
# Teksty slowo w slowo ze stron sklepow na Ceneo (pobrane 30.11.2026), bez poprawek. Bez liczby opinii i bez AggregateRating.
import html as H
E = H.escape

CENEO = {'apv': ('apvsport.pl', 'https://www.ceneo.pl/sklepy/apvsport.pl-s15238'),
         'aq': ('aquaholm.pl', 'https://www.ceneo.pl/sklepy/aquaholm.pl-s15164')}

# (klucz, autor, kierunek, tekst)
# klient 30.11 21:37-21:40: "Opinie klientow", wszystkie opinie (dynamiczna karuzela). Dane: opinie_ceneo.json (pobrane z Ceneo 30.11.2026, teksty 1:1).
import json as _json, os as _os
_D = _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'opinie_ceneo.json'), encoding='utf-8'))
O = {}
for _k in ('apv', 'aq'):
    for _o in _D[_k]:
        O[_o['id']] = (_o['autor'], _k, _o['tekst'], _o['data'], _o['ocena'])
_APV = [o['id'] for o in _D['apv']]; _AQ = [o['id'] for o in _D['aq']]
_WSZ = sorted(O, key=lambda k: O[k][3], reverse=True)
ZESTAWY = {'futura': _APV + _AQ, 'bieznia': _APV + _AQ, 'wanna': _AQ + _APV, 'glowna': _WSZ}

GWIAZDKA = 'M12 2.6l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.4l-5.9 3.3 1.3-6.6-4.9-4.6 6.6-.8z'
def gwiazdki(cls='gw'):
    p = ''.join(f'<path transform="translate({i * 24} 0)" d="{GWIAZDKA}"/>' for i in range(5))
    return f'<svg class="{cls}" viewBox="0 0 120 24" width="120" height="24" role="img" aria-label="Ocena 5 na 5"><title>Ocena 5 na 5</title>{p}</svg>'

def karta(k):
    autor, kier, tekst, data, ocena = O[k]
    sklep = CENEO[kier][0]
    assert ocena == '5/5', ocena
    akap = ''.join(f'<p>{E(a, quote=False)}</p>' for a in tekst.split('\n\n'))
    dl = ' dl' if len(tekst) > 300 else ''
    return (f'<figure class="opk{dl}">{gwiazdki()}<blockquote class="opk-t">{akap}</blockquote>'
            + ('<button type="button" class="opk-r" aria-expanded="false">Czytaj całą opinię</button>' if dl else '')
            + f'<figcaption><span class="kw {kier}"></span><span><b>{E(autor)}</b><small>{data[8:10]}.{data[5:7]}.{data[:4]} · Ceneo, {sklep} (marka TREG)</small></span></figcaption></figure>')

CSS = '''
/* karuzela opinii: licznik + strzalki, takze na telefonie (klient 30.11 21:40) */
.opn-r{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:12px 24px;margin-top:16px}.opn-r .lead{margin:0;flex:1 1 320px}.opn .tor{margin-top:16px}
@media (max-width:900px){.opn-r .opn-n{width:100%;justify-content:space-between}.opn-n .nav button{width:46px;height:46px}.opn-n .nav button::before{left:15px;top:16px}}
.opn-n{display:flex;align-items:center;gap:14px;flex:none}.opn-l{font-size:.9rem;color:#3b4550;font-weight:600;white-space:nowrap}
/* opinie z Ceneo: belka oceny (ocena + marka TREG + Ceneo) i karty rownej wysokosci */
.opn .sg{display:flex;flex-wrap:nowrap;align-items:center;justify-content:space-between;gap:16px 32px;margin-bottom:20px}.opn .sg h2{flex:1;min-width:0}.opn .sg .nav{flex:none}
.opn h2{display:flex;align-items:center;gap:12px}
.opn-b{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:16px 32px;padding:20px 24px;background:#fff;border:1px solid var(--line)}
.opn-oc{display:flex;flex-wrap:wrap;align-items:center;gap:16px 40px;margin:0}
.opn-oc .r{display:flex;align-items:center;gap:16px;padding:0;background:none;border:0}
.opn-oc b{font-size:clamp(36px,2.6vw,48px);line-height:1;font-weight:800;font-stretch:92%;color:var(--ink)}
.opn-oc .gw{width:120px;height:24px}
.opn-oc .r>span{display:flex;flex-direction:column;align-items:flex-start;gap:6px}
.opn-oc .tg{display:inline-block;padding:4px 10px;background:var(--ink);color:#fff;font-size:.78rem;font-weight:800;letter-spacing:.05em;text-transform:uppercase;line-height:1.3}
.opn-oc small{display:block;margin:0;font-size:.95rem;color:var(--ink);font-weight:600;line-height:1.35}
.opn-a{display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:flex-end}
.opn-a .btn{min-height:52px}
.opn-wk{grid-column:1/-1;max-width:none;margin:0;padding:14px 0 0;border-top:1px solid var(--line);background:none;color:var(--ink);font-size:.95rem;line-height:1.55}
.opn-wk b{font-weight:800}
.opn .lead{max-width:80ch;margin:16px 0 0;color:#3b4550;font-size:.98rem}
.gw{display:block;fill:#a14a00;flex:none}
.opn .tor{grid-auto-columns:min(86vw,clamp(300px,calc((100% - 48px)/3),520px));align-items:stretch;margin-top:24px;gap:24px}
.opk{margin:0;display:flex;flex-direction:column;background:#fff;border:1px solid var(--line);padding:24px;min-width:0;position:relative}
.opk .gw{width:110px;height:22px}
.opk-t{margin:16px 0 0;font-size:1rem;line-height:1.6;color:var(--ink)}
.opk-t p{margin:0}.opk-t p+p{margin-top:12px}
.opk.dl:not(.on) .opk-t{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:7;overflow:hidden}
.opk-r{align-self:flex-start;margin-top:8px;padding:8px 0;min-height:44px;border:0;background:none;font:700 .95rem Archivo,"Archivo fb",Arial,sans-serif;color:var(--ink);text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.opk figcaption{display:flex;gap:12px;align-items:center;margin-top:auto;padding-top:16px;border-top:1px solid var(--line)}
.opk-t{margin-bottom:16px}
.opk-r{margin-top:-8px;margin-bottom:12px}
.opk figcaption .kw{width:12px;height:12px;margin:0;flex:none}
.opk figcaption b{display:block;font-size:1rem}
.opk figcaption small{display:block;color:#3b4550;font-size:.88rem;line-height:1.4}
@media (max-width:900px){.opn .sg{display:block;margin-bottom:16px}.opn-b{grid-template-columns:minmax(0,1fr);padding:16px;gap:16px}.opn-oc .r{gap:8px 12px;flex-wrap:wrap}.opn-oc .r>span{flex-basis:100%}.opn h2{display:block;font-size:clamp(22px,6vw,26px)}.opn h2 .kw{display:inline-block;vertical-align:.12em;margin-right:8px}.opn-a{justify-content:stretch}.opn-a .btn{flex:1;justify-content:center}.opn .tor{grid-auto-columns:min(84vw,420px);gap:16px}.opk{padding:20px}}
'''

JS = ('<script>document.querySelectorAll(".opk-r").forEach(function(b){b.addEventListener("click",function(){var k=b.parentNode,on=k.classList.toggle("on");'
      'b.setAttribute("aria-expanded",on);b.textContent=on?"Zwiń opinię":"Czytaj całą opinię"})})</script>')

WKROTCE = '<b>Wkrótce wspólna ocena TREG.</b> Po zebraniu opinii pod treg.pl (Opinie Zaufane Ceneo) ta sekcja pokaże wspólną ocenę ze wszystkich sklepów TREG.'

def sekcja(zestaw, tytul=None, lead=None):
    """zestaw: futura / bieznia / wanna / glowna"""
    klucze = ZESTAWY[zestaw]
    kier = {O[k][1] for k in klucze}
    kolej = [x for x in ('apv', 'aq') if x in kier]
    if tytul is None:
        tytul = 'Opinie klientów'   # klient 30.11 21:37
    if lead is None:
        lead = f'Wszystkie opinie z Ceneo ({len(klucze)}) ze sklepów marki TREG: apvsport.pl (bieżnie) i aquaholm.pl (wanny). Teksty bez zmian.'
    kw = kolej[0] if len(kolej) == 1 else 'apv'
    oceny = ''.join(f'<div class="r {k}"><b>5,0</b>{gwiazdki()}<span><span class="tg">Sklep marki TREG</span><small>Ocena sklepu {CENEO[k][0]} (marka TREG) na Ceneo</small></span></div>' for k in kolej)
    if len(kolej) == 2:
        przyc = ''.join(f'<a class="btn {k}" href="{CENEO[k][1]}" target="_blank" rel="noopener">Zobacz opinie {CENEO[k][0]} na Ceneo</a>' for k in kolej)
    else:
        przyc = f'<a class="btn {kolej[0]}" href="{CENEO[kolej[0]][1]}" target="_blank" rel="noopener">Zobacz opinie na Ceneo</a>'
    nav = '<div class="opn-n"><span class="opn-l" data-licz="opn-t" aria-live="polite"></span><div class="nav" data-nav="opn-t"><button type="button" data-k="-1" aria-label="Poprzednie opinie"></button><button type="button" data-k="1" aria-label="Następne opinie"></button></div></div>'
    return (f'<section class="sek szary opn" id="opinie" aria-labelledby="h-opinie">\n  <div class="wrap">\n'
            f'    <div class="sg"><h2 id="h-opinie"><span class="kw {kw}"></span>{E(tytul)}</h2></div>\n'
            f'    <div class="opn-b"><div class="opn-oc">{oceny}</div><div class="opn-a">{przyc}</div><p class="opn-wk">{WKROTCE}</p></div>\n'
            f'    <div class="opn-r"><p class="lead">{E(lead)}</p>{nav}</div>\n'
            f'    <div class="tor" id="opn-t" data-tor data-auto="5000" aria-roledescription="karuzela" aria-label="Opinie klientów">{"".join(karta(k) for k in klucze)}</div>\n  </div>\n{JS}\n</section>')
