/* Ürün penceresi: herhangi bir sayfada data-u="Ürün adı|Kalem" taşıyan öğeye basınca açılır.
   Sırasıyla: en ucuz fiyat, bütün marketler, fiyat geçmişi, benzer ürünler. Ana sayfadaki arama önerileri de buradadır. */
(function(){const d=document,E=x=>String(x).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';'),N=x=>x.toLocaleString('tr-TR',{minimumFractionDigits:2,maximumFractionDigits:2}),tl=x=>N(x)+' TL';
const kat=x=>String(x).toLocaleLowerCase('tr-TR').replace(/[çğıöşüâîû]/g,c=>'cgiosuaiu'['çğıöşüâîû'.indexOf(c)]),AY='Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık'.split(' '),gun=t=>{const[,m,g]=t.split('-');return +g+' '+AY[m-1]};
const slug=x=>kat(x).replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,''),BIR={kg:'kg',l:'litre',adet:'adet'};
const TAZE=new Set(['Taze meyve','Taze sebze','Domates','Patlıcan','Salatalık','Havuç','Limon','Portakal','Mandalina','Greyfurt','Üzüm','Armut','Ayva','Nar','Kivi']);
let NZ={},V=null,H=null,G=null,EK=null;const M=new Map,al=u=>fetch(u).then(r=>{if(!r.ok)throw 0;return r.json()});
const kel=n=>kat(n).replace(/[^a-z0-9.%]+/g,' ').trim().split(' '),yalin=u=>{const b=new Set(kel(u[4]||''));return kel(u[0]).filter(x=>!/\d/.test(x)&&x.length>2&&!b.has(x)&&!/^(adet|paket|litre|demet|gr|ml|lt)$/.test(x))};
/* ürünün asıl adı: miktardan önceki son kelime ("Starking Elma 1 Kg" -> elma) */
const bas=n=>{const k=kel(n);let i=k.findIndex(x=>/^\d/.test(x));if(i<1)i=k.length;return k[i-1]||''};
function hazirla(L){L.forEach(u=>{const k=u[0]+'|'+u[1];if(!M.has(k))M.set(k,u)})}
const veri=()=>V||(V=al('/fiyat.json').then(x=>{NZ=x.z||{};x.y=new Set((x.y||[]).map(i=>x.u[i]));hazirla(x.u);return x}).catch(e=>{V=null;throw e})),gecmis=()=>G||(G=al('/fiyat_gecmisi.json').then(x=>H=x).catch(()=>{G=null;return null}));
const genis=()=>EK||(EK=al('/ek.json').then(x=>{hazirla(x.u);return x}).catch(()=>{EK=null}));

/* --- benzerler --- */
function benzer(F,u){const w=yalin(u),adet=F.u.filter(x=>x!==u&&x[1]===u[1]&&!F.y.has(x)&&x[3].length);let h='',L=[];
 for(const t of [bas(u[0]),...w.slice().reverse()]){L=adet.filter(x=>kel(x[0]).includes(t));h=t;if(L.length>1)break}
 if(L.length<2){if(TAZE.has(u[1])&&!L.length)return{h:'',L:[]};if(!L.length)L=adet}
 const br=(u[3][0]||[])[3],A=L.filter(x=>x[3][0][3]===br);if(A.length>1)L=A;const ks=new Set(w),p=x=>yalin(x).filter(y=>y!==h&&ks.has(y)).length,bf=x=>Math.min(...x[3].map(f=>f[2]||9e9));
 return{h,L:L.map(x=>[x,TAZE.has(u[1])?0:p(x)]).sort((a,b)=>b[1]-a[1]||bf(a[0])-bf(b[0])||a[0][3][0][1]-b[0][3][0][1]).slice(0,8).map(x=>x[0])}}

