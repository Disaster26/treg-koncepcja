# Sklep treg.pl: karty wszystkich produktow, kategorie, koszyk, dostawa, regulamin, polityka prywatnosci, kontakt, o firmie.
# Dane: produkty.json (dane_sklepu.py, aquaholm.pl Store API 24.11.2026), tresci regulaminu i polityki z treg.pl (strony WP 648, 655).
# Kolejnosc: build.py -> miasta.py -> produkt.py -> sklep.py (sklep.py importuje produkt, wiec wystarczy build.py + sklep.py).
import json, os, re, html as H
import produkt
from miasta import NAGL, STOPKA, LB, BAZA, WA, idx, wytnij, popraw_linki
STYL_P = produkt.STYL_P
E = H.escape
P = json.load(open('produkty.json', encoding='utf-8'))
PID = {p['id']: p for p in P}

# dane do zwyklego przelewu (klient WA 30.11 18:14, wspolne dla wszystkich sklepow)
PRZELEW = {'konto': '83 1870 1045 2078 1075 7170 0001', 'odbiorca': 'TREG Łukasz Pawluczuk', 'adres': 'ul. 30 Lipca 2, 17-100 Bielsk Podlaski'}

def zl(n): return f'{n:,}'.replace(',', ' ') + ' zł'

STYL_S = STYL_P.replace('</style>', '''
.kat{padding:clamp(28px,4vw,64px) 0 clamp(22px,3vw,40px);background:var(--g)}
.kat h1{font-size:clamp(34px,3.4vw,64px);font-stretch:92%;max-width:24ch}
.cech .cf{max-width:760px;width:100%}.cech:nth-of-type(even) .cf{justify-self:end}
.cech .cf img{aspect-ratio:4/3;object-fit:cover;width:100%;height:auto}
.kat+.sek{padding-top:clamp(24px,2.6vw,44px)}
.kat .lead{max-width:76ch;font-size:clamp(18px,1.2vw,21px);margin-top:16px}
.filtry{display:flex;flex-wrap:wrap;gap:10px;margin-top:26px;align-items:center}
.filtry button{min-height:46px;padding:0 18px;border:2px solid var(--ink);background:#fff;font:700 1rem Archivo,Arial,sans-serif;cursor:pointer;border-radius:2px}
.filtry button[aria-pressed="true"]{background:var(--ink);color:#fff}
.filtry label{margin-left:auto;display:flex;align-items:center;gap:10px;font-weight:600}
.filtry select{min-height:46px;padding:0 12px;border:2px solid var(--line);background:#fff;font:600 1rem Archivo,Arial,sans-serif}
.ile{margin:18px 0 0;color:var(--mut)}
.siat{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,290px),1fr));gap:clamp(16px,1.6vw,28px)}
.kt{display:flex;flex-direction:column;background:#fff;border:1px solid var(--line)}
.kt .f{display:block;aspect-ratio:4/3;overflow:hidden;background:#fff;border-bottom:1px solid var(--line)}
.kt .f img{width:100%;height:100%;object-fit:contain}
.kt .in{display:flex;flex-direction:column;flex:1;padding:16px 18px 18px}
.kt h2,.kt h3{font-size:1.12rem;line-height:1.3;font-weight:700;font-stretch:100%;letter-spacing:0;display:flex;gap:10px;align-items:baseline}.kt h2 .kw,.kt h3 .kw{flex:none}.kt h2 a,.kt h3 a{text-decoration:none;color:var(--ink);min-width:0}.kt h2 a:hover,.kt h3 a:hover{text-decoration:underline}
.kt .po{margin-top:8px;color:var(--mut);font-size:.95rem;line-height:1.45}
/* 02.12 karty jak kettlersport.pl (klient WA 22:14-22:21): nazwa wersalikami, cena, "Oszczedzasz", ramki parametrow w pigulce */
.kt h2,.kt h3{text-transform:uppercase;font-size:.98rem!important;font-weight:600!important;letter-spacing:.02em!important;line-height:1.35!important}
.kt .cena{margin-top:12px;padding-top:0;display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 12px}.kt .cena b{font-size:1.35rem}.kt .cena s{color:var(--mut);font-size:.95rem}
.osz{display:inline-block;margin-top:8px;padding:5px 10px;background:#fbf1c7;color:#1e2124;font-weight:700;font-size:.88rem;align-self:flex-start}
.chipy{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 0;padding:0;list-style:none}
.chipy li{display:inline-flex;align-items:center;gap:5px;border:1px solid #2b2f33;padding:3px 8px;font-size:.74rem;font-weight:600;letter-spacing:.03em;text-transform:uppercase;line-height:1.3;color:#1e2124;background:#fff;white-space:nowrap}
.chipy svg{width:13px;height:13px;flex:none}
.kt .dost{margin-top:auto;padding-top:12px;display:flex;flex-wrap:wrap;gap:4px 12px;align-items:center}.kt .dost .gratis{color:#0b7a3e;font-weight:600}
.kt .dok{margin-top:10px}
.szary .kt{border-color:#dfe4e9}
.kt[hidden]{display:none}
.nk{white-space:nowrap;font-weight:800;letter-spacing:.02em}
.przel{margin-top:20px;padding:16px 20px;border:1px solid var(--line);background:#f4f6f8}.przel h3{font-size:1.15rem}.przel dl{margin-top:8px}.przel[hidden]{display:none}
.zamf .op-z>span{font-weight:800}
.zamf.dost-b{margin-top:18px;padding:14px 18px 16px}.zamf.dost-b fieldset{margin:0}.zamf.dost-b legend{margin-bottom:2px}
.zamf .op[hidden],.zamf [data-adres][hidden]{display:none}
.zamf .odb{background:#fff;border-left:4px solid var(--ink);padding:12px 14px;margin-top:8px;font-weight:400}
.razem[hidden],.potw dt[hidden],.potw dd[hidden]{display:none}
.gl .duze{aspect-ratio:auto;min-height:clamp(260px,34vw,620px);display:flex;align-items:center;justify-content:center}
.gl .duze img{width:auto;max-width:100%;height:auto;max-height:min(70vh,760px);object-fit:contain}
.mini{grid-template-columns:repeat(8,minmax(0,1fr))}
.lst{columns:2;column-gap:clamp(24px,3vw,60px);margin:18px 0 0;padding-left:0;list-style:none;max-width:1200px}
.lst li{break-inside:avoid;position:relative;padding:0 0 10px 26px;line-height:1.45}
.lst li::before{content:"";position:absolute;left:2px;top:.42em;width:9px;height:9px;background:var(--aq)}
.bz .lst li::before{background:var(--apv)}
.lst-h{font-size:clamp(20px,1.4vw,26px);margin-top:clamp(30px,3vw,50px)}
.mat{max-width:80ch;margin-top:14px;color:var(--mut)}
.dok.pyt{background:var(--ink)}
.wa-k{margin-top:12px;display:inline-flex}
.tekst{padding:clamp(30px,4vw,64px) 0 clamp(50px,6vw,90px)}
.tekst .wrap{max-width:980px}
.tekst h1{font-size:clamp(32px,3vw,54px);font-stretch:92%}
.tekst h2{font-size:clamp(22px,1.6vw,30px);margin-top:36px}
.tekst h3{font-size:1.15rem;margin-top:24px}
.tekst p,.tekst li{line-height:1.6;max-width:80ch}.tekst p{margin-top:12px}
.tekst ul,.tekst ol{margin:12px 0 0 22px}.tekst li{margin-top:6px}
.tekst .okr{margin-bottom:18px}
.kosz-s{padding:clamp(28px,4vw,60px) 0 clamp(50px,6vw,90px)}
.kosz-s h1{font-size:clamp(32px,3vw,54px);font-stretch:92%}
.kg{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(24px,4vw,70px);align-items:start;margin-top:26px}
#lista{list-style:none;margin:0;padding:0;border-top:1px solid var(--line)}
.poz{display:grid;grid-template-columns:160px minmax(0,1fr) auto auto auto;gap:16px;align-items:center;padding:16px 0;border-bottom:1px solid var(--line)}
.poz img{width:160px;height:128px;object-fit:contain;background:#fff}
.poz .nz{font-weight:700;color:var(--ink);text-decoration:none}.poz .nz:hover{text-decoration:underline}
.poz .cj{display:block;color:var(--mut);font-size:.93rem;margin-top:4px}
.poz .ilosc{display:flex;border:2px solid var(--ink)}.poz .ilosc button{width:40px;border:0;background:#fff;font-size:1.2rem;cursor:pointer}
.poz .ilosc input{width:44px;border:0;text-align:center;font:700 1rem Archivo,Arial,sans-serif;-moz-appearance:textfield}
.poz .wr{white-space:nowrap;font-size:1.1rem}
.poz .us{border:0;background:none;color:var(--mut);text-decoration:underline;cursor:pointer;font:600 .95rem Archivo,Arial,sans-serif;min-height:44px}
.razem{display:flex;justify-content:space-between;align-items:baseline;margin-top:8px;font-size:1rem}.razem b{font-size:1.15rem}.razem.dz{margin-top:12px;padding-top:10px;border-top:1px solid var(--line);font-weight:700}.razem.dz b{font-size:1.4rem}
.uw{color:var(--mut);margin-top:8px}
.kg .sk2 .f{aspect-ratio:1}.kg .sk2 h3{font-size:1rem}.kg .sk2 .dok{min-height:42px;font-size:.95rem}}
.pusty{padding:28px;background:var(--g);margin-top:10px}
.pusty .akc{display:flex;flex-wrap:wrap;gap:12px;margin-top:16px}
.zamf{background:var(--g);padding:clamp(20px,2.4vw,34px)}
.zamf h2{font-size:1.5rem}
.zamf fieldset{border:0;padding:0;margin:18px 0 0}
.zamf legend{font-weight:800;margin-bottom:8px}
.zamf label{display:block;font-weight:600;margin-top:10px}
.zamf input[type=text],.zamf input[type=email],.zamf input[type=tel]{display:block;width:100%;min-height:50px;margin-top:6px;padding:0 12px;border:2px solid var(--line);background:#fff;font:1rem Archivo,Arial,sans-serif}
.zamf .r2{display:grid;grid-template-columns:1fr 1fr;gap:0 14px}
.zamf .op{display:flex;gap:12px;align-items:flex-start;background:#fff;padding:12px 14px;margin-top:8px;font-weight:600;cursor:pointer}
.zamf .op input{width:20px;height:20px;margin:2px 0 0;flex:none;accent-color:var(--ink)}
.zamf .op small{display:block;font-weight:400;color:var(--mut)}
.zamf .zg{display:flex;gap:10px;font-weight:400;align-items:flex-start}.zamf .zg input{width:20px;height:20px;flex:none;margin-top:2px}
.zamf .btn{margin-top:18px;width:100%;justify-content:center}
.komunikat{margin-top:14px;padding:14px;background:#fff;border-left:4px solid var(--aq)}
.kroki{list-style:none;margin:20px 0 0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;counter-reset:k}
.kroki li{counter-increment:k;display:flex;align-items:center;gap:10px;min-height:54px;padding:8px 14px;background:var(--g);font-weight:700;color:var(--mut);line-height:1.2}
.kroki li::before{content:counter(k);flex:none;display:grid;place-items:center;width:32px;height:32px;border:2.5px solid currentColor;font-weight:800}
.kroki li.ok{color:var(--ink)}.kroki li.ok::before{background:var(--ink);border-color:var(--ink);color:#fff}
.kroki li[aria-current]{background:var(--ink);color:#fff}.kroki li[aria-current]::before{border-color:#fff;background:transparent;color:#fff}
.potw{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:clamp(24px,4vw,70px);align-items:start;margin-top:26px}
.potw .ok-h{font-size:clamp(24px,1.8vw,34px);display:flex;gap:14px;align-items:center}
.potw .ok-h::before{content:"";flex:none;width:30px;height:30px;background:var(--ink);box-shadow:-8px -8px 0 -2px #fff,-8px -8px 0 0 var(--aq)}
.potw dl{margin:18px 0 0;display:grid;grid-template-columns:minmax(0,12em) minmax(0,1fr);border-top:1px solid var(--line)}
.potw dt,.potw dd{margin:0;padding:12px 0;border-bottom:1px solid var(--line)}.potw dt{color:var(--mut);font-weight:600}.potw dd{font-weight:700}
.potw ol{margin:14px 0 0;padding-left:22px}.potw ol li{margin-top:10px;line-height:1.5}
.potw .bok{background:var(--g);padding:clamp(20px,2.4vw,34px)}
.potw .bok h2{font-size:1.4rem}
.potw .akc{display:flex;flex-wrap:wrap;gap:12px;margin-top:20px}
@media (max-width:1000px){.potw{grid-template-columns:minmax(0,1fr)}}
@media (max-width:700px){.kroki{grid-template-columns:1fr 1fr}.kroki li{font-size:.95rem;min-height:50px;padding:8px 10px}.potw dl{grid-template-columns:1fr}.potw dt{padding-bottom:0;border-bottom:0}.potw dd{padding-top:2px}}
@media (max-width:1000px){.kg{grid-template-columns:minmax(0,1fr)}}
@media (max-width:700px){.lst{columns:1}.filtry label{margin-left:0;width:100%}.filtry select{flex:1}
.poz{grid-template-columns:84px minmax(0,1fr) auto;grid-template-areas:"f o o" "f i w" ". u u";gap:8px 12px}.poz .fz{grid-area:f}.poz img{width:84px;height:68px}.poz .op{grid-area:o}.poz .ilosc{grid-area:i;justify-self:start}.poz .wr{grid-area:w;justify-self:end}.poz .us{grid-area:u;justify-self:start;min-height:36px}
.zamf .r2{grid-template-columns:1fr}}
/* koszyk w stylu karty oferty (klient 30.11 20:45-20:51): 50/50, kompaktowo, ramki jak "Dokup do biezni" */
.kosz-s h1{font-size:clamp(24px,2vw,30px);font-stretch:normal}
.kosz-s .kroki{margin-top:14px;gap:4px}.kosz-s .kroki li{min-height:40px;padding:6px 12px;font-size:.9rem;gap:8px}.kosz-s .kroki li::before{width:24px;height:24px;border-width:2px;font-size:.85rem}
.kg{gap:clamp(20px,2.4vw,40px);margin-top:20px}
.kg #lista{border:1px solid var(--line);padding:0 16px;background:#fff}
.kg .poz{grid-template-columns:76px minmax(0,1fr) auto;grid-template-areas:"f o o" "f i w" "f u w";gap:6px 14px;padding:12px 0}.kg .poz:last-child{border-bottom:0}
.kg .poz .fz{grid-area:f}.kg .poz img{width:76px;height:76px}.kg .poz .op{grid-area:o}.kg .poz .nz{font-size:.92rem;line-height:1.3}.kg .poz .cj{font-size:.85rem;margin-top:2px}
.kg .poz .ilosc{grid-area:i;justify-self:start;border-width:1px}.kg .poz .ilosc button{width:34px;font-size:1rem}.kg .poz .ilosc input{width:38px;min-height:34px;font-size:.92rem}
.kg .poz .wr{grid-area:w;justify-self:end;align-self:start;font-size:1rem}.kg .poz .us{grid-area:u;justify-self:start;min-height:28px;padding:0;font-size:.85rem}
.poz s,.rz-c s{color:var(--mut);font-weight:400;font-size:.85em;margin-left:6px}.poz .wr s{display:block;margin:2px 0 0;text-align:right}.rz-c{display:flex;align-items:baseline;gap:4px}
.zamf.dost-b{margin-top:14px;padding:12px 16px 14px}
.kg .razem{margin-top:6px;font-size:.95rem}.kg .razem b{font-size:1.05rem}.kg .razem:first-of-type{margin-top:14px}.kg .razem.dz{margin-top:10px;padding-top:10px;font-size:1rem}.kg .razem.dz b{font-size:1.3rem}
.kg .dokup{margin-top:14px;padding:12px 16px;border:1px solid var(--line);background:#fff}.kg .dokup .war-t{display:block;font-size:.95rem;font-weight:700;margin:0 0 2px}
.kg .dokup ul{list-style:none;margin:0;padding:0}.kg .dokup li{display:grid;grid-template-columns:64px minmax(0,1fr) auto;gap:12px;align-items:center;padding:8px 0;border-top:1px solid var(--line)}.kg .dokup li:first-child{border-top:0}.kg .dokup li[hidden]{display:none}
.kg .dokup img{width:64px;height:64px;object-fit:contain;background:#fff}.kg .dokup a{display:block;color:var(--ink);font-size:.86rem;line-height:1.3;text-decoration:none}.kg .dokup a:hover{text-decoration:underline}.kg .dokup b{display:block;font-size:.9rem;margin-top:2px}.kg .dokup b s{color:var(--mut);font-weight:400;margin-left:6px;font-size:.85em}
.kg .dokup .dk{min-height:38px;padding:0 14px;border:2px solid var(--ink);background:#fff;color:var(--ink);font:700 .88rem Archivo,Arial,sans-serif;cursor:pointer}.kg .dokup .dk:hover{background:var(--ink);color:#fff}
.kg .uw{font-size:.85rem;margin-top:10px}
.kg .zamf{padding:clamp(16px,1.6vw,24px)}.kg .zamf h2{font-size:1.1rem}.kg .zamf label{font-size:.88rem;margin-top:8px}
.kg .zamf input[type=text],.kg .zamf input[type=email],.kg .zamf input[type=tel]{min-height:42px;margin-top:4px;border-width:1px;font-size:.95rem}
.kg .zamf fieldset{margin-top:14px}.kg .zamf legend{font-size:.95rem;margin-bottom:4px}
.kg .zamf .op{padding:9px 12px;margin-top:6px;border:1px solid var(--line);font-size:.92rem;gap:10px}.kg .zamf .op input{width:18px;height:18px}.kg .zamf .op small{font-size:.82rem;line-height:1.35}
.kg .zamf .odb{padding:10px 12px;font-size:.88rem;margin-top:6px}
.kg .zamf .zg{font-size:.85rem;margin-top:12px}.kg .zamf .btn{margin-top:14px;min-height:50px}.kg .zamf .komunikat{font-size:.82rem;margin-top:12px}
/* delikatniej (klient 30.11 20:52-20:53): mniej bialego nad tytulem, lzejsza typografia, cienkie jasne ramki, lekkie kroki */
.kosz-s{padding-top:14px}.kosz-s .okr{margin:0;font-size:.85rem}.kosz-s h1{margin-top:6px;font-size:clamp(22px,1.7vw,26px);font-weight:700}
.kosz-s .kroki{margin-top:10px;gap:0;border-bottom:1px solid var(--line)}.kosz-s .kroki li{min-height:36px;padding:4px 10px 6px 0;background:none;color:#7a848d;font-weight:500;font-size:.86rem;border-bottom:2px solid transparent;margin-bottom:-1px}
.kosz-s .kroki li::before{width:20px;height:20px;border-width:1px;font-weight:600;font-size:.75rem;border-radius:50%}
.kosz-s .kroki li[aria-current]{background:none;color:var(--ink);font-weight:600;border-bottom-color:var(--ink)}.kosz-s .kroki li[aria-current]::before{background:var(--ink);border-color:var(--ink);color:#fff}
.kosz-s .kroki li.ok{color:var(--ink)}
.kg{margin-top:16px}
.kg .poz .nz{font-weight:600;display:block}.kg .poz .wr{font-weight:600}.kg .poz .ilosc{border:1px solid var(--line)}.kg .poz .ilosc button{color:var(--ink)}
.kg .razem b{font-weight:600}.kg .razem.dz{font-weight:600}.kg .razem.dz b{font-size:1.15rem;font-weight:700}
.kg .zamf,.kg .zamf.dost-b{background:#f6f8fa;border:1px solid #e6eaee}.kg .zamf.dost-b{padding:10px 16px 14px}.kg .zamf.dost-b fieldset{margin:0}
.kg .zamf h2{font-size:1rem;font-weight:600}.kg .zamf legend{font-weight:600;font-size:.9rem}.kg .zamf label{font-weight:500}
.kg .zamf input[type=text],.kg .zamf input[type=email],.kg .zamf input[type=tel]{min-height:40px;border:1px solid var(--line)}
.kg .zamf .op{font-weight:500;border-color:#e3e8ec}.kg .zamf .op-z>span{font-weight:600}.kg .zamf .op input{accent-color:var(--ink)}
.kg .zamf .btn{min-height:46px;font-size:.95rem;font-weight:600}.kg .zamf .odb{border-left-width:2px}
.kg .dokup{border-color:#e3e8ec}.kg .dokup .war-t{font-weight:600}.kg .dokup b{font-weight:600}.kg .dokup .dk{min-height:34px;border-width:1px;font-weight:600;font-size:.84rem}
.kg #lista{border-color:#e3e8ec}.kg .poz{border-color:#edf0f3}
/* UX (klient 30.11 20:54-20:57): bledy przy polach, kwota przy przycisku, podsumowanie obok formularza */
.kg .zamf .err{display:block;margin-top:4px;color:#b3261e;font-size:.8rem;font-weight:500}
.kg .zamf input.bl{border-color:#b3261e;background:#fff8f7}.kg .zamf .zg.bl span{color:#b3261e}
.kg .zamf .dz-f{display:flex;justify-content:space-between;align-items:baseline;margin:14px 0 0;padding-top:12px;border-top:1px solid var(--line);font-weight:600}.kg .zamf .dz-f b{font-size:1.15rem}
@media (min-width:1001px){.kg>div:first-child{position:sticky;top:calc(var(--hh) + 12px)}}
@media (min-width:1001px){.kg .zamf .plf{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);column-gap:6px;align-items:stretch}.kg .zamf .plf .op-z{grid-column:1/-1}}
/* konto, uwagi, kod rabatowy, pasek zaufania (klient 30.11 21:11) */
.kg .lnk{border:0;background:none;padding:0;color:var(--ink);text-decoration:underline;font:500 .86rem Archivo,Arial,sans-serif;cursor:pointer}
.kg .zamf .konto{padding-bottom:14px;margin-bottom:12px;border-bottom:1px solid var(--line)}.kg .zamf .konto .lnk{display:inline-block;margin-top:8px}
.kg .zamf .pod{display:block;margin-top:6px;font-size:.8rem;color:var(--mut)}.kg .zamf .pod[hidden]{display:none}.kg .zamf .fv .dk,.kg .kodr .dk{min-height:38px;margin-top:8px;padding:0 14px;border:1px solid var(--ink);background:#fff;color:var(--ink);font:600 .86rem Archivo,Arial,sans-serif;cursor:pointer}
.kg .zamf #rej[hidden],.kg .zamf #log[hidden]{display:none}
.kg .zamf input[type=password]{display:block;width:100%;min-height:40px;margin-top:4px;padding:0 12px;border:1px solid var(--line);background:#fff;font:.95rem Archivo,Arial,sans-serif}
.kg .zamf.dost-b .uwg{display:block;margin-top:10px;font-size:.86rem;font-weight:500}.kg .uwg small{color:var(--mut);font-weight:400}
.kg .uwg textarea{display:block;width:100%;margin-top:4px;padding:8px 12px;border:1px solid var(--line);background:#fff;font:.92rem/1.4 Archivo,Arial,sans-serif;resize:vertical}
.kg .kodr{margin-top:8px}.kg .kodr #kod-p{display:flex;flex-wrap:wrap;gap:0 8px;align-items:center}.kg .kodr #kod-p[hidden]{display:none}.kg .kodr input{flex:1 1 160px;min-height:38px;margin-top:8px;padding:0 12px;border:1px solid var(--line);font:.92rem Archivo,Arial,sans-serif}
.kg .kodr .err{flex-basis:100%;display:block;margin-top:4px;color:#b3261e;font-size:.8rem}.kg .kodr .err[hidden]{display:none}
.kg .pyt-t{margin-top:8px;font-size:.86rem;color:var(--mut)}.kg .pyt-t a{color:var(--ink);font-weight:600;white-space:nowrap}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.kg .zamf .ufn{list-style:none;margin:10px 0 0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 12px;font-size:.8rem;color:var(--mut)}.kg .zamf .ufn li{position:relative;padding-left:16px}.kg .zamf .ufn li::before{content:"";position:absolute;left:2px;top:.32em;width:7px;height:4px;border:solid #2e7d32;border-width:0 0 2px 2px;transform:rotate(-45deg)}
/* potwierdzenie bez bloku z krokami (klient 30.11 21:21), wyrownane jak koszyk: 50/50 */
.potw.potw2{grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(20px,2.4vw,40px);margin-top:16px}
.potw2 .p-h{font-size:1rem;font-weight:600;margin:0}
.potw2 #lista-p{list-style:none;margin:10px 0 0;padding:0 16px;border:1px solid #e3e8ec;background:#fff}
.potw2 #lista-p .poz{padding:12px 0;border-bottom:1px solid #edf0f3;gap:6px 14px}.potw2 #lista-p .poz:last-child{border-bottom:0}.potw2 #lista-p .nz{display:block;font-weight:600;font-size:.92rem;line-height:1.3}.potw2 #lista-p .cj{font-size:.85rem}.potw2 #lista-p .wr{font-weight:600}
.potw2 dl{margin:10px 0 0;grid-template-columns:minmax(0,11em) minmax(0,1fr);border-top:0}.potw2 dt,.potw2 dd{padding:9px 0;border-bottom:1px solid #edf0f3;font-size:.92rem}.potw2 dt{font-weight:500}.potw2 dd{font-weight:600;overflow-wrap:anywhere}
.potw2 .p-s dd{text-align:right}.potw2 .p-s .dz{border-bottom:0;padding-top:12px;font-size:1rem}.potw2 .p-s dd.dz{font-size:1.15rem;font-weight:700}
.potw2 .p-r{background:#f6f8fa;border:1px solid #e6eaee;padding:clamp(16px,1.6vw,24px)}.potw2 .p-r dl{background:none}
.potw2 .przel{margin-top:14px;padding:12px 16px;background:#fff;border:1px solid #e3e8ec}.potw2 .przel h3{font-size:.95rem;font-weight:600}.potw2 .przel dl{margin-top:4px}.potw2 .przel dt,.potw2 .przel dd{font-size:.88rem;padding:7px 0}.potw2 .przel dd:last-child,.potw2 .przel dt:nth-last-child(2){border-bottom:0}
.potw2 .komunikat{font-size:.82rem;margin-top:12px}
.przel-w{margin-top:clamp(16px,2vw,24px);padding:14px 18px;background:#fff;border:1px solid #e3e8ec}.przel-w[hidden]{display:none}.przel-w h3{font-size:1rem;font-weight:600}
.przel-w .pw{display:grid;grid-template-columns:1.1fr 1.5fr 1.7fr 1.5fr .8fr;gap:10px 20px;margin-top:10px}.przel-w .pw span{display:block;font-size:.8rem;color:var(--mut)}.przel-w .pw b{display:block;margin-top:2px;font-size:.92rem;font-weight:600;overflow-wrap:anywhere}
@media (max-width:1000px){.przel-w .pw{grid-template-columns:1fr 1fr}}@media (max-width:480px){.przel-w .pw{grid-template-columns:1fr}}
@media (max-width:1000px){.potw.potw2{grid-template-columns:minmax(0,1fr)}}
@media (max-width:700px){.potw2 dl{grid-template-columns:minmax(0,1fr) auto}.potw2 .p-r dl,.potw2 .przel dl{grid-template-columns:1fr}.potw2 .p-r dt{padding-bottom:0;border-bottom:0}.potw2 .p-r dd{padding-top:2px}.potw2 .p-s dt{padding-bottom:9px;border-bottom:1px solid #edf0f3}.potw2 .p-s dd{padding-top:9px}}
/* czytelne stany pol i kafli (klient 30.11 22:08-22:10): blekitne kratki jak pola adresu (#e8f0fe), ramka po najechaniu jak kafle wariantow w ofercie */
.kg .zamf .op,.kg .zamf .dokr label{background:#e8f0fe;border:2px solid #e8f0fe;transition:background-color .15s,border-color .15s,box-shadow .15s;cursor:pointer}
.kg .zamf .dokr{gap:8px}.kg .zamf .dokr label{padding:8px 14px}
@media (hover:hover){.kg .zamf .op:hover,.kg .zamf .dokr label:hover{background:#eef4fa;border-color:#7d93a8;box-shadow:0 3px 12px rgba(16,40,70,.12)}}
.kg .zamf .op:active,.kg .zamf .dokr label:active{border-color:#7d93a8;background:#dfe9fb}
.kg .zamf .op:has(input:checked),.kg .zamf .dokr label:has(input:checked){border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink);background:#dde8fc}
.kg .zamf .op:has(input:focus-visible),.kg .zamf .dokr label:has(input:focus-visible){outline:2px solid var(--aq);outline-offset:2px}
.kg .zamf .op input:focus-visible,.kg .zamf .dokr input:focus-visible{outline:0}
.kg .zamf input[type=text],.kg .zamf input[type=email],.kg .zamf input[type=tel],.kg .zamf input[type=password],.kg .uwg textarea,.kg .kodr input{background:#e8f0fe;border:2px solid #e8f0fe;transition:border-color .15s,box-shadow .15s,background-color .15s}
@media (hover:hover){.kg .zamf input[type=text]:hover,.kg .zamf input[type=email]:hover,.kg .zamf input[type=tel]:hover,.kg .zamf input[type=password]:hover,.kg .uwg textarea:hover,.kg .kodr input:hover{border-color:#7d93a8;box-shadow:0 3px 12px rgba(16,40,70,.12)}}
.kg .zamf input[type=text]:focus,.kg .zamf input[type=email]:focus,.kg .zamf input[type=tel]:focus,.kg .zamf input[type=password]:focus,.kg .uwg textarea:focus,.kg .kodr input:focus{outline:0;border-color:var(--ink);box-shadow:0 3px 12px rgba(16,40,70,.12);background:#eef4fa}
.kg .zamf input.bl,.kg .zamf input.bl:focus{border-color:#b3261e;background:#fff3f2}
.kg .zamf .dokf,.kg .zamf .plf{position:relative;margin-top:30px}.kg .zamf .dokf::before,.kg .zamf .plf::before{content:"";position:absolute;left:0;right:0;top:-15px;height:1px;background:var(--line)}
.kg .zamf h2{font-size:1.05rem}.kg .zamf legend,.kg .zamf.dost-b legend{font-size:.98rem;font-weight:600;color:var(--ink);margin-bottom:6px}
.kg .zamf .dokf>legend,.kg .zamf .plf>legend{float:left;width:100%;padding:0;grid-column:1/-1}.kg .zamf .dokf>legend+*,.kg .zamf .plf>legend+*{clear:both}
.kg .zamf .op{margin-top:8px}
/* wieksze zdjecia w koszyku i w Dokup do biezni (klient 30.11 22:09) */
.kg .poz{grid-template-columns:120px minmax(0,1fr) auto}.kg .poz img{width:120px;height:120px}
.kg .dokup li{grid-template-columns:96px minmax(0,1fr) auto}.kg .dokup img{width:96px;height:96px}
@media (max-width:480px){.kg .poz{grid-template-columns:96px minmax(0,1fr) auto}.kg .poz img{width:96px;height:96px}.kg .dokup li{grid-template-columns:76px minmax(0,1fr) auto}.kg .dokup img{width:76px;height:76px}}
/* klient 30.11 22:13: ciemniejsze tlo paneli, biale pola i kafle (porownanie: biale 1,22:1 vs blekitne 1,07:1 do tla - biale czytelniejsze) */
.kg .zamf,.kg .zamf.dost-b,.potw2 .p-r{background:#e4e9ef;border-color:#d3dae2}
.kg .zamf .op,.kg .zamf .dokr label,.kg .zamf input[type=text],.kg .zamf input[type=email],.kg .zamf input[type=tel],.kg .zamf input[type=password],.kg .uwg textarea{background:#fff;border-color:#fff}
.kg .kodr input{background:#fff;border-color:var(--line)}
.kg .zamf .op:has(input:checked),.kg .zamf .dokr label:has(input:checked){background:#f0f5fc;border-color:var(--ink)}
.kg .zamf input[type=text]:focus,.kg .zamf input[type=email]:focus,.kg .zamf input[type=tel]:focus,.kg .zamf input[type=password]:focus,.kg .uwg textarea:focus,.kg .kodr input:focus{background:#fff}
.kg .zamf .fv{background:#edf1f5;border-color:#d3dae2}
/* pasek krokow jak w Media Expert (klient 30.11 22:40), akcent TREG */
.kroki2{list-style:none;display:flex;align-items:center;gap:0;margin:12px 0 0;padding:10px 0 12px;border-bottom:1px solid var(--line);counter-reset:none}
.kroki2 li{display:flex;align-items:center;flex:1 1 0;min-width:0}.kroki2 li:last-child{flex:0 0 auto}
.kroki2 li:not(:last-child)::after{content:"";flex:1;height:1px;background:#cfd6dd;margin:0 14px}
.kroki2 li.ok:not(:last-child)::after{background:var(--ink)}
.kroki2 a,.kroki2 .kw2{display:inline-flex;align-items:center;gap:8px;color:#5c6670;text-decoration:none;font-size:.86rem;font-weight:500;white-space:nowrap}
.kroki2 a:hover .tx{text-decoration:underline;text-underline-offset:3px}
.kroki2 .nr{display:grid;place-items:center;width:24px;height:24px;border-radius:50%;background:#e4e8ec;color:#5c6670;font-size:.78rem;font-weight:600;flex:none;transition:background-color .15s,color .15s}
.kroki2 li.on .nr{background:var(--apv);color:#fff}.kroki2 li.on a,.kroki2 li.on .kw2{color:var(--ink);font-weight:600}
.kroki2 li.ok .nr{background:var(--ink);color:#fff;font-size:0}.kroki2 li.ok .nr::before{content:"";width:9px;height:5px;border:solid #fff;border-width:0 0 2px 2px;transform:translateY(-1px) rotate(-45deg)}
.kroki2 li.ok a,.kroki2 li.ok .kw2{color:var(--ink)}
@media (max-width:600px){.kroki2 li:not(:last-child)::after{margin:0 6px}.kroki2 a,.kroki2 .kw2{gap:5px;font-size:.72rem}.kroki2 .nr{width:20px;height:20px;font-size:.7rem}}
@media (max-width:600px){.kroki2 li:not([aria-current]) .tx{display:none}.kroki2 li[aria-current]{flex:0 0 auto}.kroki2 li[aria-current]:not(:last-child)::after{width:24px;flex:0 0 24px}}
#k-dost,#k-pl,#k-dane{scroll-margin-top:calc(var(--hh) + 16px)}
/* klient 30.11 23:07: Dane do zamowienia znow na gorze prawej kolumny */
/* czerwony krzyzyk usuwania pozycji (klient 30.11 22:40) */
.kg .poz{position:relative}.kg .poz .op{padding-right:44px}
.kg .poz .us{grid-area:auto;position:absolute;top:6px;right:-6px;width:40px;height:40px;min-height:40px;padding:0;display:grid;place-items:center;border-radius:50%;color:var(--apv);background:transparent;text-decoration:none;transition:background-color .15s}
.kg .poz .us:hover{background:rgba(215,20,15,.1)}.kg .poz .us:focus-visible{outline:2px solid var(--apv);outline-offset:1px}
.kg .poz .wr{align-self:end}
/* podsumowanie (klient 30.11 22:36) */
.kroki li a{color:inherit;text-decoration:underline;text-underline-offset:3px}
.psum .ps-h{display:flex;justify-content:space-between;align-items:baseline;gap:12px;margin:0 0 8px}.psum .ps-h h2,.psum .ps-s h3{font-size:1rem;font-weight:600;margin:0}
.psum .zm{font-size:.86rem;color:var(--ink);text-decoration:underline;text-underline-offset:3px;font-weight:500}
.psum #ps-lista{list-style:none;margin:0;padding:0 16px;border:1px solid #e3e8ec;background:#fff}
.psum #ps-lista .poz{grid-template-columns:96px minmax(0,1fr) auto;grid-template-areas:"f o w";padding:12px 0}.psum #ps-lista img{width:96px;height:96px}.psum #ps-lista .nz{display:block;font-weight:600;font-size:.92rem;line-height:1.3}
.psum .ps-s{background:#fff;padding:12px 14px;margin-top:10px}.psum .ps-s:first-child{margin-top:0}.psum .ps-s .ps-h{margin-bottom:4px}
.psum .ps-s p{margin:2px 0 0;font-size:.92rem;line-height:1.45;overflow-wrap:anywhere}.psum .ps-s small{color:var(--mut);font-size:.84rem}
.psum .zg{margin-top:14px}.psum .ps-wr{margin-top:10px;text-align:center;font-size:.9rem}.psum .ps-wr a{color:var(--ink)}
@media (max-width:480px){.psum #ps-lista .poz{grid-template-columns:72px minmax(0,1fr);grid-template-areas:"f o" "f w"}.psum #ps-lista img{width:72px;height:72px;grid-area:f}.psum #ps-lista .wr{justify-self:start;text-align:left}.psum #ps-lista .wr s{display:inline;margin-left:6px}}
.poz s,.rz-c s{white-space:nowrap}
/* paragon / faktura (klient 30.11 21:09) */
.kg .zamf .dokr{display:flex;flex-wrap:wrap;gap:6px 22px}.kg .zamf .dokr label{display:inline-flex;align-items:center;gap:8px;margin:0;font-size:.92rem;font-weight:500;cursor:pointer}.kg .zamf .dokr input{width:18px;height:18px;margin:0;accent-color:var(--ink)}
.kg .zamf .fv{margin-top:6px;padding:4px 12px 12px;background:#fff;border:1px solid #e3e8ec}.kg .zamf .fv[hidden],.kg .zamf #fv-adr[hidden],.kg .zamf .fs[hidden]{display:none}
.kg .zamf .fs{display:flex;gap:8px;align-items:center;font-size:.86rem;margin-top:10px}.kg .zamf .fs input{width:18px;height:18px;margin:0;flex:none;accent-color:var(--ink)}
@media (max-width:700px){.kosz-s .kroki{grid-template-columns:repeat(3,minmax(0,.9fr)) minmax(0,1.3fr);gap:6px}.kosz-s .kroki li{font-size:.68rem;gap:4px;padding-right:0;min-width:0;overflow-wrap:normal;min-height:34px;line-height:1.15}.kosz-s .kroki li::before{width:18px;height:18px;font-size:.68rem}}
/* ikony metod platnosci (rozmowa 01.12 14:02: przy przelewie tradycyjnym blankiet przelewu, przy BLIK logo BLIK) */
.kg .zamf .op>span{flex:1 1 auto;min-width:0}
.kg .zamf .op .pl-ik{flex:none;display:flex;align-items:center;margin-left:auto;padding-left:8px;font-style:normal}
.kg .zamf .op .pl-ik svg{height:40px;width:auto;display:block}
/* klient WA 01.12 16:43: obrazki platnosci troche wieksze (byly 24-30 px, malo widoczne) */
@media (min-width:1001px){.kg .zamf .plf .op:not(.op-z) .pl-ik svg{height:34px}.kg .zamf .plf .op:not(.op-z) .pl-ik{padding-left:6px}.kg .zamf .op-z .pl-ik svg{height:44px}}
@media (max-width:480px){.kg .zamf .op .pl-ik svg{height:34px}}
</style>''')

