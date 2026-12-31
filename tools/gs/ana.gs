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
  var q; try { var m = e.postData.contents; q = JSON.parse(m.slice(0, 4) === 'H4sI' && m.length < 4e5 ? Utilities.ungzip(Utilities.newBlob(Utilities.base64Decode(m), 'application/x-gzip')).getDataAsString() : m); } catch (x) { return fisJson_({ hata: 'istek' }); }
  if (q && q.is === 'trafik') return fisJson_(trafikYaz_(q));
  if (q && q.Data) return fisJson_(trafikPost_(q, e.parameter || {}));
  return api_(q || {});
}