/* --- geçmiş --- yalnızca bugün de satan marketler: eski fiyat bugünkü fiyat gibi görünmesin */
const seri=(u,m)=>{const s=H&&H.p[u[0]+'|'+u[1]];return s&&u[3].some(f=>f[0]===m&&!f[4])?s[m]:null};
const onceki=(u,m)=>{const s=seri(u,m);return s&&s.length>1?s[s.length-2][1]:null};
const oran=(a,b)=>{const p=(b/a-1)*100;return `<span class="${p>0?'up':'down'}">%${Math.abs(p).toLocaleString('tr-TR',{maximumFractionDigits:Math.abs(p)<1?1:0})} ${p>0?'arttı':'düştü'}</span>`};
function grafik(u,m){const hep=u[3].map(f=>[f[0],seri(u,f[0])]).filter(x=>x[1]),S=hep.find(x=>x[0]===m);if(!S)return '<p class="u-not">Bu marketin fiyat geçmişi henüz birikmedi.</p>';
 const son=H.d.length-1,s=S[1],bg=gun(H.d[s[0][0]]);if(s.length<2)return `<p class="u-not">${E(m)} fiyatı ${bg} tarihindeki ilk ölçümden beri değişmedi: <b>${tl(s[0][1])}</b></p>`;
 const W=640,Y=230,sol=12,sag=12,ust=34,alt=34,T=H.d.map(x=>+new Date(x+'T00:00')),t0=T[0],t1=T[son]||t0+1,X=i=>sol+(T[i]-t0)/(t1-t0||1)*(W-sol-sag),v=hep.flatMap(x=>x[1].map(y=>y[1]));let lo=Math.min(...v),hi=Math.max(...v);const pay=(hi-lo)*.12||1;lo-=pay;hi+=pay;
 const y=p=>ust+(hi-p)/(hi-lo)*(Y-ust-alt),yol=s=>s.map((a,i)=>(i?`H${X(a[0]).toFixed(1)}V`:`M${X(a[0]).toFixed(1)} `)+y(a[1]).toFixed(1)).join('')+`H${X(son).toFixed(1)}`,en=s.reduce((a,b)=>b[1]<a[1]?b:a),ek=s.reduce((a,b)=>b[1]>a[1]?b:a);
 const yaz=(a,c)=>{const j=s.indexOf(a),x1=X(a[0]),x2=j<s.length-1?X(s[j+1][0]):X(son),cx=Math.max(54,Math.min(W-54,(x1+x2)/2));return `<text x="${cx.toFixed(1)}" y="${(y(a[1])+c).toFixed(1)}" text-anchor="middle" class="u-gt">${tl(a[1])}</text>`};
 return `<svg class="u-g" viewBox="0 0 ${W} ${Y}" role="img" aria-label="${E(m)} fiyatı ${bg} tarihinde ${tl(s[0][1])}, bugün ${tl(s[s.length-1][1])}"><path d="M${sol} ${Y-alt+8}H${W-sag}" class="u-ek"/>${hep.filter(x=>x[0]!==m).map(x=>`<path d="${yol(x[1])}" class="u-di"/>`).join('')}<path d="${yol(s)}" class="u-as"/><circle cx="${X(son)}" cy="${y(s[s.length-1][1])}" r="6" class="u-nk"/>${yaz(ek,-11)}${yaz(en,22)}<text x="${sol}" y="${Y-6}" class="u-gx">${gun(H.d[0])}</text><text x="${W-sag}" y="${Y-6}" text-anchor="end" class="u-gx">bugün</text></svg>${hep.length>1?'<p class="u-ac">Kalın çizgi seçili market, ince çizgiler diğerleri.</p>':''}`}
/* seçili marketin ilk ölçümden bugüne değişimi ve indirimli olup olmadığı */
const nrm=(u,m)=>{const z=NZ[u[0]+'|'+u[1]];return z&&z[m]};
function ozet(u,m){const f=u[3].find(x=>x[0]===m),s=seri(u,m),z=nrm(u,m);if(!s||!f)return '';const a=s[0][1],b=f[1],t=gun(H.d[s[0][0]]);
 return `<p class="u-oz">${Math.abs(b/a-1)<.0005?`${E(m)} fiyatı ${t} gününden beri ${s.length>1?'değişip aynı yere döndü':'aynı'}: <b>${tl(b)}</b>`:`${E(m)} fiyatı ${t} gününden beri <b>${oran(a,b)}</b>: ${tl(a)} iken ${tl(b)}`}.${z?b<z?` Şu an indirimde, normal fiyatı <b>${tl(z)}</b>.`:` Şu an her zamankinden pahalı, normal fiyatı <b>${tl(z)}</b>.`:''}</p>`}
function degisim(u){const L=[];u[3].forEach(f=>{const s=seri(u,f[0]);if(s)for(let i=1;i<s.length;i++)L.push([s[i][0],f[0],s[i-1][1],s[i][1]])});L.sort((a,b)=>b[0]-a[0]);
 return L.length?`<table class="u-dt"><tr><th>Tarih</th><th>Market</th><th>Önce</th><th>Sonra</th></tr>${L.slice(0,10).map(x=>`<tr><td>${gun(H.d[x[0]])}</td><td>${E(x[1])}</td><td>${tl(x[2])}</td><td>${tl(x[3])} <small>${oran(x[2],x[3])}</small></td></tr>`).join('')}</table>`:''}

