(function(g){
const TR={'ç':'c','ğ':'g','ı':'i','ö':'o','ş':'s','ü':'u','â':'a','î':'i','û':'u'};
const nor=s=>String(s||'').toLocaleLowerCase('tr-TR').replace(/spaghetti/g,'spagetti').replace(/[çğıöşüâîû]/g,c=>TR[c]).replace(/(\d),(\d)/g,'$1.$2');
const BR={kg:['g',1000],gr:['g',1],g:['g',1],lt:['ml',1000],l:['ml',1000],litre:['ml',1000],ml:['ml',1],cl:['ml',10]};
const DOLGU=new Set('adet paket uht pet sise kutu ve urun li lu lik luk'.split(' '));
const KOK=w=>w.length>4?w.replace(/(lari|leri|lar|ler|si|su|i|u)$/,''):w;
function coz(ad){let s=nor(ad),b=null,m;
 if(m=s.match(/(\d+)\s*x\s*(\d+(?:\.\d+)?)\s*(kg|gr|g|litre|lt|l|ml|cl)\b/)){b=[BR[m[3]][0],m[1]*m[2]*BR[m[3]][1]];s=s.replace(m[0],' ')}
 else if(m=s.match(/(\d+(?:\.\d+)?)\s*(kg|gr|g|litre|lt|l|ml|cl)\b/)){b=[BR[m[2]][0],m[1]*BR[m[2]][1]];s=s.replace(m[0],' ')}
 else if(m=s.match(/(\d+)\s*('?l[iu]\b|adet)/)){b=['adet',+m[1]];s=s.replace(m[0],' ')}
 return {b,k:[...new Set((s.match(/%?\d+(?:\.\d+)?|[a-z]+/g)||[]).filter(w=>w.length>1&&!DOLGU.has(w)).map(KOK))]}}
function hazirla(U){const df={};const L=U.map(u=>{const c=coz(u[0]);c.k.forEach(w=>df[w]=(df[w]||0)+1);return {ad:u[0],f:u[3],m:coz(u[4]||'').k,...c}});const mar=new Set(L.flatMap(u=>u.m.slice(0,1)));
 const w=t=>Math.log(1+L.length/(1+(df[t]||0)));return {L,w,mar}}
function ara(V,x){// x: {ad, tartili}
 const q=coz(x.ad);if(!q.k.length)return [];const R=[];
 for(const u of V.L){let o=0,t=0,z=0;
  for(const k of q.k){const a=V.w(k);t+=a;if(u.k.includes(k))o+=a;else if(k.length>3&&u.k.some(y=>y.length>3&&(y.startsWith(k)||k.startsWith(y))))o+=a*.85}
  if(!o)continue;for(const k of u.k)if(!q.k.includes(k)&&!q.k.some(y=>y.length>3&&k.length>3&&(y.startsWith(k)||k.startsWith(y))))z+=V.w(k);
  let p=2*o/(t+o+z);
  if(u.m.length){if(!u.m.some(y=>q.k.includes(y)))p*=.55}else if(q.k.some(y=>V.mar.has(y)&&!u.k.includes(y)))p*=.7;
  if(x.tartili&&!(u.b&&u.b[0]=='g'&&u.b[1]==1000))p*=.4;
  if(q.b&&u.b){if(q.b[0]!=u.b[0]||Math.abs(q.b[1]-u.b[1])>.03*u.b[1]){if(x.tartili&&u.b[0]=='g'&&u.b[1]==1000);else p*=.45}}
  else if(!x.tartili)p*=.85;
  R.push([p,u])}
 return R.sort((a,b)=>b[0]-a[0]).slice(0,5)}
const ESIK=.66;
function eslestir(V,F){return F.urunler.map(x=>{const adet=+x.adet>0?+x.adet:1,tutar=+x.tutar||0,tartili=!!x.tartili,a=ara(V,{ad:x.ad,tartili});
 const s={ad:x.ad,adet,tutar,tartili,aday:a.map(y=>y[1]),sec:a.length&&a[0][0]>=ESIK?0:-1};
 if(s.sec==0&&tutar>0){const orta=a[0][1].f[Math.floor(a[0][1].f.length/2)][1]*adet;if(tutar/orta>3.5||tutar/orta<.28)s.sec=-1}return s})}
function hesap(S){const E=S.filter(s=>s.sec>=0),M={};let ode=0,en=0;
 E.forEach(s=>{const f=s.aday[s.sec].f;ode+=s.tutar;en+=Math.min(...f.map(y=>y[1]))*s.adet;f.forEach(y=>{const m=M[y[0]]=M[y[0]]||{ad:y[0],n:0,t:0,o:0};m.n++;m.t+=y[1]*s.adet;m.o+=s.tutar})});
 return {n:E.length,ode,en,M:Object.values(M).sort((a,b)=>(b.n>=E.length/2)-(a.n>=E.length/2)||(a.t/a.o)-(b.t/b.o))}}
g.fisTest={coz,hazirla,ara,eslestir,hesap};
const $=i=>document.getElementById(i),e=x=>String(x).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';'),tl=x=>x.toLocaleString('tr-TR',{minimumFractionDigits:2,maximumFractionDigits:2})+' TL';
async function kucult(f){const u=URL.createObjectURL(f);try{const i=await new Promise((r,j)=>{const i=new Image;i.onload=()=>r(i);i.onerror=j;i.src=u});
 const k=Math.min(1,2200/Math.max(i.width,i.height)),c=document.createElement('canvas');c.width=i.width*k;c.height=i.height*k;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.drawImage(i,0,0,c.width,c.height);
 return c.toDataURL('image/jpeg',.82).split(',')[1]}finally{URL.revokeObjectURL(u)}}
const HATA={anahtar:'Fiş okuma henüz açılmadı. Kısa süre sonra tekrar dene.',dolu:'Bugünkü ücretsiz fiş okuma hakkı doldu. Yarın tekrar dene.',okunamadi:'Fiş okunamadı. Fişi düz bir zemine koyup daha yakından ve ışıklı bir yerde çek.',buyuk:'Fotoğraf çok büyük. Daha küçük bir dosya dene.'};
function anlat(r,S){const t=S.reduce((a,s)=>a+s.tutar,0),p=[...S].sort((a,b)=>b.tutar-a.tutar),AY='Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık'.split(' ');const d=/^\d{4}-\d\d-\d\d$/.test(r.tarih)?r.tarih.split('-'):0;
 let o=`${d?+d[2]+' '+AY[d[1]-1]+' '+d[0]+' tarihinde ':''}${r.market?r.market+' marketinden ':''}${S.length} ürün almışsın, toplam ${tl(+r.toplam||t)}. `;if(p.length>2){const u=p.slice(0,3),k=u.reduce((a,s)=>a+s.tutar,0);o+=`En çok parayı ${u.map(s=>s.ad+' ('+tl(s.tutar)+')').join(', ')} için ödemişsin. Bu üçü fişin %${Math.round(k/t*100)} kadarı. `}
 const f=S.filter(s=>s.sec>=0).map(s=>[s,s.tutar-Math.min(...s.aday[s.sec].f.map(y=>y[1]))*s.adet]).sort((a,b)=>b[1]-a[1])[0];if(f&&f[1]>1){const m=f[0].aday[f[0].sec].f.reduce((a,b)=>b[1]<a[1]?b:a);o+=`En büyük fark ${f[0].ad} ürününde: bugün ${m[0]} marketinde ${tl(f[1])} daha ucuz.`}return o}
g.fisTest.anlat=anlat;
g.fisKur=function(RELAY){g.fisRelay=RELAY;let V=null,mesgul=false;const say=t=>$('fs').textContent=t;
 const yukle=async f=>{if(!f||mesgul)return;mesgul=true;$('fo').innerHTML='';
  try{let b;say('Fotoğraf hazırlanıyor...');try{b=await kucult(f)}catch(_){say('Bu dosya açılamadı. JPG veya PNG bir fotoğraf dene.');return}
   say('Fiş okunuyor, 10 ila 30 saniye sürebilir...');
   const [r,d]=await Promise.all([fetch(RELAY,{method:'POST',body:JSON.stringify({action:'fis',s:'enflasyonmetre.online',img:b})}).then(x=>x.json()),V||fetch('/fiyat.json').then(x=>x.json())]);
   if(d.u){V=hazirla(d.u);V.d=d.d}
   if(r.hata||!r.urunler||!r.urunler.length){say(HATA[r.hata]||HATA.okunamadi);return}
   g.fisGoster(V,r)}catch(_){say('Bağlantı kurulamadı. Biraz sonra tekrar dene.')}finally{mesgul=false;$('fc').value=$('fd').value=''}};
 $('fc').onchange=$('fd').onchange=ev=>yukle(ev.target.files[0])};
g.fisGoster=function(V,r){const S=eslestir(V,r);
 const kaydet=async()=>{const bug=new Date().toLocaleDateString('sv'),f={market:r.market||'Market',tarih:/^\d{4}-\d\d-\d\d$/.test(r.tarih)&&r.tarih<=bug?r.tarih:bug,toplam:+r.toplam||S.reduce((a,s)=>a+s.tutar,0),u:S.map(s=>[s.ad,s.adet,s.tartili?1:0,s.tutar,s.sec>=0?s.aday[s.sec].ad:''])};
  if(!uyeOturum()){try{sessionStorage.setItem('fis',JSON.stringify(f))}catch(_){}location.href='/hesabim/';return}
  $('fk').disabled=true;$('fkd').textContent='Kaydediliyor...';const c=await uyeCagir(g.fisRelay,{action:'fisKaydet',fis:f}).catch(()=>({hata:1}));if(c.hata){$('fk').disabled=false;$('fkd').textContent=uyeHata(c.hata);return}$('fkd').innerHTML='Kaydedildi. <a href="/hesabim/">Fişlerim ve harcamalarım</a>'};
 const ciz=()=>{const h=hesap(S),yok=S.filter(s=>s.sec<0),tam=S.reduce((a,s)=>a+s.tutar,0);
  $('fs').textContent=`Fişte ${S.length} ürün okundu, ${h.n} tanesi listemizde bulundu.`;let o=`<h2>Ne aldın?</h2><p>${e(anlat(r,S))}</p><p class="fisy"><button class="btn" id="fk">Fişi kaydet ve takip et</button></p><p id="fkd" class="kucuk" role="status">Kaydedince harcama trendini, en çok aldıklarını ve fiyat uyarılarını görürsün. Ücretsiz üyelik ister.</p>`;
  if(h.n){const iyi=h.M.filter(m=>m.n>=h.n/2),t=iyi[0]||h.M[0],k=t.o-t.t;
   o+=`<div class="fisk"><div><small>Bu ${h.n} ürüne ödediğin</small><b>${tl(h.ode)}</b></div><div><small>En uygun tek market: ${e(t.ad)}</small><b>${tl(t.t)}</b><small>${t.n==h.n?'':`${t.n} ürün için, sen ${tl(t.o)} ödedin. `}${k>.005?tl(k)+' daha ucuz':k<-.005?tl(-k)+' daha pahalı':'aynı tutar'}</small></div><div><small>Her birini en ucuz marketten alsaydın</small><b>${tl(h.en)}</b><small>${h.ode-h.en>.005?tl(h.ode-h.en)+' daha ucuz':h.en-h.ode>.005?'Sen '+tl(h.en-h.ode)+' daha ucuza almışsın':'Zaten en uygun fiyata almışsın'}</small></div></div>`;
   o+='<h2>Aynı sepet marketlerde kaça?</h2><table><tr><th>Market</th><th>Ürün</th><th>Tutar</th><th>Fark</th></tr>'+h.M.map(m=>`<tr><td>${e(m.ad)}</td><td>${m.n} / ${h.n}</td><td>${tl(m.t)}<br><small>sen ${tl(m.o)}</small></td><td><b class="${m.t<m.o-.005?'down':m.t>m.o+.005?'up':''}">${m.t<m.o-.005?tl(m.o-m.t)+' ucuz':m.t>m.o+.005?tl(m.t-m.o)+' pahalı':'aynı'}</b></td></tr>`).join('')+'</table><p class="kucuk">Her satır yalnızca o markette bulunan ürünleri karşılaştırır.</p>'}
  o+='<h2>Ürün ürün</h2><p>Yanlış eşleşen varsa listeden doğrusunu seç.</p><div class="fisu">'+S.map((s,i)=>{const u=s.sec>=0?s.aday[s.sec]:null,f=u&&u.f.reduce((a,b)=>b[1]<a[1]?b:a);
   return `<div class="${u?'':'yok'}"><p><b>${e(s.ad)}</b> <small>${s.adet!=1?s.adet.toLocaleString('tr-TR')+(s.tartili?' kg, ':' adet, '):''}fişte ${tl(s.tutar)}</small></p>${s.aday.length?`<select data-i="${i}" aria-label="${e(s.ad)} için eşleşen ürün">${s.aday.map((a,j)=>`<option value="${j}"${j==s.sec?' selected':''}>${e(a.ad)}</option>`).join('')}<option value="-1"${u?'':' selected'}>Hiçbiri, hesaba katma</option></select>`:''}<p>${u?`En ucuz ${e(f[0])}: <b>${tl(f[1]*s.adet)}</b>`:'Listemizde yok, hesaba katılmadı'}</p></div>`}).join('')+'</div>';
  if(yok.length)o+=`<p>Hesaba katılmayan ${yok.length} ürünün fişteki tutarı ${tl(yok.reduce((a,s)=>a+s.tutar,0))}.</p>`;
  if(r.toplam&&Math.abs(r.toplam-tam)>Math.max(1,.02*r.toplam))o+=`<p class="kucuk">Okunan ürünlerin toplamı ${tl(tam)}, fişte yazan toplam ${tl(+r.toplam)}. Bazı satırlar yanlış okunmuş olabilir.</p>`;
  const g_=r.tarih&&/^\d{4}-\d\d-\d\d$/.test(r.tarih)?Math.round((new Date(V.d)-new Date(r.tarih))/864e5):0;
  if(g_>7)o+=`<p class="kucuk">Fiş ${g_} gün önceye ait. Karşılaştırma bugünkü fiyatlarla yapıldığı için aradaki fark zamdan da kaynaklanabilir.</p>`;
  $('fo').innerHTML=o;$('fk').onclick=kaydet;$('fo').querySelectorAll('select').forEach(x=>x.onchange=()=>{S[x.dataset.i].sec=+x.value;ciz()})};ciz()};
})(typeof window=='undefined'?globalThis:window);