def podstrona(tytul, opis, sciezka, tresc, ld=None, skrypty=''):
    url = BAZA + sciezka
    ldtag = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>' if ld else ''
    return f'''<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow" data-podglad>
<title>{E(tytul)}</title>
<meta name="description" content="{E(opis)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="../img/favicon.svg" type="image/svg+xml">
<link rel="preload" as="font" type="font/woff2" href="../fonts/archivo-rdzen.woff2" crossorigin>
<link rel="preload" as="font" type="font/woff2" href="../fonts/archivo-pl.woff2" crossorigin>
{STYL_S}
{ldtag}
</head>
<body>
<a class="skip" href="#tresc">Przejdź do treści</a>
{NAGL}
<main id="tresc">
{tresc}
</main>
{STOPKA}
{LB}
{skrypty}
<script src="../app.js?v=3012m" defer></script>
<script src="../koszyk.js?v=3012m" defer></script>
<script src="../wa.js?v=3012m" data-firma="TREG" data-kolor="#1e2124" defer></script>
</body>
</html>
'''

def zapisz(sciezka, s):
    os.makedirs(sciezka, exist_ok=True)
    open(f'{sciezka}/index.html', 'w', encoding='utf-8').write(s)
    STRONY.append(sciezka + '/')
STRONY = []

DOST = {'jest': ('jest', 'Dostępny'), 'zam': ('zam', 'Czas realizacji: 14 dni'), 'brak': ('brak', 'Brak w magazynie')}
SCH = {'jest': 'InStock', 'zam': 'BackOrder', 'brak': 'OutOfStock'}
def kier(p): return 'aq' if p['typ'] == 'wanna' else 'apv'
def img(p, i, w): z = p['zdjecia'][i]; return '../img/p/' + (z['d'][0] if w == 'd' else z['m'][0])
def tech(p, klucz):
    for k, v in p.get('tech', []):
        if k.lower().startswith(klucz.lower()): return v
    return None
def ladnie(v):
    v = re.sub(r'(\d)(kg|KM|W|cm|l)\b', r'\1 \2', v)
    return v.replace(' – ', '-').replace('–', '-').replace('″', '"').replace('"', ' cala')

def opis_krotki(p):
    if p['typ'] == 'wanna':
        x = [f'{p["wym"][0]} x {p["wym"][1]} x {p["wym"][2]} cm']
        if p['dysze_pow'] and p['dysze_wod']: x.append(f'{int(p["dysze_pow"]) + int(p["dysze_wod"])} dysz')
        if p['grzalka']: x.append(f'podgrzewacz {p["grzalka"]} W')
        x += [n for k, n in (('wodospad', 'wodospad'), ('bluetooth', 'Bluetooth'), ('pilot', 'pilot')) if p['cechy_n'].get(k)]
        return ', '.join(x)
    if p['typ'] == 'bieznia':
        x = []
        m = tech(p, 'Moc silnika')
        if m: x.append('silnik ' + ladnie(m.split('(')[0]).strip())
        if p['pas']: x.append('pas ' + p['pas'].replace('x', ' x ') + ' cm')
        x.append(f'ekran Android {p["ekran"].replace(".", ",")} cala' if p['ekran'] else 'ekran LCD')
        o = tech(p, 'Maksymalne obciążenie')
        if o: x.append('do ' + ladnie(o))
        return ', '.join(x)
    return (p.get('wyroznienia') or [''])[0]

# --- 02.12 "w pigulce" (klient WA 02.12 18:20-22:21, wzor nero24.pl/apvsport i kettlersport.pl): parametry z ofert klienta
IK_BT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="m7 7 10 10-5 5V2l5 5L7 17"/></svg>'
IK_NACH = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M3 20h18L3 8z"/></svg>'
IK_PILOT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><rect x="7" y="2.5" width="10" height="19" rx="2.5"/><circle cx="12" cy="8" r="1.8"/><path d="M10 13.5h4M10 17h4"/></svg>'
IK_APP = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><rect x="6" y="2.5" width="12" height="19" rx="2"/><path d="M10.5 18.5h3"/></svg>'
_TXT_O = {}
def tekst_o(p):
    if p['id'] not in _TXT_O:
        o = oferty.O[p['id']]
        _TXT_O[p['id']] = re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', o['opis_html'])))
    return _TXT_O[p['id']]

def dodatki_biezni(p):
    """nachylenie, Bluetooth, aplikacje - tylko gdy sa w opisie oferty klienta"""
    t = tekst_o(p); wy = []
    m = re.search(r'Maksymalny kąt nachylenia:\s*([\d,]+)\s*°', t)
    if m: wy.append(('Nachylenie', f'do {m.group(1)}°'))
    elif re.search(r'Regulacja kąta nachylenia:\s*elektroniczn', t): wy.append(('Nachylenie', 'regulacja elektroniczna'))
    if re.search(r'bluetooth', t, re.I): wy.append(('Bluetooth', 'tak'))
    apl = [a for a in ('Kinomap', 'Zwift', 'FitShow') if re.search(a, t, re.I)]
    if apl: wy.append(('Aplikacje', ', '.join(apl)))
    elif re.search(r'kompatybiln\w* z wieloma zewnętrznymi aplikacjami|aplikacj', t, re.I): wy.append(('Aplikacje', 'zewnętrzne aplikacje'))
    return wy

# 03.12 klient (WA 18:42): kafelki maja sie zmieniac razem z oferta -> dane kafelkow jako atrybuty produktu "Kafelek: <klucz>"
# (kolejnosc i wyglad stale, wartosci z panelu). Ta sama regula w motywie WordPress (inc/kafelki.php).
KAF_B = [('Moc', '', '{}'), ('Ekran', '', 'Ekran {}'), ('Prędkość', '', '{}'), ('Pas biegowy', '', 'Pas {}'), ('Nachylenie', 'nach', 'Nachylenie {}'),
         ('Maks. obciążenie', '', 'Maks. obciążenie {}'), ('Bluetooth', 'bt', 'Bluetooth'), ('Aplikacje', 'app', 'App')]
KAF_W = [('Wymiary', '', '{}'), ('Pojemność', '', 'Pojemność {}'), ('Podgrzewacz', '', 'Podgrzewacz {}'), ('Dysze', '', '{} dysz'),
         ('Wodospad', '', 'Wodospad'), ('LED RGB', '', 'LED RGB'), ('Bluetooth', 'bt', 'Bluetooth'), ('Pilot', 'pilot', 'Pilot')]

def kafelki_dane(p):
    """[(klucz, wartosc)] - wartosci z ofert klienta; 'tak' = kafelek bez wartosci (np. Wodospad, Pilot)"""
    if p['typ'] not in ('bieznia', 'wanna'): return []
    o = oferty.O[p['id']]; F = dict(fakty(p, o)); wy = []
    if p['typ'] == 'bieznia':
        # 03.12 klient (WA 17:25-17:44): moc stala/szczytowa | ekran | predkosc | pas | nachylenie N poz. | maks. obciazenie | (Bluetooth) | App
        mc = F.get('Moc silnika', '')
        m = re.match(r'([\d,]+)\s*KM', mc)
        if m:
            sz = re.search(r'/\s*([\d,]+)\s*KM', mc)
            wy.append(('Moc', m.group(1) + ' KM' + ('/' + sz.group(1) + ' KM' if sz else '')))
        v = F.get('Ekran', '')
        m = re.search(r'([\d,.]+)\s*(?:″|"|cal)', v)
        if m: wy.append(('Ekran', m.group(1).replace('.', ',') + '″'))
        elif 'LCD' in v: wy.append(('Ekran', 'LCD'))
        else:                                        # APV6000 / APV5000: "duży dotykowy ekran TFT 10.1 (Android)" tylko w Cechach
            m = re.search(r'ekran TFT\s*([\d.,]+)\s*\(', tekst_o(p))
            if m: wy.append(('Ekran', m.group(1).replace('.', ',') + '″'))
        v = F.get('Prędkość', '')
        if v: wy.append(('Prędkość', re.sub(r'\s*[–-]\s*', '-', v)))
        v = F.get('Pas biegowy', '')
        if v: wy.append(('Pas biegowy', v.replace(' x ', 'x')))
        dod = dict(dodatki_biezni(p))
        mp = re.search(r'Liczba stopni nachylenia pasa:\s*(\d+)', tekst_o(p))
        if mp: wy.append(('Nachylenie', f'{mp.group(1)} poz.'))
        elif 'apv8000' in p['slug']: wy.append(('Nachylenie', '20 poz.'))   # klient 03.12: APV8000 ma 20 poziomow
        elif 'Nachylenie' in dod:
            b = dod['Nachylenie']; wy.append(('Nachylenie', 'tak' if 'elektron' in b else b.replace('do ', '')))
        mo = re.search(r'(\d+)\s*kg', F.get('Maks. obciążenie', ''))
        if mo: wy.append(('Maks. obciążenie', f'{mo.group(1)} kg'))
        if 'Bluetooth' in dod: wy.append(('Bluetooth', 'tak'))
        if 'Aplikacje' in dod: wy.append(('Aplikacje', 'tak'))
    else:
        t = tekst_o(p)
        w = p.get('wym') or ()
        if len(w) >= 2: wy.append(('Wymiary', f'{w[0]}x{w[1]} cm'))
        else:
            m = re.search(r'(\d{3}) x (\d{2,3}) x \d{2} cm', p['nazwa'])
            if m: wy.append(('Wymiary', f'{m.group(1)}x{m.group(2)} cm'))
        # 03.12 klient (WA): kafelki "pojemnosc" i "pilot" (tylko gdy sa w danych oferty)
        v = re.match(r'(\d{2,4})', F.get('Pojemność', '') or str(p.get('pojemnosc') or ''))
        if v: wy.append(('Pojemność', f'{v.group(1)} l'))
        v = F.get('Podgrzewacz wody', '')
        if v: wy.append(('Podgrzewacz', v))
        dp, dw = F.get('Dysze powietrzne', ''), F.get('Dysze wodne', '')
        n = sum(int(re.match(r'\d+', x).group(0)) for x in (dp, dw) if re.match(r'\d+', x))
        if n: wy.append(('Dysze', str(n)))
        # 03.12 klient (WA 19:44): wodospad tylko gdy oferta go ma (nazwa oferty na aquaholm.pl albo "innowacyjny wodospad" w Cechach);
        # "bateria ... oraz wodospadem" w zestawie naroznych to nie funkcja wodospadu
        if re.search(r'WODOSPAD', o['nazwa']) or re.search(r'innowacyjn\w* wodospad', t, re.I): wy.append(('Wodospad', 'tak'))
        if re.search(r'LED RGB', t): wy.append(('LED RGB', 'tak'))
        if re.search(r'bluetooth', t, re.I): wy.append(('Bluetooth', 'tak'))
        if p.get('cechy_n', {}).get('pilot'): wy.append(('Pilot', 'tak'))
    return wy

