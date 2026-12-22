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
 else if(m=s.match(/\b(demet|adet|bag)\b/)){b=['adet',1];s=s.replace(m[0],' ')}
 return {b,k:[...new Set((s.match(/%?\d+(?:\.\d+)?|[a-z]+/g)||[]).filter(w=>w.length>1&&!DOLGU.has(w)).map(KOK))]}}
function hazirla(U,E){const df={},N=U.length;const L=U.concat(E||[]).map((u,i)=>{const c=coz(u[0]);c.k.forEach(w=>df[w]=(df[w]||0)+1);return {e:i>=N,ad:u[0],ka:u[1],kk:coz(u[1]).k,f:u[3],m:coz(u[4]||'').k,...c}});const mar=new Set(L.flatMap(u=>u.m.slice(0,1)));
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
// Muadil: aynı türden başka marka. Gramaj farklıysa birim fiyattan fişteki gramaja çevrilir.
const OZEL=['organik','glutensiz','laktozsuz','bebek','light','diyet','bio','vegan','sekersiz','cocuk','kedi','kopek'].map(KOK);
const KARSI={havlu:['kagit','mendil','islak','losyon'],tava:['somon','balik','dondurulmus','yogurt','bazlama','kaymak','pizza'],kulot:['emici','mesane','bebek','hasta'],cikolata:['gofret','biskuvi','dondurma','sos','krema'],muz:['sut','dondurma','kefir'],elma:['cay','sirke','sut'],limon:['cay','soda','deterjan','kolonya'],et:['bulyon'],top:['kabak','kavun'],sabun:['bulasik'],krem:['peynir','santi','karamel']};
const ters=(T,q,u)=>T.some(k=>Object.keys(KARSI).some(a=>KOK(a)==k&&KARSI[a].some(y=>{const z=KOK(y);return u.k.some(w=>w.startsWith(z))&&!q.some(w=>w.startsWith(z))})));
const icer=(L,k)=>L.some(y=>y==k||(k.length>4&&y.length>4&&(y.startsWith(k)||k.startsWith(y))));
function muadil(V,x){const q=coz(x.ad),b=x.tartili?['g',1000]:q.b;let T=coz(x.tur||'').k.filter(k=>!/\d/.test(k));
 if(!T.length){const K=[...new Set(V.L.filter(u=>!u.e).map(u=>u.ka))].map(a=>[a,coz(a).k]).filter(a=>a[1].length&&a[1].every(k=>icer(q.k,k))).sort((a,b)=>b[1].length-a[1].length);if(!K.length)return null;T=K[0][1]}
 const bir=x.tutar/x.adet,makul=u=>{const o=u.f[0][1]*(b&&u.b?b[1]/u.b[1]:1)/bir;return !(bir>0)||(b?o<3&&o>.25:o<2&&o>.4)};
 const bul=(T,e)=>V.L.filter(u=>u.e==e&&(b?u.b&&u.b[0]==b[0]&&(!x.tartili||u.b[1]==1000):true)&&(T.every(k=>icer(u.k,k))||(!e&&T.every(k=>icer(u.kk,k))))&&makul(u)&&!ters(T,q.k,u)&&OZEL.every(o=>!u.k.includes(o)||q.k.includes(o)));
 const cok=C=>{const S={};C.forEach(u=>S[u.ka]=(S[u.ka]||0)+1);const k=Object.entries(S).sort((a,b)=>b[1]-a[1])[0];return k?C.filter(u=>u.ka==k[0]):C};
 let C=[],ka='';for(;T.length;T=T.slice(1)){const A=cok(bul(T,false)),B=cok(bul(T,true));C=A.concat(B);if(C.length){ka=C[0].ka;break}}
 if(!C.length)return null;
 const M={};C.forEach(u=>{const o=b?u.b[1]/b[1]:1,uy=o>=.5&&o<=2?0:1;u.f.forEach(f=>{const p=f[1]/o,m=M[f[0]];if(!m||uy<m.uy||(uy==m.uy&&p<m.p))M[f[0]]={uy,p:Math.round(p*100)/100,ad:u.ad,t:f[4]||'',il:f[5]||'',cev:b?Math.abs(o-1)>.03:2}})});
 return {ka,M}}
// Her market için: varsa aynısı, yoksa muadili. Dönen: [market, fiyat, muadil mi, ürün adı, gramaj çevrildi mi]
function fiyatlar(V,x,u){const F={},bir=x.tutar/x.adet;if(u)u.f.forEach(f=>F[f[0]]=[f[0],f[1],0,u.ad,0,f[4]||'',f[5]||'']);
 const m=muadil(V,x);if(m)Object.entries(m.M).forEach(([a,y])=>{const yalin=x.tartili&&!coz(x.ad).k.some(k=>V.mar.has(k))?0:1;const orta=u?u.f[Math.floor(u.f.length/2)][1]:bir;if(!F[a]&&!(orta>0&&(y.p/orta>3||y.p/orta<.25)))F[a]=[a,y.p,yalin,y.ad,+y.cev,y.t,y.il]});
 return Object.values(F).sort((a,b)=>a[2]-b[2]||a[1]-b[1])}   // ilk sıra: aynısının en ucuzu, hiç yoksa muadilin en ucuzu
function eslestir(V,F){return F.urunler.map(x=>{const adet=+x.adet>0?+x.adet:1,tutar=+x.tutar||0,tartili=!!x.tartili,a=ara(V,{ad:x.ad,tartili});
 const s={ad:x.ad,tur:x.tur||'',adet,tutar,tartili,aday:a.map(y=>y[1]),sec:a.length&&a[0][0]>=ESIK?0:-1};
 if(s.sec==0&&tutar>0){const orta=a[0][1].f[Math.floor(a[0][1].f.length/2)][1]*adet;if(tutar/orta>3.5||tutar/orta<.28)s.sec=-1}
 s.mu=fiyatlar(V,s,null);if(s.sec<0&&s.mu.length)s.sec=-2;return s})}
const fy=(V,s)=>s.sec>=0?fiyatlar(V,s,s.aday[s.sec]):s.sec==-2?s.mu:[];
function hesap(V,S){const E=S.filter(s=>s.sec!=-1),M={};let ode=0,en=0,mu=0;
 E.forEach(s=>{const f=fy(V,s);if(s.sec==-2)mu++;ode+=s.tutar;en+=f[0][1]*s.adet;f.forEach(y=>{const m=M[y[0]]=M[y[0]]||{ad:y[0],n:0,mu:0,t:0,o:0};m.n++;m.mu+=y[2];m.t+=y[1]*s.adet;m.o+=s.tutar})});
 return {n:E.length,mu,ode,en,M:Object.values(M).sort((a,b)=>(b.n>=E.length*.7)-(a.n>=E.length*.7)||(a.t/a.o)-(b.t/b.o))}}
g.fisTest={fiyatlar,muadil,fy,coz,hazirla,ara,eslestir,hesap};
const $=i=>document.getElementById(i),e=x=>String(x).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';'),tl=x=>x.toLocaleString('tr-TR',{minimumFractionDigits:2,maximumFractionDigits:2})+' TL';
let onizle='';const RESIM={};let sonResim=null;
async function kucult(f){const u=URL.createObjectURL(f);try{const i=await new Promise((r,j)=>{const i=new Image;i.onload=()=>r(i);i.onerror=j;i.src=u});
 const k=Math.min(1,2200/Math.max(i.width,i.height)),c=document.createElement('canvas');c.width=i.width*k;c.height=i.height*k;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.drawImage(i,0,0,c.width,c.height);
 const o=document.createElement('canvas'),z=240/i.width;o.width=240;o.height=Math.min(420,i.height*z);o.getContext('2d').drawImage(i,0,0,240,i.height*z);onizle=o.toDataURL('image/jpeg',.6);
 sonResim=c;
 return c.toDataURL('image/jpeg',.82).split(',')[1]}finally{URL.revokeObjectURL(u)}}
