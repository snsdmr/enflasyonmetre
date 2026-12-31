(function(){
const R=document.currentScript.dataset.r,$=i=>document.getElementById(i),ek=$('ek'),RENK=['#143fa6','#0b7a46','#d98200','#7a3fb0','#0a8f9c','#b0306a','#5b6b1f','#8a5a2b'];let A='';
try{if(location.hash.length>20){A=location.hash.slice(1);localStorage.setItem('yonetim',A);localStorage.setItem('enf_ben','1');history.replaceState(null,'',location.pathname)}else A=localStorage.getItem('yonetim')||''}catch(_){}
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
/* kurulum: ada göre bağlantılar */
const bag=()=>{const a=$('ad').value.trim();document.querySelectorAll('[data-u]').forEach(i=>i.value=R+'?'+i.dataset.u+'&ad='+encodeURIComponent(a||'iPhone'));const m=(a||'Modem').replace(/[ığüşöçİĞÜŞÖÇ]/g,x=>'igusocIGUSOC'['ığüşöçİĞÜŞÖÇ'.indexOf(x)]).replace(/[^\w.-]+/g,'-');$('md').value='D=/opt; [ -w $D ] || D=$HOME; curl -fsSL -o $D/trafik.sh https://enflasyonmetre.online/cihaz/trafik.sh && (crontab -l 2>/dev/null; echo "*/15 * * * * AD='+m+' sh $D/trafik.sh") | crontab - && BEKLE=0 AD='+m+' sh $D/trafik.sh'};
$('ad').oninput=bag;bag();
document.querySelectorAll('.ln button').forEach(b=>b.onclick=async()=>{const i=b.previousElementSibling;try{await navigator.clipboard.writeText(i.value)}catch(_){i.select();document.execCommand('copy')}b.textContent='Kopyalandı';setTimeout(()=>b.textContent='Kopyala',1600)});
if(!A)return;
/* ekran */
const iki=x=>('0'+x).slice(-2),ist=t=>new Date(t+108e5),kod=t=>{const d=ist(t),s=d.getUTCHours(),a=s>=6&&s<22?15:30;return d.toISOString().slice(0,10)+' '+iki(s)+':'+iki(Math.floor(d.getUTCMinutes()/a)*a)};
const once=(s,t)=>{if(!t)return'yok';const k=Math.round((s-t)/6e4);return k<1?'şimdi':k<60?k+' dakika önce':k<1440?Math.floor(k/60)+' saat önce':Math.floor(k/1440)+' gün önce'};
const TUR={bilgisayar:'Bilgisayar',telefon:'Android telefon',televizyon:'Televizyon',modem:'Modem',iphone:'iPhone'},AD=x=>x==='Site'?'Siteyi gezen biri':x;
const ciz=v=>{const M=new Map(v.kayitlar),bugun=kod(v.simdi).slice(0,10),ad=[...new Set([...Object.keys(v.cihazlar),...v.kayitlar.slice(-90).map(x=>x[1])])],rk=a=>RENK[ad.indexOf(a)%RENK.length],ilk=v.kayitlar.length?v.kayitlar[0][0]:'9';
 const son=v.kayitlar[v.kayitlar.length-1];ek.textContent='';
 const iyi=!v.alarm&&son&&v.simdi-new Date(son[0].replace(' ','T')+':00+03:00')<27e5;
 ek.append(el('p','dr '+(iyi?'ok':'yok'),iyi?'Kayıt geliyor':'Kayıt gelmiyor'),el('p','mt',son?'Son kayıt '+(son[0].slice(0,10)===bugun?'bugün':son[0].slice(8,10)+'.'+son[0].slice(5,7))+' saat '+son[0].slice(11).replace(':','.')+', '+AD(son[1]):'Henüz kayıt yok'));
 let sg=v.simdi;while(kod(sg)===v.dilim)sg+=6e4;if(M.has(v.dilim))ek.append(el('p','mt','Bu dilim tamam. Sıradaki kayıt saat '+kod(sg).slice(11).replace(':','.')+' dilimi, ilk uyanan cihaz yapacak.'));
 const sr=el('div','sr'),bil=el('p','mt');let bos=0,bas=Math.floor(v.simdi/36e5)*36e5-23*36e5;
 for(let h=0;h<24;h++){const k=el('div'),t0=bas+h*36e5,s=ist(t0).getUTCHours(),a=s>=6&&s<22?15:30;for(let m=0;m<60;m+=a){const t=t0+m*6e4;if(t>v.simdi)break;const c=kod(t),i=el('i'),w=M.get(c),su=c===v.dilim;if(w)i.style.background=rk(w);else if(!su&&c>ilk){i.className='b';bos++}i.title=c.slice(11).replace(':','.')+', '+(w?AD(w):su?'bekleniyor':c>ilk?'boş':'kayıt henüz başlamamıştı');i.onclick=()=>bil.textContent='Saat '+i.title;k.append(i)}k.append(el('span','',h%3?'':iki(s)));sr.append(k)}
 bil.textContent=bos?'Son 24 saatte '+bos+' dilim boş kaldı (kırmızı çerçeveli).':'Son 24 saatte boş dilim yok.';ek.append(sr,bil);
 const tb=el('table','tb'),bs=el('tr');['Cihaz','Son kayıt','Bugün','Son görülme',''].forEach(x=>bs.append(el('th','',x)));tb.append(bs);
 [...ad].sort((a,b)=>((v.cihazlar[b]||{}).g||0)-((v.cihazlar[a]||{}).g||0)).forEach(a=>{const c=v.cihazlar[a]||{},r=el('tr'),d=el('td'),n=el('i','nk'),sn=[...v.kayitlar].reverse().find(x=>x[1]===a);n.style.background=rk(a);d.append(n,el('b','',AD(a)));if(TUR[c.t])d.append(el('div','mt',TUR[c.t]));
  r.append(d,el('td','',c.k?once(v.simdi,c.k):sn?(sn[0].slice(0,10)===bugun?'':sn[0].slice(8,10)+'.'+sn[0].slice(5,7)+' ')+sn[0].slice(11).replace(':','.'):v.simdi-c.g<36e5?'bağlı, sırasını bekliyor':'yok'),el('td','',v.kayitlar.filter(x=>x[1]===a&&x[0].slice(0,10)===bugun).length+''),el('td','',a==='Site'?'':once(v.simdi,c.g)));
  const z=el('td');if(v.cihazlar[a]){const b=el('button','sil','Sil');b.onclick=()=>yukle(a);z.append(b)}r.append(z);tb.append(r)});
 ek.append(ad.length?tb:el('p','mt','Henüz cihaz eklenmedi. Aşağıdan ekle.'))};

const yukle=sil=>fetch(R,{method:'POST',body:JSON.stringify({s:'enflasyonmetre.online',action:'yonetim',anahtar:A,is:'cihazlar',...(sil?{sil}:{})})}).then(r=>r.json()).then(v=>{if(v.hata){ek.textContent=v.hata==='yetki'?'Kayıt ekranı yalnızca sana gelen maildeki bağlantıyla açılır.':'Ekran yüklenemedi, sayfayı yenile.';return}ciz(v)}).catch(()=>{ek.textContent='Ekran yüklenemedi, sayfayı yenile.'});
ek.textContent='Yükleniyor';yukle();setInterval(()=>document.hidden||yukle(),12e4);
})();