def chipy(p):
    """krotkie ramki parametrow na kartach list (jak kettlersport.pl), z kafelki_dane w stalej kolejnosci"""
    if p['typ'] not in ('bieznia', 'wanna'): return []
    D = dict(kafelki_dane(p)); IK = {k: f'<i class="i-{k}"></i>' for k in ('nach', 'bt', 'app', 'pilot')}; IK[''] = ''
    wy = []
    for k, ik, wz in (KAF_B if p['typ'] == 'bieznia' else KAF_W):
        v = (D.get(k) or '').strip()
        if not v or v.lower() in ('nie', '-', '0'): continue
        wy.append((IK[ik], wz.replace(' {}', '').replace('{}', '') if v.lower() == 'tak' else wz.format(v)))
    return wy[:8]

def nazwa_listy(p):
    """krotka nazwa na kartach list (jak kettlersport.pl); komercyjne zaczynaja sie od 'Komercyjna' (klient 28.11 22:08); pelna nazwa w ofercie"""
    if p['typ'] != 'bieznia': return p['nazwa']
    k = krotka_nazwa(p)
    return ('Komercyjna bieżnia ' + k.replace('Komercyjna ', '')) if k.startswith('Komercyjna') else 'Bieżnia ' + k

def chipy_html(p):
    c = chipy(p)
    return ('<ul class="chipy" aria-label="Najważniejsze parametry">' + ''.join(f'<li>{ik}{E(t)}</li>' for ik, t in c) + '</ul>') if c else ''

def oszcz_html(p):
    return f'<span class="osz">Oszczędzasz {zl(p["stara"] - p["cena"])}</span>' if p.get('stara') and p['stara'] > p['cena'] else ''

def karta(p, nag='h3'):
    k = kier(p); d = (p['dost'], p['czas']) if p['dost'] == 'zam' else DOST[p['dost']]
    st = f'<s>{zl(p["stara"])}</s>' if p['stara'] else ''
    z = p['zdjecia'][PODOBNE_ZDJ.get(p['id'], 0)]
    if p['dost'] != 'brak':
        kup = (f'<button type="button" class="dok" data-kosz data-id="{p["id"]}" data-nazwa="{E(p["nazwa"])}" data-cena="{p["cena"]}" '
               f'data-url="../{p["slug"]}/" data-img="../img/p/{z["m"][0]}">Dodaj do koszyka</button>')
    else:
        kup = f'<a class="dok pyt" href="../{p["slug"]}/">Zobacz i zapytaj o termin</a>'
    atr = f'data-typ="{p["typ"]}" data-cena="{p["cena"]}" data-dost="{p["dost"]}"'
    if p['typ'] == 'wanna': atr += f' data-ksztalt="{p["ksztalt"]}" data-kolor="{p["kolor"]}" data-kup="{0 if p["dost"] == "brak" else 1}"'
    if p['typ'] == 'bieznia': atr += f' data-model="{"apv8000" if p["model"] == "APV8000" else "inne"}"'
    return (f'<article class="kt" {atr}><a class="f" href="../{p["slug"]}/" tabindex="-1" aria-hidden="true">'
            f'<img src="../img/p/{z["m"][0]}" srcset="../img/p/{z["m"][0]} {z["m"][1]}w, ../img/p/{z["d"][0]} {z["d"][1]}w" sizes="(max-width:640px) 92vw, (max-width:1100px) 45vw, 22vw" width="{z["m"][1]}" height="{z["m"][2]}" loading="lazy" decoding="async" alt="{E(p["nazwa"])}"></a>'
            f'<div class="in"><{nag}><a href="../{p["slug"]}/" title="{E(p["nazwa"])}">{E(nazwa_listy(p))}</a></{nag}>'
            f'<p class="cena"><b>{zl(p["cena"])}</b>{st}</p>{oszcz_html(p)}{chipy_html(p)}{ATK_KARTA if p['typ'] in ('wanna', 'bieznia') else ''}'
            f'<p class="dost {d[0]}"><span class="b" aria-hidden="true"></span>{d[1]}<span class="gratis">Transport gratis</span></p>{kup}</div></article>')


# --- karty produktow: uporzadkowane kopie ofert z aquaholm.pl (oferty.py), kolejnosc elementow jak u klienta
import oferty, opinie
SL = {p['id']: (p['slug'], ', '.join(x for x in oferty.nazwa_oferty(oferty.O[p['id']]) if x)) for p in P}
MALE = {'APV6000', 'APV5000', 'APV900', 'APV600'}   # mniejsze bieznie: na zamowienie, domyslnie na koncu list
for p in P:                                   # nazwy, ceny i dostepnosc wg aktualnych ofert klienta (28.11.2026)
    o = oferty.O[p['id']]
    p['nazwa'], p['podtytul'] = oferty.nazwa_oferty(o)
    c = [int(round(x)) for x in o['ceny']]
    p['cena'], p['stara'] = (c[1], c[0]) if len(c) > 1 else (c[0], None)
    if p['id'] == 20530: p['stara'] = 199   # klient WA 30.11 18:17: cena regularna pasa piersiowego 199 zl (promocyjna 125 zl)
    p['dost'] = 'brak' if 'Brak w magazynie' in o['stock'] else ('zam' if 'Czas realizacji' in o['nazwa'] else 'jest')
    p['czas'] = 'Czas realizacji: 3 dni'   # wanny i APV8000 3 dni wg klienta (WA 28.11 18:53 i 19:05)
    if p.get('model') in MALE: p['dost'], p['czas'] = 'zam', 'Na zamówienie'   # klient 28.11 19:13

def kolejnosc_wanien():
    """klient WA 01.12 10:45: oferty wanien uporzadkowane na wzor biezni. Bieznie: najpierw glowna seria (APV8000),
    warianty tej samej serii obok siebie, kolejnosc z aquaholm.pl, a to, czego nie ma od reki, na koncu.
    Wanny: grupy prostokatne > narozne > podwojne; w grupie para biala + czarna tego samego modelu obok siebie
    (jak warianty serii), najpierw modele dostepne, potem brak w magazynie; w obu czesciach kolejnosc z aquaholm.pl."""
    kol = oferty.KOL_WANNY
    pary = {}
    for i in kol:
        x = PID[i]; pary.setdefault((x['ksztalt'], x['kod'].rstrip('C'), tuple(x.get('wym') or ())), []).append(x)
    def klucz(g):
        return (['prostokatna', 'narozna', 'podwojna'].index(g[0]['ksztalt']), all(x['dost'] == 'brak' for x in g), min(kol.index(x['id']) for x in g))
    return [x for g in sorted(pary.values(), key=klucz) for x in sorted(g, key=lambda x: x['kod'].endswith('C'))]
KOL_WANNY_SKLEP = [x['id'] for x in kolejnosc_wanien()]
STYL_S = STYL_S.replace('</style>', oferty.CSS + '@media (max-width:900px){#tresc{padding-top:63px}}</style>')   # podstrony: staly pasek Wanny/Bieznie nie zaslania poczatku tresci
IK_ODZ = {'Darmowa wysyłka': '<rect x="1" y="3" width="15" height="13"/><polygon points="16 8 20 8 23 11 23 16 16 16 16 8"/><circle cx="5.5" cy="18.5" r="2.5"/><circle cx="18.5" cy="18.5" r="2.5"/>',
          'Dostępne Raty 0%': '<polyline points="20 6 9 17 4 12"/>',
          'Zapłać za 30 dni PayPo': '<rect x="3" y="4" width="18" height="16" rx="2"/><line x1="3" y1="10" x2="21" y2="10"/>',
          'Dostępne Płatności Blik': '<circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/>'}
ODZ_TXT = {}   # tresc kafelkow 1:1 jak na aquaholm.pl
# 02.12 wanny (WA 01.12): "Szanowny Kliencie!" w ramce, kafelki kolorow w opisie, Cechy ze zdjeciem pilota obok, tabela Opisu funkcji, opis sluchawki pod filmem
STYL_S = STYL_S.replace('</style>', '''
.opis .uwk{margin:4px 0 0;padding:14px 18px;border-left:4px solid #D7140F;background:#f4f6f8}.opis .uwk p{margin:0;text-align:left}
.opis h3[data-g]{border-top:0;margin-top:26px;padding-top:0}.opis .war{max-width:620px;margin-top:14px}.opis .war-t{display:none}
.opis .obc{display:grid;grid-template-columns:minmax(0,1fr) minmax(200px,300px);gap:clamp(18px,2.4vw,40px);align-items:center}
.opis .obc .siatka{grid-template-columns:minmax(0,1fr);margin-top:0}.opis .obc .mk{max-width:300px;margin:0 auto}
@media (max-width:760px){.opis .obc{grid-template-columns:minmax(0,1fr)}.opis .obc .mk{max-width:240px}}
.opis .par1 td{padding:11px 18px}
.opis .siatka.rys{grid-template-columns:minmax(0,1fr);max-width:980px}.opis .siatka.rys .mk{max-width:980px}
.opis .obc .mk{max-width:340px}
.opis .fopis{margin-top:10px;text-align:left}.opis .fopis p{margin:0 0 6px}.opis .fopis ul{margin:0}
@media (max-width:560px){.opis .par1 td{padding:10px 12px}}
.op-logo{display:block;width:auto;height:52px;max-width:119px;object-fit:contain;flex:none;align-self:center}
@media (max-width:560px){.op-logo{height:44px}}
.op-logo-apv{height:36px;max-width:140px}
@media (max-width:560px){.op-logo-apv{height:31px;max-width:121px}}
.opis .war-d{max-width:760px;margin-top:10px}.opis .war-d .war-l{gap:12px}
.opis .war-d .war-l a{gap:14px;padding:10px;min-height:96px}
.opis .war-d .war-l img{width:96px;height:96px}
.opis .war-d .war-l span{font-size:1.08rem;line-height:1.35}.opis .war-d .war-l b{font-weight:700}
.opis .war-d .war-l small{font-size:.98rem;margin-top:2px}
@media (max-width:560px){.opis .war-d .war-l{grid-template-columns:minmax(0,1fr)}.opis .war-d .war-l a{min-height:84px}.opis .war-d .war-l img{width:80px;height:80px}}
.opis h3.of-k{margin-top:18px;font-size:1.05rem}
.opw .siatka .mk:hover .oi img,.opw .siatka .mk:hover .fa img,.opw .obok .ob-f .mk:hover .oi img{transform:none}
.opw .siatka{align-items:start}
.opis .siatka.rys{margin-left:auto;margin-right:auto}.opis .siatka.rys .mk{margin-left:auto;margin-right:auto}
.opis .siatka .mk .oi img{margin-left:auto;margin-right:auto}
.opis .kk-n1 .kk-i{grid-template-columns:minmax(0,1fr);row-gap:0}
.opis .kk-n1 .kk-ih{grid-column:1;grid-row:1;padding-top:0}.opis .kk-n1 .kk-it{grid-column:1;grid-row:2}.opis .kk-n1 .kk-if{grid-column:1;grid-row:3;margin-top:16px}
.opis .kk-if2{gap:16px;align-items:start}
.opis .kk-if .mk{aspect-ratio:auto;overflow:visible;background:none;display:flex;justify-content:center}
.opis .kk-if .oi{height:auto;display:flex;justify-content:center}
.opis .kk-if .oi img{width:auto;height:auto;max-width:100%;max-height:none;object-fit:contain;margin:0 auto}
@media (max-width:640px){.opis .kk-if2{grid-template-columns:minmax(0,1fr)}}
.opw .kk-if .mk:hover .oi img{transform:none}
.at-c{list-style:none;margin:10px 0 2px;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4px}
.at-c li{display:flex;flex-direction:column;align-items:center;gap:3px;margin:0;padding:5px 2px;background:#f4f6f8;font-size:11px;font-weight:700;line-height:1.15;color:var(--ink);text-align:center;white-space:nowrap;min-width:0}
.at-c li::before{content:none}
.at-c span{max-width:100%;line-height:1.2}
@media (min-width:641px) and (max-width:1100px){.at-c{gap:3px}.at-c li{font-size:10px;padding:4px 0;letter-spacing:-.01em}}
.at-k{list-style:none;margin:14px 0 2px;padding:0;display:flex;flex-wrap:nowrap;gap:clamp(10px,2.4vw,32px);align-items:center}
.at-k li{display:flex;align-items:center;gap:8px;margin:0;min-height:40px;font-weight:700;font-size:.95rem;color:var(--ink);white-space:nowrap}
.at-k svg{flex:none;width:24px;height:24px;color:var(--aq)}
@media (max-width:640px){.at-k{justify-content:space-between;gap:4px}.at-k li{flex-direction:column;gap:3px;min-height:0;font-size:.72rem;text-align:center;flex:1 1 0}.at-k svg{width:22px;height:22px}}
.opis .pak{margin-top:clamp(32px,3vw,48px);padding-top:clamp(24px,2.4vw,36px);border-top:1px solid var(--line)}
.opis .pak-h{display:flex;align-items:center;gap:12px;color:var(--apv)}.opis .pak-h h3{margin:0;padding:0;border:0;color:var(--ink)}.opis .pak-h h3::before{content:none}.opis .pak-h svg{flex:none}
.opis .pak-z{display:flex;flex-wrap:wrap;justify-content:center;align-items:flex-start;gap:16px;margin-top:20px}
.opis .pak-f{margin:0;height:var(--h);width:auto;flex:0 0 auto;overflow:hidden;background:#f4f6f8}
.opis .pak-f .oi{display:block;width:100%;height:100%;padding:0;border:0;background:none;cursor:zoom-in}
.opis .pak-f img{display:block;width:100%;height:100%;object-fit:contain;transform:none!important;max-width:none;max-height:none}
.opis .pak-d{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(20px,3vw,48px);align-items:start;margin-top:24px}
.opis .pak-tx p{margin:0 0 8px;text-align:left}.opis .pak-t{margin:0}
@media (max-width:1100px){.opis .pak-f{height:auto;width:100%;flex:1 1 100%}}
@media (max-width:760px){.opis .pak-d{grid-template-columns:minmax(0,1fr)}}
.opis ul.temp{list-style:none;margin:14px 0 0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.opis ul.temp li{display:flex;align-items:center;gap:10px;margin:0;padding:10px 12px;background:#f4f6f8;border:1px solid var(--line);font-weight:600;line-height:1.3}
.opis ul.temp li::before{content:none}
.opis ul.temp li span{text-align:left}.opis ul.temp li b{display:block;font-weight:700}.opis ul.temp li small{display:block;font-size:.95rem;color:var(--ink);font-weight:500;white-space:nowrap}
.opis .tk{flex:none;width:16px;height:16px;border-radius:50%}
.tk-z{background:#16a34a}.tk-n{background:#2563eb}.tk-c{background:#dc2626}.tk-p{background:#dc2626;box-shadow:0 0 0 4px rgba(220,38,38,.25)}
@media (prefers-reduced-motion:no-preference){.tk-p{animation:tkp 1.2s ease-in-out infinite}@keyframes tkp{50%{opacity:.35}}}
@media (max-width:1100px){.opis .obc ul.temp,.opis .fopis ul.temp{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){.opis ul.temp{grid-template-columns:repeat(2,minmax(0,1fr))}}
.opw .siatka .mk:not(.fm2),.opw .media-s .siatka .mk:not(.fm2){aspect-ratio:auto;background:none}
.opw .siatka .mk:not(.fm2) .oi{display:block;height:auto}
.opw .siatka .mk:not(.fm2) .oi img{display:block;margin:0 auto;width:auto;height:auto;max-width:100%}
.opw .siatka.jw{display:flex;flex-wrap:wrap;justify-content:center;align-items:flex-start;gap:12px;--jw:250px}
.opw .siatka.jw > .jwf{min-width:0;height:auto;margin:0;overflow:hidden;background:none;border:0}
.opw .siatka.jw > .jwf .oi{display:block;width:100%;height:100%}
.opw .siatka.jw > .jwf .oi img{display:block;width:100%!important;height:100%!important;max-width:none!important;max-height:none!important;object-fit:contain;transform:none!important}
.opw .siatka.jw.zw > .jwf.ukr{display:none}
@media (max-width:640px){.opw .siatka.jw{gap:10px}.opw .siatka.jw > .jwf{flex:1 1 100%!important}}
</style>''')

# --- 30.11 (tip-top): wlasne znaki w stylu logo TREG (kwadratowe zakonczenia linii), atuty pod galeria, karty sekcji opisu
def znak(d, w=28):
    return (f'<svg width="{w}" height="{w}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" '
            f'stroke-linecap="square" stroke-linejoin="miter" aria-hidden="true">{d}</svg>')
ZN = {
    'wysylka': '<path d="M2 6h12v10H2z"/><path d="M14 9h4.5l3.5 3.5V16h-8"/><rect x="4.5" y="16.5" width="4" height="4"/><rect x="15.5" y="16.5" width="4" height="4"/>',
    'raty': '<path d="M3 3h18v18H3z"/><path d="M8 16 16 8"/><rect x="7" y="7" width="2.6" height="2.6"/><rect x="14.4" y="14.4" width="2.6" height="2.6"/>',
    'paypo': '<path d="M3 5h18v16H3z"/><path d="M3 10h18M8 3v4M16 3v4"/><rect x="13" y="13.5" width="4" height="4"/>',
    'blik': '<path d="M6 2h12v20H6z"/><path d="M10 18.5h4"/><rect x="8.6" y="9" width="1.8" height="1.8"/><rect x="11.1" y="9" width="1.8" height="1.8"/><rect x="13.6" y="9" width="1.8" height="1.8"/>',
    'gratis': '<path d="M3 8h18v5H3z"/><path d="M5 13v8h14v-8M12 8v13"/><path d="M12 8 8.5 4.5 6 7l2 1zM12 8l3.5-3.5L18 7l-2 1z"/>',
    'tetno': '<path d="M2 12h4.5l2-5 4 10 2.5-6 1.5 1H22"/>',
    'skladanie': '<path d="M4 20h16"/><path d="M6 20 14 6l3 1.5"/><path d="M10 13.5 15 16v4"/><rect x="15.5" y="3.5" width="4" height="4"/>',
    'paczka': '<path d="M3 7.5 12 3l9 4.5v9L12 21l-9-4.5z"/><path d="M3 7.5 12 12l9-4.5M12 12v9"/><path d="M7.5 5.2 16.5 9.8"/>',
}
ATUTY = {'Darmowa wysyłka': ('wysylka', 'Dostawa w cenie produktu'),
         'Dostępne Raty 0%': ('raty', 'RRSO 0%, kalkulator rat przy cenie'),
         'Zapłać za 30 dni PayPo': ('paypo', 'Kup teraz, zapłać później'),
         'Dostępne Płatności Blik': ('blik', 'Szybka płatność kodem z telefonu')}
def atuty_kompakt():
    """03.12 klient (WA 18:53): na listach pasek piktogramow w jednym rzedzie, krotkie podpisy, bez opisow"""
    li = [('wysylka', 'Darmowa wysyłka'), ('raty', 'Raty 0%'), ('paypo', 'PayPo 30 dni'), ('blik', 'BLIK')]
    return '<ul class="at-k" aria-label="Zakupy w TREG">' + ''.join(f'<li>{znak(ZN[z], 24)}<span>{E(n)}</span></li>' for z, n in li) + '</ul>'

# 03.12 klient (WA 19:20): pasek korzysci w kazdej karcie listy (pod kafelkami, nad dostepnoscia), jeden rzad
from pasek import ATK_LI, ATK_KARTA, maska as _maska, CSS_IKONY   # 03.12 pasek korzysci wspolny z build.py
_IKD = lambda s: re.search(r'<svg[^>]*>(.*)</svg>', s, re.S).group(1)
CSS_IKONY += ''.join(f'.chipy .i-{k}{{--m:{_maska(_IKD(v), "2.2", "round")}}}' for k, v in (('nach', IK_NACH), ('bt', IK_BT), ('app', IK_APP), ('pilot', IK_PILOT)))
STYL_S = STYL_S.replace('</style>', CSS_IKONY + '</style>')

def atuty_html(odznaki):
    li = [(ATUTY.get(x, ('raty', ''))[0], ODZ_TXT.get(x, x), ATUTY.get(x, ('', ''))[1]) for x in odznaki]
    if not li: return ''
    out = []
    for z, t, s in li:
        sm = f'<small>{E(s)}</small>' if s else ''
        out.append(f'<li>{znak(ZN[z])}<span><b>{E(t)}</b>{sm}</span></li>')
    return '<ul class="atuty" aria-label="Zakupy w TREG">' + ''.join(out) + '</ul>'

def _txt(b): return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', b))).strip()
def _figury(b): return re.findall(r'<figure class="(?:ukr )?mk">.*?</figure>', b, re.S)
def _fig_kk(f, cls='kk-f'): return f.replace('<figure class="ukr mk">', f'<figure class="mk {cls}">').replace('<figure class="mk">', f'<figure class="mk {cls}">')
def _cena(h):
    """ramka z cena klienta -> (etykieta, stara cena, nowa cena); teksty klienta bez zmian"""
    stara = re.search(r'<del>(.*?)</del>', h, re.S)
    if not stara: return None
    etyk = _txt(h.split('<del>')[0])
    reszta = _txt(re.sub(r'.*?</del>', '', h, count=1, flags=re.S))
    nowa = re.search(r'(\d[\d ]*zł|gratis)', reszta, re.I)
    return etyk, _txt(stara.group(1)), (nowa.group(1) if nowa else '')

def _cena_html(c):
    return (f'<p class="kk-c"><span class="kk-ce">{E(c[0])}</span><span class="kk-cw"><del>{E(c[1])}</del><b>{E(c[2])}</b></span></p>') if c else ''

def karta_gratis(nag, obok_b):
    """'Gratisy!' / 'Oferujemy ... dodatkowe wyposazenie': lista, cena zestawu i zdjecie zestawu w jednej karcie"""
    t = re.search(r'<div class="ob-t">(.*?)</div><div class="ob-f', obok_b, re.S)
    wyr = re.findall(r'<div class="wyr">(.*?)</div>', t.group(1) if t else '', re.S)
    czesci, cena, uwagi = [], None, []
    for w in wyr:
        if '<ul' in w:
            czesci.append(re.sub(r'<ul class="ol[^"]*">', '<ul class="kk-l">', w))
        elif '<del>' in w:
            for p_ in re.findall(r'<p>(.*?)</p>', w, re.S):
                if '<del>' in p_ and not cena: cena = _cena(p_)
                else: uwagi.append(_txt(p_))
        else:
            czesci.append(w.replace('<p>', '<p class="kk-w">', 1))
    if cena and not cena[2]: cena = (cena[0], cena[1], 'gratis')
    figs = _figury(obok_b)
    h3 = nag.replace('<h3 class="red"', '<h3 class="red kk-h"', 1)
    uw = ''.join(f'<p class="kk-u">{E(u)}</p>' for u in uwagi if u)
    foto = f'<div class="kk-fw">{_fig_kk(figs[0])}</div>' if figs else ''
    return (f'<div class="kk kk-gr"><div class="kk-t"><div class="kk-hd">{znak(ZN["gratis"], 30)}{h3}</div>'
            + ''.join(czesci) + _cena_html(cena) + uw + f'</div>{foto}</div>')

def karta_oferty(nag, obok_b, x):
    """'Pas piersiowy' / 'Zestaw promocyjny': karta oferty - zdjecie, opis klienta, cena, przycisk do koszyka"""
    t = re.search(r'<div class="ob-t">(.*?)</div><div class="ob-f', obok_b, re.S)
    wyr = re.findall(r'<div class="wyr">(.*?)</div>', t.group(1) if t else '', re.S)
    opis, cena, uwagi = [], None, []
    for w in wyr:
        if '<ul' in w:
            opis += [_txt(li) for li in re.findall(r'<li>(.*?)</li>', w, re.S)]
        else:
            for p_ in re.findall(r'<p>(.*?)</p>', w, re.S):
                tp = _txt(p_)
                if '<del>' in p_ and not cena: cena = _cena(p_)
                elif tp.startswith('Cena promocyjna') and cena:
                    m = re.search(r'(\d[\d ]*zł)', tp)
                    cena = (cena[0], cena[1], m.group(1) if m else cena[2])
                else: uwagi.append(tp)
    figs = _figury(obok_b)[:1]          # klient 30.11 12:08: wystarczy gorne zdjecie pasa
    if cena and x.get('stara'): cena = (cena[0], zl(x['stara']), cena[2])
    h3 = nag.replace('<h3 class="red"', '<h3 class="red kk-h"', 1)
    op = ''.join(f'<p>{E(o[:1].upper() + o[1:])}</p>' for o in opis)
    kup = (f'<button type="button" class="dok kk-b" data-kosz data-id="{x["id"]}" data-nazwa="{E(x["nazwa"])}" data-cena="{x["cena"]}" '
           f'data-url="../{x["slug"]}/" data-img="../img/p/{x["zdjecia"][0]["m"][0]}">Dodaj do koszyka</button>')
    uw = ''.join(f'<p class="kk-u">{E(u)}</p>' for u in uwagi if u)
    foto = f'<div class="kk-fw kk-bial">{_fig_kk(figs[0])}</div>' if figs else ''
    return (f'<div class="kk kk-of">{foto}<div class="kk-t"><div class="kk-hd">{znak(ZN["tetno"], 30)}{h3}</div>{op}'
            f'<div class="kk-zak">{_cena_html(cena)}{kup}</div>{uw}</div></div>')