const HATA={anahtar:'Fiş okuma henüz açılmadı. Kısa süre sonra tekrar dene.',dolu:'Bugünkü ücretsiz fiş okuma hakkı doldu. Yarın tekrar dene.',okunamadi:'Fiş okunamadı. Fişi düz bir zemine koyup daha yakından ve ışıklı bir yerde çek.',buyuk:'Fotoğraf çok büyük. Daha küçük bir dosya dene.'};
const IL='Adana,Adıyaman,Afyonkarahisar,Ağrı,Aksaray,Amasya,Ankara,Antalya,Ardahan,Artvin,Aydın,Balıkesir,Bartın,Batman,Bayburt,Bilecik,Bingöl,Bitlis,Bolu,Burdur,Bursa,Çanakkale,Çankırı,Çorum,Denizli,Diyarbakır,Düzce,Edirne,Elazığ,Erzincan,Erzurum,Eskişehir,Gaziantep,Giresun,Gümüşhane,Hakkari,Hatay,Iğdır,Isparta,İstanbul,İzmir,Kahramanmaraş,Karabük,Karaman,Kars,Kastamonu,Kayseri,Kırıkkale,Kırklareli,Kırşehir,Kilis,Kocaeli,Konya,Kütahya,Malatya,Manisa,Mardin,Mersin,Muğla,Muş,Nevşehir,Niğde,Ordu,Osmaniye,Rize,Sakarya,Samsun,Siirt,Sinop,Sivas,Şanlıurfa,Şırnak,Tekirdağ,Tokat,Trabzon,Tunceli,Uşak,Van,Yalova,Yozgat,Zonguldak'.split(',');
let form=null; // sepet yeniden çizilince yazılanlar kaybolmasın
function yayin(K,id,r,h){const x=g.fisDepo.liste().find(y=>y.id==id)||{};
 if(form&&form.id==id){K.replaceWith(form.el);form.h=h;return}
 K.className='yk';K.innerHTML=x.y?'<h2>Fişin yayın sırasında</h2><p>Onaylandıktan sonra <a href="/fisler/">yayınlanan fişler</a> sayfasında görünür. <button type="button" class="lnk" id="ykal">Yayından kaldır</button></p>':`<h2>Fişini yayınlayalım mı?</h2><p>Başkaları görsün, yorum yapsın: aynı ürünleri kim nerede kaça almış? Adın yalnızca baş harfiyle yazılır.</p><label class="rz"><input type="checkbox" id="yi"><span><b>Fişimi yayınlayabilirsiniz.</b> Fişimin fotoğrafı ve içindekiler herkese açık yayınlansın.</span></label><form id="yf" class="cf" hidden></form>`;
 form={id,el:K,h};
 const al=$('ykal');if(al){al.onclick=async()=>{al.disabled=true;const q=await uyeCagir(g.fisRelay,{action:'yayinKaldir',id}).catch(()=>({}));if(q.tamam){const L=g.fisDepo.liste();L.forEach(y=>{if(y.id==id)delete y.y});g.fisDepo.yaz('fisler',L);form=null;yayin(K,id,r,h)}else al.disabled=false};return}
 $('yi').onchange=ev=>{const f=$('yf');f.hidden=!ev.target.checked;if(!ev.target.checked||f.innerHTML)return;
  f.innerHTML=`<div class="yr"><div><b>Görünmesini istemediğin yerleri karala</b><p class="kucuk">Kart numarası, ad, telefon, adres gibi bilgilerin üzerinden parmağınla veya fareyle geç.</p><canvas id="yc"></canvas><p class="fisy"><button type="button" class="lnk" id="yg">Karalamayı geri al</button></p><label id="ys" hidden>Fişin fotoğrafını yeniden seç<input type="file" accept="image/*" id="yd"></label></div><div><label>Adının baş harfi<input name="harf" maxlength="1" required autocomplete="off"></label><label>Hitap<select name="hitap"><option value="">Yazılmasın</option><option>Hanım</option><option>Bey</option></select></label><label>Şehir<select name="sehir" required><option value="">Seç</option>${IL.map(a=>`<option${a==(g.fisDepo.oku('fisIl','')||'')?' selected':''}>${a}</option>`).join('')}</select></label><label>Notun (isteğe bağlı)<textarea name="not" maxlength="280" rows="3" placeholder="Bu alışveriş için ne düşünüyorsun?"></textarea></label><p class="kucuk">Fişin önce bize gelir, onaylandıktan sonra yayınlanır. İstediğin zaman "Son fişlerin" bölümünden kaldırabilirsin.</p><button type="submit">Yayına gönder</button><p id="yn" role="status"></p></div></div>`;
  const c=$('yc'),X=c.getContext('2d');let kaynak=null,cz=[],su=null;
  const ciz=()=>{X.drawImage(kaynak,0,0,c.width,c.height);X.strokeStyle='#111';X.lineCap=X.lineJoin='round';X.lineWidth=c.width*.055;cz.forEach(p=>{X.beginPath();X.moveTo(p[0][0],p[0][1]);p.forEach(n=>X.lineTo(n[0],n[1]+.1));X.stroke()})};
  const kur=k=>{kaynak=k;const z=Math.min(1,1000/k.width,2400/k.height);c.width=k.width*z;c.height=k.height*z;cz=[];ciz();$('ys').hidden=true;c.hidden=false};
  if(RESIM[id])kur(RESIM[id]);else{c.hidden=true;$('ys').hidden=false;$('yd').onchange=async v=>{try{await kucult(v.target.files[0]);kur(sonResim)}catch(_){$('yn').textContent='Bu dosya açılamadı.'}}}
  const yer=v=>{const b=c.getBoundingClientRect();return[(v.clientX-b.left)*c.width/b.width,(v.clientY-b.top)*c.height/b.height]};
  c.onpointerdown=v=>{v.preventDefault();c.setPointerCapture(v.pointerId);su=[yer(v)];cz.push(su);ciz()};c.onpointermove=v=>{if(su){su.push(yer(v));ciz()}};c.onpointerup=c.onpointercancel=()=>su=null;$('yg').onclick=()=>{cz.pop();if(kaynak)ciz()};
  f.onsubmit=async v=>{v.preventDefault();const s=$('yn'),b=f.querySelector('[type=submit]');if(!kaynak){s.textContent='Fişin fotoğrafını seç.';return}b.disabled=true;s.textContent='Gönderiliyor...';const h=form.h;
   const q=await uyeCagir(g.fisRelay,{action:'yayinla',id,izin:true,harf:f.harf.value,hitap:f.hitap.value,sehir:f.sehir.value,not:f.not.value,img:c.toDataURL('image/jpeg',.72).split(',')[1],ozet:{odenen:h.ode,en:h.en,enMarket:'',adet:h.n}}).catch(()=>({hata:1}));
   if(q.tamam||q.hata=='var'){const L=g.fisDepo.liste();L.forEach(y=>{if(y.id==id)y.y=1});g.fisDepo.yaz('fisler',L);form=null;yayin(K,id,r,h);return}
   b.disabled=false;s.textContent={eski:'Bu fişin süresi doldu. Yayınlamak için fişi yeniden okut.',eksik:'Baş harfini ve şehrini kontrol et.',cok:'Şu an çok istek var, biraz sonra tekrar dene.',resim:'Fotoğraf gönderilemedi. Biraz sonra tekrar dene.'}[q.hata]||'Gönderilemedi. Biraz sonra tekrar dene.'}}}
