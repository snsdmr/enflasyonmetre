/* Kur, altın ve İstanbul trafiği: sayfa açıkken dakikada bir tazelenir. Alınamazsa sayfadaki son kayıt ve saati kalır. */
(function(){
var A='https://finans.truncgil.com/api/v1/rates',T='https://tkmservices.ibb.gov.tr/web/api/TrafficData/v1/TrafficIndex_Sc1_Cont';
var q=function(s){return [].slice.call(document.querySelectorAll(s))};
function para(n,tam){var o=tam&&n>=1000?0:2;return n.toLocaleString('tr-TR',{minimumFractionDigits:o,maximumFractionDigits:o})}
function deg(c){return Math.abs(c)<.005?'değişmedi':(c>0?'▲':'▼')+' %'+para(Math.abs(c))}
function yaz(e,t){if(e.textContent!==t)e.textContent=t}
function al(u){return fetch(u,{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()})}
function kur(){al(A).then(function(j){
  q('[data-k]').forEach(function(e){var x=j.data[e.dataset.k];if(!x||!x.selling||!x.buying)return;
    q2(e,'.sa_',para(x.selling,e.dataset.tam)+' TL');q2(e,'.al_',para(x.buying,e.dataset.tam)+' TL');
    var d=e.querySelector('.dg_');if(d){yaz(d,deg(x.change||0));if(d.dataset.r)d.className='dg_ '+(x.change>.004?'up':x.change<-.004?'down':'')}});
  q('.psa').forEach(function(e){yaz(e,j.meta.updated_at.slice(11,16))});
  window.PIYASA=j.data;document.dispatchEvent(new Event('piyasa'))}).catch(function(){})}
function q2(e,s,t){var x=e.querySelector(s);if(x)yaz(x,t)}
function trafik(){var L=q('[data-trafik]');if(!L.length)return;al(T).then(function(j){if(typeof j.TI!=='number')throw 0;
  L.forEach(function(e){q2(e,'.sa_','%'+j.TI);q2(e,'.dg_','Avrupa %'+j.TI_Av+', Anadolu %'+j.TI_An)})})
  .catch(function(){L.forEach(function(e){if(e.querySelector('.sa_').textContent==='–')q2(e,'.dg_','şu an alınamadı')})})}
function hep(){if(!document.hidden){kur();trafik()}}
hep();setInterval(hep,60000);document.addEventListener('visibilitychange',hep);
})();
