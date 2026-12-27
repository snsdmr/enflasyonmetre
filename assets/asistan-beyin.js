/* Fiyat asistanının hesap bölümü. Cevaptaki her rakam burada, sitenin kendi verisinden hesaplanır.
   Yapay zekâ yalnızca soruyu kategoriye ayırır; ziyaretçiye gösterilen hiçbir cümleyi ya da rakamı yazmaz. */
(function(K){
const n=x=>String(x==null?'':x).replace(/İ/g,'i').replace(/I/g,'ı').toLowerCase().replace(/[çğıöşüâîû]/g,c=>'cgiosuaiu'['çğıöşüâîû'.indexOf(c)]).replace(/[^a-z0-9.,%#]+/g,' ').trim();
const f2=x=>x.toLocaleString('tr-TR',{minimumFractionDigits:2,maximumFractionDigits:2}),tl=x=>f2(x)+'\u00a0TL',tam=x=>Math.round(x).toLocaleString('tr-TR')+'\u00a0TL',yz=(x,d=1)=>(x<0?'-':'')+'%'+Math.abs(x).toLocaleString('tr-TR',{maximumFractionDigits:d});
const AY='Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık'.split(' '),gun=s=>+s.slice(8)+' '+AY[+s.slice(5,7)-1],ayy=s=>AY[+s.slice(5,7)-1]+' '+s.slice(0,4);
const geri=(d,g)=>{const t=new Date(d+'T12:00:00Z');t.setUTCDate(t.getUTCDate()-g);return t.toISOString().slice(0,10)};
const slug=s=>n(s).replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
const BOY=/(\d+(?:[.,]\d+)?)\s*(kg|gr|g|lt|l|ml|cl)\b/;
const cevir=(m,b)=>({kg:[m,'kg'],g:[m/1e3,'kg'],gr:[m/1e3,'kg'],l:[m,'l'],lt:[m,'l'],ml:[m/1e3,'l'],cl:[m/100,'l']}[b]);
const paket=(u,f)=>{if(f[2]>0)return[f[1]/f[2],f[3]];const m=BOY.exec(n(u[0]));return m?cevir(+m[1].replace(',','.'),m[2]):null};
/* --- ürün bulma: Türkçede asıl ad sonda durur ("elma sirkesi" elma değildir) --- */
const COP=new Set('adet kg gr g lt l ml cl dokme paket pk li lu ve ile the boy'.split(' '));
const kel=x=>n(x).replace(/[.,]/g,' ').split(' ').filter(w=>w&&!COP.has(w)&&!/^\d/.test(w));
const EKI=/^(y?[iuae]|s[iu]|l[ae]r[iu]?|n?[iu]n|[dt][ae]n?|[iu]n[iuae]|n[iu])$/,on=(w,t)=>w.startsWith(t)&&EKI.test(w.slice(t.length))||t.length>3&&t.endsWith('k')&&w.startsWith(t.slice(0,-1)+'g')&&w.length-t.length<3;
const uy=(w,t)=>w===t||t.length>1&&on(w,t)||w.length>2&&on(t,w)||t==='tavuk'&&w==='pilic';
const ES={mazot:'motorin',patates:'patates',sogan:'soğan',kiyma:'kıyma',tuvaletkagidi:'tuvalet kağıdı',yag:'ayçiçek yağı','sivi yag':'ayçiçek yağı',siviyag:'ayçiçek yağı','cay':'çay','et':'kıyma','kirmizi et':'kıyma','camasir deterjani':'deterjan','makina deterjani':'bulaşık deterjanı','bez':'bebek bezi','su':'pet su'};
K.hazirla=D=>{const U=D.fiyat.u.concat(D.asistan.MX||[]).map(u=>({u,k:kel(u[0]),c:n(u[1]),hk:/ ve /.test(u[1])?[]:kel(u[1])}));return Object.assign({U,H:D.gecmis},D.asistan)};
const DIS={cay:/bitki|yesil|soguk|ada cayi|form|meyve|papatya|ihlamur|poset|gizli|tabag|kasig|bardag|makine/,sut:/laktozsuz|cikolata|muzlu|cilek|kakao|badem|yulaf|soya|protein|devam|misir/,yogurt:/laktozsuz|meyve|cilek|protein/,limon:/deterjan|sabun|kolonya|suyu|sos|tuz|ice tea|gazoz|soda|cay/,su:/salgam|maden|limon|soda|camasir|sirke|gul|nar |meyve/,peynir:/laktozsuz/,yumurta:/bildircin/,domates:/kuru|konserve|salca/,seker:/kup|pudra|esmer|vanilin/};
K.bul=(V,ad)=>{const a0=n(ad).replace(BOY,' ').replace(/\s+/g,' ').trim(),a=ES[a0]?n(ES[a0]):a0,T=kel(a);if(!T.length)return[];const s=T[T.length-1],bs=x=>x.k.length&&uy(x.k[x.k.length-1],s);
 let L=V.U.filter(x=>x.c===T.join(' ')||(x.hk.length===T.length&&x.hk.every((w,i)=>uy(w,T[i]))));
 const ilk=kel(a0),dk=ilk.length===1&&Object.keys(DIS).find(k=>uy(ilk[0],k)),el=A=>dk?A.filter(x=>!DIS[dk].test(n(x.u[0]))):A;
 if(L.length){const b=L.filter(x=>T.every(t=>x.k.some(w=>uy(w,t))));if(b.length)L=b;const h=L.filter(bs);if(h.length)L=h;L=el(L);if(L.length&&T.length===1&&!L.some(bs)&&V.U.some(x=>/^taze /.test(x.c)&&bs(x)))L=[]}
 if(!L.length){L=V.U.filter(x=>T.every(t=>x.k.some(w=>uy(w,t))||x.hk.some(w=>uy(w,t))));if(!L.length)return[];
  const bas=L.filter(x=>bs(x)||x.hk.length&&uy(x.hk[x.hk.length-1],s));if(bas.length)L=bas;
  const taze=L.filter(x=>/^taze /.test(x.c));if(taze.length&&T.length===1)L=taze}
 {const b=el(L);if(b.length)L=b}
 return L.map(x=>x.u)};
K.diger=(V,ad)=>{const T=kel(ad);return T.length?V.X.filter(x=>{const k=kel(x[0]+' '+x[1]);return T.every(t=>k.some(w=>uy(w,t)))}):[]};
const MK=[['BİM','bim'],['A101','a101','a 101'],['Şok','sok'],['Migros','migros'],['CarrefourSA','carrefoursa','carrefour','karfur'],['Tarım Kredi','tarim kredi','tarim'],['Hakmar','hakmar'],['Happy Center','happy center','happy']];
const market=x=>{const a=n(x);const m=MK.find(k=>k.slice(1).includes(a));return m?m[0]:null};
/* --- bir ürün için seçenekler: ihtiyaç kadar paket, zincir başına en ucuzu --- */
K.secenek=(V,u)=>{let L=K.bul(V,u.ad||'');const b=BOY.exec(n(u.ad||'')),mk=(u.marketler||[]).map(market).filter(Boolean);let m=u.miktar>0?u.miktar:0,br=n(u.birim||'').replace('litre','l').replace('kilo','kg').replace('gram','gr');
 let ih=null,say=1;if(m&&cevir(1,br))ih=cevir(m,br);else if(m)say=m;
 let O=[];L.forEach(x=>x[3].forEach(f=>{if(f[4]||mk.length&&!mk.includes(f[0]))return;const p=paket(x,f);if(b){const h=cevir(+b[1].replace(',','.'),b[2]);if(!p||p[1]!==h[1]||Math.abs(p[0]/h[0]-1)>.04)return}
  let a=say;if(ih){if(!p||p[1]!==ih[1])return;a=Math.max(1,Math.ceil(ih[0]/p[0]-.03))}else if(m&&p&&p[1]==='adet')a=Math.max(1,Math.ceil(m/p[0]-.03));
  O.push({x,m:f[0],p:f[1],b:f[2],un:f[3],a,t:a*f[1],pk:p,h:x[2]?1:0})}));
 if(!O.length&&ih){return K.secenek(V,Object.assign({},u,{miktar:0,birim:''}))}
 const br_=ih||b||(m&&O.some(o=>o.un==='adet')),un={};O.forEach(o=>{if(o.b>0)un[o.un]=(un[o.un]||0)+1});const enun=Object.keys(un).sort((a,c)=>un[c]-un[a])[0];
 if(!br_&&enun){O=O.filter(o=>o.b>0&&o.un===enun);O.sort((a,c)=>a.b-c.b)}else O.sort((a,c)=>a.t-c.t);
 const g={},R=[];O.forEach(o=>{if(!g[o.m]){g[o.m]=1;R.push(o)}});return R};
const eskiF=(V,o,di)=>{const s=(V.H.p[o.x[0]+'|'+o.x[1]]||{})[o.m];let r=null;(s||[]).forEach(z=>{if(z[0]<=di)r=z[1]});return r};
const gunNo=(V,q)=>{const son=V.H.d.length-1,h=q.tarih&&/^\d{4}-\d\d-\d\d$/.test(q.tarih)?q.tarih:geri(V.d,q.gun_once>0?q.gun_once:7);let i=-1;V.H.d.forEach((d,j)=>{if(d<=h)i=j});return{h,i:Math.max(0,Math.min(i,son)),erken:i<0}};
const P=x=>({p:x}),Tb=(h,r)=>({t:{h,r}}),L=(...a)=>({l:a}),C=(...a)=>({c:a});
const ade=o=>o.a>1?`${o.a} x `:'',adi=o=>o.a>1&&o.pk&&o.pk[1]==='kg'&&Math.abs(o.pk[0]-1)<.01&&/ (1 )?kg$/i.test(o.x[0])?`${o.a} kg ${o.x[0].replace(/ +(1 )?kg$/i,'')}`:ade(o)+o.x[0];
const YOK=ad=>[P(`"${String(ad).slice(0,50)}" için kayıtlı bir fiyat bulamadım. Daha genel bir ad dene, örneğin "peynir" ya da "deterjan".`),L(['Fiyat arama sayfası','/fiyatlar/'])];
const NOT='Market fiyatları İstanbul Kadıköy çevresindeki şubelerden. Kendi şubende farklı olabilir.';
const ist=(u,o)=>u.miktar?`${u.miktar.toLocaleString('tr-TR')} ${u.birim&&!/^(adet|tane)$/i.test(u.birim)?u.birim+' ':''}${u.ad}`:u.ad;
const F={};
F.fiyat=(V,q)=>{const us=(q.urunler||[]).filter(u=>u.ad);if(!us.length)return[P('Hangi ürünün fiyatını öğrenmek istiyorsun?'),C('Süt kaç para?','2 kg domates nerede ucuz?')];if(us.length>1)return F.sepet(V,q);
 const u=Object.assign({marketler:q.marketler},us[0]),oz=kel(u.ad).join(' '),dg=V.X.some(x=>n(x[1])===oz),R=dg?[]:K.secenek(V,u);
 if(!R.length){const X=(dg?V.X.filter(x=>n(x[1])===oz):K.diger(V,u.ad)).slice(0,6);if(X.length)return[P(`**${X[0][0]}**: ${tl(X[0][2])}${X[0][3]&&X[0][3]!=='TL/adet'?' ('+X[0][3]+')':''}.`),...(X.length>1?[Tb(['Kalem','Fiyat'],X.map(x=>[x[0]+(x[3]&&x[3]!=='TL/adet'?', '+x[3]:''),tl(x[2])]))]:[]),P(`${gun(V.d)} itibarıyla kayıtlı fiyat.`)];return YOK(u.ad)}
 const o=R[0],son=R[R.length-1],br=!us[0].miktar&&R.every(r=>r.b>0);
 const r=[P(`En uygunu **${o.m}**: ${adi(o)}, **${tl(o.t)}**${o.b>0&&!(o.pk&&Math.abs(o.pk[0]-1)<.01&&o.a===1)?` (${tl(o.b)}/${o.un})`:''}.`)];
 if(R.length>1){r.push(Tb(['Market','Ürün',us[0].miktar?'Tutar':'Fiyat',...(br?['Birim']:[])],R.slice(0,7).map(z=>[z.m,adi(z),tl(z.t),...(br?[tl(z.b)+'/'+z.un]:[])])));if(us[0].miktar&&son.t>o.t+.01)r.push(P(`En pahalı seçenekle arasında ${tl(son.t-o.t)} fark var.`))}
 r.push(P(NOT),L([`${o.x[1]} fiyatları`,'/urun/'+slug(o.x[1])+'/']),C(`${us[0].ad[0].toLocaleUpperCase('tr')+us[0].ad.slice(1)} geçen hafta kaç paraydı?`,'Bugün ne ucuzladı?'));return r};
F.gecmis=(V,q)=>{const us=(q.urunler||[]).filter(u=>u.ad).slice(0,12),G=gunNo(V,q);if(!us.length)return[P('Hangi ürünü merak ediyorsun?'),C('Süt geçen hafta kaç paraydı?')];
 const gida=V.G01,rows=[];let e=0,y=0,eks=[],gd=0;us.forEach(u=>{const R=K.secenek(V,Object.assign({marketler:q.marketler},u)).filter(o=>eskiF(V,o,G.i)!=null);if(!R.length){eks.push(u.ad);return}
  const o=R[0],a=eskiF(V,o,G.i)*o.a;e+=a;y+=o.t;if(gida.includes(o.x[1]))gd++;rows.push([adi(o)+', '+o.m,tl(a),tl(o.t),Math.abs(o.t-a)<.01?'aynı':(o.t>a?'+':'-')+tl(Math.abs(o.t-a))])});
 if(!rows.length)return YOK(us.map(u=>u.ad).join(', '));
 const d=y-e,D=gun(V.H.d[G.i]),r=[P(Math.abs(d)<.01?`${D} ile bugün arasında fiyat değişmemiş: **${tl(y)}**.`:d>0?`${D} günü alsaydın **${tl(d)} daha az** öderdin: o gün ${tl(e)}, bugün ${tl(y)}.`:`Beklemen iyi olmuş. ${D} günü ${tl(e)} idi, bugün ${tl(y)}: **${tl(-d)} daha ucuz**.`),Tb(['Ürün',D,'Bugün','Fark'],rows)];
 if(G.erken){r.push(P(`Fiyat kaydımız ${gun(V.H.d[0])} günü başladı, bu yüzden en eski kaydı gösterdim.`));const ay=Math.round((new Date(V.d)-new Date(G.h))/2628e6),g=ay>=1&&gd===rows.length&&V.GE.map(z=>[z,{'1 ay önce':1,'3 ay önce':3,'6 ay önce':6,'1 yıl önce':12}[z[0]]]).filter(z=>z[1]).sort((a,b)=>Math.abs(a[1]-ay)-Math.abs(b[1]-ay))[0];if(g)r.push(P(`TÜİK gıda enflasyonuna göre tahmin: ${g[0][0]} yaklaşık ${tl(y*g[0][1])} olurdu. Bu gerçek raf fiyatı değil.`))}
 if(eks.length)r.push(P('Kaydını bulamadıklarım: '+eks.join(', ')+'.'));return r};
F.sepet=(V,q)=>{const us=(q.urunler||[]).filter(u=>u.ad).slice(0,20),S=[],eks=[];us.forEach(u=>{const R=K.secenek(V,u);R.length?S.push({u,R}):eks.push(u.ad)});if(!S.length)return YOK(us.map(u=>u.ad).join(', '));
 const enaz=s=>s.R.reduce((a,b)=>b.t<a.t?b:a),bol=S.reduce((t,s)=>t+enaz(s).t,0),M=[...new Set(S.flatMap(s=>s.R.map(o=>o.m)))].map(m=>{let t=0,k=0;S.forEach(s=>{const o=s.R.find(z=>z.m===m);if(o){t+=o.t;k++}});return{m,t,k}}).sort((a,b)=>b.k-a.k||a.t-b.t),b=M[0];
 const r=[P(`En ucuzlarını ayrı ayrı alırsan toplam **${tl(bol)}**.`+(b.k===S.length?` Tek markette en uygunu **${b.m}**: ${tl(b.t)}.`:` Tek markette en çok ürün **${b.m}** için var: ${S.length} üründen ${b.k} tanesi, ${tl(b.t)}.`)),Tb(['Ürün','En ucuz','Tutar'],S.map(s=>{const o=enaz(s);return[adi(o),o.m,tl(o.t)]}))];
 const tm=M.filter(m=>m.k===S.length);if(tm.length>1)r.push(Tb(['Hepsi tek markette','Tutar'],tm.map(m=>[m.m,tl(m.t)])));if(eks.length)r.push(P('Bulamadıklarım: '+eks.join(', ')+'.'));r.push(P(NOT));return r};
F.market=(V,q)=>{if((q.urunler||[]).some(u=>u.ad))return F.fiyat(V,q);const Z=V.LV;if(!Z.length)return[P('Bugün market karşılaştırması için yeterli veri yok.')];
 return[P(`Genel alışverişte fiyat düzeyi en düşük zincir **${Z[0].m}**: aynı ürünlerde ortalamanın ${yz(100-Z[0].v)} ${Z[0].v<100?'altında':'üstünde'}.`),Tb(['Market','Ortalamaya göre'],Z.map(z=>[z.m,(z.v>100?'+':'')+yz(z.v-100)])),P('Alacaklarını yazarsan o liste için en uygun marketi hesaplarım.'),L(['Market karşılaştırması','/market/']),C('1 kg pirinç, 1 lt süt ve 30 yumurta en ucuz nerede?')]};
const degis=(V,g,yon)=>{const h=geri(V.d,g);let i=0;V.H.d.forEach((d,j)=>{if(d<=h)i=j});const son=V.H.d.length-1,R=[];if(g===1)i=Math.max(0,son-1);
 V.U.forEach(({u})=>u[3].forEach(f=>{if(f[4])return;const s=(V.H.p[u[0]+'|'+u[1]]||{})[f[0]];if(!s||s.length<2)return;const a=eskiF(V,{x:u,m:f[0]},i);if(!a||Math.abs(a-f[1])<.01)return;const c=(f[1]/a-1)*100,z=s[s.length-1],y=s[s.length-2];if(Math.abs(c)>120||yon>0&&c>94&&c<106||yon>0&&s.slice(0,-1).some(w=>w[0]<z[0]&&Math.abs(w[1]/f[1]-1)<.03)||z[0]===son&&Math.abs(z[1]/y[1]-1)>=.4)return;R.push({u,m:f[0],a,p:f[1],c})}));return{R,d:V.H.d[i],kisa:V.H.d[i]>h}};
const hareket=(V,q,yon)=>{const g={bugun:1,hafta:7,ay:30}[q.donem]||30,Z=degis(V,g,yon),u=(q.urunler||[])[0];let A=Z.R.filter(x=>yon>0?x.c>0:x.c<0);if(u&&u.ad){const S=new Set(K.bul(V,u.ad));A=A.filter(x=>S.has(x.u))}
 A.sort((a,b)=>yon*(b.c-a.c));const T=[],k={};A.forEach(x=>{if(T.length<8&&!k[x.u[1]]){k[x.u[1]]=1;T.push(x)}});const f=yon>0?'pahalandı':'ucuzladı';
 if(!T.length)return[P(`${gun(Z.d)} gününden bugüne izlediğimiz ürünlerde ${f.replace('dı','an').replace('land','lan')} bir kayıt yok.`),L(['Bugünkü fiyat değişimleri',yon>0?'/zamlananlar/':'/indirimler/'])];
 const o=T[0],r=[P(`${gun(Z.d)} gününden bugüne en çok **${o.u[0]}** ${f} (${o.m}): ${tl(o.a)} iken ${tl(o.p)} oldu, **${yz(Math.abs(o.c),0)}**.`),Tb(['Ürün','Önce','Şimdi','Değişim'],T.map(x=>[x.u[0]+', '+x.m,tl(x.a),tl(x.p),(x.c>0?'+':'')+yz(x.c,0)]))];
 if(Z.kisa&&g>1)r.push(P(`Fiyat kaydımız ${gun(V.H.d[0])} günü başladığı için dönem o günden sayılıyor.`));r.push(P('Kampanyanın başlaması ya da bitmesi de fiyatı böyle oynatabilir.'),L([yon>0?'Zamlanan ürünler':'İndirimdeki ürünler',yon>0?'/zamlananlar/':'/indirimler/']),C(yon>0?'Bu ay ne ucuzladı?':'Bu ay en çok ne pahalandı?'));return r};
F.pahalanan=(V,q)=>hareket(V,q,1);F.ucuzlayan=(V,q)=>hareket(V,q,-1);
F.akaryakit=(V,q)=>{const a=n(q.il||'istanbul avrupa');let r=V.F.find(x=>n(x[0])===a)||V.F.find(x=>n(x[0]).startsWith(a));if(!r)return[P('Bu ili bulamadım. İl adını yazar mısın?'),C('Ankara benzin fiyatı')];
 const y={benzin:1,motorin:2,lpg:3}[n(q.yakit||'').replace(/mazot|dizel/,'motorin').replace('otogaz','lpg')],ad=['','Benzin','Motorin','LPG'],lt=q.litre>0?q.litre:0,yy=y?[y]:[1,2,3].filter(i=>r[i]);if(!r[yy[0]])return[P(`${r[0]} için ${ad[yy[0]]} kaydı yok.`)];
 const b=[P(yy.map(i=>`${ad[i]} **${tl(r[i])}**`).join(', ')+` (${r[0]}, ${gun(V.FD)}).`+(lt?` ${lt} litre ${ad[yy[0]].toLowerCase()} **${tl(lt*r[yy[0]])}** tutar.`:q.tutar>0?` ${tam(q.tutar)} ile ${(q.tutar/r[yy[0]]).toLocaleString('tr-TR',{maximumFractionDigits:1})} litre ${ad[yy[0]].toLowerCase()} alınır.`:''))];
 if(q.gun_once>0||q.tarih){const h=q.tarih||geri(V.d,q.gun_once),t=yy.map(i=>{const s=((V.FG.p[r[0]]||{})[' bml'[i]])||[];let e=null;s.forEach(z=>{if(z[0]<=h)e=z});e=e||s[0];return e&&[ad[i],tl(e[1]),tl(r[i]),Math.abs(e[1]-r[i])<.005?'aynı':(r[i]>e[1]?'+':'-')+tl(Math.abs(r[i]-e[1]))]}).filter(Boolean);b.push(Tb(['Yakıt',gun(h<V.FG.ilk?V.FG.ilk:h),'Bugün','Fark'],t));if(h<V.FG.ilk)b.push(P(`Akaryakıt kaydımız ${gun(V.FG.ilk)} günü başladı.`))}
 if(!q.il)b.push(P('Başka bir il için adını yazman yeterli.'));b.push(L([r[0]+' akaryakıt sayfası','/akaryakit/'+slug(r[0])+'/']),C(`${r[0]} benzin geçen hafta kaç paraydı?`));return b};
/* --- hane bütçesi --- */
const nufus=q=>{const y=q.yetiskin>0?Math.min(12,q.yetiskin):0,c=q.cocuk>0?Math.min(12,q.cocuk):0,k=q.kisi>0?Math.min(12,q.kisi):0;if(y||c)return[y+c,(y||1)+.59*c];return k?[k,k===1?1:2+.59*(k-2)]:null};
const sepetT=(V,m)=>V.V.reduce((t,v)=>t+Math.min(...v.s.map(o=>Math.max(1,Math.ceil(v.q*m/o.b-.1))*o.p)),0);
F.maas_yeter=(V,q)=>{const N=nufus(q);if(!q.maas)return[P('Hesaplayabilmem için aylık gelirini ve evde kaç kişi olduğunuzu yaz. Kiran varsa ekle.'),P('Örnek: "Maaşım 45.000, 4 kişiyiz, kira 18.000, yeter mi?" Maaşın bu cihazda hesaplanır, yapay zekâya gönderilmez.')];
 const kr=q.kira||0,sat=(N?[N]:[[1,1],[2,2],[4,3.18]]).map(([k,m])=>{const s=sepetT(V,m);return[k,s,q.maas-kr-s]}),r=[];
 if(N){const[k,s,a]=sat[0];r.push(P(`${k} kişilik evde ${V.V.length} temel market ürünü, hepsi en ucuz yerden alınırsa ayda yaklaşık **${tam(s)}**. Bu, gelirinin ${yz(s/q.maas*100,0)} kadarı.`),P(a<0?`${kr?'Kira ve temel':'Temel'} market gideri gelirini **${tam(-a)} aşıyor**. Yani bu gelir yetmiyor.`:`${kr?'Kira ve temel market':'Temel market'} giderinden sonra **${tam(a)}** kalıyor. Fatura, ulaşım, et, giyim ve borçların bu tutardan küçükse yeter.`))}
 else r.push(P(`Evde kaç kişi olduğunu yazmadın, birkaç duruma göre hesapladım${kr?' (kira düşüldü)':''}:`),Tb(['Hane','Temel market','Geriye kalan'],sat.map(x=>[x[0]+' kişi',tam(x[1]),x[2]<0?'-'+tam(-x[2]):tam(x[2])])));
 if(!kr)r.push(P('Kira ödüyorsan tutarını da yaz, onu da düşeyim.'));r.push(P('Sepete kırmızı et, ekmek, atıştırmalık ve dışarıda yemek dahil değil.'),L(['Mutfak masrafı hesabı','/mutfak-masrafi/']),C('Nasıl tasarruf ederim?'));return r};
F.zam=(V,q)=>{let e=q.eski_maas,y=q.maas||q.yeni_maas,z=q.zam_yuzde;if(e&&z&&!y)y=e*(1+z/100);if(y&&z&&!e)e=y/(1+z/100);if(!z&&e&&y)z=(y/e-1)*100;if(!z)return[P('Zammın enflasyona yetişip yetişmediğini hesaplayabilirim. Eski ve yeni maaşını, bir de zammı en son ne zaman aldığını yaz.'),P('Örnek: "Ocak 2026\'da 28.000 alıyordum, şimdi 35.000, zararda mıyım?"')];
 const S=V.S,k=(s,a)=>{const t=+s.slice(0,4)*12+ +s.slice(5)-1-a;return Math.floor(t/12)+'-'+String(t%12+1).padStart(2,'0')},t=q.tarih&&V.I[q.tarih.slice(0,7)]?q.tarih.slice(0,7):null,A=t?[t]:[k(S,6),k(S,12)],r=[];
 A.forEach(a=>{const f=(V.I[S]/V.I[a]-1)*100,g=((1+z/100)/(1+f/100)-1)*100;r.push([ayy(a)+' - '+ayy(S),yz(f),yz(z),(g<0?'-':'+')+yz(Math.abs(g))])});
 const f=V.I[S]/V.I[A[A.length-1]],g=(1+z/100)/f-1,is=A.map(a=>(1+z/100)/(V.I[S]/V.I[a])>1),b=[P(!t&&is[0]!==is[1]?`Son zammını ne zaman aldığına bağlı. Zammın ${yz(z)}: son 6 ayın enflasyonunu karşılıyor, son 1 yılınkini karşılamıyor.`:g<-.002?`**Zarardasın.** Zammın ${yz(z)}, ${ayy(A[A.length-1])} ayından bu yana enflasyon ${yz((f-1)*100)}. Alım gücün ${yz(-g*100)} azalmış.`:g>.002?`**Kârdasın.** Zammın ${yz(z)}, ${ayy(A[A.length-1])} ayından bu yana enflasyon ${yz((f-1)*100)}. Alım gücün ${yz(g*100)} artmış.`:`Başa baş. Zammın enflasyonla hemen hemen aynı.`)];
 if(e&&g<-.002&&(t||is[0]===is[1]))b.push(P(`Aynı alım gücü için maaşının **${tam(e*f)}** olması gerekirdi.`));if(!t)b.push(Tb(['Dönem','Enflasyon','Zammın','Alım gücü'],r),P('Son zammını hangi ay aldığını yazarsan tam o döneme göre hesaplarım.'));
 b.push(P(`Hesap TÜİK verisiyle, son açıklanan ay ${ayy(S)}.`));if((q.urunler||[]).some(u=>u.ad))b.push(P('**Yazdığın ürünlerde durum:**'),...F.gecmis(V,Object.assign({},q,{tarih:null,gun_once:30})));b.push(L(['Enflasyon ve maaş hesabı','/enflasyon-hesaplama/']));return b};
F.aldim=(V,q)=>{const us=(q.urunler||[]).filter(u=>u.ad&&u.odenen>0);if(!us.length)return F.gecmis(V,q);let t=0,o_=0;const eks=[],R=[],B=[];us.slice(0,15).forEach(u=>{const s=K.secenek(V,u);if(!s.length){eks.push(u.ad);return}
  if(!(u.miktar>0&&cevir(1,n(u.birim||'').replace('litre','l').replace('kilo','kg').replace('gram','gr')))&&!BOY.test(n(u.ad))&&s[0].b>0){const z=s[0],m=u.odenen/z.b,y=z.un==='adet'?`${Math.ceil(m)} adetten`:m<1?`${Math.round(m*100)*10} ${z.un==='l'?'mililitreden':'gramdan'}`:`${m.toLocaleString('tr-TR',{maximumFractionDigits:1})} ${z.un==='l'?'litreden':'kilodan'}`,ha=z.un==='adet'&&u.miktar>0;
   if(!ha){B.push(`**${u.ad}**: bugün en ucuz ${z.un==='l'?'litre':z.un==='kg'?'kilo':'adet'} fiyatı **${tl(z.b)}** (${z.m}). ${tl(u.odenen)} karşılığında **${y} az** aldıysan pahalı, çok aldıysan uygun.`);return}}const o=s.reduce((a,b)=>b.t<a.t?b:a);t+=o.t;o_+=u.odenen;R.push([ist(u),tl(u.odenen),`${o.m}, ${adi(o)}: ${tl(o.t)}`,(u.odenen>o.t+.01?'+':u.odenen<o.t-.01?'-':'')+tl(Math.abs(u.odenen-o.t))])});
 if(!R.length&&!B.length)return YOK(eks.join(', '));if(!R.length)return[...B.map(P),P('Kaç gram ya da kaç adet aldığını yazarsan net söylerim.'),P(NOT)];const d=o_-t;return[P(d>.01?`Bugünkü en ucuz seçeneğe göre **${tl(d)} fazla** ödemişsin.`:d<-.01?`İyi almışsın: bugünkü en ucuz seçenekten **${tl(-d)} daha az** ödemişsin.`:'Bugünkü en ucuz fiyatla aynı ödemişsin.'),Tb(['Aldığın','Ödediğin','Bugün en ucuzu','Fark'],R),P('Marka ve gramaj farklıysa karşılaştırma tam olmaz. Marka ve gramajı yazarsan daha doğru bakarım.'),...B.map(P),...(eks.length?[P('Bulamadıklarım: '+eks.join(', ')+'.')]:[]),L(['Fişini yükle, hepsine bakalım','/fis/'])]};
F.tasarruf=(V,q)=>{const us=(q.urunler||[]).filter(u=>u.ad);if(us.length){const R=[];let k=0;us.slice(0,12).forEach(u=>{const s=K.secenek(V,u);if(s.length<2)return;const a=s.reduce((x,y)=>y.t<x.t?y:x),b=s.reduce((x,y)=>y.t>x.t?y:x);k+=b.t-a.t;R.push([ist(u),`${a.m}: ${tl(a.t)}`,`${b.m}: ${tl(b.t)}`])});if(R.length)return[P(`Bunları en ucuz yerlerden alırsan en pahalıya göre **${tl(k)}** cebinde kalır.`),Tb(['Ürün','En ucuz','En pahalı'],R),P(NOT)]}
 const N=nufus(q)||[4,3.18],m=N[1],E=sepetT(V,m),M=[...new Set(V.V.flatMap(v=>v.s.map(o=>o.m)))].map(a=>{let t=0,e=0;V.V.forEach(v=>{const c=s=>s.length?Math.min(...s.map(o=>Math.max(1,Math.ceil(v.q*m/o.b-.1))*o.p)):0,s=v.s.filter(o=>o.m===a);if(!s.length)e++;t+=c(s.length?s:v.s)});return{a,t,e}}).filter(x=>x.e<=3).sort((a,b)=>a.t-b.t),u=degis(V,7).R.filter(x=>x.c<-8).sort((a,b)=>a.c-b.c),g={},ind=[];u.forEach(x=>{if(ind.length<4&&!g[x.u[1]]){g[x.u[1]]=1;ind.push(x)}});
 const r=[];if(M.length>1){const a=M[0],z=M[M.length-1];r.push(P(`${N[0]} kişilik temel aylık sepette en büyük kazanç market seçiminde: **${a.a}** ${tam(a.t)}, **${z.a}** ${tam(z.t)}. Arada ayda **${tam(z.t-a.t)}** var.`));if(a.t-E>20)r.push(P(`Her ürünü en ucuz olduğu yerden alırsan ${tam(E)} tutar, tek markete göre ${tam(a.t-E)} daha az. Yol masrafı bunu geçmesin.`))}
 if(ind.length)r.push(P('**Son bir haftada ucuzlayanlardan:**'),Tb(['Ürün','Önce','Şimdi'],ind.map(x=>[x.u[0]+', '+x.m,tl(x.a),tl(x.p)])));r.push(P('Etikete değil kilogram ve litre fiyatına bak. Büyük paket her zaman ucuz olmuyor.'),P('Aldıklarını yazarsan her biri için en ucuz yeri çıkarırım.'),L(['Otomatik sepet','/sepet/'],['Fiş analizi','/fis/']));return r};
F.enflasyon=(V,q)=>{const S=V.S,a=q.tarih&&V.I[q.tarih.slice(0,7)]?q.tarih.slice(0,7):null;if(a){const k=V.I[S]/V.I[a],t=q.tutar||1000;return[P(`${ayy(a)} tarihindeki ${tam(t)}, ${ayy(S)} fiyatlarıyla **${tam(t*k)}** eder. Aradaki enflasyon ${yz((k-1)*100)} (TÜİK).`),L(['Enflasyon hesaplama','/enflasyon-hesaplama/'])]}
 return[P(`${ayy(S)}: aylık **${yz(V.TU[1],2)}**, yıllık **${yz(V.TU[0],2)}** (TÜİK).`),P(`Bizim günlük endeksimiz ${gun(V.ilk)} gününden bu yana ${yz(Math.abs(V.gen-100),2)} ${V.gen>100?'arttı':'azaldı'}. Resmi istatistik değildir.`),L(['Enflasyon oranları','/enflasyon-orani/']),C('Bu ay en çok ne pahalandı?')]};
F.emekli_zammi=(V,q)=>{const Z=V.Z,m=q.maas;return[P(`${Z.ay} zammı ${Z.kesin?'':'şimdilik '}SSK ve Bağ-Kur emeklisi için **${yz(Z.e,2)}**${Z.m!=null?`, memur ve memur emeklisi için **${yz(Z.m,2)}**`:''}.${Z.kesin?'':` Kesin oran ${Z.gun} günü belli olacak.`}`),...(m?[Tb(['','Zamlı tutar'],[['SSK, Bağ-Kur',tam(m*(1+Z.e/100))],...(Z.m!=null?[['Memur',tam(m*(1+Z.m/100))]]:[])])]:[]),L(['Zam hesaplama','/emekli-zammi/'])]};
F.kira=(V,q)=>{const k=q.kira||q.tutar;return[P(`${V.KR[0]} ayında yenilenen kiralarda artış tavanı **${yz(V.KR[1],2)}**.`+(k?` ${tam(k)} kira en fazla **${tam(k*(1+V.KR[1]/100))}** olur.`:'')),L(['Kira artışı hesaplama','/kira-artis-orani/'])]};
const OR=['Bu ay en çok ne pahalandı?','Hangi markete gideyim?','2 kg domates nerede ucuz?','Maaşım yeter mi?'];
F.selam=()=>[P('Merhaba. Fiyat, market, akaryakıt, maaş ve enflasyon sorularını sitenin kendi verisiyle yanıtlıyorum.'),C(...OR)];
F.tahmin=()=>[P('Geleceğe dair fiyat tahmini yapmıyorum, yalnızca kayıtlı fiyatlara bakıyorum.'),C('Bu ay en çok ne pahalandı?')];
F.konu_disi=()=>[P('Buna cevap veremem. Yalnızca fiyat, market, akaryakıt, maaş, kira ve enflasyon sorularına bakıyorum.'),C(...OR.slice(0,3))];
F.belirsiz=()=>[P('Tam anlayamadım. Ürün adını ya da ne hesaplamak istediğini biraz daha açık yazar mısın?'),C(...OR)];
K.cevap=(V,q)=>{const f=Object.prototype.hasOwnProperty.call(F,q.niyet)?F[q.niyet]:F.belirsiz;try{return f(V,q)}catch(e){return F.belirsiz()}};
/* --- 1.000 ve üstü tutarlar cihazdan çıkmaz: yapay zekâya #1, #2 diye gider, cevap gelince yerine konur --- */
const say=s=>{s=String(s).trim();if(/^\d{1,3}([.\s]\d{3})+(,\d+)?$/.test(s))s=s.replace(/[.\s]/g,'');return parseFloat(s.replace(',','.'))||0};
K.gizle=t=>{const D=[];t=String(t).replace(/\S+@\S+/g,' ').replace(/(?:\+?90|0)?[\s(]*5\d\d[\s)]*\d{3}[\s-]*\d\d[\s-]*\d\d(?!\d)/g,' ').replace(/\d{9,}/g,' ');
 t=t.replace(/(?<![#\d.,])(\d+(?:[.,]\d+)?)\s*(bin|milyon)(?![a-zçğıöşü])|(?<![#\d.,])\d{1,3}(?:\.\d{3})+(?:,\d+)?|(?<![#\d.,])\d{4,8}(?:,\d+)?/gi,(m,a,b,i,s)=>{const v=b?say(a)*(/bin/i.test(b)?1e3:1e6):say(m);if(v<1000||!b&&/^20[0-3]\d$/.test(m)&&!/^\s*(tl|lira|₺)/i.test(s.slice(i+m.length)))return m;D.push(v);return'#'+D.length});return[t.replace(/\s+/g,' ').trim(),D]};
K.ac=(q,D)=>{const g=x=>{if(typeof x==='string'&&/^#\d+$/.test(x.trim()))return D[+x.trim().slice(1)-1]||0;const v=typeof x==='number'?x:say(x==null?'':x);return isFinite(v)&&v>0&&v<1e9?v:0},r={niyet:String(q.niyet||'')};
 'miktar maas eski_maas yeni_maas zam_yuzde kira tutar kisi yetiskin cocuk litre gun_once'.split(' ').forEach(k=>{if(q[k]!=null)r[k]=g(q[k])});['il','yakit','tarih','donem'].forEach(k=>{if(q[k])r[k]=String(q[k]).slice(0,40)});
 r.marketler=(Array.isArray(q.marketler)?q.marketler:[]).slice(0,8).map(String);r.urunler=(Array.isArray(q.urunler)?q.urunler:[]).slice(0,20).map(u=>({ad:String(u&&u.ad||'').slice(0,60),miktar:g(u&&u.miktar),birim:String(u&&u.birim||'').slice(0,10),odenen:g(u&&u.odenen)})).filter(u=>u.ad);return r};
/* --- net sorular yapay zekâya gitmeden anında yanıtlanır --- */
const SORU=/\b(kac|para|lira|tl|fiyati?|fiyatlari|ne|kadar|nerede|nerde|hangi|markette?|marketten|marketin|markete|en|ucuz|ucuza|uygun|uyguna|su|an|bugun|simdi|acaba|peki|bir|var|mi|bulabilirim|bulurum|alirim|alabilirim|almak|istiyorum|satiliyor|tutar|eder|dir|nedir|soyle|bana|guncel)\b/g;
K.yerel=(V,t)=>{let a=n(t).replace(/[.,]+(?= |$)/g,'');if(!a||a.length>90||/#/.test(a))return null;
 if(/^(merhaba|selam|slm|selamun aleykum|iyi gunler|iyi aksamlar|gunaydin|sen kimsin|ne yapabilirsin|yardim)$/.test(a))return{niyet:'selam'};
 const g=/\bdun\b/.test(a)?1:/(gecen|onceki) hafta\w*/.test(a)?7:/(gecen|onceki) ay\w*/.test(a)?30:/(gecen|onceki) (yil|sene)\w*/.test(a)?365:0;
 const b=a.replace(/\b(dun|(gecen|onceki) (hafta|ay|yil|sene)\w*|idi|ydi|paraydi|kadardi|kacti|kacdi|liraydi)\b/g,' ').replace(/\s+/g,' ').trim();
 const dn=/bugun|dun/.test(a)?'bugun':/hafta/.test(a)?'hafta':'ay';
 if(/^((bu|son|gecen) (ay|hafta|gun)\w* |bugun |dun )?(en cok |en fazla )?(ne|neler|hangi urun(ler)?)? ?(en cok |en fazla )?(pahalandi|pahalanan|zamlandi|zamlanan|artti|zam geldi|zam gelen)( urun(ler)?| ne| nedir| neler| hangisi| bu ay| bu hafta| bugun)*$/.test(a))return{niyet:'pahalanan',donem:dn};
 if(/^((bu|son|gecen) (ay|hafta|gun)\w* |bugun |dun )?(en cok |en fazla )?(ne|neler|hangi urun(ler)?)? ?(en cok |en fazla )?(ucuzladi|ucuzlayan|indirimde|dustu|indirime girdi)( urun(ler)?| ne| nedir| neler| var| hangisi| bu ay| bu hafta| bugun)*$/.test(a))return{niyet:'ucuzlayan',donem:dn};
 if(/^(en (ucuz|uygun) market( hangisi| neresi| nerede)?|hangi market(e|te|ten)?( (en|daha))?( ucuz| uygun)?( gideyim| gitmeliyim| gidelim)?|nereye gideyim|en ucuz alisveris (nerede|nereden))$/.test(a))return{niyet:'market'};
 if(/^(nasil tasarruf (ederim|edebilirim|yaparim)|tasarruf)$/.test(a))return{niyet:'tasarruf'};
 if(/^maasim (bana )?yeter mi$/.test(a))return{niyet:'maas_yeter'};
 if(/^((su an(ki)?|guncel|yillik|aylik) )?enflasyon( orani)?( kac| ne kadar| yuzde kac)?$/.test(a))return{niyet:'enflasyon'};
 if(/^((ocak|temmuz) )?(\d{4} )?(emekli|memur) zamm?i( ne kadar| kac| yuzde kac)?$/.test(a))return{niyet:'emekli_zammi'};
 const y=/\b(benzin|motorin|mazot|dizel|lpg|otogaz)\b/.exec(a);if(y){const k=b.replace(y[0],' ').replace(/(\d+) ?(lt|litre)\b/,' ').replace(/(\d+)/,' ').replace(SORU,' ').trim().replace(/(?:da|de|ta|te|nda|nde)$/,''),lt=/(\d+) ?(lt|litre)\b/.exec(a);if(!k)return{niyet:'akaryakit',yakit:y[1],gun_once:g,litre:lt?+lt[1]:0};const il=V.F.find(x=>n(x[0])===k||n(x[0]).split(' ')[0]===k);return il?{niyet:'akaryakit',yakit:y[1],il:il[0],gun_once:g,litre:lt?+lt[1]:0}:null}
 if(/\b(ve|ile|yoksa|maas\w*|zam\w*|kira\w*|aldim|alsaydim|alsam|olurdu|kisi\w*|neden|niye|nasil|tasarruf|zarar\w*|kar)\b|,/.test(a))return null;
 const mk=MK.find(k=>k.slice(1).some(z=>new RegExp('\\b'+z+'(?:da|de|ta|te|dan|den|un|in)?\\b').test(b)));let c=b;if(mk)c=c.replace(new RegExp('\\b('+mk.slice(1).join('|')+')(?:da|de|ta|te|dan|den|un|in)?\\b'),' ');
 const m=/(\d+(?:[.,]\d+)?) ?(kg|kilo|gr|gram|lt|litre|l|ml|adet|tane|paket)?\b/.exec(c),soru=/kac|fiyat|nerede|nerde|nereden|hangi|ucuz|uygun|ne kadar/.test(a);c=c.replace(SORU,' ').replace(/\bnereden\b/g,' ');if(m)c=c.replace(m[0],' ');c=c.replace(/\s+/g,' ').trim();
 if(!c||c.length<3&&!/^(un|et)$/.test(c)||c.split(' ').length>3||!soru&&(c.split(' ').length>2||a!==c&&!m)||/\d/.test(c))return null;const D=K.bul(V,c);if(!D.length&&!V.X.some(x=>n(x[1])===c||c.length>4&&kel(x[1]).includes(c)))return null;
 return{niyet:g?'gecmis':'fiyat',gun_once:g,marketler:mk?[mk[0]]:[],urunler:[{ad:c,miktar:m?+m[1].replace(',','.'):0,birim:m&&m[2]?m[2]:m?'adet':''}]}};
K.n=n;
})(typeof window==='undefined'?module.exports:(window.AsisBeyin={}));