function anlat(V,r,S){const t=S.reduce((a,s)=>a+s.tutar,0),p=[...S].sort((a,b)=>b.tutar-a.tutar),AY='Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık'.split(' ');const d=/^\d{4}-\d\d-\d\d$/.test(r.tarih)?r.tarih.split('-'):0;
 let o=`${d?+d[2]+' '+AY[d[1]-1]+' '+d[0]+' tarihinde ':''}${r.market?r.market+' marketinden ':''}${S.length} ürün almışsın, toplam ${tl(+r.toplam||t)}. `;if(p.length>2){const u=p.slice(0,3),k=u.reduce((a,s)=>a+s.tutar,0);o+=`En çok parayı ${u.map(s=>s.ad+' ('+tl(s.tutar)+')').join(', ')} için ödemişsin. Bu üçü fişin %${Math.round(k/t*100)} kadarı. `}
 const f=S.filter(s=>s.sec!=-1).map(s=>[s,s.tutar-fy(V,s)[0][1]*s.adet]).sort((a,b)=>b[1]-a[1])[0];if(f&&f[1]>1){const m=fy(V,f[0])[0];o+=`En büyük fark ${f[0].ad} ürününde: bugün ${m[0]} marketinde ${m[2]?'muadili ('+m[3]+')':'aynısı'} ${tl(f[1])} daha ucuz.`}return o}