/* --- pencere --- */
let P=null,YIGIN=[];
function kur(){P=d.createElement('dialog');P.className='urn';P.setAttribute('aria-labelledby','u-ad');P.innerHTML='<div class="u-ust"><button type="button" class="u-geri" hidden>Geri</button><button type="button" class="u-x" aria-label="Kapat">×</button></div><div class="u-ic"></div>';d.body.append(P);
 P.querySelector('.u-x').onclick=kapat;P.querySelector('.u-geri').onclick=()=>{YIGIN.pop();const y=YIGIN[YIGIN.length-1];y&&ciz(y[0],y[1])};
 P.addEventListener('cancel',e=>{e.preventDefault();kapat()});P.addEventListener('click',e=>{if(e.target===P)return kapat();const m=e.target.closest('[data-mk]');if(m)secili(m.dataset.mk);const k=e.target.closest('[data-kars]');if(k&&window.karsilastir){const u=k.dataset.kars;kapat();setTimeout(()=>window.karsilastir(u),60)}})}
function kapat(){if(!P||!P.open)return;P.close();YIGIN=[];d.documentElement.classList.remove('u-acik');if(history.state&&history.state.urun)history.back()}
addEventListener('popstate',()=>{if(P&&P.open){P.close();YIGIN=[];d.documentElement.classList.remove('u-acik')}});
let SU=null;
function secili(m){P.querySelectorAll('.u-mk [data-mk]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mk===m));const oz=P.querySelector('#u-oz');if(oz)oz.innerHTML=ozet(SU,m);const g=P.querySelector('#u-gr');if(g)g.innerHTML=`<p class="u-kim"><b>${E(m)}</b></p>`+grafik(SU,m);
 }
async function ac(k,m){if(!P)kur();const F=await veri();let u=M.get(k);if(!u){await genis();u=M.get(k)}if(!u)return false;await gecmis();YIGIN.push([k,m]);
 if(!P.open){history.pushState({urun:1},'');P.showModal();d.documentElement.classList.add('u-acik')}ciz(k,m,F);try{window.gtag&&gtag('event','view_item',{item_name:u[0]})}catch(e){}return true}
async function ciz(k,m){const F=await veri(),u=SU=M.get(k),f=u[3],en=f[0],pa=f[f.length-1],fk=pa[1]-en[1],b=benzer(F,u);m=m&&f.some(x=>x[0]===m)?m:en[0];
 const ayni=f.filter(x=>x[1]-en[1]<.005).map(x=>x[0]),v=window.Liste&&Liste.var(k),taze=TAZE.has(u[1]),SY=new Set(F.k||[]);
 const sat=x=>{const o=onceki(u,x[0]),s=seri(u,x[0]),yeni=s&&s.length>1&&s[s.length-1][0]===H.d.length-1;return `<li><button type="button" data-mk="${E(x[0])}" aria-pressed="false"><span>${E(x[0])}${x[4]?`<small>${x[4].split('-').reverse().join('.')} tarihli fişten</small>`:o?`<small>${yeni?'bugün':gun(H.d[s[s.length-1][0]])} ${oran(o,x[1])}</small>`:s?'<small>fiyatı değişmedi</small>':''}${nrm(u,x[0])>x[1]?`<small>indirimde, normali ${tl(nrm(u,x[0]))}</small>`:''}</span><b${x[1]-en[1]<.005&&f.length>1?' class="et"':''}>${tl(x[1])}</b></button></li>`};
 P.querySelector('.u-geri').hidden=YIGIN.length<2;
 P.querySelector('.u-ic').innerHTML=`<h2 id="u-ad">${E(u[0])}</h2><div class="u-en"><span class="et">${tl(en[1])}</span><p>${f.length>1?`En ucuz: <b>${E(ayni.slice(0,3).join(', '))}</b>`:`Yalnızca <b>${E(en[0])}</b> fiyatı var`}${en[2]&&BIR[en[3]]&&Math.abs(en[2]-en[1])>.01?`<br>${tl(en[2])} / ${BIR[en[3]]}`:''}${fk>.004?`<br>En pahalısından ${tl(fk)} ucuz`:''}</p></div><div id="u-oz" aria-live="polite"></div>
<div class="u-dg"><button class="ekle yz${v?' on':''}" type="button" aria-pressed="${!!v}" data-l="${E(k)}" data-p="${en[1]}">${v?'✓ Listende':'+ Listeme ekle'}</button>${window.karsilastir&&H&&H.p[k]?`<button type="button" class="u-kr" data-kars="${E(k)}">Başka ürünle karşılaştır</button>`:''}</div>
<h3>Hangi markette kaça?</h3><ul class="u-mk">${f.map(sat).join('')}</ul>${f.length>1&&pa[1]>=2*en[1]?'<p class="u-uy">Marketler arasında fark büyük. Kampanya ya da şube farkı olabilir, almadan önce raf fiyatına bak.</p>':''}
${H&&H.p[k]?`<h3>Fiyat geçmişi</h3><div id="u-gr"></div>${degisim(u)}`:''}
${b.L.length?`<h3>${taze&&b.h?'Diğer çeşitler':'Benzer ürünler'}</h3><ul class="u-bz">${b.L.map(x=>`<li><button type="button" data-u="${E(x[0]+'|'+x[1])}"><span>${E(x[0])}<small>${E(x[3][0][0])}${!taze&&x[3][0][2]&&BIR[x[3][0][3]]?', '+tl(x[3][0][2])+' / '+BIR[x[3][0][3]]:''}</small></span><b>${tl(x[3][0][1])}</b></button></li>`).join('')}</ul>`:''}
<p class="u-son">${gun(F.d)} fiyatları, İstanbul Kadıköy çevresi.${SY.has(u[1])?` <a href="/urun/${slug(u[1])}/">${E(u[1])} sayfası</a>`:''}</p>`;
 P.scrollTop=0;secili(m)}
d.addEventListener('click',e=>{const a=e.target.closest('[data-u]');if(!a||e.ctrlKey||e.metaKey||e.shiftKey||e.button||e.target.closest('.ekle'))return;e.preventDefault();const g=()=>{if(a.href)location.href=a.href};ac(a.dataset.u,a.dataset.m).then(o=>o||g()).catch(g)});
['pointerenter','touchstart','focusin'].forEach(t=>d.addEventListener(t,e=>{if(e.target.closest&&e.target.closest('[data-u]')){veri().catch(()=>{});gecmis()}},{passive:true,capture:true}));
window.Urun={ac,bas};

/* --- arama önerileri --- */
const f=d.querySelector('form.ara'),q=f&&f.querySelector('input[type=search]');if(q){const K=d.createElement('div');K.className='oner';K.hidden=true;f.append(K);let w;
 const fk_=u=>{const s=seri(u,u[3][0][0]);if(!s||s.length<2)return '';const a=s[0][1],b=u[3][0][1];return Math.abs(b/a-1)<.005?'':`<small>${oran(a,b)}</small>`},kpt=()=>{K.hidden=true},yap=async()=>{const t=kat(q.value.trim()),p=t.split(/\s+/).filter(Boolean);if(t.length<2)return kpt();const F=await veri().catch(()=>null);if(!F||kat(q.value.trim())!==t)return;
  const L=[],HV=F.u.filter(u=>!F.y.has(u)),tara=A=>{for(const u of A){const a=' '+kel(u[0]).join(' ')+' ',i=kat(u[1]);if(!p.every(x=>a.includes(' '+x)||(' '+i).includes(' '+x)))continue;L.push([u,(i===t||bas(u[0])===p[p.length-1]?0:p.every(x=>a.includes(' '+x+' '))?1:2)])}};tara(HV);if(L.length<4&&t.length>2){const G2=await genis();if(kat(q.value.trim())!==t)return;if(G2)tara(G2.u)}await gecmis();if(kat(q.value.trim())!==t)return;
  L.sort((a,b)=>a[1]-b[1]||b[0][3].length-a[0][3].length||a[0][3][0][1]-b[0][3][0][1]);
  K.innerHTML=L.length?L.slice(0,6).map(([u])=>`<button type="button" data-u="${E(u[0]+'|'+u[1])}"><span>${E(u[0])}<small>${u[3].length>1?u[3].length+' markette, en ucuz '+E(u[3][0][0]):E(u[3][0][0])}</small></span><span class="oner-f"><b>${tl(u[3][0][1])}</b>${fk_(u)}</span></button>`).join('')+(L.length>6?`<button type="submit" class="oner-h">${L.length} sonucun hepsini gör</button>`:''):'<p>Bu adla ürün bulamadık. Daha kısa yazmayı dene, örneğin yalnızca "peynir".</p>';K.hidden=false};
 q.addEventListener('focus',()=>{veri().catch(()=>{});yap()});q.addEventListener('input',()=>{clearTimeout(w);w=setTimeout(yap,120)});
 q.addEventListener('keydown',e=>{if(e.key==='Escape')kpt();if(e.key==='ArrowDown'&&!K.hidden){e.preventDefault();const b=K.querySelector('button');b&&b.focus()}});
 K.addEventListener('keydown',e=>{const b=d.activeElement;if(e.key==='ArrowDown'&&b.nextElementSibling){e.preventDefault();b.nextElementSibling.focus()}if(e.key==='ArrowUp'){e.preventDefault();(b.previousElementSibling||q).focus()}if(e.key==='Escape'){kpt();q.focus()}});
 d.addEventListener('click',e=>{if(!f.contains(e.target)||e.target.closest('[data-u]'))kpt()})}
})();
