/* Her sayfada çalışan küçük yardımcılar: alt menü, uzun tablolar, listem, paylaşma. */
(function(){const d=document,$=(s,k)=>(k||d).querySelector(s),$$=(s,k)=>[...(k||d).querySelectorAll(s)],kat=x=>x.toLocaleLowerCase('tr').replace(/[çğıöşüâîû]/g,c=>'cgiosuaiu'['çğıöşüâîû'.indexOf(c)]);
const el=(t,c,x)=>{const e=d.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
/* listem: üyelik yok, yalnızca bu tarayıcıda durur */
const oku=()=>{try{const l=JSON.parse(localStorage.getItem('liste'));return Array.isArray(l)?l:[]}catch(e){return[]}},yaz=l=>{try{localStorage.setItem('liste',JSON.stringify(l))}catch(e){}isaretle()};
const say=(o,p)=>{try{window.gtag&&gtag('event',o,p||{})}catch(e){}};
const Liste=window.Liste={oku,yaz,var:k=>oku().some(x=>x.k===k),sil:k=>yaz(oku().filter(x=>x.k!==k)),cevir:(k,p)=>{const l=oku(),v=l.findIndex(x=>x.k===k);if(v>=0)l.splice(v,1);else{if(l.length>=60)return false;l.push({k,p:+p||0});say('add_to_list')}yaz(l);return v<0}};
function isaretle(){const l=oku(),K=new Set(l.map(x=>x.k));$$('[data-l]').filter(b=>b.classList.contains('ekle')).forEach(b=>{const v=K.has(b.dataset.l),y=b.classList.contains('yz');b.classList.toggle('on',v);b.setAttribute('aria-pressed',v);b.textContent=y?(v?'✓ Listende':'+ Listeme ekle'):v?'✓':'+'});
 const t=$('.tab [data-t=listem]');if(t){let i=$('i',t);if(l.length){if(!i){i=el('i');t.append(i)}i.textContent=l.length}else if(i)i.remove()}
 const s=$('#lsv');if(s){s.hidden=!l.length;const b=$('b',s);if(b)b.textContent=`Listende ${l.length} ürün var`}}
Liste.isaretle=isaretle;
d.addEventListener('click',e=>{const b=e.target.closest('.ekle[data-l]');if(b){e.preventDefault();Liste.cevir(b.dataset.l,b.dataset.p);return}
 const h=e.target.closest('.hzr button');if(h){const g=d.getElementById(h.parentNode.dataset.i);if(g){g.value=h.textContent.replace(/\s*TL$/,'');g.dispatchEvent(new Event('input',{bubbles:true}))}return}
 const w=e.target.closest('.wa');if(w){const k=w.closest('.kutu')||d,m=[($('h1')||{}).textContent,...$$('.snc>div',k).map(x=>{const b=$('b',x).textContent.trim(),a=x.textContent.replace(b,'').trim();return a[0].toLocaleUpperCase('tr')+a.slice(1)+': '+b}),location.origin+location.pathname].join('\n');say('share');open('https://wa.me/?text='+encodeURIComponent(m),'_blank','noopener');return}
 const c=e.target.closest('[data-ics]');if(c){const s=d.getElementById(c.dataset.ics),t=s.options[s.selectedIndex].text.split(' '),a='Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık'.split(' ').indexOf(t[0])+1,g=(+t[1]+1)+String(a).padStart(2,'0')+'01';
  const x=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Enflasyonmetre//TR','BEGIN:VEVENT','UID:kira-'+g+'@enflasyonmetre.online','DTSTAMP:'+new Date().toISOString().replace(/[-:]|\.\d+/g,''),'DTSTART;VALUE=DATE:'+g,'RRULE:FREQ=YEARLY','SUMMARY:Kira yenileme ayı','DESCRIPTION:Güncel kira artış oranı: https://enflasyonmetre.online/kira-artis-orani/','BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:Kira yenileme ayı','TRIGGER:-P7D','END:VALARM','END:VEVENT','END:VCALENDAR'].join('\r\n'),l=el('a');l.href=URL.createObjectURL(new Blob([x],{type:'text/calendar'}));l.download='kira-yenileme.ics';l.click()}});
/* uzun tablolar: satırlar HTML'de durur, ilk bölümü görünür */
$$('table[data-g]').forEach(t=>{const r=$$('tr',t).slice(1),n=+t.dataset.g;let acik=false,q='';const b=el('button','dev'),ciz=()=>{let i=0;r.forEach(x=>{const v=!q||x.k_.includes(q);x.hidden=!v||(!acik&&!q&&i>=n);if(v)i++});b.hidden=acik||!!q};
 b.type='button';b.textContent=`Tümünü göster (${r.length})`;b.onclick=()=>{acik=true;ciz()};t.after(b);
 if(r.length>=40){r.forEach(x=>x.k_=kat(x.cells[0].textContent));const a=el('input','tara');a.type='search';a.placeholder='Bu listede ara';a.setAttribute('aria-label','Bu listede ara');a.oninput=()=>{q=kat(a.value.trim());ciz()};t.before(a)}ciz()});
/* alt menü */
let S=null;function sayfa(b,ic){if(S)S.remove();S=el('dialog','syf');const k=el('div'),x=el('button','x','×');x.type='button';x.setAttribute('aria-label','Kapat');x.onclick=()=>S.close();k.append(x,el('h2','',b),ic);S.append(k);S.onclick=e=>{if(e.target===S)S.close()};d.body.append(S);S.showModal()}
$$('.tab [data-t]').forEach(a=>{const t=a.dataset.t;if(t=='hesap')a.onclick=e=>{e.preventDefault();const k=el('div');[['Emekli ve memur zammı','/emekli-zammi/'],['Asgari ücretle ne alınır?','/asgari-ucret/'],['Kira artışı','/kira-artis-orani/'],['Enflasyon hesaplama','/enflasyon-hesaplama/'],['Aylık mutfak masrafı','/mutfak-masrafi/'],['En ucuz sepet','/sepet/']].forEach(([x,u])=>{const l=el('a','',x);l.href=u;k.append(l)});sayfa('Hesapla',k)};
 if(t=='menu')a.onclick=e=>{const m=$('main .altl');if(!m)return;e.preventDefault();sayfa('Bütün bölümler',m.cloneNode(true))}});
/* Pinti düğmesi: aşağı kaydırırken ve form doldururken çekilir */
const P=d.getElementById('asb'),dar=matchMedia('(max-width:860px)');if(P){let y=scrollY,f=false;const g=v=>P.classList.toggle('gz',dar.matches&&(v||f));addEventListener('scroll',()=>{const n=scrollY;if(Math.abs(n-y)>8){g(n>y&&n>80);y=n}},{passive:true});d.addEventListener('focusin',e=>{if(e.target.matches('main input,main select,main textarea')){f=true;g(true)}});d.addEventListener('focusout',()=>{f=false;g(false)});P.setAttribute('aria-label',"Pinti'ye sor")}
/* son seçilen il */
const IL=d.getElementById('il');if(IL){try{const v=localStorage.getItem('il');if(v&&[...IL.options].some(o=>o.value==v)){IL.value=v;IL.dispatchEvent(new Event('change'))}}catch(e){}IL.addEventListener('change',()=>{try{localStorage.setItem('il',IL.value)}catch(e){}})}
isaretle();addEventListener('storage',isaretle)})();