g.fisTest.anlat=anlat;
g.fisKur=function(RELAY){g.fisRelay=RELAY;let V=null,mesgul=false;const say=t=>$('fs').textContent=t;
 // bekleme ekranı: fişin kendisi, tarama çizgisi, gerçek adımlar ve geçen süre
 const IP=['Kısaltılmış ürün adları açılıyor.','Adet, gramaj ve tutarlar ayrılıyor.','Satır indirimleri hesaba katılıyor.','Ürünlerin toplamı fişin toplamıyla karşılaştırılıyor.'];
 const D=g.fisDepo;let cikis=false;
 // sayfadan çıkarken yarım kalan istekler hata sayılmasın, bekleyen fiş silinmesin
 ['pagehide','beforeunload'].forEach(x=>addEventListener(x,()=>cikis=true));addEventListener('pageshow',v=>{cikis=false;if(v.persisted&&D.bekleyen())location.reload()});
 const bekle=(u,T)=>{const k=$('fb');T=T||Date.now();k.hidden=false;$('uk').hidden=true;document.querySelector('.fisy').hidden=true;
  k.innerHTML=`<div class="ff">${u?`<img src="${u}" alt="Yüklediğin fiş">`:''}<i></i></div><div class="fa"><h2>Fişin analiz ediliyor</h2><p role="status">${window.fisDevam?'<b>Lütfen bekle,</b> genelde 10 ila 30 saniye sürer. Fotoğraf gönderildikten sonra sayfadan çıkarsan sonuç kaybolmaz, döndüğünde burada bulursun.':'<b>Lütfen sayfadan ayrılma,</b> genelde 10 ila 30 saniye sürer.'}</p><ol><li class="su">Fotoğraf hazırlanıyor</li><li>Yapay zeka fişi okuyor</li><li>Market fiyatlarıyla karşılaştırılıyor</li></ol><div class="fp"><i></i></div><p class="fi"><span></span><b>0 sn</b></p>${window.Notification&&Notification.permission=='default'?'<button type="button" class="lnk" id="fhb">Hazır olunca bana bildir</button>':''}</div>`;const hb=$('fhb');if(hb)hb.onclick=async()=>{try{const z=await Notification.requestPermission();hb.outerHTML=z=='granted'?'<p class="kucuk">Tamam, başka sekmeye geçersen haber vereceğiz.</p>':''}catch(_){hb.remove()}};
  const li=[...k.querySelectorAll('li')],cub=k.querySelector('.fp i'),ip=k.querySelector('.fi span'),sn=k.querySelector('.fi b');
  const t=setInterval(()=>{const g=(Date.now()-T)/1000;cub.style.width=Math.min(94,100*(1-Math.exp(-g/14)))+'%';sn.textContent=Math.floor(g)+' sn';ip.textContent=g>35?'Biraz uzun sürdü, fiş bir kez daha okunuyor.':IP[Math.floor(g/4)%IP.length]},250);
  k.scrollIntoView({behavior:'smooth',block:'center'});
  return {adim:n=>li.forEach((x,m)=>x.className=m<n?'ok':m==n?'su':''),bitti:async ok=>{clearInterval(t);if(ok){li.forEach(x=>x.className='ok');cub.style.width='100%';await new Promise(r=>setTimeout(r,450))}k.hidden=true;k.innerHTML='';$('uk').hidden=ok;document.querySelector('.fisy').hidden=false}}};
 const kimlik=()=>crypto.randomUUID?crypto.randomUUID():'10000000-1000-4000-8000-100000000000'.replace(/[018]/g,c=>(c^crypto.getRandomValues(new Uint8Array(1))[0]&15>>c/4).toString(16));
 const fiyatlar=async()=>{if(V)return V;const [d,k]=await Promise.all([fetch('/fiyat.json').then(x=>x.json()),fetch('/ek.json').then(x=>x.json()).catch(()=>({u:[]}))]);V=hazirla(d.u,k.u);V.d=d.d;return V};
 const sorgula=async(id,t)=>{for(;;){await new Promise(r=>setTimeout(r,3000));let r;try{r=await D.sor(RELAY,id)}catch(_){if(Date.now()-t>15e4)throw 0;continue}if(r.bekle||(r.hata=='yok'&&Date.now()-t<6e4)){if(Date.now()-t>24e4)throw 0;continue}return r}};
 const goster=async(x)=>{await fiyatlar();g.fisGoster(V,x.r,x.id);liste();$('fs').scrollIntoView({behavior:'smooth',block:'start'})};
 // iş: yeni yükleme ya da yarım kalan okumayı sürdürme
 const calis=async(B,id,al)=>{let ok=false,mes='';mesgul=true;
  try{B.adim(1);const [r]=await Promise.all([al(),fiyatlar()]);
   if(r.hata||!r.urunler||!r.urunler.length){mes=HATA[r.hata]||HATA.okunamadi;return}
   D.ekle(id,r);D.haber(1);B.adim(2);await new Promise(x=>setTimeout(x,500));await B.bitti(true);ok=true;await goster({id,r})}
  catch(_){if(!cikis)await new Promise(r=>setTimeout(r,300));mes='Bağlantı kurulamadı. Biraz sonra tekrar dene.'}
  finally{if(cikis)return;if(!ok){D.yaz('fisBekle',null);D.haber(0);await B.bitti(false);say(mes);$('fs').scrollIntoView({behavior:'smooth',block:'center'})}mesgul=false}};
 const yukle=async f=>{if(!f||mesgul)return;mesgul=true;$('fo').innerHTML='';say('');const u=URL.createObjectURL(f),B=bekle(u),id=kimlik(),t=Date.now();let b;
  $('fc').value=$('fd').value='';
  try{b=await kucult(f)}catch(_){await B.bitti(false);say('Bu dosya açılamadı. JPG veya PNG bir fotoğraf dene.');mesgul=false;return}
  RESIM[id]=sonResim;D.yaz('fisBekle',{id,t,k:onizle});const rz=$('frz');
  await calis(B,id,()=>fetch(RELAY,{method:'POST',body:JSON.stringify({action:'fis',s:'enflasyonmetre.online',img:b,id,resim:!!(rz&&rz.checked),sehir:($('fil')||{}).value||''})}).then(x=>x.json()).catch(v=>{if(!window.fisDevam)throw v;return sorgula(id,t)}));URL.revokeObjectURL(u)};
 const liste=()=>{const L=D.liste(),k=$('son');k.hidden=!L.length;if(!L.length){k.innerHTML='';return}
  k.innerHTML=`<h2>Son fişlerin</h2><p class="kucuk">Bu cihazda, bu tarayıcıda saklanır. Tarayıcı verilerini silersen kaybolur.${uyeOturum()?'':' Kalıcı olsun istersen <a href="/hesabim/#uye">ücretsiz üye ol</a>.'}</p>`+L.map((x,i)=>`<div class="sf"><span><b>${e(x.r.market||'Market')}</b><small>${/^\d{4}-\d\d-\d\d$/.test(x.r.tarih)?x.r.tarih.split('-').reverse().join('.')+', ':''}${x.r.urunler.length} ürün${x.k?', hesabında kayıtlı':''}</small></span><strong>${tl(+x.r.toplam||x.r.urunler.reduce((a,u)=>a+u.tutar,0))}</strong><button class="btn" data-a="${i}">Aç</button><button class="lnk" data-s="${i}">Sil</button></div>`).join('');
  k.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>goster(L[b.dataset.a]));
  k.querySelectorAll('[data-s]').forEach(b=>b.onclick=async()=>{const x=L[b.dataset.s];b.disabled=true;await fetch(RELAY,{method:'POST',body:JSON.stringify({s:'enflasyonmetre.online',action:'fisUnut',id:x.id})}).catch(()=>{});D.yaz('fisler',D.liste().filter(y=>y.id!=x.id));liste()})};
 g.fisListe=liste;liste();
 const yarim=D.bekleyen();if(yarim)calis(bekle(yarim.k,yarim.t),yarim.id,()=>sorgula(yarim.id,yarim.t));
 else if(location.hash=='#son'&&D.liste()[0])goster(D.liste()[0]);
 const il=$('fil');if(il){il.innerHTML='<option value="">Seçmek istemiyorum</option>'+IL.map(a=>`<option>${a}</option>`).join('');il.value=D.oku('fisIl','')||'';il.onchange=()=>D.yaz('fisIl',il.value||null)}
 $('fc').onchange=$('fd').onchange=ev=>yukle(ev.target.files[0])};