def karta_info(h3, tekst, figs, z):
    k2 = ' kk-if2' if len(figs) > 1 else ''
    return (f'<article class="kk-i"><div class="kk-if{k2}">' + ''.join(_fig_kk(f) for f in figs) + '</div>'
            f'<div class="kk-ih">{znak(ZN[z], 30)}{h3}</div><div class="kk-it">{tekst}</div></article>')

# 03.12 klient (WA 18:35): lewe zdjecie pakowania przyciac od gory, zeby wyrownac z prawym (skrzynia zostaje cala)
PAK_KADR = {'7db8165352c0.webp': (0, 150, 570, 695)}
def pak_obraz(n, w, h):
    """zdjecie pakowania po przycieciu z PAK_KADR (bez skalowania), wynik img/o/<nazwa>-pk.webp"""
    if n not in PAK_KADR: return n, w, h
    k = n.replace('.webp', '-pk.webp')
    if not os.path.exists('img/o/' + k):
        from PIL import Image
        Image.open('img/o/' + n).convert('RGB').crop(PAK_KADR[n]).save('img/o/' + k, 'WEBP', quality=88, method=6)
    x0, y0, x1, y1 = PAK_KADR[n]
    return k, x1 - x0, y1 - y0

def pakowanie_dane(p):
    """dane przesylki tylko z ofert klienta i stron sklepu (Dostawa i platnosci); bez zgadywania"""
    wy = []
    if p['typ'] == 'bieznia':
        m = re.search(r'Wymiary opakowania:\s*([\d,. x]+cm)', tekst_o(p))
        if m: wy.append(('Wymiary paczki', re.sub(r'\s+', ' ', m.group(1)).strip()))
        if p.get('model') in WAGI: wy.append(('Waga z opakowaniem', WAGI[p['model']][1] + ' kg'))
        wy.append(('Opakowanie', 'karton na palecie'))
    else:
        wy.append(('Opakowanie', 'drewniana skrzynia na palecie'))
    wy += [('Dostawa', 'kurier, przesyłka paletowa'), ('Koszt dostawy', '0 zł'),
           ('Odbiór osobisty', '0 zł, sklep w Bielsku Podlaskim'), ('Przesyłka', 'ubezpieczona')]
    return wy

def pakowanie_html(p, h3, tekst, calosc):
    imgs, bylo = [], set()
    for t in re.findall(r'<img [^>]*>', calosc):
        s = re.search(r'src="\.\./img/o/([^"]+\.webp)"', t); wh = re.search(r'width="(\d+)" height="(\d+)"', t)
        if not s or not wh or s.group(1) in bylo: continue
        bylo.add(s.group(1))
        imgs.append(pak_obraz(s.group(1), int(wh.group(1)), int(wh.group(2))))
    imgs = imgs[:2]
    hh = min([520] + [h for _, _, h in imgs])
    alt = E(p['nazwa']) + ' - pakowanie'
    figs = ''.join(f'<figure class="pak-f" style="aspect-ratio:{w}/{h};max-width:{w}px"><button type="button" class="oi" data-lb="../img/o/{n}" aria-label="Powiększ zdjęcie">'
                   f'<img src="../img/o/{n}" width="{w}" height="{h}" loading="lazy" decoding="async" alt="{alt}"></button></figure>' for n, w, h in imgs)
    h3 = re.sub(r'<h3([^>]*)>.*?</h3>', r'<h3\1>Pakowanie i dostawa</h3>', h3, count=1, flags=re.S)
    tab = '<table class="par pak-t"><tbody>' + ''.join(f'<tr><th scope="row">{E(a)}</th><td>{E(b)}</td></tr>' for a, b in pakowanie_dane(p)) + '</tbody></table>'
    return (f'<div class="pak"><div class="pak-h">{znak(ZN["paczka"], 30)}{h3}</div>'
            f'<div class="pak-z" style="--h:{hh}px">{figs}</div>'
            f'<div class="pak-d"><div class="pak-tx">{tekst}</div>{tab}</div></div>')

def karty_opisu(ciag, p):
    """Gratisy / Pas piersiowy (Zestaw promocyjny) / Skladanie / Pakowanie jako karty (bez rozowych ramek i pustej kolumny)"""
    wy, i, info = [], 0, []
    def zrzuc():
        if info:
            wy.append(f'<div class="kk-siat kk-n{len(info)}">' + ''.join(info) + '</div>'); info.clear()
    while i < len(ciag):
        b = ciag[i]; nx = ciag[i + 1] if i + 1 < len(ciag) else ''
        t = _txt(b).lower() if b.startswith('<h3') else ''
        if b.startswith('<h3') and 'class="red"' in b and nx.startswith('<div class="obok"') and re.search(r'oferujemy .*wyposażenie|^gratisy', t):
            zrzuc(); wy.append(karta_gratis(b, nx)); i += 2; continue
        if b.startswith('<h3') and 'class="red"' in b and nx.startswith('<div class="obok"') and re.search(r'^pas piersiowy|^zestaw promocyjny', t):
            zrzuc(); wy.append(karta_oferty(b, nx, PID[20530])); i += 2; continue
        if b.startswith('<div class="obok ob-n"') and re.search(r'łatwa do złożenia', _txt(b), re.I):
            h3 = re.search(r'<h3(.*?)>(.*?)</h3>', b, re.S)
            zd = re.sub(r'\s+', ' ', _txt(h3.group(2))).strip().rstrip('.') + '.'
            # klient 30.11: karty wyrownane - krotki naglowek jak w pasku przejsc, zdanie klienta jako tekst
            info.append(karta_info(f'<h3{h3.group(1)}>Składanie</h3>', f'<p>{E(zd)}</p>', _figury(b)[:1], 'skladanie')); i += 1; continue
        if b.startswith('<h3') and t.startswith('pakowanie'):
            j = i + 1; cial = []
            while j < len(ciag) and not ciag[j].startswith(('<h3', '<div class="media-s', '<div class="kk', '<div class="obok ob-n')):
                cial.append(ciag[j]); j += 1
            calosc = '\n'.join(cial)
            tekst = ''.join(f'<p>{x}</p>' for x in re.findall(r'<p>(.*?)</p>', calosc, re.S))
            if re.search(r'<img ', calosc):          # 03.12 klient (WA 18:34-18:35): pakowanie wieksze, rowne, z danymi przesylki
                zrzuc(); wy.append(pakowanie_html(p, b, tekst, calosc)); i = j; continue
        zrzuc(); wy.append(b); i += 1
    zrzuc()
    return wy

def bez_marginesow(n_d, n_m):
    """zdjecie produktu bez bialych marginesow (zrodlo: wersja 1200, bez powiekszania), maks. 600 px"""
    wy = n_m.replace('.webp', '-k.webp')
    if not os.path.exists('img/p/' + wy):
        from PIL import Image, ImageChops
        im = Image.open('img/p/' + n_d).convert('RGB')
        bb = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).convert('L').point(lambda v: 255 if v > 18 else 0).getbbox() or (0, 0) + im.size
        w, h = im.size; m = round(max(bb[2] - bb[0], bb[3] - bb[1]) * .04)
        im = im.crop((max(0, bb[0] - m), max(0, bb[1] - m), min(w, bb[2] + m), min(h, bb[3] + m)))
        if im.width > 600: im = im.resize((600, round(im.height * 600 / im.width)), Image.LANCZOS)
        im.save('img/p/' + wy, 'WEBP', quality=84, method=6)
    from PIL import Image
    return (wy,) + Image.open('img/p/' + wy).size

PODOBNE_ZDJ = {20187: 1}   # klient 30.11 12:08: w Podobnych TQ 6 KM komercyjna na zdjeciu rozlozonej biezni (jak pozostale), nie zlozonej
def mini_karta(x):
    z0 = x['zdjecia'][PODOBNE_ZDJ.get(x['id'], 0)]
    z = {'m': bez_marginesow(z0['d'][0], z0['m'][0])}
    st = f'<s>{zl(x["stara"])}</s>' if x['stara'] else ''
    cz = {'zam': x.get('czas', ''), 'brak': 'Brak w magazynie', 'jest': ''}[x['dost']]
    czh = f'<span class="cz">{cz}</span>' if cz else ''
    return (f'<article class="pk"><a class="f" href="../{x["slug"]}/" tabindex="-1" aria-hidden="true"><img src="../img/p/{z["m"][0]}" width="{z["m"][1]}" height="{z["m"][2]}" loading="lazy" decoding="async" alt=""></a>'
            f'<div class="in"><h3><a href="../{x["slug"]}/">{E(x["nazwa"])}</a></h3>{czh}<span class="c">{zl(x["cena"])}{st}</span></div></article>')

SKR_P = '''<script>
(function(){var d=document,du=d.getElementById('duze'),bd=du.parentNode,mb=[].slice.call(d.querySelectorAll('.mini2 button')),nr=d.getElementById('nrz'),cur=0;
var gf=d.getElementById('gfilm'),off=0;
function film(b){gf.innerHTML='';var x=d.createElement('button');x.type='button';x.className='fa';x.setAttribute('aria-label','Odtwórz film: '+b.dataset.tyt);x.innerHTML='<img alt="" src="'+b.dataset.poster+'"><span class="od" aria-hidden="true"></span><span class="et">Film</span>';x.addEventListener('click',function(){if(x.querySelector('iframe'))return;var f=d.createElement('iframe');f.src='https://www.youtube-nocookie.com/embed/'+b.dataset.film+'?autoplay=1&rel=0';f.title=b.dataset.tyt;f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;x.appendChild(f)});gf.appendChild(x)}
function pokaz(i){if(!mb.length)return;cur=(i+mb.length)%mb.length;var b=mb[cur],jf=b.hasAttribute('data-film');if(gf){gf.hidden=!jf;gf.parentNode.classList.toggle('zf',jf);if(jf)film(b);else gf.innerHTML=''}if(!jf){if(b.dataset.ss){du.srcset=b.dataset.ss;du.sizes='(max-width:900px) calc(100vw - 34px), 50vw'}else du.removeAttribute('srcset');du.src=b.dataset.duze;du.width=b.dataset.w;du.height=b.dataset.h;du.style.maxWidth='min(100%,'+b.dataset.w+'px)';du.alt=du.alt.replace(/zdjęcie \\d+$/,'zdjęcie '+(cur+1-off))}
mb.forEach(function(x){x.setAttribute('aria-current',x===b)});if(nr)nr.textContent=cur+1;var s=b.parentNode;s.scrollTo({left:b.offsetLeft-s.offsetLeft-s.clientWidth/2+b.clientWidth/2,behavior:'smooth'})}
mb.forEach(function(b,i){b.addEventListener('click',function(){pokaz(i)})});
var gp=d.querySelector('.gl2 .gp'),gn=d.querySelector('.gl2 .gn');if(gp){gp.addEventListener('click',function(){pokaz(cur-1)});gn.addEventListener('click',function(){pokaz(cur+1)})}
var lz=[].slice.call(d.querySelectorAll('.gl2 .lbz'));bd.addEventListener('click',function(){if(lz[cur-off])lz[cur-off].click()});
var tx=0;[bd,gf].forEach(function(el){if(!el)return;el.addEventListener('touchstart',function(e){tx=e.touches[0].clientX},{passive:true});el.addEventListener('touchend',function(e){var dd=e.changedTouches[0].clientX-tx;if(Math.abs(dd)>45){pokaz(cur+(dd<0?1:-1))}})});
var il=d.getElementById('il');if(il)d.querySelectorAll('[data-il]').forEach(function(b){b.addEventListener('click',function(){il.value=Math.max(1,(+il.value||1)+(+b.dataset.il))})});if(il)il.addEventListener('change',function(){il.value=Math.max(1,Math.floor(Number(String(il.value).replace(',','.')))||1)});
var p=d.getElementById('pasek'),z=d.querySelector('.zak .kup');
if('IntersectionObserver' in window)new IntersectionObserver(function(e){var on=!e[0].isIntersecting&&e[0].boundingClientRect.top<0;p.classList.toggle('on',on);p.setAttribute('aria-hidden',!on)}).observe(z);
var zn=d.querySelector('.zakl2');function zh(){if(zn)d.documentElement.style.setProperty('--zh',zn.offsetHeight+'px')}zh();addEventListener('resize',zh);var za=[].slice.call(d.querySelectorAll('.zakl2 a'));za.forEach(function(a){new MutationObserver(function(){}).observe(a,{attributes:true,attributeFilter:['class']})});if(za.length&&'IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting)za.forEach(function(a){a.classList.toggle('on',a.getAttribute('href')==='#'+e.target.id)})})},{rootMargin:'-30% 0px -60% 0px'});za.forEach(function(a){var x=d.getElementById(a.getAttribute('href').slice(1));if(x)io.observe(x)})}
/* szczegoly oferty: na telefonie rozwijane sekcje (domyslnie zwiniete), od 901 px zakladki */
var sk=[].slice.call(d.querySelectorAll('details.sk')),tb=[].slice.call(d.querySelectorAll('.tabs [role=tab]')),mq=matchMedia('(min-width:901px)'),os=d.getElementById('opis');
if(sk.length&&os){os.classList.add('js-tabs');sk.forEach(function(x){x.setAttribute('role','tabpanel');x.setAttribute('aria-labelledby','t-'+x.id.slice(2))});
function tab(i,f){sk.forEach(function(x,j){x.open=j===i});tb.forEach(function(b,j){b.setAttribute('aria-selected',j===i);b.tabIndex=j===i?0:-1});if(f)tb[i].focus()}
tb.forEach(function(b,i){b.addEventListener('click',function(){tab(i)});b.addEventListener('keydown',function(e){var k={ArrowRight:1,ArrowLeft:-1}[e.key];if(k){e.preventDefault();tab((i+k+tb.length)%tb.length,1)}})});
function tryb(){if(mq.matches){var o=-1;sk.forEach(function(x,j){if(o<0&&x.open)o=j});tab(o<0?0:o)}else sk.forEach(function(x){x.open=true})}
if(mq.addEventListener)mq.addEventListener('change',tryb);tryb()}
/* opis: domyslnie zwiniety (ok. 9 linii, wygaszenie), "Zobacz pełny opis" / "Zwiń opis" (klient 30.11) */
var ot=d.getElementById('opis-t'),rz=d.getElementById('rozw');if(ot&&rz){var rzs=rz.querySelector('span');
function ust(z){ot.classList.toggle('zw',z);rz.classList.toggle('up',!z);rz.setAttribute('aria-expanded',!z);rzs.textContent=z?'Zobacz pełny opis':'Zwiń opis'}
ot.classList.add('zw');if(ot.scrollHeight>ot.clientHeight+40){rz.hidden=false;ust(true)}else ot.classList.remove('zw');
rz.addEventListener('click',function(){var z=!ot.classList.contains('zw');ust(z);if(z){var r=d.getElementById('opis').getBoundingClientRect().top;if(r<0)scrollBy({top:r-90,behavior:'instant'})}});
function hs(){var h=location.hash&&d.getElementById(location.hash.slice(1));if(h&&ot.contains(h)&&ot.classList.contains('zw')){ust(false);setTimeout(function(){h.scrollIntoView()},30)}}addEventListener('hashchange',hs);hs();d.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]'),h=a&&d.getElementById(a.getAttribute('href').slice(1));if(h&&ot.contains(h)&&ot.classList.contains('zw')){e.preventDefault();ust(false);history.replaceState(null,'',a.getAttribute('href'));setTimeout(function(){h.scrollIntoView({behavior:'smooth'})},30);setTimeout(function(){var t=h.getBoundingClientRect().top,c=parseFloat(getComputedStyle(d.documentElement).scrollPaddingTop)+parseFloat(getComputedStyle(h).scrollMarginTop);if(Math.abs(t-c)>8)h.scrollIntoView({behavior:'smooth'})},900)}});
ot.addEventListener('click',function(e){if(ot.classList.contains('zw')){e.preventDefault();e.stopPropagation();ust(false)}},true)}
var rd=d.getElementById('raty-d');if(rd){var rn=d.getElementById('raty-n'),c=+rd.dataset.cena,f=function(x){return x.toFixed(2).replace('.',',').replace(/\\B(?=(\\d{3})+(?!\\d))/g,' ')+' zł'};
function lic(){var o=rn.options[rn.selectedIndex],n=+o.value,w=+o.dataset.w,s=Math.round(c*w*100)/100;d.getElementById('raty-r').textContent=f(Math.round(s/n*100)/100);d.getElementById('raty-s').textContent=f(s);d.getElementById('raty-0').textContent=w===1?'Raty 0%, RRSO 0%':'Raty oprocentowane, koszt kredytu '+f(Math.round((s-c)*100)/100)}
rn.addEventListener('change',lic);lic();d.querySelectorAll('[data-raty]').forEach(function(b){b.addEventListener('click',function(){if(rd.showModal)rd.showModal();else rd.setAttribute('open','')})});
rd.querySelector('[data-zamknij]').addEventListener('click',function(){rd.close?rd.close():rd.removeAttribute('open')});rd.addEventListener('click',function(e){if(e.target===rd&&rd.close)rd.close()})}
d.querySelectorAll('[data-wiecej]').forEach(function(b){var g=b.previousElementSibling,n=b.querySelector('span').outerHTML;b.addEventListener('click',function(){var z=g.classList.toggle('zw');b.setAttribute('aria-expanded',!z);b.innerHTML=z?b.dataset.wiecej+' '+n:'Zwiń';if(z){var r=g.getBoundingClientRect().top;if(r<0)scrollBy({top:r-140,behavior:'instant'})}})});
/* podobne produkty: karuzela przesuwa sie sama od prawej do lewej, stop po najechaniu / dotyku */
var t=d.getElementById('ptor');if(t&&!matchMedia('(prefers-reduced-motion: reduce)').matches){var st=false,wid=true,dt=0;
t.addEventListener('mouseenter',function(){st=true});t.addEventListener('mouseleave',function(){st=false});
t.addEventListener('touchstart',function(){dt=Date.now()},{passive:true});
if('IntersectionObserver' in window)new IntersectionObserver(function(e){wid=e[0].isIntersecting},{threshold:.2}).observe(t);
var krok=function(){if(st||!wid||d.hidden||Date.now()-dt<6000||t.scrollWidth<=t.clientWidth+4)return;var k=t.children[0].getBoundingClientRect().width+parseFloat(getComputedStyle(t).columnGap||20);
if(t.scrollLeft+t.clientWidth>=t.scrollWidth-4)t.scrollTo({left:0,behavior:'smooth'});else t.scrollBy({left:k,behavior:'smooth'})};setTimeout(krok,1200);setInterval(krok,2200)}
/* klient 30.11 13:33: wyrazne powiekszenie zdjec po najechaniu (komputer): warstwa nad trescia ok. 1,7x, z cieniem, w granicach ekranu i rozdzielczosci pliku; klik = lightbox */
if(matchMedia('(hover:hover) and (pointer:fine)').matches){d.documentElement.classList.add('js-zoom');var zw=null,zt=null;
function zdejmij(){clearTimeout(zt);if(zw){var x=zw;zw=null;x.style.opacity='0';x.style.transform='scale(.75)';setTimeout(function(){x.remove()},180)}}
d.querySelectorAll('.opis:not(.opw) .oi img').forEach(function(im){var b=im.closest('.oi');
b.addEventListener('mouseenter',function(){zdejmij();zt=setTimeout(function(){if(innerWidth<901)return;var r=im.getBoundingClientRect();if(r.width<40)return;
var src=b.dataset.lb||im.currentSrc||im.src,nw=im.naturalWidth||r.width,k=Math.min(1.7,nw/r.width,(innerWidth-32)/r.width,(innerHeight-32)/r.height);if(k<1.15)k=Math.min(1.15,(innerWidth-32)/r.width,(innerHeight-32)/r.height);
var w=r.width*k,h=r.height*k,x=Math.max(16,Math.min(innerWidth-16-w,r.left+r.width/2-w/2)),y=Math.max(16,Math.min(innerHeight-16-h,r.top+r.height/2-h/2));
var z=d.createElement('div');z.className='zoomw';z.setAttribute('aria-hidden','true');z.style.cssText='left:'+x+'px;top:'+y+'px;width:'+w+'px;height:'+h+'px';
var i2=new Image();i2.alt='';i2.src=src;z.appendChild(i2);d.body.appendChild(z);zw=z;requestAnimationFrame(function(){requestAnimationFrame(function(){if(zw===z){z.style.opacity='1';z.style.transform='none'}})})},90)});
b.addEventListener('mouseleave',zdejmij);b.addEventListener('click',zdejmij)});
addEventListener('scroll',zdejmij,{passive:true});addEventListener('blur',zdejmij)}
/* lewa kolumna (galeria + atuty) przyklejona przy przewijaniu; gdy wyzsza niz okno, przykleja sie dolem */
var kl=d.querySelector('.kp-l');function klt(){if(!kl)return;if(innerWidth<901){kl.style.top='';return}var hh=parseFloat(getComputedStyle(d.documentElement).getPropertyValue('--hh'))||78;kl.style.top=Math.min(hh+16,innerHeight-kl.offsetHeight-16)+'px'}klt();addEventListener('resize',klt);addEventListener('load',klt);
/* zdjecia z boku w opisie wsuwaja sie przy przewijaniu (klient 30.11, jak ircsklep.pl) */
if('IntersectionObserver' in window&&!matchMedia('(prefers-reduced-motion: reduce)').matches){var wj=[].slice.call(d.querySelectorAll('.opis .ob-f,.opis .siatka.jeden,.opis .kk-fw,.opis .kk-if')).filter(function(x){return !(x.classList.contains('siatka')&&x.closest('.ob-f'))});
wj.forEach(function(x){x.classList.add('wj')});var iw=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('wjv');iw.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'});wj.forEach(function(x){iw.observe(x)})}
})();
</script>'''


# --- elementy ukladu oparte wylacznie na danych z oferty klienta
from bs4 import BeautifulSoup as _BS
def _tekst_oferty(o):
    b = _BS(o['opis_html'], 'html.parser')
    for x in b.find_all(['br', 'p', 'div', 'li']): x.insert_after('\n')
    return oferty.tekst_popraw(b.get_text('')).replace('\xa0', ' ')

def fakty(p, o):
    """najwazniejsze parametry jako kafelki - tylko wartosci z opisu klienta"""
    t = _tekst_oferty(o); wy = []
    def szukaj(*wz):
        for w in wz:
            m = re.search(w, t, re.I | re.M)
            if m: return re.sub(r'\s+', ' ', m.group(1)).strip(' ,;').rstrip('.') + ('.' if m.group(1).strip().endswith('szt.') else '')
    if p['typ'] == 'wanna':
        m = re.search(r'(\d{3}) x (\d{2,3}) x (\d{2}) cm', p['nazwa'])
        if m: wy.append(('Wymiary', f'{m.group(1)} x {m.group(2)} x {m.group(3)} cm'))
        v = szukaj(r'pojemno\w*\s*:?\s*(\d{2,4})\s*l?\b')
        if v: wy.append(('Pojemność', v + ' l'))
        v = szukaj(r'dysz\w* powietrznych\s*[–-]\s*(\d+ szt\.)', r'\((\d+) nowoczesnych[^)]*dysz LED RGB do masażu powietrznego')
        if v: wy.append(('Dysze powietrzne', v if 'szt' in v else v + ' szt.'))
        v = szukaj(r'ilość dysz wodnych\s*[–-]\s*(\d+ szt\.)', r'masaż wodny \((\d+) dużych')
        if v: wy.append(('Dysze wodne', v if 'szt' in v else v + ' szt.'))
        v = szukaj(r'pompy wodnej\s*[–-]\s*(\d+ W)', r'pompa wodna o mocy (\d+ W)', r'pompa wodna[^,\n]*?o mocy ([\d.,]+ ?HP)')
        if v: wy.append(('Pompa wodna', v))
        v = szukaj(r'podgrzewacza wody\s*[–-]\s*(\d+ W)', r'podgrzewacz wody o dużej mocy (\d+ W)', r'podgrzewacz wody (\d+ W)')
        if v: wy.append(('Podgrzewacz wody', v))
    elif p['typ'] == 'bieznia':
        for et, w in (('Moc silnika', r'^Moc silnika:\s*(.+)$'), ('Prędkość', r'^Prędkość:\s*(.+)$'),
                      ('Maks. obciążenie', r'^Maksymalne obciążenie ćwiczącego:\s*(.+)$'), ('Pas biegowy', r'^Wymiary pasa biegowego:\s*(.+)$')):
            v = szukaj(w)
            if v: wy.append((et, v))
        v = szukaj(r'(ekran TFT[^,\n]*?(?:cala|cali|″))', r'(Dotykowy ekran TFT [\d.,]+″?)', r'(ekran LCD)')
        if v: wy.append(('Ekran', v[:1].upper() + v[1:]))
        v = szukaj(r'^(?:Ogólne )?[Ww]ymiary urządzenia:\s*(.+)$')
        if v: wy.append(('Wymiary bieżni', v))
        wy = wy[:6]
        if p.get('model') in WAGI:                                   # wagi wg klienta (WA 28.11 18:57, 19:12), po usunieciu Informacji dodatkowych
            bez, z = WAGI[p['model']]
            wy += [('Waga bez opakowania', bez + ' kg'), ('Waga z opakowaniem', z + ' kg')]
        return wy
    return wy[:6]

