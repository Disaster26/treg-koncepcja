/* koszyk sklepu (podglad): localStorage, licznik w naglowku, strona /koszyk/ z formularzem zamowienia */
(function(){
  var d=document,KL='treg-koszyk',PAS={id:20530,nazwa:'Pas piersiowy do pomiaru tętna',cena:125};
  var skrypt=d.currentScript&&d.currentScript.src,BAZA=skrypt?skrypt.replace(/koszyk\.js.*$/,''):'/';
  function czytaj(){try{var k=JSON.parse(localStorage.getItem(KL)||'[]');return Array.isArray(k)?k:[]}catch(e){return []}}
  function zapisz(k){try{localStorage.setItem(KL,JSON.stringify(k))}catch(e){}licznik(k)}
  function zl(n){return String(n).replace(/\B(?=(\d{3})+(?!\d))/g,' ')+' zł'}
  function zl2(n){return zl(Math.round(n))}   /* kwoty bez groszy (opłaty zaokraglone do pelnych zl) */
  /* prowizja za platnosc online/BLIK i za pobraniem (klient 30.11 16:53): kwota wyliczana od wartosci zamowienia, przy metodzie i w podsumowaniu */
  /* klient 30.11 20:42: przy pobraniu, online i PayPo 1,55%, raty stala oplata za obsluge ratalna (data-stala) */
  function opl(s,p){if(!p)return 0;if(p.dataset.stala)return +p.dataset.stala;return p.dataset.prow?Math.ceil(Math.round(s*parseFloat(p.dataset.prow)*1000)/1000/100):0}   /* klient 30.11 21:47: pelne zl, zaokraglenie w gore */
  function prow(s,f){return opl(s,f&&f.querySelector('input[name=pl]:checked'))}
  function etyk(p){return p&&p.dataset.prowN||''}   /* klient 30.11 20:46: bez procentu, tylko wyliczona kwota */
  /*STARE*/var STARE0={"20739": 199, "20530": 199, "20522": 800, "20189": 8990, "20187": 8990, "20185": 7290, "20183": 6790, "20181": 6790, "20179": 6790, "20177": 7290, "20175": 7290, "20145": 8990, "19555": 10900, "19552": 12900, "19550": 12900, "19105": 11900, "19103": 11900, "19101": 11900, "19099": 11900, "19097": 11900, "19095": 11900, "19093": 11250, "19091": 11250, "19089": 11250, "18306": 11250, "17918": 11900, "17916": 11900, "17913": 11900, "17908": 11900, "17905": 11900, "17899": 11900, "17880": 11900, "17871": 11900, "17827": 11250, "17695": 11250, "15845": 11900, "13835": 11250};/*KONIEC*/
  var STARE=window.TREG_STARE||STARE0;function stara(p){var x=STARE[p.id];return x&&x>p.cena?x:0}
  function abs(u){try{return new URL(u,location.href).href}catch(e){return u}}
  function licznik(k){var n=0;(k||czytaj()).forEach(function(p){n+=p.il});
    d.querySelectorAll('[data-licznik]').forEach(function(e){e.textContent=n;e.hidden=!n});
    d.querySelectorAll('.kosz').forEach(function(a){a.setAttribute('aria-label','Koszyk, produktów: '+n)})}
  function dodaj(p,il){var k=czytaj(),j=-1;k.forEach(function(x,i){if(x.id==p.id)j=i});
    if(j>=0)k[j].il+=il;else{p.il=il;k.push(p)}zapisz(k)}
  /* okno "Dodano do koszyka" (klient 30.11 22:50-22:57): jasne, wieksze, ze zdjeciem, wartoscia koszyka i dokupem do biezni */
  var DOK=[{id:20530,nazwa:'Pas piersiowy telemetryczny do pomiaru tętna',cena:125,slug:'pas-piersiowy-do-pomiaru-tetna',img:'img/p/20530-1-600.webp'},{id:20522,nazwa:'Zestaw dodatków do bieżni APV8000',cena:499,slug:'zestaw-dodatkow-do-biezni-apv8000',img:'img/p/20522-1-600.webp'}];
  var okno,ost;
  function zamknij(){if(!okno||okno.hidden)return;okno.classList.remove('on');okno.hidden=true;d.documentElement.style.overflow='';if(ost&&ost.focus)ost.focus()}
  function pokaz(prod,il){
    if(d.getElementById('lista'))return;   /* na stronie koszyka lista sama sie przelicza */
    if(!okno){okno=d.createElement('div');okno.className='dod';okno.hidden=true;okno.innerHTML='<div class="dod-t" data-zamknij></div><div class="dod-o" role="dialog" aria-modal="true" aria-labelledby="dod-h" tabindex="-1"></div>';d.body.appendChild(okno);
      var st=d.createElement('style');st.textContent='.dod{position:fixed;inset:0;z-index:95;display:flex;align-items:center;justify-content:center;padding:16px}.dod[hidden]{display:none}.dod-t{position:absolute;inset:0;background:rgba(20,26,32,.5);opacity:0;transition:opacity .2s}.dod.on .dod-t{opacity:1}'+
        '.dod-o{position:relative;display:flex;flex-direction:column;width:min(680px,100%);max-height:85vh;background:#fff;color:#1e2124;border:1px solid #d8dee4;box-shadow:0 18px 50px rgba(16,40,70,.22);transform:translateY(12px);opacity:0;transition:transform .2s,opacity .2s;font-family:Archivo,Arial,sans-serif}.dod.on .dod-o{transform:none;opacity:1}.dod-o:focus{outline:0}'+
        '.dod-g{flex:none;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:8px 8px 8px 18px;border-bottom:1px solid #e3e8ec}.dod-h{margin:0;font-size:.95rem;font-weight:700}'+
        '.dod-x{flex:none;width:40px;height:40px;border:0;border-radius:50%;background:none;color:#1e2124;cursor:pointer;display:grid;place-items:center}.dod-x:hover{background:#eef1f4}'+
        '.dod-p{flex:none;display:grid;grid-template-columns:160px minmax(0,1fr);gap:18px;align-items:center;padding:14px 18px}.dod-p img{width:150px;height:120px;object-fit:contain;background:#fff}'+
        '.dod-p .nz{display:block;font-size:.98rem;font-weight:700;line-height:1.3}.dod-p .c{margin:4px 0 8px;color:#d7140f;font-size:1.1rem;font-weight:700}.dod-p .c s{color:#4d5862;font-weight:400;font-size:.8em;margin-left:8px}'+
        '.dod-p dl{margin:0;display:grid;grid-template-columns:auto 1fr;gap:2px 10px;font-size:.88rem;line-height:1.4}.dod-p dt{color:#4d5862}.dod-p dd{margin:0}.dod-p .rz{font-weight:700;font-size:.95rem;color:#1e2124}'+
        '.dod-a{flex:none;display:grid;grid-template-columns:1fr 1fr;gap:10px;padding:0 18px 16px}.dod-a a,.dod-a button{min-height:46px;display:flex;align-items:center;justify-content:center;font:700 .95rem Archivo,Arial,sans-serif;text-decoration:none;cursor:pointer}'+
        '.dod-a button{background:#fff;color:#1e2124;border:2px solid #1e2124}.dod-a button:hover{background:#eef1f4}.dod-a a{background:#1e2124;color:#fff;border:2px solid #1e2124}.dod-a a:hover{background:#000}'+
        '.dod-d{flex:0 1 auto;min-height:0;overflow:auto;padding:12px 18px 16px;border-top:1px solid #e3e8ec;background:#f6f8fa}.dod-d h3{margin:0 0 10px;font-size:1rem;font-weight:700}.dod-d ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:10px}'+
        '.dod-d li{position:relative;display:grid;grid-template-columns:88px minmax(0,1fr);grid-template-areas:"f n" "f c" "b b";gap:4px 12px;align-items:center;padding:10px;background:#fff;border:1px solid #e3e8ec}.dod-d img{grid-area:f;width:88px;height:88px;object-fit:contain}.dod-d .pr{position:absolute;top:4px;left:4px;background:#1e2124;color:#fff;font-size:.62rem;font-weight:700;padding:1px 4px}'+
        '.dod-d .nz{grid-area:n;font-size:.9rem;line-height:1.3}.dod-d .cn{grid-area:c;font-size:1rem;font-weight:700;color:#d7140f}.dod-d .cn s{color:#4d5862;font-weight:400;margin-left:5px;font-size:.85em}.dod-d button{grid-area:b;margin-top:6px;min-height:34px;border:1px solid #1e2124;background:#fff;font:600 .82rem Archivo,Arial,sans-serif;cursor:pointer}.dod-d button:hover{background:#1e2124;color:#fff}.dod-d button[disabled]{border-color:#2e7d32;color:#2e7d32;background:#fff;cursor:default}'+
        '@media (max-width:600px){.dod{align-items:flex-end;padding:0}.dod-o{width:100%;max-height:92vh;transform:translateY(100%)}.dod-g{padding:6px 6px 6px 14px}.dod-h{font-size:.9rem}.dod-p{grid-template-columns:100px minmax(0,1fr);gap:12px;padding:12px 14px}.dod-p img{width:100px;height:90px}.dod-p dl{font-size:.82rem}.dod-a{grid-template-columns:1fr;gap:8px;padding:0 14px 12px}.dod-a a{order:-1}.dod-d{padding:10px 14px 12px}.dod-d ul{display:flex;gap:8px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:4px}.dod-d li{flex:0 0 86%;scroll-snap-align:start;grid-template-columns:72px minmax(0,1fr)}.dod-d img{width:72px;height:72px}.dod-p .nz{font-size:.92rem}.dod-p dl{grid-template-columns:minmax(0,1fr) auto}.dod-p dd{white-space:nowrap;text-align:right}}'+
        '@media (max-height:620px){.dod-d{display:none}}@media (max-height:520px){.dod-p img{display:none}.dod-p{grid-template-columns:1fr}}'+
        '@media (prefers-reduced-motion:reduce){.dod-t,.dod-o{transition:none}}';d.head.appendChild(st);
      okno.addEventListener('click',function(e){if(e.target.closest('[data-zamknij]'))zamknij()});
      d.addEventListener('keydown',function(e){if(okno.hidden)return;if(e.key==='Escape'){zamknij();return}
        if(e.key==='Tab'){var f=[].filter.call(okno.querySelectorAll('a,button:not([disabled])'),function(x){return x.offsetParent});if(!f.length)return;var a=f[0],z=f[f.length-1];if(e.shiftKey&&d.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&d.activeElement===z){e.preventDefault();a.focus()}}})}
    var o=okno.querySelector('.dod-o'),k=czytaj();
    var stp=STARE[prod.id];stp=stp&&stp>prod.cena?stp:0;
    o.innerHTML='<div class="dod-g"><p class="dod-h" id="dod-h">Produkt dodany do Twojego koszyka</p><button type="button" class="dod-x" data-zamknij aria-label="Zamknij"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button></div>'+
      '<div class="dod-p"><img alt="" width="160" height="130"><div><span class="nz"></span><p class="c"></p><dl><dt>Ilość produktów w Twoim koszyku:</dt><dd class="d-n"></dd><dt>Suma produktów:</dt><dd class="d-s"></dd><dt>Wysyłka:</dt><dd>Za darmo</dd><dt class="rz">Razem:</dt><dd class="rz d-r"></dd></dl></div></div>'+
      '<div class="dod-a"><button type="button" data-zamknij>Kontynuuj zakupy</button><a href="'+BAZA+'koszyk/">Realizuj zamówienie</a></div>';
    o.querySelector('.dod-p img').src=prod.img;o.querySelector('.dod-p .nz').textContent=prod.nazwa+(il>1?' ('+il+' szt.)':'');
    o.querySelector('.dod-p .c').innerHTML=zl(prod.cena)+(stp?'<s>'+zl(stp)+'</s>':'');
    function sumy(){var k2=czytaj(),n2=0,s2=0;k2.forEach(function(y){n2+=y.il;s2+=y.cena*y.il});o.querySelector('.d-n').textContent=n2;o.querySelector('.d-s').textContent=zl(s2);o.querySelector('.d-r').textContent=zl(s2)}
    sumy();
    if(/\/bieznia-/.test(prod.url||'')){var pr=DOK.filter(function(x){return !k.some(function(y){return y.id==x.id})});
      if(pr.length){var dd=d.createElement('div');dd.className='dod-d';dd.innerHTML='<h3>Kupowane razem</h3><ul></ul>';var ul=dd.querySelector('ul');
        pr.forEach(function(x){var li=d.createElement('li'),sx=STARE[x.id];li.innerHTML=(sx?'<span class="pr">Promocja</span>':'')+'<img alt="" width="88" height="88"><span class="nz"></span><span class="cn"></span><button type="button">Dodaj do koszyka</button>';
          li.querySelector('img').src=BAZA+x.img;li.querySelector('.nz').textContent=x.nazwa;li.querySelector('.cn').innerHTML=zl(x.cena)+(sx?'<s>'+zl(sx)+'</s>':'');
          li.querySelector('button').onclick=function(){dodaj({id:x.id,nazwa:x.nazwa,cena:x.cena,url:BAZA+x.slug+'/',img:BAZA+x.img},1);this.disabled=true;this.textContent='Dodano';sumy()};
          ul.appendChild(li)});o.appendChild(dd)}}
    ost=d.activeElement;okno.hidden=false;d.documentElement.style.overflow='hidden';requestAnimationFrame(function(){okno.classList.add('on');o.querySelector('.dod-a a').focus()})}
  d.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-kosz]');if(!b||!b.dataset.id)return;e.preventDefault();
    var il=1,pole=b.closest('.kup')&&d.getElementById('il');if(pole)il=Math.max(1,parseInt(pole.value,10)||1);
    dodaj({id:+b.dataset.id,nazwa:b.dataset.nazwa,cena:+b.dataset.cena,url:abs(b.dataset.url||location.href),img:abs(b.dataset.img||'')},il);
    var op=d.getElementById('pas');if(op&&op.checked&&b.closest('.kup')){dodaj({id:PAS.id,nazwa:PAS.nazwa,cena:PAS.cena,url:BAZA+'pas-piersiowy-do-pomiaru-tetna/',img:BAZA+'img/p/20530-1-600.webp'},1)}
    pokaz({id:+b.dataset.id,nazwa:b.dataset.nazwa,cena:+b.dataset.cena,url:abs(b.dataset.url||location.href),img:abs(b.dataset.img||'')},il);if(lista)rysuj()});
  licznik();
  window.addEventListener('storage',function(e){if(e.key===KL){licznik();rysuj()}});

  /* strona koszyka */
  var lista=d.getElementById('lista'),suma=d.getElementById('suma'),pusty=d.getElementById('pusty'),zam=d.getElementById('zamowienie');
  function rysuj(){if(!lista)return;var k=czytaj(),s=0,sr=0;lista.innerHTML='';
    k.forEach(function(p,i){s+=p.cena*p.il;var li=d.createElement('li');li.className='poz';
      li.innerHTML='<a class="fz" href=""><img alt="" width="120" height="120" loading="lazy"></a><div class="op"><a class="nz" href=""></a><span class="cj"></span></div><div class="ilosc"><button type="button" data-z="-1" aria-label="Mniej">-</button><input type="number" min="0" step="1" inputmode="numeric" aria-label="Ilość"><button type="button" data-z="1" aria-label="Więcej">+</button></div><b class="wr"></b><button type="button" class="us" aria-label="Usuń produkt" title="Usuń"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg></button>';
      li.querySelector('.fz').href=p.url;li.querySelector('img').src=p.img;li.querySelector('.nz').href=p.url;li.querySelector('.nz').textContent=p.nazwa;
      var st=stara(p);li.querySelector('.cj').innerHTML=zl(p.cena)+(st?'<s>'+zl(st)+'</s>':'')+' / szt.';li.querySelector('input').value=p.il;li.querySelector('.wr').innerHTML=zl(p.cena*p.il)+(st?'<s>'+zl(st*p.il)+'</s>':'');sr+=(st||p.cena)*p.il;
      li.querySelectorAll('[data-z]').forEach(function(z){z.onclick=function(){var k2=czytaj();k2[i].il+=(+z.dataset.z);if(k2[i].il<1)k2.splice(i,1);zapisz(k2);rysuj()}});
      li.querySelector('input').onchange=function(){var k2=czytaj(),v=Math.floor(Number(String(this.value).replace(',','.')));if(isNaN(v))v=k2[i].il;if(v<1)k2.splice(i,1);else k2[i].il=v;zapisz(k2);rysuj()};   /* klient 30.11 22:42: 0 (lub minus przy 1) usuwa pozycje */
      li.querySelector('.us').onclick=function(){var k2=czytaj();k2.splice(i,1);zapisz(k2);rysuj()};
      lista.appendChild(li)});
    suma.textContent=zl(s);var ss=d.getElementById('suma-st');if(ss){ss.hidden=!(sr>s);ss.textContent=zl(sr)}var pr=prow(s,zam),pw=d.getElementById('prow-w');if(pw){pw.hidden=!pr;d.getElementById('prow').textContent=zl2(pr);var pz=zam&&zam.querySelector('input[name=pl]:checked');if(pz&&pz.dataset.prowN)d.getElementById('prow-n').textContent=etyk(pz);d.getElementById('dozap').textContent=pr?zl2(s+pr):zl(s);var df=d.getElementById('dozap-f');if(df)df.textContent=d.getElementById('dozap').textContent}
    if(zam)zam.querySelectorAll('input[name=pl]').forEach(function(i){var e=i.parentNode.querySelector('[data-kw]');if(e)e.textContent='+ '+zl2(opl(s,i))});pusty.hidden=!!k.length;d.querySelectorAll('[data-pelny]').forEach(function(e){e.hidden=!k.length});
    /* sugerowane do biezni: zestaw dodatkow i pas piersiowy (jak w koszyku aquaholm.pl) */
    var sg=d.getElementById('sug');if(sg){var bz=k.some(function(p){return /\/bieznia-/.test(p.url||'')}),n=0;
      sg.querySelectorAll('[data-sug]').forEach(function(a){var jest=k.some(function(p){return p.id==a.dataset.sug});a.hidden=jest;if(!jest)n++});sg.hidden=!(bz&&n)}}
  /* dostawa (klient 30.11 20:23): Kurier 0 zl (przesylka paletowa) albo Odbior osobisty 0 zl (platnosc online lub w sklepie) */
  function dostawa(){if(!zam)return;var r=d.querySelector('input[name=dost]:checked'),w=r?r.value:'kurier',odb=w==='odbior';
    zam.querySelectorAll('[data-dost]').forEach(function(l){var ok=l.dataset.dost.split(' ').indexOf(w)>=0;l.hidden=!ok;if(!ok)l.querySelector('input').checked=false});
    if(!zam.querySelector('input[name=pl]:checked')){var pv=zam.querySelector('[data-dost]:not([hidden]) input');if(pv)pv.checked=true}
    var ad=zam.querySelector('[data-adres]');if(ad){ad.hidden=odb;ad.querySelectorAll('input').forEach(function(i){i.required=!odb})}
    var oi=d.getElementById('odb-info');if(oi)oi.hidden=!odb;dokument();var dn=d.getElementById('dost-n');if(dn)dn.textContent=odb?'Odbiór osobisty':'Dostawa: kurier (przesyłka paletowa)';rysuj()}
  /* paragon / faktura na firme (klient 30.11 21:09): NIP 10 cyfr, adres firmy jak dostawy albo osobno (przy odbiorze osobistym zawsze osobno) */
  function nipOk(){var n=zam&&zam.elements.nip;if(!n)return;var c=n.value.replace(/[\s-]/g,'');n.setCustomValidity(!n.required||(/^\d{10}$/.test(c))?'':'NIP')}
  function dokument(){if(!zam||!zam.elements.dok)return;var fv=zam.querySelector('input[name=dok]:checked').value==='faktura',odb=!!d.querySelector('input[name=dost][value=odbior]:checked');
    var box=d.getElementById('fv');box.hidden=!fv;var sw=d.getElementById('fv-same-w');sw.hidden=odb;var osobno=fv&&(odb||!zam.elements.fsame.checked);d.getElementById('fv-adr').hidden=!osobno;
    ['fn','nip'].forEach(function(n){zam.elements[n].required=fv;if(!fv)blad(zam.elements[n],false)});['fu','fk','fm'].forEach(function(n){zam.elements[n].required=osobno;if(!osobno)blad(zam.elements[n],false)});nipOk()}
  /* konto (klient 30.11 21:11): w podgladzie tylko wyglad i walidacja, konto zadziala w docelowym sklepie */
  function hasla(){if(!zam||!zam.elements.h1)return;var a=zam.elements.h1,b=zam.elements.h2;a.setCustomValidity(a.required&&a.value.length<8?'x':'');b.setCustomValidity(b.required&&b.value!==a.value?'x':'')}
  function konto(){if(!zam||!zam.elements.konto)return;var rej=zam.querySelector('input[name=konto]:checked').value==='rej';d.getElementById('rej').hidden=!rej;['h1','h2'].forEach(function(n){zam.elements[n].required=rej;if(!rej)blad(zam.elements[n],false)});hasla()}
  if(zam&&zam.elements.konto){zam.querySelectorAll('input[name=konto]').forEach(function(r){r.addEventListener('change',konto)});['h1','h2'].forEach(function(n){zam.elements[n].addEventListener('input',hasla)});konto();
    var lt=d.getElementById('log-t'),lg=d.getElementById('log');lt.addEventListener('click',function(){lg.hidden=!lg.hidden;lt.setAttribute('aria-expanded',!lg.hidden);if(lg.hidden){blad(zam.elements.le,false);blad(zam.elements.lh,false);d.getElementById('log-k').hidden=true}});
    d.getElementById('log-b').addEventListener('click',function(){var ok=true;['le','lh'].forEach(function(n){var i=zam.elements[n],v=n==='le'?(!!i.value&&i.checkValidity()):!!i.value;blad(i,!v);if(!v)ok=false});d.getElementById('log-k').hidden=!ok})}
  /* kod rabatowy: w podgladzie kazdy kod jest nieprawidlowy */
  var kt=d.getElementById('kod-t');if(kt){var kp=d.getElementById('kod-p');kt.addEventListener('click',function(){kp.hidden=!kp.hidden;kt.setAttribute('aria-expanded',!kp.hidden);if(!kp.hidden)d.getElementById('kod-i').focus()});
    d.getElementById('kod-b').addEventListener('click',function(){var ki=d.getElementById('kod-i'),kk=d.getElementById('kod-k');kk.textContent=ki.value.trim()?'Kod nieprawidłowy.':'Wpisz kod rabatowy.';kk.hidden=false});d.getElementById('kod-i').addEventListener('input',function(){d.getElementById('kod-k').hidden=true})}
  rysuj();
  if(zam&&zam.elements.dok){zam.querySelectorAll('input[name=dok],input[name=fsame]').forEach(function(r){r.addEventListener('change',dokument)});zam.elements.nip.addEventListener('input',nipOk)}
  if(zam)zam.querySelectorAll('input[name=pl]').forEach(function(r){r.addEventListener('change',rysuj)});
  if(zam){d.querySelectorAll('input[name=dost]').forEach(function(r){r.addEventListener('change',function(){var pz=zam.querySelector('input[name=pl][value=przelew]');if(pz)pz.checked=true;dostawa()})});dostawa()}
  /* zamowienie: w podgladzie tylko zapis w sessionStorage i strona potwierdzenia, nic nie jest wysylane */
  /* bledy przy polach zamiast dymkow przegladarki */
  var KOM={h1:'Hasło musi mieć co najmniej 8 znaków.',h2:'Hasła nie są takie same.',le:'Wpisz adres e-mail konta.',lh:'Wpisz hasło.',fn:'Wpisz nazwę firmy.',nip:'Wpisz poprawny NIP: 10 cyfr (myślniki i spacje są dozwolone).',fu:'Wpisz adres firmy.',fk:'Wpisz kod pocztowy firmy.',fm:'Wpisz miejscowość firmy.',n:'Wpisz imię i nazwisko.',t:'Wpisz numer telefonu, zadzwonimy w sprawie dostawy.',e:'Wpisz poprawny adres e-mail, wyślemy na niego potwierdzenie.',u:'Wpisz ulicę i numer.',k:'Wpisz kod pocztowy.',m:'Wpisz miejscowość.'};
  function blad(i,pokaz){var l=i.closest('label'),e=l&&l.querySelector('.err');if(i.type==='checkbox'){l.classList.toggle('bl',pokaz);return}i.classList.toggle('bl',pokaz);if(pokaz&&!e&&l){e=d.createElement('small');e.className='err';e.textContent=KOM[i.name]||'Uzupełnij to pole.';l.appendChild(e)}if(!pokaz&&e)e.remove()}
  function sprawdz(){nipOk();hasla();var pierwszy=null;zam.querySelectorAll('input[required]').forEach(function(i){var ok=i.checkValidity();blad(i,!ok);if(!ok&&!pierwszy)pierwszy=i});if(pierwszy){pierwszy.focus();pierwszy.scrollIntoView({block:'center',behavior:'smooth'})}return !pierwszy}
  if(zam)zam.addEventListener('input',function(e){var i=e.target;if((i.classList.contains('bl')||i.closest('.bl'))&&i.checkValidity()&&(i.value||!i.required))blad(i,false)});
  if(zam)zam.addEventListener('change',function(e){var i=e.target;if(i.type==='checkbox'&&i.required&&i.checked)blad(i,false)});
  if(zam)zam.addEventListener('submit',function(e){e.preventDefault();if(!sprawdz())return
    var k=czytaj(),s=0;k.forEach(function(p){s+=p.cena*p.il});
    var pl=zam.querySelector('input[name=pl]:checked'),f=zam.elements;
    var pr=prow(s,zam),dt=new Date(),p2=function(x){return ('0'+x).slice(-2)};var o={nr:'TREG/'+dt.getFullYear()+p2(dt.getMonth()+1)+p2(dt.getDate())+'/'+String(Math.floor(1000+Math.random()*9000)),przelew:!!(pl&&pl.hasAttribute('data-przelew')),poz:k,suma:s,prow:pr,prown:etyk(pl),pl:pl?pl.parentNode.querySelector('span').firstChild.textContent:'',odb:!!d.querySelector('input[name=dost][value=odbior]:checked')};
    o.konto=!!(f.konto&&zam.querySelector('input[name=konto]:checked').value==='rej');o.uw=(zam.elements.uw&&zam.elements.uw.value.trim())||'';
    if(f.dok){o.fv=zam.querySelector('input[name=dok]:checked').value==='faktura';if(o.fv){var fa=(!o.odb&&f.fsame.checked)?[f.u.value,(f.k.value+' '+f.m.value).trim()]:[f.fu.value,(f.fk.value+' '+f.fm.value).trim()];o.fvd=[f.fn.value,'NIP '+f.nip.value.replace(/[\s-]/g,'')].concat(fa).join(', ')}}o.adr=o.odb?'Sklep TREG, ul. 30 Lipca 2, 17-100 Bielsk Podlaski':[f.n.value,f.u.value,(f.k.value+' '+f.m.value).trim()].join(', ');
    o.plv=pl?pl.value:'';o.plProw=pl&&pl.dataset.prow?pl.dataset.prow:'';o.plStala=pl&&pl.dataset.stala?pl.dataset.stala:'';
    o.n=f.n.value;o.t=f.t.value;o.e=f.e.value;o.fn=f.fn?f.fn.value:'';o.nip=f.nip?f.nip.value.replace(/[\s-]/g,''):'';
    /* klient 30.11 22:36: najpierw podsumowanie; dane formularza zachowane (bez hasel) do powrotu przyciskiem Zmien */
    var stan={};[].forEach.call(zam.elements,function(i){if(!i.name||i.type==='password')return;if(i.type==='radio'){if(i.checked)stan[i.name]=i.value}else if(i.type==='checkbox')stan[i.name]=i.checked;else if(i.type!=='submit'&&i.type!=='button')stan[i.name]=i.value});
    try{sessionStorage.setItem('treg-dane',JSON.stringify({o:o,stan:stan}))}catch(x){}
    location.href=BAZA+'podsumowanie/'});
  /* pasek krokow w koszyku (klient 30.11 22:40): Dostawa / Platnosc / Dane klienta odhaczane w miare wypelniania */
  function postep(){var kr=d.getElementById('kroki2');if(!kr||!zam)return;
    var ok=[!!d.querySelector('input[name=dost]:checked'),!!zam.querySelector('input[name=pl]:checked'),true];
    if(typeof nipOk==='function')nipOk();if(typeof hasla==='function')hasla();
    zam.querySelectorAll('#k-dane input[required],[data-adres] input[required],#fv input[required]').forEach(function(i){if(!i.closest('[hidden]')&&!i.checkValidity())ok[2]=false});
    var akt=ok.indexOf(false);
    kr.querySelectorAll('li').forEach(function(li,j){if(j>2)return;var st=ok[j]?'ok':(j===akt?'on':'');li.className=st;if(st==='on')li.setAttribute('aria-current','step');else li.removeAttribute('aria-current')})}
  if(zam){zam.addEventListener('input',postep);zam.addEventListener('change',postep);d.addEventListener('change',function(e){if(e.target.name==='dost')postep()})}
  /* odtworzenie danych po powrocie z podsumowania */
  if(zam){var dn=null;try{dn=JSON.parse(sessionStorage.getItem('treg-dane')||'null')}catch(x){}
    if(dn&&dn.stan){var st=dn.stan;[].forEach.call(zam.elements,function(i){if(!i.name||!(i.name in st))return;if(i.type==='radio')i.checked=(i.value===st[i.name]);else if(i.type==='checkbox')i.checked=!!st[i.name];else if(i.type!=='password')i.value=st[i.name]});
      dostawa();if(st.pl){var pr2=zam.querySelector('input[name=pl][value="'+st.pl+'"]');if(pr2&&!pr2.closest('[hidden]'))pr2.checked=true}dokument();konto();rysuj()}postep()}
  var ps=d.getElementById('ps');
  if(ps){var dn2=null;try{dn2=JSON.parse(sessionStorage.getItem('treg-dane')||'null')}catch(x){}
    var kk=czytaj();
    if(!dn2||!dn2.o||!kk.length){d.getElementById('ps-pusty').hidden=false}
    else{ps.hidden=false;var o2=dn2.o,s2=0,sr2=0,ul=d.getElementById('ps-lista');
      kk.forEach(function(p){s2+=p.cena*p.il;var st=stara(p);sr2+=(st||p.cena)*p.il;var li=d.createElement('li');li.className='poz';
        li.innerHTML='<img alt="" width="96" height="96"><div class="op"><span class="nz"></span><span class="cj"></span></div><b class="wr"></b>';
        li.querySelector('img').src=p.img;li.querySelector('.nz').textContent=p.nazwa;li.querySelector('.cj').innerHTML=p.il+' szt. x '+zl(p.cena)+(st?'<s>'+zl(st)+'</s>':'');li.querySelector('.wr').innerHTML=zl(p.cena*p.il)+(st?'<s>'+zl(st*p.il)+'</s>':'');ul.appendChild(li)});
      var pr3=o2.plStala?+o2.plStala:(o2.plProw?Math.ceil(Math.round(s2*parseFloat(o2.plProw)*1000)/1000/100):0);
      d.getElementById('ps-suma').textContent=zl(s2);var pss=d.getElementById('ps-suma-st');pss.hidden=!(sr2>s2);pss.textContent=zl(sr2);
      d.getElementById('ps-dost-n').textContent=o2.odb?'Odbiór osobisty':'Dostawa: kurier (przesyłka paletowa)';
      if(pr3){d.getElementById('ps-prow-w').hidden=false;d.getElementById('ps-prow-n').textContent=o2.prown;d.getElementById('ps-prow').textContent=zl(pr3)}
      d.getElementById('ps-dozap').textContent=d.getElementById('ps-dozap-f').textContent=zl(s2+pr3);
      var box=d.getElementById('ps-dane');
      function sek(tyt,linie,href){var s=d.createElement('section');s.className='ps-s';var h=d.createElement('div');h.className='ps-h';var h3=d.createElement('h3');h3.textContent=tyt;var a=d.createElement('a');a.className='zm';a.href=href;a.textContent='Zmień';a.setAttribute('aria-label','Zmień: '+tyt);h.appendChild(h3);h.appendChild(a);s.appendChild(h);
        linie.forEach(function(l){if(!l)return;var pp=d.createElement('p');if(typeof l==='object'){var sm=d.createElement('small');sm.textContent=l.m;pp.appendChild(sm)}else pp.textContent=l;s.appendChild(pp)});box.appendChild(s)}
      var K='../koszyk/#zamowienie';
      sek('Dane do zamówienia',[o2.n,o2.t,o2.e],K);
      sek('Dostawa',o2.odb?['Odbiór osobisty: 0 zł','Sklep TREG, ul. 30 Lipca 2, 17-100 Bielsk Podlaski']:['Kurier: 0 zł, przesyłka paletowa',o2.adr],'../koszyk/');
      sek('Płatność',[o2.pl,{m:pr3?'+ '+zl(pr3)+' ('+o2.prown.charAt(0).toLowerCase()+o2.prown.slice(1)+')':'Bez dodatkowych opłat'}],K);
      sek('Dokument sprzedaży',o2.fv?['Faktura na firmę',o2.fvd]:['Paragon'],K);
      sek('Konto',[o2.konto?'Zakładasz konto (login: '+o2.e+')':'Zakupy bez rejestracji'],K);
      if(o2.uw)sek('Uwagi do zamówienia',[o2.uw],'../koszyk/');
      var pf=d.getElementById('ps-f');
      pf.addEventListener('change',function(e){if(e.target.type==='checkbox'&&e.target.checked)blad(e.target,false)});
      pf.addEventListener('submit',function(e){e.preventDefault();var zg=pf.querySelector('.zg input');
        if(!zg.checked){blad(zg,true);var lz=zg.closest('label'),er=pf.querySelector('.zg-err');if(!er){er=d.createElement('small');er.className='err zg-err';er.textContent='Zaakceptuj regulamin, aby złożyć zamówienie.';lz.insertAdjacentElement('afterend',er)}zg.focus();return}
        var er2=pf.querySelector('.zg-err');if(er2)er2.remove();
        var dt=new Date(),p2=function(x){return ('0'+x).slice(-2)};o2.nr='TREG/'+dt.getFullYear()+p2(dt.getMonth()+1)+p2(dt.getDate())+'/'+String(Math.floor(1000+Math.random()*9000));
        o2.poz=kk;o2.suma=s2;o2.prow=pr3;
        try{sessionStorage.setItem('treg-zam',JSON.stringify(o2));sessionStorage.removeItem('treg-dane')}catch(x){}
        zapisz([]);location.href=BAZA+'zamowienie-przyjete/'})}}
  var lp=d.getElementById('lista-p');
  if(lp){var o=null;try{o=JSON.parse(sessionStorage.getItem('treg-zam')||'null')}catch(x){}
    if(o&&o.poz&&o.poz.length){o.poz.forEach(function(p){var li=d.createElement('li');li.className='poz';li.style.gridTemplateColumns='64px minmax(0,1fr) auto';
        li.innerHTML='<img alt="" width="64" height="64" style="width:64px;height:64px;object-fit:contain"><div class="op"><span class="nz"></span><span class="cj"></span></div><b class="wr"></b>';
        li.querySelector('img').src=p.img;li.querySelector('.nz').textContent=p.nazwa;var st=stara(p);li.querySelector('.cj').innerHTML=p.il+' szt. x '+zl(p.cena)+(st?'<s>'+zl(st)+'</s>':'');li.querySelector('.wr').textContent=zl(p.cena*p.il);lp.appendChild(li)});
      d.getElementById('p-suma').textContent=zl(o.suma);var pn=d.getElementById('p-nr');if(pn&&o.nr)pn.textContent=o.nr;var px=d.getElementById('p-przel');if(px&&o.przelew){px.hidden=false;d.getElementById('p-tyt').textContent='Zamówienie nr '+o.nr;d.getElementById('p-kw').textContent=o.prow?zl2(o.suma+o.prow):zl(o.suma)}if(o.prow){var pt=d.getElementById('p-prow-t');pt.hidden=false;if(o.prown)pt.textContent=o.prown;var pp=d.getElementById('p-prow');pp.hidden=false;pp.textContent=zl2(o.prow)}d.getElementById('p-dozap').textContent=o.prow?zl2(o.suma+o.prow):zl(o.suma);d.getElementById('p-pl').textContent=o.pl||'-';d.getElementById('p-adr').textContent=o.adr||'-';if(o.konto){d.getElementById('p-konto-t').hidden=false;d.getElementById('p-konto').hidden=false}if(o.uw){d.getElementById('p-uw-t').hidden=false;var pu=d.getElementById('p-uw');pu.hidden=false;pu.textContent=o.uw}var pdk=d.getElementById('p-dok');if(pdk)pdk.textContent=o.fv?'Faktura na firmę':'Paragon';if(o.fv&&o.fvd){d.getElementById('p-fv-t').hidden=false;var pf=d.getElementById('p-fv');pf.hidden=false;pf.textContent=o.fvd}if(o.odb){d.getElementById('p-dost').textContent='Odbiór osobisty: 0 zł';var at=d.getElementById('p-adr-t');if(at)at.textContent='Miejsce odbioru'}}
    else{var li=d.createElement('li');li.style.padding='14px 0';li.textContent='Tu pojawi się lista zamówionych produktów. Dodaj produkt do koszyka i złóż zamówienie, żeby zobaczyć przykład.';lp.appendChild(li)}}
})();