g.fisKayit=(r,S)=>{const bug=new Date().toLocaleDateString('sv');return {market:r.market||'Market',tarih:/^\d{4}-\d\d-\d\d$/.test(r.tarih)&&r.tarih<=bug?r.tarih:bug,toplam:+r.toplam||S.reduce((a,s)=>a+s.tutar,0),u:S.map(s=>[s.ad,s.adet,s.tartili?1:0,s.tutar,s.sec>=0?s.aday[s.sec].ad:'',s.tur])}};
g.fisGoster=function(V,r,id){form=null;const S=eslestir(V,r),isaret=()=>{const D=g.fisDepo,L=D.liste();L.forEach(x=>{if(x.id==id)x.k=1});D.yaz('fisler',L);if(g.fisListe)g.fisListe()};
 const kaydet=async()=>{const f=g.fisKayit(r,S);
  if(!uyeOturum()){try{sessionStorage.setItem('fis',JSON.stringify({...f,yid:id}))}catch(_){}location.href='/hesabim/';return}
  $('fk').disabled=true;$('fkd').textContent='Kaydediliyor...';const c=await uyeCagir(g.fisRelay,{action:'fisKaydet',fis:f}).catch(()=>({hata:1}));if(c.hata){$('fk').disabled=false;$('fkd').textContent=uyeHata(c.hata);return}isaret();$('fkd').innerHTML='Kaydedildi. <a href="/hesabim/">Fişlerim ve harcamalarım</a>'};
 const ciz=()=>{const h=hesap(V,S),yok=S.filter(s=>s.sec==-1),tam=S.reduce((a,s)=>a+s.tutar,0);
  $('fs').textContent=`Fişte ${S.length} ürün okundu. ${h.n-h.mu?`${h.n-h.mu} tanesinin aynısı`:''}${h.n-h.mu&&h.mu?', ':''}${h.mu?`${h.mu} tanesinin muadili`:''}${h.n?' bulundu.':'Karşılaştırılacak ürün bulunamadı.'}`;let o=`<h2>Ne aldın?</h2><p>${e(anlat(V,r,S))}</p><p class="fisy"><button class="btn" id="fk">Fişi kaydet ve takip et</button></p><p id="fkd" class="kucuk" role="status">Kaydedince harcama trendini, en çok aldıklarını ve fiyat uyarılarını görürsün. Ücretsiz üyelik ister.</p>`;const yk='<div id="yk"></div>';
  if(h.n){const iyi=h.M.filter(m=>m.n>=h.n*.7),t=iyi[0]||h.M[0],k=t.o-t.t;
   o+=`<div class="fisk"><div><small>Bu ${h.n} ürüne ödediğin</small><b>${tl(h.ode)}</b></div><div><small>En uygun tek market: ${e(t.ad)}</small><b>${tl(t.t)}</b><small>${t.n==h.n?'':`${t.n} ürün için, sen ${tl(t.o)} ödedin. `}${k>.005?tl(k)+' daha ucuz':k<-.005?tl(-k)+' daha pahalı':'aynı tutar'}</small></div><div><small>Her birini en ucuz marketten alsaydın</small><b>${tl(h.en)}</b><small>${h.ode-h.en>.005?tl(h.ode-h.en)+' daha ucuz':h.en-h.ode>.005?'Sen '+tl(h.en-h.ode)+' daha ucuza almışsın':'Zaten en uygun fiyata almışsın'}</small></div></div>`;
   o+='<h2>Aynı sepet marketlerde kaça?</h2><table><tr><th>Market</th><th>Ürün</th><th>Tutar</th><th>Fark</th></tr>'+h.M.map(m=>`<tr><td>${e(m.ad)}</td><td>${m.n} / ${h.n}${m.mu?`<br><small>${m.mu} muadil</small>`:''}</td><td>${tl(m.t)}<br><small>sen ${tl(m.o)}</small></td><td><b class="${m.t<m.o-.005?'down':m.t>m.o+.005?'up':''}">${m.t<m.o-.005?tl(m.o-m.t)+' ucuz':m.t>m.o+.005?tl(m.t-m.o)+' pahalı':'aynı'}</b></td></tr>`).join('')+'</table><p class="kucuk">Markette aynı marka varsa onun fiyatı, yoksa aynı türden en ucuz muadili alınır. Muadilin gramajı farklıysa fiyatı fişteki gramaja çevrilir. Marka ve kalite farkı olabilir.</p>'}
  o+=yk+'<h2>Ürün ürün</h2><p>Yanlış eşleşen varsa listeden doğrusunu seç.</p><div class="fisu">'+S.map((s,i)=>{const L=fy(V,s),f=L[0],mu=L.find(y=>y[2]),u=f;
   return `<div class="${u?'':'yok'}"><p><b>${e(s.ad)}</b> <small>${s.adet!=1?s.adet.toLocaleString('tr-TR')+(s.tartili?' kg, ':' adet, '):''}fişte ${tl(s.tutar)}</small></p>${s.aday.length||s.mu.length?`<select data-i="${i}" aria-label="${e(s.ad)} için eşleşen ürün">${s.mu.length?`<option value="-2"${s.sec==-2?' selected':''}>Muadilleriyle karşılaştır</option>`:''}${s.aday.map((a,j)=>`<option value="${j}"${j==s.sec?' selected':''}>${e(a.ad)}</option>`).join('')}<option value="-1"${s.sec==-1?' selected':''}>Hiçbiri, hesaba katma</option></select>`:''}${u?`<p>En ucuz ${e(f[0])}: <b>${tl(f[1]*s.adet)}</b>${f[2]?` <span class="mu">muadil</span><br><small>${e(f[3])}${f[4]==2?', fişte gramaj yazmıyor, farklı olabilir':f[4]?', fişteki gramaja çevrildi':''}</small>`:''}</p><details><summary>Bütün marketler</summary><ul>${[...L].sort((a,b)=>a[1]-b[1]).map(y=>`<li>${e(y[0])}: <b>${tl(y[1]*s.adet)}</b>${y[2]?` <small>muadil: ${e(y[3])}</small>`:''}${y[5]?` <small>${y[5].split('-').reverse().join('.')} tarihli fişten${y[6]?', '+e(y[6]):''}</small>`:''}</li>`).join('')}</ul></details>`:'<p>Aynısı da muadili de listemizde yok, hesaba katılmadı</p>'}</div>`}).join('')+'</div>';
  if(yok.length)o+=`<p>Hesaba katılmayan ${yok.length} ürünün fişteki tutarı ${tl(yok.reduce((a,s)=>a+s.tutar,0))}.</p>`;
  if(r.toplam&&Math.abs(r.toplam-tam)>Math.max(1,.02*r.toplam))o+=`<p class="kucuk">Okunan ürünlerin toplamı ${tl(tam)}, fişte yazan toplam ${tl(+r.toplam)}. Bazı satırlar yanlış okunmuş olabilir.</p>`;
  const g_=r.tarih&&/^\d{4}-\d\d-\d\d$/.test(r.tarih)?Math.round((new Date(V.d)-new Date(r.tarih))/864e5):0;
  if(g_>7)o+=`<p class="kucuk">Fiş ${g_} gün önceye ait. Karşılaştırma bugünkü fiyatlarla yapıldığı için aradaki fark zamdan da kaynaklanabilir.</p>`;
  $('fo').innerHTML=o;$('fk').onclick=kaydet;if(window.fisYayin&&id)yayin($('yk'),id,r,h);$('fo').querySelectorAll('select').forEach(x=>x.onchange=()=>{S[x.dataset.i].sec=+x.value;ciz()})};ciz()};
})(typeof window=='undefined'?globalThis:window);