def warianty_serii(p):
    """klient 30.11 12:08: kafelki wariantow tej samej serii APV8000 (komercyjna, 1 grupa, 2 grupa), przejscie do oferty wariantu"""
    if p['typ'] != 'bieznia' or p.get('model') != 'APV8000': return []
    def seria(x): m = re.search(r'SERIA ([A-Z ]+?) \dKM', x['nazwa_zrodlo']); return m.group(1) if m else None
    s0 = seria(p)
    if not s0: return []
    w = [x for x in P if x['typ'] == 'bieznia' and x.get('model') == 'APV8000' and seria(x) == s0]
    def kl(x): n = x['nazwa_zrodlo']; return 0 if n.startswith('WERSJA KOMERCYJNA') else 1 if n.startswith('1 grupa') else 2
    return sorted(w, key=kl) if len(w) > 1 else []

def etykieta_wariantu(x):
    n = x['nazwa_zrodlo']; km = re.search(r'(\d)KM', n).group(1)
    return ('Wersja komercyjna' if n.startswith('WERSJA KOMERCYJNA') else '1 grupa' if n.startswith('1 grupa') else '2 grupa'), f'{km} KM'

def warianty(p):
    """ta sama wanna w drugim kolorze (bialy / czarny) - pary z oferty klienta"""
    if p['typ'] != 'wanna': return []
    kod = p['kod'].rstrip('C')
    para = [x for x in P if x['typ'] == 'wanna' and x['kod'].rstrip('C') == kod and x.get('wym') == p.get('wym') and x.get('ksztalt') == p.get('ksztalt')]
    if len(para) < 2: return []
    return sorted(para, key=lambda x: x['kod'].endswith('C'))

SEK = [('opis', 'Opis'), ('spec', 'Specyfikacja'), ('wyp', 'Wyposażenie'), ('media', 'Zdjęcia'), ('dost', 'Dostawa i gwarancja')]
def _sekcja_nagl(t):
    t = t.lower()
    if re.search(r'gwarancja najniższej|pakowanie|czekasz', t): return 'dost'
    if re.search(r'kod produ|wymiary|opis techniczny|parametry|materiał wykonania|rysunki techniczne|schemat terminala', t): return 'spec'
    if re.search(r'akcesoria|gratis|zestaw promocyjny|wyposażenie', t): return 'wyp'
    if re.search(r'galeria|prezentacja|jak połączyć|łatwa do złożenia', t): return 'media'
    return 'opis'
GW_ZOST = re.compile(r'monitorujemy ceny|niższej cenie|Szanowny Kliencie|potwierdzenia dostępności')
def sekcje(bloki):
    """bloki opisu klienta w tej samej kolejnosci, przypisane do sekcji wg naglowka (nic nie znika)"""
    S = {k: [] for k, _ in SEK}
    biez = 'opis'; gw = False; wst = 0
    for b in bloki:
        if b.startswith('<ul class="ikony"'): continue                 # pasek ikon idzie pod blok zakupu
        if b.startswith('<h3'):
            nt = re.sub(r'<[^>]+>', '', b)
            biez = _sekcja_nagl(nt); gw = 'najniższej' in nt.lower()
            S[biez].append(b); continue
        if gw and not GW_ZOST.search(b): S['opis'].append(b); continue    # "Dostępne kolory" itp. spod gwarancji -> opis
        if b.startswith('<table class="par"') and biez == 'opis' and not any(x.startswith('<h3') for x in S['opis']):
            S['spec'].insert(wst, b); wst += 1; continue                              # tabela parametrow ze wstepu oferty -> specyfikacja
        S[biez].append(b)
    for k in S:                                                           # naglowek pierwszego bloku sekcji bez gornej linii
        if S[k] and S[k][0].startswith('<h3'): S[k][0] = S[k][0].replace('<h3', '<h3 data-p', 1)
    return S

FILM_NAGL = re.compile(r'film|prezentacja|jak połączyć', re.I)
EAN_WANIEN = {x for p in P if p['typ'] == 'wanna' for x in [oferty.O[p['id']].get('ean')] + [b.strip().lstrip("'’") for a, b in oferty.O[p['id']].get('krotki', [])] if x}

RATY = [(5, 1.0), (10, 1.0), (20, 1.0), (30, 1.36), (40, 1.36), (50, 1.45)]   # wspolczynnik laczna kwota / cena, symulator Raty Przelewy24 na aquaholm.pl 28.11.2026
def zl2(x): return f'{x:,.2f}'.replace(',', ' ').replace('.', ',') + ' zł'
def raty_html(cena):
    od = round(cena * RATY[-1][1] / RATY[-1][0] + 1e-9, 2)
    opc = ''.join(f'<option value="{n}" data-w="{w}"{" selected" if n == 20 else ""}>{n} rat{" - 0%" if w == 1 else ""}</option>' for n, w in RATY)
    return (f'<button type="button" class="raty" data-raty aria-haspopup="dialog"><span class="rt"><small>Kup od</small> <b>{zl2(od)}</b> <small>/mies.</small></span><span class="rl">raty</span></button>'
            f'<dialog class="raty-d" id="raty-d" aria-labelledby="raty-h" data-cena="{cena}"><div class="rd-in"><button type="button" class="rd-x" data-zamknij aria-label="Zamknij">&times;</button>'
            f'<h2 id="raty-h">Kalkulator rat</h2><p class="rd-c">Cena: <b>{zl2(cena)}</b></p>'
            f'<label class="rd-l">Liczba rat<select id="raty-n">{opc}</select></label>'
            f'<p class="rd-w"><span>Rata miesięczna</span><b id="raty-r"></b></p><p class="rd-s"><span>Łączna kwota do zapłaty</span><b id="raty-s"></b></p><p class="rd-0" id="raty-0">Raty 0%, RRSO 0%</p>'
            f'<button type="button" class="dok rd-b" disabled aria-disabled="true">Złóż wniosek</button>'
            f'<p class="rd-u">Kalkulator orientacyjny, wniosek w Raty Przelewy24 (Santander Consumer Bank, Alior Bank, Inbank) po uruchomieniu sklepu. Ostateczne warunki przedstawi bank przed zawarciem umowy.</p></div></dialog>')

def siatka_wiecej(kom, tekst):
    """duze kafle po 2 w rzedzie, na start 2, reszta pod przyciskiem (jak na aquaholm.pl)"""
    if len(kom) <= 2:
        return f'<div class="siatka{" jeden" if len(kom) == 1 else ""}">' + ''.join(kom) + '</div>'
    kom = kom[:2] + [x.replace('<figure class="', '<figure class="ukr ', 1) for x in kom[2:]]
    return ('<div class="siatka zw">' + ''.join(kom) + '</div>'
            f'<button type="button" class="wiecej" data-wiecej="{tekst}" aria-expanded="false">{tekst} <span>(+{len(kom) - 2})</span></button>')

MARK_F, MARK_G = '<h3 data-m="filmy"></h3>', '<h3 data-m="galeria"></h3>'
def media_dol(S, FILMY, alt):
    """filmy i "Galeria zdjec" klienta: od 30.11 w opisie, w miejscu, gdzie stoja w ofercie klienta (znaczniki MARK_F / MARK_G)"""
    wy = {}
    if FILMY:
        pr = [f[1] for f in FILMY if (f[1] or '').startswith('Prezentacja') and ' - ' not in f[1]]
        tyt = re.sub(r'\s*\(język [^)]*\)$', '', pr[0]) if pr else next((f[1] for f in FILMY if FILM_NAGL.search(f[1] or '')), 'Filmy')
        kom = [(f'<figure class="mk mf fm2"><button class="fa" type="button" data-yt="{f[0]}" aria-label="Odtwórz film: {E(f[1])}">'
                f'<img src="../img/o/{f[2][0]}" width="{f[2][1]}" height="{f[2][2]}" style="position:absolute;inset:0;margin:auto;max-width:min(100%,{f[2][1]}px);max-height:min(100%,{f[2][2]}px);object-fit:contain" loading="lazy" decoding="async" alt="">'
                f'<span class="od" aria-hidden="true"></span></button><figcaption>{E(f[1])}</figcaption></figure>') for f in FILMY]
        wy['filmy'] = (f'<div class="media-s" id="filmy"><h3 id="h-filmy">{E(tyt)}</h3>'
                       + siatka_wiecej(kom, 'Zobacz więcej filmów') + '</div>')
    # "Galeria zdjec" z opisu klienta
    med = S['media']; i = next((j for j, b in enumerate(med) if b.startswith('<h3') and 'galeria' in b.lower()), None)
    if i is not None:
        k = next((j for j in range(i + 1, len(med)) if med[j].startswith('<h3')), len(med))
        figs = []; reszta = []
        for b in med[i + 1:k]:
            f = re.findall(r'<figure class="(?:ukr )?mk">.*?</figure>', b)
            if f: figs += [x.replace('<figure class="ukr ', '<figure class="') for x in f]
            else: reszta.append(b)
        if figs:
            S['media'] = med[:i] + reszta + [MARK_G] + med[k:]
            if S['media'] and S['media'][0].startswith('<h3') and 'data-p' not in S['media'][0]: S['media'][0] = S['media'][0].replace('<h3', '<h3 data-p', 1)
            wy['galeria'] = ('<div class="media-s" id="galeria"><h3 id="h-gal">Galeria zdjęć</h3>'
                             + siatka_wiecej(figs, 'Zobacz więcej zdjęć') + '</div>')
    return wy

def bez_blokow(bloki):
    """klient 28.11 21:41-21:42: usunac tylko odsylacz "Zobacz też" (naglowek, tekst z linkiem i jego zdjecie)
    oraz akapity "Gwarancja najniższej ceny"; wszystko, co stoi dalej (np. tabela GRUPA / MODEL), zostaje"""
    wy, tryb = [], None
    for b in bloki:
        if b.startswith('<h3'):
            t = re.sub(r'<[^>]+>', '', b).strip().lower()
            if t.startswith('zobacz też'): tryb = 'zobacz'; continue
            if t.startswith('gwarancja najniższej ceny'): tryb = 'gw'; continue
            tryb = None; wy.append(b); continue
        if tryb == 'zobacz':
            if b.startswith(('<p class="of-r"', '<div class="siatka')): tryb = None; continue          # zdjecie odsylacza zamyka blok
            if b.startswith('<p') and not b.startswith('<p class="promo"'): continue
            tryb = None                                                        # tabela / lista / ramka = dalsza tresc
        if tryb == 'gw':
            b = re.sub(r'<p>(?:(?!</p>).)*?(?:monitorujemy ceny|niższej cenie)(?:(?!</p>).)*?</p>', '', b)
            if not b.strip(): continue
        wy.append(b)
    return wy

def obok(lista):
    """blok opisu "tekst + zdjecie(a) pod spodem" -> na komputerze zdjecia obok tekstu (klient 28.11 21:37)"""
    wy, i = [], 0
    while i < len(lista):
        j = i + 1 if lista[i].startswith('<h3') else i
        k = j
        while k < len(lista) and not lista[k].startswith('<h3'): k += 1
        nag, cial = lista[i:j], lista[j:k]
        m = len(cial)
        while m > 0 and cial[m - 1].startswith('<div class="siatka') and 'wiecej' not in cial[m - 1]: m -= 1
        tekst, zdj = cial[:m], cial[m:]
        if nag and zdj and 'pas piersiowy' == re.sub(r'<[^>]+>', '', nag[0]).strip().lower():
            f1 = re.findall(r'<figure class="mk">.*?</figure>', '\n'.join(zdj), re.S)
            if f1: zdj = ['<div class="siatka jeden">' + f1[0] + '</div>']
        if not tekst and nag and zdj and 'data-m=' not in nag[0] and sum(z.count('<figure') for z in zdj) == 1:
            cial = ['<div class="obok ob-n"><div class="ob-t">' + nag[0] + '</div><div class="ob-f ob1">' + '\n'.join(zdj) + '</div></div>']; nag = []
        elif tekst and zdj and not any(x.startswith('<div class="siatka') for x in tekst) and sum(z.count('<figure') for z in zdj) <= 4:
            cial = ['<div class="obok"><div class="ob-t">' + '\n'.join(tekst) + '</div><div class="ob-f' + (' ob1' if sum(z.count('<figure') for z in zdj) == 1 else '') + '">' + '\n'.join(zdj) + '</div></div>']
        wy += nag + cial
        i = k if k > i else i + 1
    return wy

def filmy_podpis(bloki, filmy):
    """tekst spod naglowka "Filmy" (np. "Prezentacja serii ...") = podpis pierwszego filmu, bez pustego naglowka w opisie"""
    wy, txt, w = [], [], False
    for b in bloki:
        if b.startswith('<h3'):
            w = re.sub(r'<[^>]+>', '', b).strip().lower() == 'filmy'
            if w: continue
        if w and b.startswith('<p'):
            txt += [x for x in (re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', t))).strip() for t in re.findall(r'<p[^>]*>.*?</p>', b)) if x]
            continue
        wy.append(b)
    if filmy and txt and filmy[0][1].strip().lower() == 'filmy':
        return wy, [(filmy[0][0], ' - '.join(txt), filmy[0][2])] + list(filmy[1:])
    return bloki, filmy

def wyjmij_filmy(bloki):
    """filmy YouTube z opisu klienta -> osobna lista (galeria + sekcja "Zobacz na filmie");
    naglowek filmu staje sie jego podpisem, reszta opisu bez zmian"""
    filmy, wy, byly, nagl = [], [], set(), None
    for b in bloki:
        if b.startswith('<h3'):
            nagl = re.sub(r'<[^>]+>', '', b).strip(); wy.append(b); continue
        if 'data-yt="' not in b: wy.append(b); continue
        for f in re.findall(r'<figure class="(?:ukr )?mk mf">.*?</figure>', b):
            yid = re.search(r'data-yt="([^"]+)"', f).group(1)
            if yid in byly: continue
            byly.add(yid)
            tyt = H.unescape(re.search(r'aria-label="Odtwórz film: ([^"]*)"', f).group(1))
            filmy.append((yid, nagl if nagl and FILM_NAGL.search(nagl) and not any(x[1] == nagl for x in filmy) else tyt, oferty.obraz_yt(yid)))
        reszta = re.sub(r'<figure class="(?:ukr )?mk mf">.*?</figure>', '', b)
        n = reszta.count('<figure')
        if not n: continue
        reszta = reszta.replace('<figure class="ukr ', '<figure class="')
        reszta = re.sub(r'<button type="button" class="wiecej".*?</button>', '', reszta)
        reszta = reszta.replace('<div class="siatka zw">', '<div class="siatka">')
        if n == 1: reszta = reszta.replace('<div class="siatka">', '<div class="siatka jeden">')
        wy.append(reszta)
    # naglowki filmow, pod ktorymi nic nie zostalo (tekst jest podpisem filmu)
    out = []
    for i, b in enumerate(wy):
        if b.startswith('<h3') and FILM_NAGL.search(re.sub(r'<[^>]+>', '', b)) and (i + 1 == len(wy) or wy[i + 1].startswith('<h3')): continue
        out.append(b)
    return out, filmy

WAGI = {'APV8000': ('114', '130'), 'APV6000': ('106', '122'), 'APV5000': ('102', '118'), 'APV900': ('98', '114'), 'APV600': ('94', '110')}
def waga_biezni(p, o):
    """waga bez opakowania / z opakowaniem wg klienta (WA 28.11 18:57 i 19:12)"""
    bez, z = WAGI.get(p.get('model'), ('114', '130'))
    return [('Waga bez opakowania', bez + ' kg'), ('Waga z opakowaniem', z + ' kg')]

# --- 01.12 wanny: literowki i zapis jednostek w opisach wanien (tresc klienta bez zmian merytorycznych)
WANNY_POPR = [(r'i zarysowaniem', 'i zarysowania'), (r'Brak zbędnych elementów nadadzą', 'Brak zbędnych elementów nada'),
              (r'(\d),(\d)\s?mm2\b', r'\1,\2 mm²'), (r'(\d)\.(\d)\s?HP\b', r'\1,\2 HP'), (r'(\d)HP\b', r'\1 HP'),
              (r'(\d+(?:[.,]\d+)?) mm-(\d+(?:[.,]\d+)?) mm', r'\1-\2 mm'), (r'(\d)\.(\d)(?=-?\d* ?mm)', r'\1,\2'),
              (r'sterowana z panela\)', 'sterowana z panelu)'), (r'\bbluetooth\b', 'Bluetooth'), (r'\bled\b', 'LED'),
              (r'<p>\((Prezentacja chromoterapii(?:(?!</p>|\)).)*)</p>', r'<p>\1</p>'),
              (r'do 3 cm a odległość pomiędzy koroną wanny, a ścianą', 'do 3 cm, a odległość pomiędzy koroną wanny a ścianą')]
def wanny_popraw(h):
    for a, b in WANNY_POPR: h = re.sub(a, b, h)
    return h

# --- 02.12 wanny: uwagi klienta z WA 01.12 16:38-16:58 (ulozenie jak w ofercie biezni, tresc klienta bez zmian)
def kolory_html(p, tytul='Dostępne kolory'):
    """klient 01.12 16:38: 'Kolor wanny' -> dostepne kolory: biala / czarna z cena, przejscie do oferty koloru"""
    WR = warianty(p)
    if not WR: return ''
    return (f'<div class="war"><span class="war-t">{tytul}</span><div class="war-l">' + ''.join(
        (f'<a href="../{x["slug"]}/"' + (' aria-current="page"' if x['id'] == p['id'] else '') + f'><img src="../img/p/{x["zdjecia"][0]["m"][0]}" width="{x["zdjecia"][0]["m"][1]}" height="{x["zdjecia"][0]["m"][2]}" loading="lazy" decoding="async" alt="">'
         f'<span><b>{"czarna" if x["kod"].endswith("C") else "biała"}</b> {E(x["kod"])}<small>{zl(x["cena"])}{" · brak w magazynie" if x["dost"] == "brak" else ""}</small></span></a>') for x in WR) + '</div></div>')

KADR_PLIK = 'img/o/kadr.json'
KADR = json.load(open(KADR_PLIK, encoding='utf-8')) if os.path.exists(KADR_PLIK) else {}
def kadr_o(n):
    """klient 01.12 16:58: zdjecia bez bialych marginesow. Przyciecie bialych pasow (bez powiekszania), wynik w img/o/<nazwa>-k.webp"""
    if n in KADR: return KADR[n]
    from PIL import Image, ImageChops
    wy = [n, 0, 0]
    try:
        im = Image.open('img/o/' + n).convert('RGB'); w, h = im.size; wy = [n, w, h]
        bb = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).convert('L').point(lambda v: 255 if v > 22 else 0).getbbox()
        if bb:
            m = round(max(bb[2] - bb[0], bb[3] - bb[1]) * .02)
            bb = (max(0, bb[0] - m), max(0, bb[1] - m), min(w, bb[2] + m), min(h, bb[3] + m))
            if (bb[2] - bb[0]) * (bb[3] - bb[1]) < w * h * .97 and (bb[2] - bb[0]) > 80 and (bb[3] - bb[1]) > 80:
                k = n.replace('.webp', '-k.webp'); c = im.crop(bb); c.save('img/o/' + k, 'WEBP', quality=86, method=6)
                wy = [k, c.width, c.height]
    except Exception:
        pass
    KADR[n] = wy
    return wy

def kadruj_html(h):
    """podmiana zdjec z img/o na wersje bez bialych marginesow, z poprawnymi wymiarami"""
    def img(m):
        t = m.group(0); n = re.search(r'src="\.\./img/o/([0-9a-f]{12}\.webp)"', t)
        if not n: return t
        k, w, hh = kadr_o(n.group(1))
        if k == n.group(1) or not w: return t
        t = t.replace(n.group(1), k)
        t = re.sub(r'width="\d+"', f'width="{w}"', t, 1); t = re.sub(r'height="\d+"', f'height="{hh}"', t, 1)
        return re.sub(r'max-width:min\(100%,\d+px\);max-height:min\(100%,\d+px\)', f'max-width:min(100%,{w}px);max-height:min(100%,{hh}px)', t)
    h = re.sub(r'<img [^>]*>', img, h)
    return re.sub(r'data-lb="\.\./img/o/([0-9a-f]{12}\.webp)"', lambda m: f'data-lb="../img/o/{kadr_o(m.group(1))[0]}"', h)

def wanny_uklad(ciag, p):
    """kolejnosc oferty wanny wg klienta (WA 01.12):
    gora: 'Szanowny Kliencie!' + 'Oferta dotyczy wanny w kolorze ...' z kafelkami dostepnych kolorow + jedna tabela (kod, producent, seria, pojemnosc, wymiary);
    opis produktu (16:48 'tu prosze przeniesc opis produktu'), Cechy wyrozniajace bez 'Nowosc' ze zdjeciem pilota obok, Opis funkcji w tabeli i reszta tekstu klienta;
    na dole: Rysunki techniczne, filmy (opis sluchawki LED pod jej filmem), Galeria zdjec, pozostale rysunki, a na samym dole Pakowanie."""
    seg = []
    for b in ciag:
        if b.startswith('<h3') or b.startswith('<div class="media-s'): seg.append([b])
        elif seg: seg[-1].append(b)
        else: seg.append([b])
    def nz(s):
        b = s[0]
        if b.startswith('<div class="media-s'): return 'media:filmy' if 'id="filmy"' in b else 'media:galeria'
        return _txt(b).lower() if b.startswith('<h3') else ''
    # 'Szanowny Kliencie! Przed dokonaniem zakupu...' (zostaje, 16:40) - wyjety z kazdego miejsca
    uwaga = []
    for s in seg:
        for j in range(len(s) - 1, -1, -1):
            if 'Szanowny Kliencie' in s[j] or ('potwierdzenia dostępności' in s[j] and not s[j].startswith('<h3')):
                uwaga.insert(0, s.pop(j))
    seg = [s for s in seg if s]
    tu = ' '.join(_txt(x) for x in uwaga)
    m = re.search(r'Szanowny Kliencie!?\s*(.*)', tu)
    uw = (f'<div class="uwk"><p><b>Szanowny Kliencie!</b> {E(m.group(1).strip())}</p></div>') if m else ''
    G = {nz(s): s for s in seg}
    def wez(pref):
        for s in list(seg):
            if nz(s).startswith(pref): seg.remove(s); return s
        return None
    wez('czekasz')                                   # 16:40: usunac "Czekasz - zyskujesz! ... *wanny dostepne od reki nie sa objete promocja"
    gora = []                                        # 03.12 klient (WA): ramka "Szanowny Kliencie!" usunieta
    of = wez('oferta dotyczy')
    if of:                                           # 03.12: "Dostepne kolory" nad (wiekszymi) kafelkami, "Oferta dotyczy wanny w kolorze ..." pod nimi, przed Wymiarami
        kol = kolory_html(p)
        if kol:
            gora += ['<h3 data-g id="s-kolory">Dostępne kolory</h3>', kol.replace('<div class="war">', '<div class="war war-d">', 1),
                     of[0].replace('<h3', '<h3 data-g class="of-k"', 1)]
        else:
            gora += [of[0].replace('<h3', '<h3 data-g', 1), '\n'.join(of[1:])]
    kod = wez('kod produ'); wym = wez('wymiary')
    if kod or wym:                                   # 16:42: kod produktu + wymiary w 1 bialo-szarej tabeli
        wiersze = []
        if kod:
            k = re.sub(r'^kod produ\w+\s*', '', _txt(kod[0]), flags=re.I)
            if k: wiersze.append(('Kod produktu', E(k)))
            for li in re.findall(r'<li>(.*?)</li>', '\n'.join(kod[1:]), re.S):
                t = _txt(li); a, _, b = t.partition(':')
                if not b: a, _, b = t.partition(' ')
                a, b = a.strip(), b.strip()
                if a.lower() == 'pojemność' and re.fullmatch(r'\d+', b): b += ' l'
                wiersze.append((E(a[:1].upper() + a[1:]), E(b)))
        if wym:
            wiersze += re.findall(r'<tr><th scope="row">(.*?)</th><td>(.*?)</td></tr>', '\n'.join(wym[1:]))
        gora += ['<h3 data-g id="s-wymiary">Wymiary</h3>', '<table class="par"><tbody>' + ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in wiersze) + '</tbody></table>']
    opis = wez('opis produktu')
    filmy = wez('media:filmy'); gal = wez('media:galeria'); rys = wez('rysunki techniczne')
    slu = wez('film słuchawki'); now = wez('nowość'); sch = wez('schemat terminala'); pak = wez('pakowanie')
    if filmy and slu:                                # 16:46: opis sluchawki LED pod filmem ze sluchawka
        op = '\n'.join(slu[1:])
        fb = filmy[0]
        i = fb.find('Odtwórz film: Film słuchawki')
        if i > 0:
            j = fb.find('</figcaption>', i)
            fb = fb[:j + 13] + f'<div class="fopis">{op}</div>' + fb[j + 13:]
            filmy = [fb] + filmy[1:]
        else:
            filmy = filmy + slu
    elif slu: seg.append(slu)
    reszta = []
    for s in seg:
        n = nz(s)
        if n.startswith('cechy wyróżniające'):       # 16:45: bez "NOWOSC", zdjecie pilota obok listy
            s = [re.sub(r'\s*<span class="nw">Nowość</span>', '', b) for b in s]
            fig = [b for b in s[1:] if b.startswith('<div class="siatka')]
            txt = [b for b in s[1:] if not b.startswith('<div class="siatka')]
            if fig and txt:
                s = [s[0], '<div class="obc"><div class="obc-t">' + '\n'.join(txt) + '</div><div class="obc-f">' + '\n'.join(fig).replace('siatka jeden', 'siatka') + '</div></div>']
        elif n.startswith('opis funkcji'):            # 16:51: "Opis funkcji" w bialo-szarej tabeli
            def tab(b):
                return re.sub(r'<ul class="ol[^"]*">(.*?)</ul>', lambda m: '<table class="par par1"><tbody>' + ''.join(
                    f'<tr><td>{li[:1].upper() + li[1:] if not li.startswith("<") else li}</td></tr>' for li in re.findall(r'<li>(.*?)</li>', m.group(1), re.S)) + '</tbody></table>', b, flags=re.S)
            s = [s[0]] + [tab(b) for b in s[1:]]
        s = [re.sub(r'\s*<span class="nw">Nowość</span>', '', b) for b in s]   # 16:45: "Nowosc" usuniete wszedzie
        reszta.append(s)
    if now:                                          # pozostale rysunki (dawniej "Nowosc!") na dol oferty, bez napisu "Nowosc"
        now = ['<h3>Funkcje w ilustracjach</h3>'] + now[1:]
    wy = gora + (opis or [])
    for s in reszta: wy += s
    if rys: rys = [rys[0]] + [b.replace('<div class="siatka jeden">', '<div class="siatka rys">') for b in rys[1:]]   # rysunki techniczne wieksze
    for s in (rys, filmy, gal, now, sch, pak):
        if s: wy += s
    return [rowna_siatka(temp_html(kadruj_html(b))) for b in wy if b]

