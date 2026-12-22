/** Enflasyonmetre: fiş okuma ve üyelik sunucusu. */
function doGet(e) { return e && e.parameter && e.parameter.f === 'fiyat' ? fiyatVer_() : ContentService.createTextOutput('ok'); }
function doPost(e) {
  var q; try { q = JSON.parse(e.postData.contents); } catch (x) { return fisJson_({ hata: 'istek' }); }
  return api_(q || {});
}
