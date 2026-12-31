/** Enflasyonmetre: fiş okuma ve üyelik sunucusu. */
function doGet(e) {
  var f = e && e.parameter && e.parameter.f;
  if (f === 'yayin') return yayinListe_();
  if (f === 'trafik') return trafikVer_();
  if (f === 'trafiksor') return trafikGet_(e.parameter);
  if (f === 'resim') return fisJson_(yayinResim_(String(e.parameter.id || ''), false));
  return f === 'fiyat' ? fiyatVer_() : ContentService.createTextOutput('ok');
}
function doPost(e) {
  var q; try { q = JSON.parse(e.postData.contents); } catch (x) { return fisJson_({ hata: 'istek' }); }
  if (q && q.is === 'trafik') return fisJson_(trafikYaz_(q));
  if (q && q.Data) return fisJson_(trafikPost_(q, e.parameter || {}));
  return api_(q || {});
}