def rowna_siatka(h):
    """03.12 klient (WA 18:07-18:10): zdjecia i ilustracje rowno, bez bialych pol - wiersze o rownej wysokosci
    (szerokosc kafelka proporcjonalna do proporcji zdjecia), wysrodkowane, nigdy ponad natywny rozmiar"""
    def siat(m):
        blok = m.group(0)
        if 'fm2' in blok or 'class="siatka rys' in blok or 'class="siatka jeden' in blok: return blok
        def fig(f):
            t = f.group(0)
            wh = re.search(r'<img [^>]*width="(\d+)" height="(\d+)"', t)
            if not wh: return t
            w, hh = int(wh.group(1)), int(wh.group(2)); ar = round(w / hh, 4)
            return t.replace('<figure class="', f'<figure style="flex:{ar} 1 calc({ar} * var(--jw,250px));max-width:{w}px;aspect-ratio:{w}/{hh}" class="jwf ', 1)
        return re.sub(r'<figure class="[^"]*mk[^"]*">.*?</figure>', fig, blok.replace('<div class="siatka', '<div class="siatka jw', 1), flags=re.S)
    return re.sub(r'<div class="siatka[^"]*">.*?</div>(?=\s*(?:<button type="button" class="wiecej"|<div|<h3|<p|$))', siat, h, flags=re.S)

def temp_html(h):
    """03.12 klient (WA 18:08): legenda kolorow sluchawki LED (zielony < 31°C ...) obok siebie - 4 kafelki z kolorowa kropka"""
    def ul(m):
        li = re.findall(r'<li>(.*?)</li>', m.group(1), re.S)
        if len(li) < 2 or not all('°C' in x for x in li): return m.group(0)
        def kl(t):
            t = t.lower()
            if 'puls' in t: return 'tk-p'
            if 'zielon' in t: return 'tk-z'
            if 'niebiesk' in t: return 'tk-n'
            if 'czerwon' in t: return 'tk-c'
            return ''
        return '<ul class="temp">' + ''.join(f'<li><span class="tk {kl(x)}" aria-hidden="true"></span>{opis_t(x)}</li>' for x in li) + '</ul>'
    def opis_t(x):
        m = re.match(r'\s*(.*?)\s*((?:&lt;|&gt;|<|>)?\s*\d.*)$', x)
        return f'<span><b>{m.group(1)}</b><small>{m.group(2)}</small></span>' if m and m.group(1) else f'<span>{x}</span>'
    return re.sub(r'<ul class="ol">((?:(?!</ul>).)*?°C(?:(?!</ul>).)*)</ul>', ul, h, flags=re.S)

# 03.12 klient (WA): w naglowku "Opis produktu" logo Aquaholm zamiast napisu (logo z aquaholm.pl, 550x241, wyswietlane 2x mniejsze)
OP_LOGO = '<img class="op-logo" src="../img/logo-aquaholm.webp" width="550" height="241" loading="lazy" decoding="async" alt="Aquaholm">'
# 03.12 klient (WA 20:50): w rogu ofert biezni logo APVsport tak jak w wannach (wektor img/logo-apvsport.svg, kolor jak na apvsport.pl)
OP_LOGO_APV = '<img class="op-logo op-logo-apv" src="../img/logo-apvsport.svg" width="280" height="72" loading="lazy" decoding="async" alt="APVsport">'

def strona_produktu(p):
    o = dict(oferty.O[p['id']])
    if o['sku'] == 'A9002180x90': o['sku'] = 'A9002185x90'                     # klient 28.11: zostaje 185 x 90
    if p['typ'] != 'wanna':                                                  # EAN-y zdublowane z wannami usuniete do czasu podania wlasciwych
        o['krotki'] = [x for x in o.get('krotki', []) if x[1].strip().lstrip("'’") not in EAN_WANIEN]
        if o.get('ean') in EAN_WANIEN: o['ean'] = None
    if p['typ'] == 'bieznia': o['info'] = [x for a, b in o['info'] for x in (waga_biezni(p, o) if a == 'Waga' else [(a, b)])]
    k = kier(p)
    kat = ('wanny-z-hydromasazem', 'Wanny z hydromasażem') if p['typ'] == 'wanna' else ('bieznie-elektryczne', 'Bieżnie elektryczne')
    marka = 'Aquaholm' if p['typ'] == 'wanna' else 'APVsport'
    alt = p['nazwa']
    # galeria: na poczatku glowny film produktu (plakat, YouTube po kliknieciu), potem wszystkie zdjecia z oferty klienta w jego kolejnosci
    bl0 = oferty.opis_bloki(o, SL, alt)
    if p['typ'] == 'wanna': bl0 = [wanny_popraw(b) for b in bl0]
    i_f = next((j for j, b in enumerate(bl0) if 'data-yt="' in b), None)
    if i_f is not None:
        i_f0 = i_f
        while i_f > 0 and not bl0[i_f].startswith('<h3'): i_f -= 1
        # 01.12 wanny: naglowek "Gwarancja najniższej ceny" jest usuwany (klient 28.11) - filmy zostaja za tekstem spod niego, jak na aquaholm.pl
        if p['typ'] == 'wanna' and re.match(r'<h3[^>]*>\s*(gwarancja najniższej ceny|zobacz też)', bl0[i_f], re.I): i_f = i_f0
        bl0 = bl0[:i_f] + [MARK_F] + bl0[i_f:]
    bloki, FILMY = wyjmij_filmy(bl0)
    bloki, FILMY = filmy_podpis(bloki, FILMY)
    bloki = bez_blokow(bloki)
    G = [oferty.obraz(u) for u, w, h in o['galeria']]
    T = [oferty.obraz(u, True) for u, w, h in o['galeria']]
    M = [oferty.obraz(u, 'm') for u, w, h in o['galeria']]
    if p['typ'] == 'wanna': T = [m if t[2] < 96 else t for t, m in zip(T, M)]   # 01.12: szerokie zdjecie - miniatura bez powiekszania w kwadracie
    if p['typ'] == 'wanna':                                                   # 02.12 (WA 01.12 16:58): zdjecia galerii bez bialych marginesow
        G = [tuple(kadr_o(g[0])) for g in G]; M = [tuple(kadr_o(m[0])) for m in M]; T = [tuple(kadr_o(t[0])) for t in T]
    g0 = G[0]
    def ss(g, m): return f'../img/o/{m[0]} {m[1]}w, ../img/o/{g[0]} {g[1]}w' if m[1] < g[1] else ''
    SZ = '(max-width:900px) calc(100vw - 34px), 50vw'
    # galeria u gory: zdjecia klienta, a po ostatnim zdjeciu filmy produktu (klient 28.11 21:50), licznik obejmuje filmy
    N = len(G) + len(FILMY)
    gf = '<div class="gfilm" id="gfilm" hidden></div>' if FILMY else ''
    gal = (f'<div class="gl2" id="gal" data-grupa><div class="duze-w"><button class="duze" type="button" aria-label="Powiększ zdjęcie">'
           f'<img id="duze" src="../img/o/{g0[0]}"{f' srcset="{ss(g0, M[0])}" sizes="{SZ}"' if ss(g0, M[0]) else ''} width="{g0[1]}" height="{g0[2]}" style="max-width:min(100%,{g0[1]}px)" fetchpriority="high" alt="{E(alt)}, zdjęcie 1"></button>{gf}')
    if N > 1:
        mf = ''.join(f'<button type="button" class="mf" data-film="{f[0]}" data-poster="../img/o/{f[2][0]}" data-tyt="{E(f[1])}" aria-label="Film: {E(f[1])}"><img src="../img/o/{f[2][0]}" width="{f[2][1]}" height="{f[2][2]}" loading="lazy" decoding="async" alt=""><span class="od" aria-hidden="true"></span></button>' for f in FILMY)
        gal += (f'<button class="gp" type="button" aria-label="Poprzednie">&#8249;</button><button class="gn" type="button" aria-label="Następne">&#8250;</button>'
                f'<span class="licz"><span id="nrz">1</span> / {N}</span></div><div class="mini2">' + ''.join(
                f'<button type="button" data-duze="../img/o/{g[0]}" data-ss="{ss(g, m)}" data-w="{g[1]}" data-h="{g[2]}"' + (' aria-current="true"' if i == 0 else '') + f' aria-label="Zdjęcie {i + 1} z {len(G)}">'
                f'<img src="../img/o/{t[0]}" width="{t[1]}" height="{t[2]}" loading="lazy" decoding="async" alt=""></button>' for i, (g, t, m) in enumerate(zip(G, T, M))) + mf + '</div>')
    else:
        gal += '</div>'
    gal += ''.join(f'<span class="lbz" hidden data-lb="../img/o/{g[0]}"><img alt="{E(alt)}, zdjęcie {i + 1}"></span>' for i, g in enumerate(G))
    gal += ''.join(f'<span class="lbz" hidden data-lb="../img/o/{f[2][0]}" data-lbyt="{f[0]}" data-tyt="{E(f[1])}"><img alt="Film: {E(f[1])}"></span>' for f in FILMY) + '</div>'
    # sekcja "Zobacz na filmie" zaraz pod blokiem zakupu: duzy pierwszy film, kolejne obok (telefon: pasek do przesuwania)
    def fig(f, duzy=False):
        return (f'<figure class="fm"><button class="fa" type="button" data-yt="{f[0]}" aria-label="Odtwórz film: {E(f[1])}">'
                f'<img src="../img/o/{f[2][0]}" width="{f[2][1]}" height="{f[2][2]}" loading="lazy" decoding="async" alt=""><span class="od" aria-hidden="true"></span></button>'
                f'<figcaption>{E(f[1])}</figcaption></figure>')
    sek_film = (f'<section class="filmy" id="filmy" aria-labelledby="h-filmy"><div class="wrap"><h2 id="h-filmy">Zobacz na filmie</h2>'
                f'<div class="ft ft{min(len(FILMY), 3)}"><div class="f1">{fig(FILMY[0], True)}</div>'
                + (f'<div class="fr">{"".join(fig(f) for f in FILMY[1:])}</div>' if len(FILMY) > 1 else '') + '</div></div></section>') if FILMY else ''
    link_film = (f'<a class="lf" href="#filmy"><span class="od" aria-hidden="true"></span>Obejrzyj film{f" ({len(FILMY)})" if len(FILMY) > 1 else ""}</a>') if FILMY else ''
    st = f'<s>{zl(p["stara"])}</s>' if p['stara'] else ''
    dost = {'zam': f'<p class="dost zam"><span class="b" aria-hidden="true"></span>{p["czas"]}</p>',
            'brak': '<p class="dost brak"><span class="b" aria-hidden="true"></span>Brak w magazynie</p>', 'jest': ''}[p['dost']]
    z0 = p['zdjecia'][0]
    kupuj = o['koszyk'] and p['dost'] != 'brak'
    if kupuj:
        kup = (f'<div class="kup kupt"><div class="ilosc"><button type="button" data-il="-1" aria-label="Mniej">-</button><input id="il" type="number" min="1" step="1" inputmode="numeric" value="1" aria-label="Ilość"><button type="button" data-il="1" aria-label="Więcej">+</button></div>'
               f'<button type="button" class="dok" data-kosz data-id="{p["id"]}" data-nazwa="{E(p["nazwa"])}" data-cena="{p["cena"]}" data-url="./" data-img="../img/p/{z0["m"][0]}">Dodaj do koszyka</button><a class="dok ztel" href="tel:+48660489335"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M6.6 3.5h3l1.5 4.2-2 1.4a12 12 0 0 0 5.8 5.8l1.4-2 4.2 1.5v3a2 2 0 0 1-2.2 2A17 17 0 0 1 4.6 5.7a2 2 0 0 1 2-2.2z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg><span><span>Zamów przez telefon</span> <span>+48 66 048 93 35</span></span></a></div>')
    else:
        kup = f'<div class="kup kupw"><a class="dok pyt" href="{WA}" target="_blank" rel="noopener">Zapytaj o termin na WhatsAppie</a><a class="dok ztel" href="tel:+48660489335"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M6.6 3.5h3l1.5 4.2-2 1.4a12 12 0 0 0 5.8 5.8l1.4-2 4.2 1.5v3a2 2 0 0 1-2.2 2A17 17 0 0 1 4.6 5.7a2 2 0 0 1 2-2.2z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg><span><span>Zamów przez telefon</span> <span>+48 66 048 93 35</span></span></a></div>'
    # podobne produkty: automatycznie z tej samej kategorii (wanny -> wanny, bieznie i akcesoria -> bieznie), tylko dostepne, kolejnosc jak w sklepie klienta
    typ_pod = 'wanna' if p['typ'] == 'wanna' else 'bieznia'
    kol_pod = KOL_WANNY_SKLEP if typ_pod == 'wanna' else oferty.KOL_BIEZNIE   # wanny w kolejnosci listy (01.12), bieznie bez zmian
    typy_pod = ('wanna',) if typ_pod == 'wanna' else ('bieznia',)
    pod = [PID[i] for i in kol_pod if i != p['id'] and PID[i]['typ'] in typy_pod and PID[i]['dost'] != 'brak' and PID[i].get('model') not in MALE]   # klient 28.11 22:03
    nav = ('<div class="nav" data-nav="ptor"><button type="button" data-k="-1" aria-label="Poprzednie produkty"></button>'
           '<button type="button" data-k="1" aria-label="Następne produkty"></button></div>') if len(pod) > 2 else ''
    sek_pod = (f'<section class="pods" aria-labelledby="h-pod"><div class="wrap"><div class="sg"><h2 id="h-pod">Podobne produkty</h2>{nav}</div>'
               f'<div class="ptor" id="ptor" data-tor>{"".join(mini_karta(x) for x in pod)}</div></div></section>') if pod else ''
    # opis klienta bez skrotow, tylko rozlozony na sekcje (Opis / Specyfikacja / Wyposazenie / Zdjecia i filmy / Dostawa i gwarancja)
    ikony = any(b.startswith('<ul class="ikony"') for b in bloki)
    # opis w kolejnosci z oferty klienta (klient 28.11 22:17: sekcje schowane w zakladkach wygladaly na usuniete)
    S = {'media': [b for b in bloki if not b.startswith('<ul class="ikony"')]}
    MED = media_dol(S, FILMY, alt)                   # filmy i Galeria zdjec w opisie, w miejscu z oferty klienta (30.11)
    sek_dol = ''
    ciag = S['media']
    if p['typ'] != 'wanna': ciag = obok(ciag)
    ciag = [MED.get('filmy', '') if b == MARK_F else MED.get('galeria', '') if b == MARK_G else b for b in ciag]
    ciag = [b for b in ciag if b]
    if p['typ'] == 'wanna': ciag = wanny_uklad(ciag, p)   # 02.12: uwagi klienta WA 01.12 (kolejnosc, tabele, filmy nad galeria, pakowanie na dole)
    ciag = karty_opisu(ciag, p)
    # klient 30.11 12:08: "Dotykowy ekran ..." pod tabela dopisany do tabeli (paski szary / bialy dalej na przemian)
    ciag = [re.sub(r'</tbody></table><p>(Dotykowy ekran [^<:]{3,60})</p>', r'<tr><th scope="row">Ekran</th><td>\1</td></tr></tbody></table>', b) for b in ciag]
    if ciag and ciag[0].startswith('<h3') and 'data-p' not in ciag[0]: ciag[0] = ciag[0].replace('<h3', '<h3 data-p', 1)
    gwar = False                                # klient 28.11 21:42: bez gwarancji najnizszej ceny
    # dane produktu: Informacje dodatkowe klienta + krotki opis (EAN / nr katalogowy / producent) + SKU i kategoria
    kr = [(a, b.lstrip("’'")) for a, b in o.get('krotki', []) if b.strip()]
    info = [(a, E(b)) for a, b in o['info'] if not (p['typ'] == 'akcesorium' and a == 'Waga')]   # "Waga: 100 kg" przy macie / pasie / zestawie to blad szablonu
    info += [(a or 'Kod', E(b)) for a, b in kr]
    if o['sku'] and not any(E(o['sku']) == b for a, b in info): info.append(('SKU', E(o['sku'])))
    info.append(('Kategoria', f'<a href="../{kat[0]}/">{kat[1]}</a>'))
    # klient 28.11 22:40: sekcja Informacje dodatkowe usunieta
    zakl = ''
    # klient 30.11 (WA, zrzut): "Opis produktu" z marka po prawej, opis zwiniety z wygaszeniem i przycisk "Zobacz pełny opis" / "Zwiń opis"
    CHV = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'
    # 30.11 (koordynacja): zwiniety tylko TEKST opisu; tabela na gorze zawsze widoczna, a sekcje pod tekstem
    # (ramki promocji, Pas piersiowy, Filmy, Galeria, Prezentowana bieżnia, Pakowanie / w wannach od filmow) zawsze widoczne
    def kotwica(b):
        if b.startswith(('<div class="obok', '<div class="media-s', '<div class="kk')): return True
        if b.startswith('<h3') and ('class="red"' in b or re.search(r'rysunki|schemat|galeria|pakowanie|prezentowana', re.sub(r'<[^>]+>', '', b), re.I)): return True
        return False
    a0 = next((k for k, b in enumerate(ciag) if b.startswith('<h3') and not kotwica(b) and 'data-g' not in b), len(ciag))   # data-g: gora oferty wanny zawsze widoczna
    a1 = next((k for k in range(a0, len(ciag)) if kotwica(ciag[k])), len(ciag))
    gora, tekst, dol = ciag[:a0], ciag[a0:a1], ciag[a1:]
    zw = (f'<div class="opz-t{" po-g" if gora else ""}" id="opis-t">\n' + '\n'.join(tekst) + f'\n</div><div class="op-b"><button type="button" class="rozw" id="rozw" aria-controls="opis-t" aria-expanded="true" hidden><span>Zwiń opis</span>{CHV}</button></div>') if tekst else ''
    szcz = (f'<div class="op-g"><h2 class="op-h">Opis produktu</h2>{OP_LOGO if p['typ'] == 'wanna' else OP_LOGO_APV if p['typ'] == 'bieznia' else f'<span class="op-m">{marka}</span>'}</div><div class="opz" id="s-opis"><div class="opis{' opw' if p['typ'] == 'wanna' else ''}" data-grupa>\n'
            + '\n'.join(gora) + zw + '\n'.join(dol) + '\n</div></div>')
    # klient 30.11 13:59: szybkie przejscia do sekcji oferty (automatycznie z naglowkow tej oferty)
    def etyk(t, red):
        tl = t.lower()
        if re.search(r'oferujemy .*wyposażenie', tl): return 'Dodatkowe wyposażenie gratis'
        if 'pas piersiowy' in tl: return 'Pas piersiowy w promocyjnej cenie'
        if red: return None
        if re.match(r'(prezentacja|film prezentowanego)', tl): return 'Filmy'
        if 'galeria' in tl: return 'Galeria zdjęć'
        if re.search(r'łatwa do złożenia', tl): return 'Składanie'
        if re.match(r'(kod produktu|kod producenta|oferta dotyczy|czekasz|nowość|wersja komercyjna)', tl): return None
        t = re.split(r' [–-] ', t)[0].strip(' ?:')
        if p['typ'] == 'wanna':                  # 01.12: wanny maja wiecej sekcji - krotsze etykiety, wszystkie w 2 rzedach (klient 30.11 14:32)
            if re.match(r'film słuchawki', tl): return 'Słuchawka LED'
            t = {'Chromoterapia (koloroterapia)': 'Chromoterapia', 'Schemat terminala sterującego': 'Schemat terminala', 'Pakowanie produktu': 'Pakowanie'}.get(t, t)
        return t if len(t) <= 34 else None
    SPIS, uzyte = [('opis', 'Opis produktu')], {'opis'}
    def h3id(m):
        atr, txt = m.group(1) or '', m.group(2)
        t = re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', txt))).strip()
        if not t: return m.group(0)
        e = etyk(t, 'class="red"' in atr)
        idm = re.search(r'id="([^"]+)"', atr)
        hid = idm.group(1) if idm else None
        if e and e not in [x[1] for x in SPIS]:
            if not hid:
                base = 's-' + re.sub(r'[^a-z0-9]+', '-', t.lower().translate(str.maketrans('ąćęłńóśźż', 'acelnoszz')))[:40].strip('-')
                hid = base; k = 2
                while hid in uzyte: hid = f'{base}-{k}'; k += 1
                atr = atr + f' id="{hid}"'
            uzyte.add(hid); SPIS.append((hid, e))
        return f'<h3{atr}>{txt}</h3>'
    szcz = szcz.replace('Oferujemy Państwu dodatkowe wyposażenie bieżni obejmujące', 'Oferujemy Państwu dodatkowe wyposażenie bieżni gratis obejmujące')   # klient 30.11 14:18
    szcz = re.sub(r'<h3((?: [^>]*)?)>(.*?)</h3>', h3id, szcz, flags=re.S)
    # 30.11: opinie kupujacych z Ceneo (bieznie: apvsport.pl, wanny: aquaholm.pl, ta sama firma)
    zest_op = 'wanna' if p['typ'] == 'wanna' else ('futura' if 'futura-prestige' in p['slug'] else 'bieznia')
    sek_op = opinie.sekcja(zest_op, produkt=p['nazwa'])   # 02.12: formularz opinii o produkcie
    SPIS.append(('opinie', 'Opinie klientów'))
    nav_s = ('<nav class="zakl2" aria-label="Szybkie przejścia do sekcji oferty"><div class="wrap">'
             + ''.join(f'<a href="#{a}">{E(b)}</a>' for a, b in SPIS) + '</div></nav>') if len(SPIS) > 2 else ''
    FK = fakty(p, o)
    if p['typ'] == 'wanna': FK = [(a, wanny_popraw(b)) for a, b in FK]
    if p['typ'] == 'bieznia': FK = FK + dodatki_biezni(p)   # 02.12: nachylenie, Bluetooth, aplikacje na kafelkach (klient WA 22:20-22:21)
    kafle = ('<ul class="fk" aria-label="Najważniejsze parametry">' + ''.join(f'<li><span>{E(a)}</span><b>{E(b)}</b></li>' for a, b in FK) + '</ul>') if FK else ''
    plusy = [(IK_ODZ.get(x, ''), ODZ_TXT.get(x, x)) for x in o['odznaki']]
    if gwar: plusy.append(('<path d="M12 3.5 5 6v5.5c0 4.2 2.9 7.6 7 9 4.1-1.4 7-4.8 7-9V6z"/><path d="m8.8 12 2.2 2.2 4.2-4.4"/>', 'Gwarancja najniższej ceny'))
    odz = ('<ul class="odz">' + ''.join(f'<li><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{sv}</svg>{E(t)}</li>' for sv, t in plusy) + '</ul>') if plusy else ''
    atuty = atuty_html(o['odznaki'])
    WR = warianty(p)
    war = ('<div class="war"><span class="war-t">Dostępne kolory</span><div class="war-l">' + ''.join(
        (f'<a href="../{x["slug"]}/"' + (' aria-current="page"' if x['id'] == p['id'] else '') + f'><img src="../img/p/{x["zdjecia"][0]["m"][0]}" width="{x["zdjecia"][0]["m"][1]}" height="{x["zdjecia"][0]["m"][2]}" loading="lazy" decoding="async" alt="">'
         f'<span><b>{"czarna" if x["kod"].endswith("C") else "biała"}</b> {E(x["kod"])}<small>{zl(x["cena"])}{" · brak w magazynie" if x["dost"] == "brak" else ""}</small></span></a>') for x in WR) + '</div></div>') if WR else ''
    WS = warianty_serii(p)
    if WS:
        war = (f'<div class="war wser"><span class="war-t">Ten model dostępny jest w {len(WS)} wariantach</span><div class="war-l ws-l">' + ''.join(
            (f'<a href="../{x["slug"]}/"' + (' aria-current="page"' if x['id'] == p['id'] else '') + f'><img src="../img/p/{bez_marginesow(x["zdjecia"][PODOBNE_ZDJ.get(x["id"], 0)]["d"][0], x["zdjecia"][PODOBNE_ZDJ.get(x["id"], 0)]["m"][0])[0]}" width="120" height="90" loading="lazy" decoding="async" alt="">'
             f'<span><b>{etykieta_wariantu(x)[0]}</b> {etykieta_wariantu(x)[1]}<small>{zl(x["cena"])}</small></span></a>') for x in WS) + '</div></div>')
    # klient 30.11 12:08: przy koszyku "dokup do bieżni" (pas piersiowy, zestaw dodatkow) - tak samo jak sugestie w koszyku
    dokup = ''
    if p['typ'] == 'bieznia' and kupuj:
        dokup = ('<div class="dokup" id="dokup"><span class="war-t">Dokup do bieżni</span><ul>' + ''.join(
            f'<li><img src="../img/p/{x["zdjecia"][0]["m"][0]}" width="76" height="76" loading="lazy" decoding="async" alt=""><span><a href="../{x["slug"]}/">{E(x["nazwa"])}</a><b>{zl(x["cena"])}</b></span>'
            f'<button type="button" class="dk" data-kosz data-id="{x["id"]}" data-nazwa="{E(x["nazwa"])}" data-cena="{x["cena"]}" data-url="../{x["slug"]}/" data-img="../img/p/{x["zdjecia"][0]["m"][0]}">Dodaj</button></li>'
            for x in (PID[20530], PID[20522])) + '</ul></div>')
    url = BAZA + p['slug'] + '/'
    pelna = p['nazwa'] + (f', {p["podtytul"]}' if p['podtytul'] else '')
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'TREG', 'item': BAZA},
                                                        {'@type': 'ListItem', 'position': 2, 'name': kat[1], 'item': BAZA + kat[0] + '/'},
                                                        {'@type': 'ListItem', 'position': 3, 'name': p['nazwa'], 'item': url}]},
        {'@type': 'Product', 'name': pelna, 'sku': o['sku'] or str(p['id']), **({'gtin13': o['ean']} if o.get('ean') else {}),
         'brand': {'@type': 'Brand', 'name': marka}, 'image': [BAZA + 'img/o/' + g[0] for g in G[:3]],
         'offers': {'@type': 'Offer', 'url': url, 'priceCurrency': 'PLN', 'price': f'{p["cena"]}.00', 'availability': 'https://schema.org/' + SCH[p['dost']],
                    'itemCondition': 'https://schema.org/NewCondition', 'seller': {'@type': 'Organization', 'name': 'TREG Łukasz Pawluczuk'}}}]}
    tytul = f'{p["nazwa"]} | TREG'
    opis_m = f'{pelna}. Cena {zl(p["cena"])}' + (f' (wcześniej {zl(p["stara"])})' if p['stara'] else '') + '.'
    if len(opis_m) > 160: opis_m = opis_m[:157].rsplit(' ', 1)[0] + '...'
    bz = ' bz' if k == 'apv' else ''
    podt = f'<span class="podt">{E(p["podtytul"])}</span>' if p['podtytul'] else ''
    pas_ikon = f'<div class="ikony-w{bz}"><div class="wrap">{oferty.pasek_ikon()}</div></div>' if ikony else ''
    raty = raty_html(p['cena'])
    pas_kup = (f'<button type="button" class="dok" data-kosz data-id="{p["id"]}" data-nazwa="{E(p["nazwa"])}" data-cena="{p["cena"]}" data-url="./" data-img="../img/p/{z0["m"][0]}" tabindex="-1">Dodaj do koszyka</button>'
               if kupuj else f'<a class="dok" href="{WA}" target="_blank" rel="noopener" tabindex="-1">Zapytaj o termin</a>')
    tresc = f'''<section class="kp{bz}" aria-labelledby="h1">
  <div class="wrap">
    <nav class="okr" aria-label="Okruszki"><a href="../">TREG</a> / <a href="../{kat[0]}/">{kat[1]}</a> / <span>{E(p['nazwa'])}</span></nav>
    <div class="kp-g">
      <div class="kp-l">{gal}{atuty}</div>
      <div class="zak" id="zakup">
        <span class="marka"><span class="kw {k}"></span>{marka}</span>
        <h1 id="h1">{E(p['nazwa'])}{podt}</h1>
        <p class="cena"><b>{zl(p['cena'])}</b>{st}<small>z VAT</small></p>
        {dost}
        {link_film}
        {kafle}
        {war}
        {kup}
        {raty}
        {dokup}
      </div>
    </div>
  </div>
</section>
{sek_pod}
{pas_ikon}
{nav_s}
<section class="opis-s{bz}" id="opis" aria-label="Szczegóły oferty">
  <div class="wrap">
    {zakl}
    {szcz}
  </div>
</section>
{sek_dol}
{sek_op}
<div class="pas" id="pasek" aria-hidden="true"><div class="wrap"><span class="n">{E(p['nazwa'])}</span><b>{zl(p['cena'])}</b>{pas_kup}</div></div>'''
    zapisz(p['slug'], podstrona(tytul, opis_m, p['slug'] + '/', tresc, ld, SKR_P))

