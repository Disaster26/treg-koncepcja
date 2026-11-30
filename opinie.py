# Opinie kupujacych z Ceneo (sklepy tej samej firmy TREG): bieznie z apvsport.pl, wanny z aquaholm.pl.
# Teksty slowo w slowo ze stron sklepow na Ceneo (pobrane 30.11.2026), bez poprawek. Bez liczby opinii i bez AggregateRating.
import html as H
E = H.escape

CENEO = {'apv': ('apvsport.pl', 'https://www.ceneo.pl/sklepy/apvsport.pl-s15238'),
         'aq': ('aquaholm.pl', 'https://www.ceneo.pl/sklepy/aquaholm.pl-s15164')}

# (klucz, autor, kierunek, tekst)
O = {
    'decyzja': ('U...o', 'apv', 'Najlepsza decyzja w tym roku!! Jako mama dwójki maluchów nie miałam szans wyrwać się na siłownię, a pogoda za oknem nie zachęca. Pan na infolinii doradził mi solidną bieżnię. Teraz biegam, kiedy dzieci śpią. Zaczęłam od marszów, a dziś zrobiłam swoje pierwsze 5 km! Dziękuję za cierpliwość i pomoc w wyborze, jestem przeszczęśliwa!'),
    'sklep': ('U...o', 'apv', 'super sklep naprawdę polecam długo szukałem dobrej bieżni i tutaj mieli najlepszą cenę a do tego darmowa dostawa wszystko przyszło w całości nic nie uszkodzone śrubki wszystkie były w komplecie złożyłem sam w pół godziny i już biegam pozdrawiam ekipę'),
    'porzadek': ('U...o', 'apv', 'Wszystko w najlepszym porządku! Błyskawiczna i sprawna transakcja oraz w pełni profesjonalna obsługa. Sama bieżnia jest bardzo dobrej jakości.'),
    'tadeusz': ('Tadeusz', 'apv', 'Polecam! Bieżnia z serii futura prestige jest świetna i warta każdej złotówki. Czuć wysoką jakość wykonania. Urządzenie działa płynnie i cicho, a obsługa jest intuicyjna. Dodatkowy plus to wielki, dotykowy ekran, który służy również jako tablet. Jestem bardzo zadowolony z zakupu - bieżnia spełniła moje oczekiwania'),
    'apv8000': ('U...o', 'apv', 'Kupiłam bieżnię APV8000 i jestem zadowolona. Super bieżnia! Kupiłam ją na obecnej promocji – stosunek jakości do ceny jest niesamowity. Sprzęt jest bardzo solidny, wykonany z dobrych materiałów i jest stabilny, ponadto ma mocny silnik. Bardzo miłym zaskoczeniem są dodatki, których nie spodziewałam się w tak niskiej cenie. Masażer idealnie sprawdza się do rozluźnienia mięśni po treningu, a mata świetnie wycisza sprzęt i chroni podłogę. Dołączony olej i inne akcesoria to super gratis od producenta, dzięki któremu od razu mogłam zacząć ćwiczyć.'),
    'futura': ('U...o', 'apv', 'Długo szukałem bieżni, która poradzi sobie z intensywnymi treningami i model APV8000 Futura prestige okazał się strzałem w dziesiątkę. Sprzęt jest bardzo duży i masywny, dzięki czemu zapewnia pełną stabilność nawet podczas szybkiego biegu – zero drgań czy chybotania. Silnik ma ogromną moc, co czuć od pierwszych sekund. Bieżnia płynnie zmienia prędkości i bez problemu radzi sobie z dużym obciążeniem. Największym plusem jest jednak komfort. Pas biegowy jest na tyle szeroki i długi, że zapewnia pełną swobodę ruchów, a system amortyzacji świetnie chroni stawy. Nawet po długim treningu nie czuć zmęczenia. Wrażenie robi też 16-calowy wyświetlacz. Ekran jest gigantyczny, bardzo czytelny i intuicyjny w obsłudze. Dzięki niemu śledzenie parametrów treningowych czy oglądanie filmów w trakcie biegu to czysta przyjemność. To sprzęt, który jakością dorównuje profesjonalnym bieżniom z siłowni. Z czystym sumieniem polecam każdemu, kto szuka solidnego i komfortowego urządzenia do domowego cardio!'),
    'jaroslaw': ('Jarosław', 'apv', 'Bieżnia elektryczna, model APV8000 SERIA FUTURA PRESTIGE 6KM\n\nPolecam. Bieżnia bdb. Cicha,duży ekran , ja ściągnąłem sobie aplikację do chodzenia Bitgym i mam chodzenie ze zwiedzaniem . *****'),
    'paleta': ('Użytkownik Ceneo', 'aq', 'Super kontakt ze sklepem i ekspresowa wysyłka. Wanna dotarła na palecie świetnie zabezpieczona, wszystko działa bez zarzutu. Polecam!'),
    'solidna': ('Użytkownik Ceneo', 'aq', 'Bardzo solidna, profesjonalna i uczciwa firma. Wanna bez zastrzeżeń. Posiadają serwis, który pomoże zainstalować zakupiony produkt'),
    'szklana': ('n...p', 'aq', '"Szklana" wanna robi wrażenie na wszystkich :) Jakość towaru bez zarzutu. Do tego błyskawiczna dostawa i miła obsługa. POLECAM!'),
    'blyskawicznie': ('m...9', 'aq', 'Szybko wręcz błyskawicznie dostarczona przesyłka, jestem zachwycona! Bardzo dobrej jakości wanna! Pozdrawiam i w 100 % polecam!'),
    'zgodny': ('T...z', 'aq', 'Wszystko w najlepszym porządku (kontakt, wysyłka oraz sam przedmiot w 100% zgodny z opisem). Transakcja przebiegła pomyślnie. Zdecydowanie polecam i pozdrawiam!'),
}

