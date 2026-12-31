/* İstanbul trafiği: canlı değer ve geçmiş doğrudan İBB'den, ilçe ve köprü geçmişi bizim arşivden. */
(function(){
var B='https://tkmservices.ibb.gov.tr/web/api/TrafficData/',K=document.getElementById('trf'),A=window.TRF,R=K?K.dataset.r:A.r,$=function(s){return K.querySelector(s)};
var G=['Pazartesi','Salı','Çarşamba','Perşembe','Cuma','Cumartesi','Pazar'],TIP=K?JSON.parse(K.dataset.tip):[],H={},son=null,ars=null;
function al(u){return fetch(u).then(function(r){if(!r.ok)throw 0;return r.json()})}
function gun(s){return (new Date(s.slice(0,10)+'T12:00:00Z').getUTCDay()+6)%7}
function dk(s){return Date.UTC(+s.slice(0,4),s.slice(5,7)-1,+s.slice(8,10),+s.slice(11,13),+s.slice(14,16))/6e4}
function iki(n){return (n<10?'0':'')+n}
function tsaat(m){var d=new Date(m*6e4);return iki(d.getUTCHours())+'.'+iki(d.getUTCMinutes())}
function tgun(m){var d=new Date(m*6e4);return d.getUTCDate()+' '+['Oca','Şub','Mar','Nis','May','Haz','Tem','Ağu','Eyl','Eki','Kas','Ara'][d.getUTCMonth()]}
function renk(v){return v>=70?'#8f0004':v>=50?'#c20006':v>=30?'#b45309':'#0a7a43'}
function ad(v){return v>=70?'çok yoğun':v>=50?'yoğun':v>=30?'orta':'açık'}
/* çizgi grafik: P=[[dakika,değer]], ikinci çizgi (olağan) isteğe bağlı */
function cizgi(E,P,o){if(P.length<2){E.innerHTML='<p class="u-not">'+(o.bos||'Veri henüz yok.')+'</p>';return}
  var W=Math.max(300,Math.round(E.clientWidth)),Y=W<600?210:270,sl=34,sg=10,us=12,al=26,a=P[0][0],b=P[P.length-1][0],ust=o.ust||100;
  var x=function(m){return sl+(m-a)/(b-a||1)*(W-sl-sg)},y=function(v){return us+(1-v/ust)*(Y-us-al)};
  var yol=function(D,bo){var s='',on=null;D.forEach(function(p){s+=(on===null||p[0]-on>(bo||o.ara||90)?'M':'L')+x(p[0]).toFixed(1)+' '+y(p[1]).toFixed(1);on=p[0]});return s};
  var s='<svg viewBox="0 0 '+W+' '+Y+'" width="'+W+'" height="'+Y+'" role="img" aria-label="'+o.ad+'">';
  for(var i=0;i<=4;i++){var v=ust*i/4;s+='<path d="M'+sl+' '+y(v)+'H'+(W-sg)+'" stroke="#e4e4e7"/><text x="'+(sl-7)+'" y="'+(y(v)+4)+'" text-anchor="end">'+Math.round(v)+'</text>'}
  var n=W<600?4:8;for(i=0;i<=n;i++){var m=a+(b-a)*i/n;s+='<text x="'+x(m)+'" y="'+(Y-6)+'" text-anchor="'+(i?i===n?'end':'middle':'start')+'">'+(o.gun?tgun(m):tsaat(m))+'</text>'}
  if(o.ol)s+='<path d="'+yol(o.ol,o.gunluk?4320:200)+'" fill="none" stroke="#8a8b92" stroke-width="2" stroke-dasharray="5 5"/>';
  s+='<path d="'+yol(P)+'" fill="none" stroke="#dc0005" stroke-width="2.4" stroke-linejoin="round"/><g class="im_" style="display:none"><path stroke="#1d1d1f" stroke-width="1"/><circle r="4.5" fill="#dc0005" stroke="#fff" stroke-width="2"/></g></svg><p class="tr_ip" aria-live="off"></p>';
  E.innerHTML=s;var S=E.querySelector('svg'),g=E.querySelector('.im_'),ip=E.querySelector('.tr_ip'),yz=function(p){ip.textContent=tgun(p[0])+(o.gunluk?': en yoğun saat %'+p[1]+', gün ortalaması %'+p[3]:' '+tsaat(p[0])+': %'+p[1])};yz(P[P.length-1]);
  S.onpointermove=S.onpointerdown=function(e){var r=S.getBoundingClientRect(),m=a+((e.clientX-r.left)/r.width*W-sl)/(W-sl-sg)*(b-a),p=P.reduce(function(q,c){return Math.abs(c[0]-m)<Math.abs(q[0]-m)?c:q});g.style.display='';g.firstChild.setAttribute('d','M'+x(p[0])+' '+us+'V'+(Y-al));g.lastChild.setAttribute('cx',x(p[0]));g.lastChild.setAttribute('cy',y(p[1]));yz(p)};
  S.onpointerleave=function(){g.style.display='none';yz(P[P.length-1])}}
function dizi(j){return j.map(function(x){return [dk(x.TrafficIndexDate),x.TrafficIndex,x.TrafficIndexDate]}).sort(function(a,b){return a[0]-b[0]})}
/* saatlik kayıttan gün gün: en yoğun saat ve 24 saatin ortalaması; eksik günler (20 saatten az) çizilmez */
function gunler(P){var G={},S=[];P.forEach(function(p){var g=p[2].slice(0,10);if(!G[g]){G[g]=[];S.push(g)}G[g].push(p[1])});return S.filter(function(g){return G[g].length>=20}).map(function(g){var L=G[g];return [dk(g+'T12:00'),Math.max.apply(0,L),g,Math.round(L.reduce(function(a,b){return a+b})/L.length)]})}
var YAZI={g:'Kırmızı çizgi gerçekleşen, kesik gri çizgi o gün ve saat için olağan yoğunluk.',a:'Saat saat yoğunluk. Tepeler akşam zirveleri, dipler gece.',y:'Kırmızı çizgi her günün en yoğun saati, kesik gri çizgi o günün 24 saatlik ortalaması. Gece boş geçtiği için ortalama hep daha düşüktür.'};YAZI.h=YAZI.g;
function genel(t){K.querySelectorAll('[data-a]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.a===t)});var E=$('#tr-g'),u={g:'1/5M',h:'7/H',a:'28/H',y:'365/H'}[t];
  (H[t]?Promise.resolve(H[t]):al(B+'v1/TrafficIndexHistory/'+u).then(dizi)).then(function(P){if(t==='y'&&!H[t])P=gunler(P);H[t]=P;
    var ol=t==='g'||t==='h'?P.filter(function(p,i){return t==='h'||i%6===0||i===P.length-1}).map(function(p){var s=+p[2].slice(11,13),d=p[2].slice(14,16)/60,w=gun(p[2]),n=s===23?TIP[(w+1)%7][0]:TIP[w][s+1];return [p[0],TIP[w][s]*(1-d)+n*d]}):t==='y'?P.map(function(p){return [p[0],p[3]]}):null;
    cizgi(E,P,{ad:'İstanbul trafik yoğunluğu',ol:ol,gun:t!=='g',gunluk:t==='y',ara:t==='y'?4320:t==='g'?30:180});$('#tr-ol').textContent=YAZI[t]}).catch(function(){E.innerHTML='<p class="u-not">İBB verisi şu an alınamadı. Servis yalnızca Türkiye\'den açılıyor; VPN açıksa kapatıp dene.</p>'})}
/* harita dosyası: ilçe ve yapıların yol parçaları */
var HR=fetch(K?K.dataset.h:A.h).then(function(r){return r.text()}).then(function(t){var b=t.trim().split('\n#\n'),S=[],n36=function(s){return parseInt(s,36)};
  var I=b[0].split('\n').map(function(l){var k=l.indexOf(':'),L=[];l.slice(k+1).split(' ').forEach(function(p){var c=/^(\w+)\.(\w+)(\+?)$/.exec(p),s=n36(c[1]),u=n36(c[2]);L.push([s,u]);if(c[3])L.push([s+10000,u])});L.forEach(function(p){S.push(p[0])});return {ad:l.slice(0,k),L:L}});
  var Y=b[1].split('\n').map(function(l){var p=l.split(';');return {ad:p[0],t:p[1],L:p[2].split(' ').map(function(q){var c=/^(\w+)([<>])(\w+)$/.exec(q);return [n36(c[1]),n36(c[3]),c[2]]})}});return {I:I,Y:Y,S:S}});
function hesap(L,D){var t=0,yg=0,h=0,ht=0;L.forEach(function(p){var x=D[p[0]];if(!x||!x.C)return;t+=p[1];if(x.C>=4)yg+=p[1];if(x.V>0){h+=x.V*p[1];ht+=p[1]}});return t?[Math.round(yg/t*100),ht?Math.round(h/ht):-1]:[-1,-1]}
var SB=['Serbest','Açık','Akıcı','Yoğun','Çok yoğun'];
function durum(L,D){var t=0,s=0;L.forEach(function(p){var x=D[p[0]];if(x&&x.C){t+=p[1];s+=x.C*p[1]}});return t?Math.round(s/t):0}
function yerel(){return Promise.all([HR,al(B+'v4/SegmentData'),al(B+'v1/TrafficIndex_Sc1_Cont')]).then(function(z){var m=z[0],D={};z[1].Data.forEach(function(x){D[x.S]=x});son={m:m,D:D};
  var tr=function(s){return s.toLocaleLowerCase('tr').replace(/(^|\s)\S/g,function(c){return c.toLocaleUpperCase('tr')})};
  var I=m.I.map(function(i,k){var r=hesap(i.L,D);return {k:k,ad:tr(i.ad),y:r[0],h:r[1]}}),Y=m.Y.map(function(i,k){var r=hesap(i.L,D);return {k:k,ad:i.ad,t:i.t,y:r[0],h:r[1],d:durum(i.L,D),L:i.L}});
  $('#tr-i').innerHTML=I.filter(function(x){return x.y>=0}).sort(function(a,b){return b.y-a.y||a.h-b.h}).map(function(x){return '<button type="button" data-g="d'+x.k+'"><span>'+x.ad+'</span><i><u style="width:'+Math.max(1,x.y)+'%"></u></i><b>%'+x.y+'</b><small>'+(x.h>0?x.h+' km/sa':'')+'</small></button>'}).join('');
  var kop=Y.slice(0,4).map(function(x){var f=function(o){var L=x.L.filter(function(p){return p[2]===o}),d=durum(L,D),h=hesap(L,D)[1];return '<span>'+(o==='>'?'Anadolu yönü':'Avrupa yönü')+' <b class="c'+d+'">'+(SB[d-1]||'veri yok')+'</b> '+(h>0?h+' km/sa':'')+'</span>'};return '<button type="button" data-g="y'+x.k+'"><strong>'+x.ad+'</strong>'+f('>')+f('<')+'</button>'}).join('');$('#tr-b').innerHTML=kop;
  var A={k:'Diğer köprüler',t:'Tüneller',v:'Viyadükler',j:'Kavşaklar'};$('#tr-y').innerHTML=['j','k','t','v'].map(function(t){var L=Y.slice(4).filter(function(x){return x.t===t&&x.d}).sort(function(a,b){return b.d-a.d||a.h-b.h});return L.length?'<h3>'+A[t]+'</h3><div class="yp_">'+L.map(function(x){return '<button type="button" data-g="y'+x.k+'"><span>'+x.ad+'</span><b class="c'+x.d+'">'+SB[x.d-1]+'</b><small>'+(x.h>0?x.h+' km/sa':'')+'</small></button>'}).join('')+'</div>':''}).join('');
  $('#tr-s').textContent=z[1].Date.slice(11,16).replace(':','.');
  gonder(m,D,z[2]);}).catch(function(){$('#tr-i').innerHTML=$('#tr-b').innerHTML='<p class="u-not">İlçe ve köprü bilgisi şu an alınamadı.</p>'})}
/* her yol parçası iki karakter: 3 bit durum + 8 bit hız */
var CH='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
function ham(S,D){return S.map(function(s){var x=D[s]||{},n=((x.C||0)&7)*256+Math.max(0,Math.min(255,x.V||0));return CH[n>>6]+CH[n&63]}).join('')}
function kayit(m,D,t){var s=function(L){return [].concat.apply([],L.map(function(x){return hesap(x.L,D)}))};return {is:'trafik',i:[t.TI,t.TI_Av,t.TI_An].map(Math.round),d:s(m.I),y:s(m.Y),h:ham(m.S,D)}}
function yolla(q){return fetch(R,{method:'POST',body:JSON.stringify(q)}).then(function(r){return r.json()})}
function gonder(m,D,t){try{if(navigator.webdriver||!R)return;var an=Date.now();if(an-(+localStorage.getItem('trfG')||0)<84e4)return;localStorage.setItem('trfG',an);yolla(kayit(m,D,t)).catch(function(){})}catch(e){}}
/* başka sayfalarda: bu dilimin kaydı yoksa sessizce bir kez kaydet */
if(!K){yolla({is:'trafik',sor:1}).then(function(c){if(!c.bos)return;return Promise.all([HR,al(B+'v4/SegmentData'),al(B+'v1/TrafficIndex_Sc1_Cont')]).then(function(z){var D={};z[1].Data.forEach(function(x){D[x.S]=x});return yolla(kayit(z[0],D,z[2]))})}).catch(function(){});return}
function gecmis(kod){var E=$('#tr-p'),d=kod[0]==='d',n=+kod.slice(1),ad=d?son.m.I[n].ad:son.m.Y[n].ad;K.querySelectorAll('[data-g]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.g===kod)});
  $('#tr-pk').hidden=false;$('#tr-pa').textContent=(d?ad.toLocaleLowerCase('tr').replace(/^\S/,function(c){return c.toLocaleUpperCase('tr')}):ad)+': yoğun yolların payı';E.innerHTML='<p class="u-not">Yükleniyor</p>';$('#tr-pk').scrollIntoView({block:'nearest',behavior:'smooth'});
  (ars?Promise.resolve(ars):al(R+'?f=trafik')).then(function(j){ars=j;cizgi(E,j.map(function(r){return [dk(r[0]),+r[d?2:3].split(' ')[n*2]]}).filter(function(p){return p[1]>=0}),{ad:ad+' trafik geçmişi',ara:100,gun:j.length>200,bos:'Bu yerin geçmişi yeni birikmeye başladı. En az iki kayıt olunca grafik burada çıkacak.'})}).catch(function(){E.innerHTML='<p class="u-not">Geçmiş şu an alınamadı.</p>'})}
function simdi(){al(B+'v1/TrafficIndex_Sc1_Cont').then(function(j){var v=j.TI,t=new Date(Date.now()+108e5),w=(t.getUTCDay()+6)%7,o=TIP[w][t.getUTCHours()];
  $('#tr-n').textContent='%'+v;$('#tr-n').style.color=renk(v);$('#tr-d').textContent=ad(v);$('#tr-av').textContent='%'+j.TI_Av;$('#tr-an').textContent='%'+j.TI_An;var f=v-o;
  $('#tr-o').textContent=G[w]+' '+iki(t.getUTCHours())+'.00 için olağan %'+o+'. '+(Math.abs(f)<5?'Şu an olağan düzeyde.':'Şu an '+Math.abs(f)+' puan '+(f>0?'daha yoğun.':'daha sakin.'))}).catch(function(){$('#tr-o').textContent='Canlı değer şu an alınamadı.'})}
K.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;if(b.dataset.a)genel(b.dataset.a);else if(b.dataset.g&&son)gecmis(b.dataset.g)});
simdi();genel('g');yerel();var KY=/kayit/.test(location.search+location.hash);   /* #kayit: sekme arkada da olsa düzenli kaydeder */
setInterval(function(){if(KY||!document.hidden){simdi();yerel()}},9e5);
var bk;addEventListener('resize',function(){clearTimeout(bk);bk=setTimeout(function(){var a=K.querySelector('[data-a][aria-pressed=true]');if(a)genel(a.dataset.a)},250)});
})();