for p in P: strona_produktu(p)
json.dump(KADR, open(KADR_PLIK, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
# 03.12: dane kafelkow do atrybutow WooCommerce ("Kafelek: <klucz>") - eksport do sklepu WordPress
json.dump({x['slug']: kafelki_dane(x) for x in P}, open('kafelki.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
oferty.zapisz_obrazy()

# --- kategorie
def kategoria(sciezka, h1, tytul, opis, lead, prod, filtry, dodatkowe=''):
    fb = ''.join(f'<button type="button" data-f="{f}" aria-pressed="{"true" if f == "" else "false"}">{E(n)}</button>' for f, n in filtry)
    tresc = f'''<section class="kat" aria-labelledby="h1">
  <div class="wrap">
    <nav class="okr" aria-label="Okruszki"><a href="../">TREG</a> / {E(h1)}</nav>
    <h1 id="h1">{E(h1)}</h1>{'<a class="pg-link" href="#w-pigulce">Czym różnią się bieżnie? Porównanie w pigułce &darr;</a>' if 'w-pigulce' in dodatkowe else ''}
    <div class="filtry" role="group" aria-label="Filtruj produkty">{fb}<label>Sortuj<select id="sort"><option value="">polecane</option><option value="r">cena: od najniższej</option><option value="m">cena: od najwyższej</option></select></label></div>
    <p class="ile" id="ile" aria-live="polite"></p>
  </div>
</section>
<section class="sek" aria-label="Produkty">
  <div class="wrap"><div class="siat" id="siat">{''.join(karta(x, 'h2') for x in prod)}</div></div>
</section>
{dodatkowe}
<section class="sek szary" aria-labelledby="h-dostawa">
  <div class="wrap">
    <div class="sg"><div><h2 id="h-dostawa">Dostawa, płatności i serwis</h2><p class="lead">Więcej na stronie <a href="../dostawa-i-platnosci/">Dostawa i płatności</a>.</p></div></div>
    {wytnij('<div class="info4">', '</section>', produkt.strona)}</section>'''
    skr = '''<script>
(function(){var d=document,s=d.getElementById('siat'),k=[].slice.call(s.children),bt=[].slice.call(d.querySelectorAll('[data-f]')),so=d.getElementById('sort'),ile=d.getElementById('ile'),f='';
function odm(n){return n===1?'produkt':(n%10>=2&&n%10<=4&&(n%100<10||n%100>=20)?'produkty':'produktów')}
function rob(){var n=0;k.forEach(function(e){var ok=!f||f.split(';').every(function(w){var a=w.split(':');return e.dataset[a[0]]===a[1]});e.hidden=!ok;if(ok)n++});
var v=so.value,l=k.slice();if(v)l.sort(function(a,b){return v==='r'?a.dataset.cena-b.dataset.cena:b.dataset.cena-a.dataset.cena});l.forEach(function(e){s.appendChild(e)});ile.textContent=n+' '+odm(n)}
bt.forEach(function(b){b.addEventListener('click',function(){f=b.dataset.f;bt.forEach(function(x){x.setAttribute('aria-pressed',x===b)});rob()})});so.addEventListener('change',rob);rob()})();
</script>'''
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'TREG', 'item': BAZA}, {'@type': 'ListItem', 'position': 2, 'name': h1, 'item': BAZA + sciezka + '/'}]},
        {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': BAZA + x['slug'] + '/'} for i, x in enumerate(prod)]}]}
    zapisz(sciezka, podstrona(tytul, opis, sciezka + '/', tresc, ld, skr))

W = [p for p in P if p['typ'] == 'wanna']
W.sort(key=lambda p: KOL_WANNY_SKLEP.index(p['id']))   # 01.12 na wzor biezni: prostokatne > narozne > podwojne, pary biala/czarna obok siebie, dostepne przed brakiem (kolejnosc z aquaholm.pl)
kategoria('wanny-z-hydromasazem', 'Wanny z hydromasażem', 'Wanny z hydromasażem Aquaholm: prostokątne, narożne, podwójne | TREG',
          f'{len(W)} wanien z hydromasażem Aquaholm Premium Line: prostokątne, narożne i podwójne, białe i czarne. Podgrzewacz, LED RGB, Bluetooth. Raty 0%.',
          f'{len(W)} modeli z serii Premium Line: prostokątne, narożne i podwójne, białe i czarne. Większość z podgrzewaczem wody, oświetleniem LED RGB, Bluetooth i pilotem.',
          W, [('', 'Wszystkie'), ('ksztalt:prostokatna', 'Prostokątne'), ('ksztalt:narozna', 'Narożne'), ('ksztalt:podwojna', 'Podwójne'), ('kolor:biala', 'Białe'), ('kolor:czarna', 'Czarne'), ('kup:1', 'Dostępne do zamówienia')])   # filtr dostepnosci jak w bieżniach
B = [p for p in P if p['typ'] in ('bieznia', 'akcesorium')]
B.sort(key=lambda p: (p.get('model') in MALE, oferty.KOL_BIEZNIE.index(p['id'])))  # kolejnosc jak na aquaholm.pl: bieznie i akcesoria razem, jak u klienta
A = [p for p in P if p['typ'] == 'akcesorium']

def krotka_nazwa(p):
    m = re.search(r'WERSJA KOMERCYJNA.*?(APV\d+).*?SERIA ([A-Z ]+?) ?(\d)KM', p['nazwa'])
    if m: return f'Komercyjna {m.group(1)} {m.group(2).title()} {m.group(3)} KM'
    n = re.sub(r'^(Elektryczna bieżnia do biegania i chodzenia|Bieżnia elektryczna do biegania i chodzenia)\s*(APVsport\s*)?', '', p['nazwa']).strip()
    return n or p['nazwa']

def pigulka_biezni(lista):
    """klient WA 02.12 18:20-18:21 (wzor nero24.pl/apvsport #seria-apv8000): czym roznia sie biezenie - w pigulce, tylko dane z ofert klienta.
    Kolumny, w ktorych wszystkie modele maja te sama wartosc, ida do zdania 'Wspolne' nad tabela."""
    kol = [('Silnik', lambda F, p: re.sub(r' AC\b', '', re.sub(r'\s*\(moc stała\)', '', F.get('Moc silnika', '')).replace(' (moc szczytowa)', ' szczyt.'))),
           ('Prędkość', lambda F, p: re.sub(r'\s*[–-]\s*', '-', F.get('Prędkość', ''))),
           ('Pas biegowy', lambda F, p: F.get('Pas biegowy', '')),
           ('Ekran', lambda F, p: re.sub(r'(\d)$', r'\1″', re.sub(r'(\d)\.(\d)', r'\1,\2', F.get('Ekran', ''))).replace('Dotykowy ekran', 'dotykowy').replace('Ekran LCD', 'LCD')),
           ('Maks. obciążenie', lambda F, p: re.sub(r'(\d)kg', r'\1 kg', F.get('Maks. obciążenie', ''))),
           ('Nachylenie', lambda F, p: dict(dodatki_biezni(p)).get('Nachylenie', '')),
           ('Czas realizacji', lambda F, p: 'od ręki' if p['dost'] == 'jest' else p.get('czas', '').replace('Czas realizacji: ', '').replace('Na zamówienie', 'na zamówienie') if p['dost'] == 'zam' else 'brak w magazynie')]
    W = []
    for p in lista:
        F = dict(fakty(p, oferty.O[p['id']]))
        W.append((p, [f(F, p) for _, f in kol]))
    wsp = [j for j in range(len(kol)) if len({w[1][j] for w in W}) == 1 and W[0][1][j]]
    zm = [j for j in range(len(kol)) if j not in wsp]
    wsp_t = '; '.join(f'{kol[j][0].lower()}: {W[0][1][j]}' for j in wsp)
    th = ''.join(f'<th scope="col">{kol[j][0]}</th>' for j in zm)
    tr = ''.join(f'<tr><th scope="row"><a href="../{p["slug"]}/">{E(krotka_nazwa(p))}</a></th>' + ''.join(f'<td data-l="{kol[j][0]}">{E(v[j]) or "-"}</td>' for j in zm)
                 + f'<td data-l="Cena" class="pg-c"><b>{zl(p["cena"])}</b>{f"<s>{zl(p['stara'])}</s>" if p.get('stara') else ""}</td></tr>' for p, v in W)
    return (f'<p class="pg-w">{"Wspólne dla wszystkich modeli w tabeli: " + E(wsp_t) + "." if wsp_t else ""}</p>'
            f'<div class="pg-t"><table class="pg"><thead><tr><th scope="col">Model</th>{th}<th scope="col">Cena</th></tr></thead><tbody>{tr}</tbody></table></div>')

_B8 = [p for p in B if p['typ'] == 'bieznia' and p.get('model') == 'APV8000']
_BM = [p for p in B if p['typ'] == 'bieznia' and p.get('model') != 'APV8000']
PIGULKA = f'''<section class="sek szary pigulka" id="w-pigulce" aria-labelledby="h-pig">
  <div class="wrap">
    <h2 id="h-pig">Czym różnią się nasze bieżnie? W pigułce</h2>
    <p class="lead">Najważniejsze parametry z ofert w jednej tabeli. Kliknij model, żeby zobaczyć pełną ofertę. Masz pytanie? Zadzwoń: <a href="tel:+48660489335">+48 66 048 93 35</a>.</p>
    <h3 class="pg-h">Seria APV8000</h3>
    {pigulka_biezni(_B8)}
    <h3 class="pg-h">Pozostałe modele</h3>
    {pigulka_biezni(_BM)}
  </div>
</section>'''
STYL_S = STYL_S.replace('</style>', '''
.pigulka h2{margin-bottom:8px}.pigulka .pg-h{font-size:1.15rem;margin:28px 0 6px}.pg-w{margin:0 0 10px;color:var(--mut);font-size:.95rem}
.pg-t{overflow-x:auto;background:#fff;border:1px solid #dfe4e9}
.pg{width:100%;border-collapse:collapse;font-size:.95rem}.pg th,.pg td{padding:11px 14px;text-align:left;vertical-align:top;border-bottom:1px solid #e3e8ec}
.pg thead th{font-size:.8rem;text-transform:uppercase;letter-spacing:.04em;color:var(--mut);font-weight:700;background:#f4f6f8;white-space:nowrap}
.pg tbody tr:nth-child(even){background:#f7f9fa}.pg tbody tr:hover{background:#eef4fa}
.pg tbody th a{color:var(--ink);font-weight:700;text-decoration:none}.pg tbody th a:hover{text-decoration:underline}
.pg-c{white-space:nowrap}.pg-c b{display:block}.pg-c s{color:var(--mut);font-size:.85rem}
.kat .pg-link{display:inline-block;margin-top:12px;font-weight:700;color:var(--ink)}
@media (max-width:760px){.pg thead{display:none}.pg,.pg tbody,.pg tr,.pg th,.pg td{display:block;width:100%}.pg tr{padding:12px 14px;border-bottom:1px solid #dfe4e9}
.pg th,.pg td{padding:3px 0;border:0}.pg tbody th{font-size:1rem;margin-bottom:4px}.pg td{display:grid;grid-template-columns:42% 1fr;gap:8px}.pg td::before{content:attr(data-l);color:var(--mut);font-size:.88rem}.pg-c b{display:inline;margin-right:8px}.pg td.pg-c{grid-template-columns:42% auto 1fr;align-items:baseline}}
</style>''')
kategoria('bieznie-elektryczne', 'Bieżnie elektryczne', 'Bieżnie elektryczne APVsport APV8000, APV6000, APV5000 | TREG',
          f'{len(B) - len(A)} bieżni elektrycznych APVsport: APV8000 z silnikiem do 6 KM i pasem 145 x 58 cm, APV6000, APV5000, APV900, APV600. Akcesoria. Raty 0%.',
          'Bieżnie APVsport do domu i do intensywnego treningu: APV8000 z silnikiem do 6 KM, pasem 145 x 58 cm i ekranem Android, a także APV6000, APV5000, APV900 i APV600. Doradzimy przy wyborze modelu, mamy własny serwis i części.',
          B, [('', 'Wszystkie'), ('model:apv8000', 'APV8000'), ('model:inne', 'Pozostałe modele'), ('typ:akcesorium', 'Akcesoria'), ('dost:zam', 'Dostępne do zamówienia')], PIGULKA)

# --- koszyk
def kroki(stany, linki):
    # stany: 'ok' (zrobione, ptaszek), 'on' (aktywny, czerwony), '' (dalej); linki: adresy lub None
    t = ['Dostawa', 'Płatność', 'Dane klienta', 'Podsumowanie']
    li = ''
    for i, (x, st, h) in enumerate(zip(t, stany, linki)):
        cur = ' aria-current="step"' if st == 'on' else ''
        w = f'<span class="nr" aria-hidden="true">{i + 1}</span><span class="tx">{x}</span>'
        w = f'<a href="{h}">{w}</a>' if h else f'<span class="kw2">{w}</span>'
        li += f'<li class="{st}" data-krok="{i + 1}"{cur}>{w}</li>'
    return f'<ol class="kroki2" id="kroki2" aria-label="Etapy zamówienia">{li}</ol>'

def karta_sug(x):
    z = x['zdjecia'][0]
    st = f'<s>{zl(x["stara"])}</s>' if x['stara'] else ''
    return (f'<li data-sug="{x["id"]}"><img src="../img/p/{z["m"][0]}" width="76" height="76" loading="lazy" decoding="async" alt=""><span><a href="../{x["slug"]}/">{E(x["nazwa"])}</a><b>{zl(x["cena"])}{st}</b></span>'
            f'<button type="button" class="dk" data-kosz data-id="{x["id"]}" data-nazwa="{E(x["nazwa"])}" data-cena="{x["cena"]}" data-url="../{x["slug"]}/" data-img="../img/p/{z["m"][0]}">Dodaj</button></li>')
SUG = f'''<section class="dokup sug" id="sug" aria-labelledby="h-sug" hidden><h2 id="h-sug" class="war-t">Dokup do bieżni</h2><ul>{karta_sug(PID[20530])}{karta_sug(PID[20522])}</ul></section>'''

kosz = f'''<section class="kosz-s" aria-labelledby="h1">
  <div class="wrap">
    <nav class="okr" aria-label="Okruszki"><a href="../">TREG</a> / Koszyk</nav>
    <h1 id="h1">Koszyk</h1>
    {kroki(['', '', 'on', ''], ['#k-dost', '#k-pl', '#k-dane', None])}
    <div class="pusty" id="pusty" hidden><p>Koszyk jest pusty.</p><div class="akc"><a class="btn aq" href="../wanny-z-hydromasazem/">Wanny z hydromasażem</a><a class="btn apv" href="../bieznie-elektryczne/">Bieżnie elektryczne</a></div></div>
    <div class="kg" data-pelny hidden>
      <div>
        <ul id="lista" aria-label="Produkty w koszyku"></ul>
        {SUG}
        <div class="zamf dost-b" id="k-dost"><fieldset form="zamowienie"><legend>Dostawa</legend>
          <label class="op"><input type="radio" name="dost" form="zamowienie" value="kurier" checked><span>Kurier: 0 zł<small>Przesyłka paletowa</small></span></label>
          <label class="op"><input type="radio" name="dost" form="zamowienie" value="odbior"><span>Odbiór osobisty: 0 zł<small>Płatność online lub w sklepie</small></span></label>
        </fieldset>
        <label class="uwg">Uwagi do zamówienia <small>(opcjonalnie)</small><textarea name="uw" form="zamowienie" rows="2" maxlength="500" placeholder="Napisz swoje uwagi dotyczące zamówienia"></textarea></label></div>
        <p class="razem"><span>Razem za produkty</span><span class="rz-c"><s id="suma-st" hidden></s><b id="suma">0 zł</b></span></p>
        <p class="razem"><span id="dost-n">Dostawa: kurier (przesyłka paletowa)</span><b>0 zł</b></p>
        <p class="razem" id="prow-w" hidden><span id="prow-n">Opłata za płatność</span><b id="prow">0 zł</b></p>
        <p class="razem dz"><span>Do zapłaty</span><b id="dozap">0 zł</b></p>
        <div class="kodr"><button type="button" class="lnk" id="kod-t" aria-expanded="false">Masz kod rabatowy?</button>
          <div id="kod-p" hidden><label for="kod-i" class="sr">Kod rabatowy</label><input type="text" id="kod-i" placeholder="Kod rabatowy" autocomplete="off"><button type="button" class="dk" id="kod-b">Zastosuj</button><small class="err" id="kod-k" hidden>Kod nieprawidłowy.</small></div></div>
        <p class="pyt-t">Masz pytania? Zadzwoń: <a href="tel:+48660489335">+48 66 048 93 35</a> <span style="white-space:nowrap">(pon.-pt. 9:00-18:00)</span></p>
      </div>
      <form class="zamf" id="zamowienie" novalidate>
        <div class="konto" id="k-dane">
          <div class="dokr" role="radiogroup" aria-label="Sposób zakupu"><label><input type="radio" name="konto" value="gosc" checked>Zakupy bez rejestracji</label><label><input type="radio" name="konto" value="rej">Zarejestruj się i załóż konto</label></div>
          <div class="fv" id="rej" hidden><div class="r2"><label>Hasło<input type="password" name="h1" autocomplete="new-password"></label><label>Powtórz hasło<input type="password" name="h2" autocomplete="new-password"></label></div><small class="pod">Co najmniej 8 znaków. Loginem do konta będzie podany niżej e-mail.</small></div>
          <button type="button" class="lnk" id="log-t" aria-expanded="false">Masz już konto? Zaloguj się</button>
          <div class="fv" id="log" hidden><div class="r2"><label>E-mail<input type="email" name="le" autocomplete="username"></label><label>Hasło<input type="password" name="lh" autocomplete="current-password"></label></div><button type="button" class="dk" id="log-b">Zaloguj się</button><small class="pod" id="log-k" hidden>To podgląd sklepu: logowanie zadziała w docelowym sklepie.</small></div>
        </div>
        <h2>Dane do zamówienia</h2>
        <div class="r2"><label>Imię i nazwisko<input type="text" name="n" autocomplete="name" required></label><label>Telefon<input type="tel" name="t" autocomplete="tel" required></label></div>
        <label>E-mail<input type="email" name="e" autocomplete="email" required></label>
        <div data-adres><label>Ulica i numer<input type="text" name="u" autocomplete="street-address" required></label>
        <div class="r2"><label>Kod pocztowy<input type="text" name="k" autocomplete="postal-code" required></label><label>Miejscowość<input type="text" name="m" autocomplete="address-level2" required></label></div></div>
        <fieldset class="dokf"><legend>Dokument sprzedaży</legend>
          <div class="dokr"><label><input type="radio" name="dok" value="paragon" checked>Paragon</label><label><input type="radio" name="dok" value="faktura">Faktura na firmę</label></div>
          <div class="fv" id="fv" hidden>
            <div class="r2"><label>Nazwa firmy<input type="text" name="fn" autocomplete="organization"></label><label>NIP<input type="text" name="nip" inputmode="numeric" autocomplete="off" placeholder="10 cyfr"></label></div>
            <label class="fs" id="fv-same-w"><input type="checkbox" name="fsame" checked><span>Adres firmy taki sam jak adres dostawy</span></label>
            <div id="fv-adr" hidden><label>Adres firmy: ulica i numer<input type="text" name="fu" autocomplete="off"></label>
            <div class="r2"><label>Kod pocztowy<input type="text" name="fk" autocomplete="off"></label><label>Miejscowość<input type="text" name="fm" autocomplete="off"></label></div></div>
          </div>
        </fieldset>
        <fieldset class="plf" id="k-pl"><legend>Płatność</legend>
          <label class="op op-z" data-dost="kurier odbior"><input type="radio" name="pl" value="przelew" checked data-przelew><span>Przelew tradycyjny<small>Bez dodatkowych opłat. Dane do przelewu zostaną wysłane w wiadomości e-mail potwierdzającej zamówienie.</small></span><i class="pl-ik pl-przelew"><svg viewBox="0 0 52 34" aria-hidden="true"><rect x="1" y="1" width="50" height="32" rx="2" fill="#fff" stroke="#d2403a" stroke-width="1.6"/><rect x="1" y="1" width="50" height="6" fill="#f6d3d1"/><path d="M5 12h42" stroke="#d2403a" stroke-width=".9"/><path d="M5 18h42" stroke="#d2403a" stroke-width=".9"/><path d="M5 24h26" stroke="#d2403a" stroke-width=".9"/><path d="M9 9.5v3M9 15.5v3" stroke="#d2403a" stroke-width=".7"/><path d="M13 9.5v3M13 15.5v3" stroke="#d2403a" stroke-width=".7"/><path d="M17 9.5v3M17 15.5v3" stroke="#d2403a" stroke-width=".7"/><path d="M21 9.5v3M21 15.5v3" stroke="#d2403a" stroke-width=".7"/><path d="M25 9.5v3M25 15.5v3" stroke="#d2403a" stroke-width=".7"/><path d="M29 9.5v3M29 15.5v3" stroke="#d2403a" stroke-width=".7"/><path d="M33 9.5v3M33 15.5v3" stroke="#d2403a" stroke-width=".7"/><path d="M37 9.5v3M37 15.5v3" stroke="#d2403a" stroke-width=".7"/><path d="M41 9.5v3M41 15.5v3" stroke="#d2403a" stroke-width=".7"/><path d="M45 9.5v3M45 15.5v3" stroke="#d2403a" stroke-width=".7"/><path d="M35 27.5h12" stroke="#1f2a33" stroke-width="1.2"/><path d="M36 26c2-3 3 1 5-1.5s2 1 4-.5" fill="none" stroke="#1f2a33" stroke-width="1"/></svg></i></label>
          <label class="op" data-dost="kurier"><input type="radio" name="pl" value="pobranie" data-prow="1.55" data-prow-n="Opłata za pobranie"><span>Płatność przy odbiorze<small data-kw>+ 0 zł</small></span><i class="pl-ik pl-pobranie"><svg viewBox="0 0 52 34" aria-hidden="true"><rect x="3" y="6" width="46" height="22" rx="2" fill="#e8f4ea" stroke="#2f7d3b" stroke-width="1.6"/><circle cx="26" cy="17" r="6" fill="none" stroke="#2f7d3b" stroke-width="1.6"/><text x="26" y="20.3" text-anchor="middle" font-family="Arial,sans-serif" font-size="8.5" font-weight="700" fill="#2f7d3b">zł</text><circle cx="10" cy="17" r="1.6" fill="#2f7d3b"/><circle cx="42" cy="17" r="1.6" fill="#2f7d3b"/></svg></i></label>
          <label class="op" data-dost="kurier odbior"><input type="radio" name="pl" value="online" data-prow="1.55" data-prow-n="Opłata za przelew online / BLIK / kartę"><span>Przelew online / BLIK / karta<small data-kw>+ 0 zł</small></span><i class="pl-ik pl-online"><svg viewBox="0 0 80 34" aria-hidden="true"><rect x="1" y="2" width="30" height="30" rx="6" fill="#000"/><defs><linearGradient id="blikg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e52f08"/><stop offset=".5" stop-color="#e94f96"/><stop offset="1" stop-color="#7a2df2"/></linearGradient></defs><text x="5" y="22" font-family="Arial,sans-serif" font-size="12.5" font-weight="700" fill="#fff" letter-spacing="-.3">blik</text><circle cx="25.5" cy="9" r="3" fill="url(#blikg)"/><rect x="38" y="6" width="40" height="24" rx="3" fill="#fff" stroke="#1f2a33" stroke-width="1.4"/><rect x="38.7" y="11" width="38.6" height="4" fill="#1f2a33"/><path d="M43 23h12M58 23h6" stroke="#1f2a33" stroke-width="1.6"/></svg></i></label>
          <label class="op" data-dost="kurier odbior"><input type="radio" name="pl" value="raty" data-stala="240" data-prow-n="Opłata za obsługę ratalną"><span>Raty<small>Opłata za obsługę ratalną: <span data-kw>+ 240 zł</span></small></span><i class="pl-ik pl-raty"><svg viewBox="0 0 52 34" aria-hidden="true"><rect x="8" y="4" width="36" height="27" rx="2" fill="#fff" stroke="#1f2a33" stroke-width="1.5"/><path d="M8 11h36" stroke="#1f2a33" stroke-width="1.5"/><path d="M16 2v5M36 2v5" stroke="#1f2a33" stroke-width="1.6"/><g fill="#027fd1"><rect x="13" y="15" width="6" height="5"/><rect x="23" y="15" width="6" height="5"/><rect x="33" y="15" width="6" height="5"/><rect x="13" y="23" width="6" height="5"/></g></svg></i></label>
          <label class="op" data-dost="kurier odbior"><input type="radio" name="pl" value="paypo" data-prow="1.55" data-prow-n="Opłata PayPo"><span>PayPo: zapłać za 30 dni<small data-kw>+ 0 zł</small></span><i class="pl-ik pl-paypo"><svg viewBox="0 0 52 34" aria-hidden="true"><rect x="1" y="6" width="50" height="22" rx="11" fill="#fff" stroke="#1f2a33" stroke-width="1.4"/><text x="26" y="21.5" text-anchor="middle" font-family="Arial,sans-serif" font-size="11" font-weight="700" fill="#1f2a33">30 dni</text></svg></i></label>
          <label class="op" data-dost="odbior" hidden><input type="radio" name="pl" value="sklep" data-sklep><span>Płatność w sklepie<small>Bez dodatkowych opłat</small></span><i class="pl-ik pl-sklep"><svg viewBox="0 0 52 34" aria-hidden="true"><path d="M10 14v17h32V14" fill="#fff" stroke="#1f2a33" stroke-width="1.5"/><path d="M7 14l4-10h30l4 10z" fill="#d7140f"/><rect x="22" y="20" width="8" height="11" fill="#027fd1"/></svg></i></label>
        </fieldset>
        <p class="dz-f">Do zapłaty <b id="dozap-f">0 zł</b></p>
        <button class="btn ciem" type="submit">Przejdź do podsumowania</button>
      </form>
    </div>
  </div>
</section>'''
_kj = open('koszyk.js', encoding='utf-8').read()
_kj = re.sub(r'/\*STARE\*/var STARE0=.*?;/\*KONIEC\*/', lambda m: '/*STARE*/var STARE0=' + json.dumps({str(x['id']): x['stara'] for x in P if x.get('stara')}) + ';/*KONIEC*/', _kj, count=1)
open('koszyk.js', 'w', encoding='utf-8', newline='\n').write(_kj)
STARE_JS = '<script>window.TREG_STARE=' + json.dumps({str(x['id']): x['stara'] for x in P if x.get('stara')}) + '</script>'   # klient 30.11 20:43: przekreslona cena regularna w koszyku
zapisz('koszyk', podstrona('Koszyk | TREG', 'Koszyk sklepu TREG: wanny z hydromasażem Aquaholm i bieżnie elektryczne APVsport.', 'koszyk/', kosz, None, STARE_JS))

# --- podsumowanie zamowienia (klient 30.11 22:36): wszystko przed zlozeniem zamowienia, zgoda i przycisk z obowiazkiem zaplaty
pods = f'''<section class="kosz-s" aria-labelledby="h1">
  <div class="wrap">
    <nav class="okr" aria-label="Okruszki"><a href="../">TREG</a> / <a href="../koszyk/">Koszyk</a> / Podsumowanie</nav>
    <h1 id="h1">Podsumowanie zamówienia</h1>
    {kroki(['ok', 'ok', 'ok', 'on'], ['../koszyk/#k-dost', '../koszyk/#k-pl', '../koszyk/#k-dane', None])}
    <div class="pusty" id="ps-pusty" hidden><p>Brak danych zamówienia. Wróć do koszyka i uzupełnij dane.</p><div class="akc"><a class="btn ciem" href="../koszyk/">Wróć do koszyka</a></div></div>
    <div class="kg psum" id="ps" hidden>
      <div>
        <div class="ps-h"><h2>Produkty</h2><a class="zm" href="../koszyk/">Zmień</a></div>
        <ul id="ps-lista" aria-label="Produkty w zamówieniu"></ul>
        <p class="razem"><span>Razem za produkty</span><span class="rz-c"><s id="ps-suma-st" hidden></s><b id="ps-suma">0 zł</b></span></p>
        <p class="razem"><span id="ps-dost-n">Dostawa</span><b>0 zł</b></p>
        <p class="razem" id="ps-prow-w" hidden><span id="ps-prow-n">Opłata za płatność</span><b id="ps-prow">0 zł</b></p>
        <p class="razem dz"><span>Do zapłaty</span><b id="ps-dozap">0 zł</b></p>
      </div>
      <form class="zamf" id="ps-f" novalidate>
        <div id="ps-dane"></div>
        <label class="zg"><input type="checkbox" required><span>Akceptuję <a href="../regulamin/">regulamin sklepu</a> i zapoznałem się z <a href="../polityka-prywatnosci/">polityką prywatności</a>.</span></label>
        <label class="zg"><input type="checkbox" name="opinia"><span>Chcę po dostawie dostać e-mail z prośbą o opinię o zakupie (Opinie Zaufane Ceneo). Zgoda dobrowolna.</span></label>
        <p class="dz-f">Do zapłaty <b id="ps-dozap-f">0 zł</b></p>
        <button class="btn ciem" type="submit">Zamawiam i płacę</button>
        <p class="ps-wr"><a href="../koszyk/#zamowienie">Wróć do koszyka</a></p>
      </form>
    </div>
  </div>
</section>'''
zapisz('podsumowanie', podstrona('Podsumowanie zamówienia | TREG', 'Podsumowanie zamówienia w sklepie TREG przed jego złożeniem.', 'podsumowanie/', pods, None, STARE_JS))

# --- potwierdzenie zamowienia (podglad: dane z koszyka w sessionStorage, nic nie jest wysylane)
potw = f'''<section class="kosz-s" aria-labelledby="h1">
  <div class="wrap">
    <nav class="okr" aria-label="Okruszki"><a href="../">TREG</a> / <a href="../koszyk/">Koszyk</a> / Potwierdzenie</nav>
    <h1 id="h1">Dziękujemy, zamówienie przyjęte</h1>
    {kroki(['ok', 'ok', 'ok', 'ok'], [None, None, None, None])}
    <div class="potw potw2">
      <div class="p-l">
        <h2 class="p-h">Podsumowanie zamówienia</h2>
        <ul id="lista-p" aria-label="Zamówione produkty"></ul>
        <dl class="p-s">
          <dt>Razem za produkty</dt><dd id="p-suma">-</dd>
          <dt>Dostawa</dt><dd id="p-dost">Kurier: 0 zł (przesyłka paletowa)</dd>
          <dt id="p-prow-t" hidden>Opłata za płatność</dt><dd id="p-prow" hidden>-</dd>
          <dt class="dz">Do zapłaty</dt><dd class="dz" id="p-dozap">-</dd>
        </dl>
      </div>
      <div class="p-r">
        <h2 class="p-h">Szczegóły zamówienia</h2>
        <dl>
          <dt>Numer zamówienia</dt><dd id="p-nr">-</dd>
          <dt>Płatność</dt><dd id="p-pl">-</dd>
          <dt>Dokument</dt><dd id="p-dok">Paragon</dd>
          <dt id="p-fv-t" hidden>Dane do faktury</dt><dd id="p-fv" hidden>-</dd>
          <dt id="p-konto-t" hidden>Konto</dt><dd id="p-konto" hidden>Konto zostało założone</dd>
          <dt id="p-adr-t">Adres dostawy</dt><dd id="p-adr">-</dd>
          <dt id="p-uw-t" hidden>Uwagi</dt><dd id="p-uw" hidden>-</dd>
        </dl>
      </div>
    </div>
    <div class="przel przel-w" id="p-przel" hidden><h3>Dane do przelewu</h3><div class="pw">
      <div><span>Odbiorca</span><b>{PRZELEW["odbiorca"]}</b></div>
      <div><span>Adres</span><b>{PRZELEW["adres"]}</b></div>
      <div><span>Numer konta</span><b class="nk">{PRZELEW["konto"]}</b></div>
      <div><span>Tytuł przelewu</span><b id="p-tyt">-</b></div>
      <div><span>Kwota</span><b id="p-kw">-</b></div>
    </div></div>
  </div>
</section>'''
zapisz('zamowienie-przyjete', podstrona('Zamówienie przyjęte | TREG', 'Potwierdzenie zamówienia w sklepie TREG.', 'zamowienie-przyjete/', potw, None, STARE_JS))

# --- strony tresci z treg.pl
def czysty_html(h):
    h = re.sub(r'<(script|style|iframe|img|figure)[^>]*>.*?</\1>|<img[^>]*>', '', h, flags=re.S)
    h = re.sub(r'<(/?)(span|div|font|section|a)[^>]*>', '', h)
    h = re.sub(r'<(p|h1|h2|h3|h4|ul|ol|li|strong|b|em|br)\s[^>]*>', r'<\1>', h)
    h = re.sub(r'<h1>', '<h2>', h).replace('</h1>', '</h2>')
    h = re.sub(r'<p>\s*(?:&nbsp;|\s)*</p>', '', h)
    h = h.replace('biuro@aquaholm.pl', 'sklep@treg.pl')
    h = re.sub(r'(?<!\+48 )66 048 93 35', '+48 66 048 93 35', h)   # klient 30.11 21:01: telefon wszedzie +48 66 048 93 35   # klient 30.11 16:41: e-mail sklepu sklep@treg.pl
    return h.strip()

def tekst(sciezka, h1, tytul, opis, html_tresc, ld_typ='WebPage'):
    t = f'<section class="tekst" aria-labelledby="h1"><div class="wrap"><nav class="okr" aria-label="Okruszki"><a href="../">TREG</a> / {E(h1)}</nav><h1 id="h1">{E(h1)}</h1>{html_tresc}</div></section>'
    zapisz(sciezka, podstrona(tytul, opis, sciezka + '/', t))

ZR = 'tresci'
def wczytaj(n): return json.load(open(f'{ZR}/{n}', encoding='utf-8'))['content']['rendered']
reg = czysty_html(wczytaj('regulamin.json'))
reg = re.sub(r'Regulamin Sklepu Internetowego treg\.pl', '', reg, count=1)
reg = re.sub(r'<p>\s*(?:<strong>\s*</strong>|<b>\s*</b>)?\s*</p>', '', reg)
tekst('regulamin', 'Regulamin sklepu', 'Regulamin sklepu internetowego treg.pl | TREG', 'Regulamin sklepu internetowego treg.pl prowadzonego przez TREG Łukasz Pawluczuk z Bielska Podlaskiego: zamówienia, płatności, dostawa, zwroty i reklamacje.', reg)
pol = czysty_html(wczytaj('polityka.json'))
tekst('polityka-prywatnosci', 'Polityka prywatności', 'Polityka prywatności | TREG', 'Polityka prywatności serwisu treg.pl: administrator danych TREG Łukasz Pawluczuk, cele i podstawy przetwarzania, prawa użytkowników, pliki cookies.', pol)

dost_html = f'''<p>Sklep treg.pl prowadzi TREG Łukasz Pawluczuk z Bielska Podlaskiego. Wanny i bieżnie wysyłamy kurierem w całej Polsce jako przesyłki paletowe, każdą solidnie pakujemy i ubezpieczamy. Zamówienie można też odebrać osobiście w sklepie w Bielsku Podlaskim.</p>
<h2>Dostawa</h2>
<ul><li><b>Kurier: 0 zł</b>, przesyłka paletowa (wanny i bieżnie jadą na palecie, solidnie zapakowane i ubezpieczone).</li><li><b>Odbiór osobisty: 0 zł</b> w sklepie: {PRZELEW["adres"]}, poniedziałek-piątek 9:00-18:00. Płatność online lub w sklepie.</li><li>Koszt transportu pokrywamy my, nie doliczamy go do zamówienia.</li>
<li>Produkty oznaczone „na zamówienie” mają czas realizacji 30 dni. Przed wysyłką potwierdzimy termin.</li></ul>
<p><b>Sprawdź przesyłkę przy kurierze.</b> Reklamacje uszkodzeń mechanicznych powstałych w transporcie rozpatrujemy na podstawie protokołu reklamacyjnego spisanego w obecności doręczyciela.</p>
<h2>Płatności</h2>
<ul><li>Przelew tradycyjny: bez dodatkowych opłat. Dane do przelewu ({PRZELEW["odbiorca"]}, {PRZELEW["adres"]}, numer konta {PRZELEW["konto"]}) wysyłamy w wiadomości e-mail potwierdzającej zamówienie, w tytule numer zamówienia.</li><li>Płatność przy odbiorze (za pobraniem, przy dostawie kurierem).</li><li>Przelew online / BLIK / karta.</li><li>Raty.</li><li>PayPo: zapłać za 30 dni.</li><li>Płatność w sklepie (przy odbiorze osobistym): bez dodatkowych opłat.</li></ul>
<p>Przy płatności przy odbiorze, przelewie online / BLIK / karcie, ratach i PayPo doliczana jest opłata, której kwotę koszyk wylicza automatycznie i pokazuje przy każdej metodzie przed złożeniem zamówienia. Przy odbiorze osobistym do wyboru: przelew tradycyjny, przelew online / BLIK / karta, raty, PayPo lub płatność w sklepie.</p>
<h2>Zwroty</h2>
<p>Kupując przez internet jako konsument, możesz odstąpić od umowy w ciągu 14 dni od otrzymania towaru, bez podawania przyczyny. Zwracany towar musi być nieużywany, w oryginalnym opakowaniu i kompletny (z osprzętem). Pieniądze za zwrócony towar odeślemy na podane konto lub adres w ciągu 7 dni roboczych. Koszty zwrotu ponosi kupujący. Pokrywamy koszty przesyłek wynikłych z błędnej realizacji zamówienia przez nasz sklep. Szczegóły w <a href="../regulamin/">regulaminie</a>.</p>
<h2>Gwarancja i serwis</h2>
<p>Mamy profesjonalny serwis gwarancyjny i pogwarancyjny na terenie całego kraju oraz magazyn części zamiennych do naszych produktów. Do każdego produktu dołączamy dokument gwarancyjny z dowodem zakupu, instrukcją montażu i obsługi oraz drukiem reklamacyjnym. Typ i okres gwarancji zależą od modelu i są opisane w dokumencie gwarancyjnym.</p>
<p>Zwroty i reklamacje prosimy kierować na adres: TREG Łukasz Pawluczuk, ul. 30 Lipca 2, 17-100 Bielsk Podlaski, tel. <a href="tel:+48660489335">+48 66 048 93 35</a>, e-mail <a href="mailto:sklep@treg.pl">sklep@treg.pl</a>.</p>'''
tekst('dostawa-i-platnosci', 'Dostawa i płatności', 'Dostawa, płatności, zwroty i serwis | TREG', 'Dostawa wanien i bieżni 0 zł: kurier (przesyłka paletowa) lub odbiór osobisty w Bielsku Podlaskim. Płatność BLIK, raty 0%, PayPo, przelew lub przy odbiorze. Zwroty 14 dni, serwis i części.', dost_html)

kon = popraw_linki(wytnij('<section class="sek kontakt" id="kontakt"', '</section>') + '</section>')
kon = kon.replace('<h2 id="h-kontakt">Zadzwoń albo napisz</h2>', '<h1 id="h-kontakt">Kontakt</h1><p class="lead" style="margin-top:12px">TREG Łukasz Pawluczuk, ul. 30 Lipca 2, 17-100 Bielsk Podlaski, NIP 543-200-95-88, REGON 200140166.</p>')
kon = f'<div class="wrap" style="padding-top:clamp(22px,3vw,40px)"><nav class="okr" aria-label="Okruszki"><a href="../">TREG</a> / Kontakt</nav></div>' + kon
zapisz('kontakt', podstrona('Kontakt: TREG Bielsk Podlaski, tel. +48 66 048 93 35 | TREG', 'Kontakt ze sklepem TREG: tel. +48 66 048 93 35 (pon.-pt. 9-18), sklep@treg.pl, ul. 30 Lipca 2, 17-100 Bielsk Podlaski. Wanny z hydromasażem i bieżnie.', 'kontakt/', kon,
                           {'@context': 'https://schema.org', '@type': 'Store', 'name': 'TREG Łukasz Pawluczuk', 'telephone': '+48660489335', 'email': 'sklep@treg.pl', 'url': BAZA,
                            'address': {'@type': 'PostalAddress', 'streetAddress': 'ul. 30 Lipca 2', 'postalCode': '17-100', 'addressLocality': 'Bielsk Podlaski', 'addressCountry': 'PL'}}))

fir = popraw_linki(wytnij('<section class="sek firma" id="firma"', '</section>') + '</section>')
fir = fir.replace('poster="film/', 'poster="../film/').replace('data-src="film/', 'data-src="../film/')
fir = fir.replace('<h2 id="h-firma">TREG: jedna firma, dwa kierunki</h2>', '<h1 id="h-firma">TREG: jedna firma, dwa kierunki</h1>')
fir = fir.replace('href="#wanny"', 'href="../wanny-z-hydromasazem/"').replace('href="#bieznie"', 'href="../bieznie-elektryczne/"')
opi = popraw_linki(wytnij('<section class="sek szary opn" id="opinie"', '</section>') + '</section>').replace('href="#kontakt"', 'href="../kontakt/"')
zapisz('o-firmie', podstrona('O firmie TREG z Bielska Podlaskiego: Aquaholm i APVsport | TREG', 'TREG Łukasz Pawluczuk z Bielska Podlaskiego: wanny z hydromasażem Aquaholm i bieżnie elektryczne APVsport. Produkcja, serwis i magazyn części.', 'o-firmie/',
                             f'<div class="wrap" style="padding-top:clamp(22px,3vw,40px)"><nav class="okr" aria-label="Okruszki"><a href="../">TREG</a> / O firmie</nav></div>' + fir + opi))

# --- mapa strony
sm = open('sitemap.xml', encoding='utf-8').read()
for s in [x for x in STRONY if x not in ("zamowienie-przyjete/", "koszyk/", "podsumowanie/")]:
    if BAZA + s not in sm: sm = sm.replace('</urlset>', f'<url><loc>{BAZA}{s}</loc></url>\n</urlset>')
open('sitemap.xml', 'w', encoding='utf-8').write(sm)
print('sklep ok', len(STRONY))

# --- 02.12 strona glowna: 4 polecane modele pod kaflami TRENING / REGENERACJA (wzor klienta WA 22:11), dane z ofert
def polecana(p):
    z0 = p['zdjecia'][PODOBNE_ZDJ.get(p['id'], 0)]
    k = bez_marginesow(z0['d'][0], z0['m'][0])
    if p['typ'] == 'bieznia': n = 'APVsport ' + krotka_nazwa(p)
    else: n = f'Aquaholm Premium Line {p["kod"]}' + (' narożna' if p.get('ksztalt') == 'narozna' else '')
    c = [t for ik, t in chipy(p)]
    if p['typ'] == 'bieznia': c = [t for t in c if t.endswith(' KM')][:1] + [t for t in c if t.startswith('Ekran')] + [t for t in c if t.startswith('Pas')]
    else: c = [t for t in c if not t.startswith('Pojemność')]   # glowna bez zmian (zaakceptowana 02.12): wymiary / podgrzewacz / dysze
    sp = ' / '.join(c[:3])
    st = f'<s>{zl(p["stara"])}</s>' if p.get('stara') else ''
    return (f'<a class="hz-c" href="{p["slug"]}/"><img src="img/p/{k[0]}" width="{k[1]}" height="{k[2]}" loading="lazy" decoding="async" alt="{E(p["nazwa"])}">'
            f'<b class="n">{E(n)}</b><span class="s">{E(sp)}</span><span class="c">{zl(p["cena"])}{st}</span><span class="zl-b">Zobacz ofertę</span></a>')
POL_ID = [20185, 20175, 19555, 17916]   # dostepne: APV8000 Futura Prestige 6 KM, Premium Line 6 KM, wanna A9014, narozna A9011
_ix = open('index.html', encoding='utf-8').read()
if '<!--POLECANE-->' in _ix:
    _ix = _ix.replace('<!--POLECANE-->', '<div class="hz-l">' + ''.join(polecana(PID[i]) for i in POL_ID if PID[i]['dost'] != 'brak') + '</div>')
    open('index.html', 'w', encoding='utf-8').write(_ix)