ZESTAWY = {
    'futura': ['tadeusz', 'futura', 'jaroslaw', 'decyzja', 'apv8000'],
    'bieznia': ['decyzja', 'sklep', 'porzadek', 'apv8000', 'tadeusz'],
    'wanna': ['paleta', 'solidna', 'szklana', 'blyskawicznie', 'zgodny'],
    'glowna': ['decyzja', 'paleta', 'tadeusz', 'solidna', 'sklep'],
}

GWIAZDKA = 'M12 2.6l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.4l-5.9 3.3 1.3-6.6-4.9-4.6 6.6-.8z'
def gwiazdki(cls='gw'):
    p = ''.join(f'<path transform="translate({i * 24} 0)" d="{GWIAZDKA}"/>' for i in range(5))
    return f'<svg class="{cls}" viewBox="0 0 120 24" width="120" height="24" role="img" aria-label="Ocena 5 na 5"><title>Ocena 5 na 5</title>{p}</svg>'

def karta(k):
    autor, kier, tekst = O[k]
    sklep = CENEO[kier][0]
    akap = ''.join(f'<p>{E(a, quote=False)}</p>' for a in tekst.split('\n\n'))
    dl = ' dl' if len(tekst) > 300 else ''
    return (f'<figure class="opk{dl}">{gwiazdki()}<blockquote class="opk-t">{akap}</blockquote>'
            + ('<button type="button" class="opk-r" aria-expanded="false">Czytaj całą opinię</button>' if dl else '')
            + f'<figcaption><span class="kw {kier}"></span><span><b>{E(autor)}</b><small>Opinia z Ceneo, {sklep} (marka TREG)</small></span></figcaption></figure>')

CSS = '''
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
@media (max-width:900px){.opn .sg{display:block;margin-bottom:16px}.opn .sg .nav{display:none}.opn-b{grid-template-columns:minmax(0,1fr);padding:16px;gap:16px}.opn-oc .r{gap:8px 12px;flex-wrap:wrap}.opn-oc .r>span{flex-basis:100%}.opn h2{display:block;font-size:clamp(22px,6vw,26px)}.opn h2 .kw{display:inline-block;vertical-align:.12em;margin-right:8px}.opn-a{justify-content:stretch}.opn-a .btn{flex:1;justify-content:center}.opn .tor{grid-auto-columns:min(84vw,420px);gap:16px}.opk{padding:20px}}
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
        tytul = {'futura': 'Opinie kupujących bieżnie w apvsport.pl, sklepie marki TREG', 'bieznia': 'Opinie kupujących bieżnie w apvsport.pl, sklepie marki TREG',
                 'wanna': 'Opinie kupujących wanny w aquaholm.pl, sklepie marki TREG', 'glowna': 'Opinie kupujących sklepów marki TREG: apvsport.pl i aquaholm.pl'}[zestaw]
    if lead is None:
        if len(kolej) == 2:
            lead = '5 najlepszych opinii kupujących z Ceneo: bieżnie ze sklepu apvsport.pl i wanny ze sklepu aquaholm.pl. Oba sklepy to marki TREG z Bielska Podlaskiego.'
        else:
            lead = f'5 najlepszych opinii kupujących ze sklepu {CENEO[kolej[0]][0]} na Ceneo. {CENEO[kolej[0]][0]} to sklep marki TREG z Bielska Podlaskiego, pełne teksty bez skrótów.'
    kw = kolej[0] if len(kolej) == 1 else 'apv'
    oceny = ''.join(f'<div class="r {k}"><b>5,0</b>{gwiazdki()}<span><span class="tg">Sklep marki TREG</span><small>Ocena sklepu {CENEO[k][0]} (marka TREG) na Ceneo</small></span></div>' for k in kolej)
    if len(kolej) == 2:
        przyc = ''.join(f'<a class="btn {k}" href="{CENEO[k][1]}" target="_blank" rel="noopener">Zobacz opinie {CENEO[k][0]} na Ceneo</a>' for k in kolej)
    else:
        przyc = f'<a class="btn {kolej[0]}" href="{CENEO[kolej[0]][1]}" target="_blank" rel="noopener">Zobacz opinie na Ceneo</a>'
    nav = '<div class="nav" data-nav="opn-t"><button type="button" data-k="-1" aria-label="Poprzednie opinie"></button><button type="button" data-k="1" aria-label="Następne opinie"></button></div>'
    return (f'<section class="sek szary opn" id="opinie" aria-labelledby="h-opinie">\n  <div class="wrap">\n'
            f'    <div class="sg"><h2 id="h-opinie"><span class="kw {kw}"></span>{E(tytul)}</h2>{nav}</div>\n'
            f'    <div class="opn-b"><div class="opn-oc">{oceny}</div><div class="opn-a">{przyc}</div><p class="opn-wk">{WKROTCE}</p></div>\n'
            f'    <p class="lead">{E(lead)}</p>\n'
            f'    <div class="tor" id="opn-t" data-tor>{"".join(karta(k) for k in klucze)}</div>\n  </div>\n{JS}\n</section>')
