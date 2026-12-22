/* Fiş okunurken sayfadan çıkan ziyaretçiye sitenin her sayfasında "fişin hazır" bildirimi gösterir. */
(function(){const oku=(k,b)=>{try{return JSON.parse(localStorage.getItem(k))||b}catch(_){return b}},yaz=(k,v)=>{try{v==null?localStorage.removeItem(k):localStorage.setItem(k,JSON.stringify(v))}catch(_){}};
const F=window.fisDepo={oku,yaz,bekleyen:()=>{if(!window.fisDevam){yaz('fisBekle',null);return null}const b=oku('fisBekle',null);if(b&&Date.now()-b.t>3e5){yaz('fisBekle',null);return null}return b},liste:()=>oku('fisler',[]),
 ekle:(id,r)=>{const L=oku('fisler',[]).filter(x=>x.id!=id);L.unshift({id,t:Date.now(),r});yaz('fisler',L.slice(0,20));yaz('fisBekle',null)},
 sor:async(R,id)=>fetch(R,{method:'POST',body:JSON.stringify({s:'enflasyonmetre.online',action:'fisSonuc',id})}).then(x=>x.json()),
 haber:(ok)=>{try{if(document.hidden&&window.Notification&&Notification.permission=='granted'){const n=new Notification(ok?'Fişin hazır':'Fişin okunamadı',{body:ok?'Aynı alışveriş hangi markette ucuz, gör.':'Daha yakından ve ışıkta tekrar çek.',icon:'/assets/icon-192.png'});n.onclick=()=>{window.focus();location.href='/fis/';n.close()}}}catch(_){}
  if(document.hidden){const e=document.title;document.title=(ok?'✓ Fişin hazır':'Fiş okunamadı')+' | Enflasyonmetre';document.addEventListener('visibilitychange',()=>document.title=e,{once:true})}}};
const kutu=(h,ok)=>{let k=document.getElementById('fbil');if(!k){k=document.createElement('div');k.id='fbil';k.setAttribute('role','status');document.body.appendChild(k)}k.className=ok?'ok':'';k.innerHTML=h+'<button aria-label="Kapat">×</button>';k.querySelector('button').onclick=()=>k.remove()};
F.izle=async R=>{const b=F.bekleyen();if(!b)return;kutu('<i></i><span>Fişin okunuyor, gezmeye devam edebilirsin.</span>');
 for(;;){await new Promise(r=>setTimeout(r,4000));if(!F.bekleyen()){const v=F.liste().some(x=>x.id==b.id);v?kutu('<span><b>Fişin hazır.</b> <a href="/fis/#son">Sonucu gör</a></span>',1):kutu('<span>Fişin okunamadı. <a href="/fis/">Tekrar dene</a></span>');return}
  let r;try{r=await F.sor(R,b.id)}catch(_){continue}
  if(r.bekle||(r.hata=='yok'&&Date.now()-b.t<9e4))continue;
  if(r.urunler&&r.urunler.length){F.ekle(b.id,r);F.haber(1);kutu('<span><b>Fişin hazır.</b> <a href="/fis/#son">Sonucu gör</a></span>',1)}else{F.yaz('fisBekle',null);F.haber(0);kutu('<span>Fişin okunamadı. <a href="/fis/">Tekrar dene</a></span>')}return}}
})();
