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

# 02.12 klient WA 18:22 "chce zaczac zbierac opinie": formularz opinii o produkcie (gwiazdki 1-5, tresc, podpis),
# publikacja po sprawdzeniu zakupu; w WooCommerce: natywne opinie produktow "tylko zweryfikowani wlasciciele" (bez platnych wtyczek)
FORM_CSS = """
.opf{margin-top:28px;background:#fff;border:1px solid var(--line)}
.opf>summary{list-style:none;cursor:pointer;display:flex;align-items:center;justify-content:space-between;gap:16px;padding:18px 22px;font-weight:700;font-size:1.05rem}
.opf>summary::-webkit-details-marker{display:none}.opf>summary span.b{flex:none;padding:10px 18px;background:var(--ink);color:#fff;font-size:.95rem}
.opf[open]>summary span.b{background:#5b6670}
.opf form{display:grid;gap:14px;padding:0 22px 22px;max-width:720px}
.opf fieldset{border:0;margin:0;padding:0}.opf legend{font-weight:600;margin-bottom:6px}
.opf .gwz{display:inline-flex;flex-direction:row-reverse;gap:4px}.opf .gwz input{position:absolute;opacity:0;width:1px;height:1px}
.opf .gwz label{cursor:pointer;width:34px;height:34px;display:block}.opf .gwz svg{width:34px;height:34px;fill:#d5dbe0;transition:fill .15s}
.opf .gwz input:checked~label svg,.opf .gwz label:hover svg,.opf .gwz label:hover~label svg{fill:#a14a00}
.opf .gwz input:focus-visible+label{outline:2px solid var(--ink);outline-offset:2px}
.opf label.p{display:grid;gap:6px;font-weight:600}.opf textarea,.opf input[type=text],.opf input[type=email]{font:inherit;font-weight:400;padding:11px 12px;border:1px solid #cfd6dd;background:#fff;width:100%}
.opf textarea{min-height:120px;resize:vertical}.opf .zg{display:flex;gap:10px;align-items:flex-start;font-size:.92rem}.opf .zg input{width:18px;height:18px;margin-top:2px;flex:none;accent-color:var(--ink)}
.opf .dw{display:grid;grid-template-columns:1fr 1fr;gap:14px}.opf .btn{justify-self:start}.opf .ok{padding:14px 16px;background:#e8f5ec;border-left:4px solid #0b7a3e;margin:0}.opf .er{color:#b3261e;font-size:.9rem;margin:0}
@media (max-width:640px){.opf .dw{grid-template-columns:1fr}.opf>summary{flex-wrap:wrap;padding:16px}.opf form{padding:0 16px 16px}}
"""
CSS = CSS + FORM_CSS
def formularz(nazwa):
    gw = ''.join(f'<input type="radio" name="ocena" id="oc{i}" value="{i}"><label for="oc{i}" title="{i} na 5"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{GWIAZDKA}"/></svg><span class="skip">{i} na 5</span></label>' for i in range(5, 0, -1))
    return (f'<details class="opf" id="dodaj-opinie"><summary>Kupiłeś ten produkt? Oceń go i pomóż innym w wyborze<span class="b">Napisz opinię</span></summary>'
            f'<form novalidate data-produkt="{E(nazwa)}"><fieldset><legend>Twoja ocena</legend><div class="gwz">{gw}</div></fieldset>'
            f'<label class="p">Opinia<textarea name="tresc" maxlength="2000" required placeholder="Jak sprawdza się produkt? Co się podoba, co można poprawić?"></textarea></label>'
            f'<div class="dw"><label class="p">Imię lub podpis<input type="text" name="podpis" maxlength="60" required autocomplete="given-name"></label>'
            f'<label class="p">E-mail (nie będzie publikowany)<input type="email" name="email" required autocomplete="email"></label></div>'
            f'<label class="zg"><input type="checkbox" name="kupilem" required><span>Kupiłem ten produkt w sklepie TREG. Opinia pojawi się po sprawdzeniu zakupu.</span></label>'
            f'<p class="er" hidden></p><button class="btn ciem" type="submit">Wyślij opinię</button></form></details>'
            '<script>(function(){var f=document.querySelector("#dodaj-opinie form");if(!f)return;f.addEventListener("submit",function(e){e.preventDefault();var er=f.querySelector(".er"),b=[];'
            'if(!f.querySelector("[name=ocena]:checked"))b.push("wybierz ocenę");if(!f.tresc.value.trim())b.push("wpisz opinię");if(!f.podpis.value.trim())b.push("podaj podpis");'
            'if(!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(f.email.value))b.push("podaj poprawny e-mail");if(!f.kupilem.checked)b.push("potwierdź zakup");'
            'if(b.length){er.textContent="Uzupełnij: "+b.join(", ")+".";er.hidden=false;return}'
            'f.innerHTML=\'<p class="ok"><b>Dziękujemy za opinię!</b> Pojawi się na stronie po sprawdzeniu zakupu.</p>\'})})()</script>')

def sekcja(zestaw, tytul=None, lead=None, produkt=None):
    """zestaw: futura / bieznia / wanna / glowna; produkt: nazwa produktu -> formularz "Napisz opinie" (02.12)"""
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
            f'    <div class="tor" id="opn-t" data-tor data-auto="5000" aria-roledescription="karuzela" aria-label="Opinie klientów">{"".join(karta(k) for k in klucze)}</div>\n'
            + (f'    {formularz(produkt)}\n' if produkt else '') + f'  </div>\n{JS}\n</section>')
