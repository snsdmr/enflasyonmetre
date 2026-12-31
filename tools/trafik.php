<?php
/* Enflasyonmetre Istanbul trafik kaydi. Turkiye'deki bir hostinge yuklenir, cron ile 15 dakikada bir calisir.
   Once arsive sorar; o dilimi baska bir cihaz kaydettiyse veri indirmez. Sifre ya da kisisel bilgi icermez, sitenin dosyalarina dokunmaz. */
$A = getenv('TRF_A') ?: 'https://script.google.com/macros/s/AKfycbyiiJOo6ZJDfAXb45pddrzmYA3g0PpN3FSL-J15sDXfd9A_yV-6NuEMuSIiYq-I3RUtGQ/exec';
$B = getenv('TRF_B') ?: 'https://tkmservices.ibb.gov.tr/web/api/TrafficData/v4/SegmentData';
function al($u, $veri = null) {
  $c = curl_init($u);
  curl_setopt_array($c, [CURLOPT_RETURNTRANSFER => true, CURLOPT_FOLLOWLOCATION => true, CURLOPT_TIMEOUT => 60, CURLOPT_ENCODING => '', CURLOPT_USERAGENT => 'enflasyonmetre-bot/1.0 (+https://enflasyonmetre.online)']);
  if ($veri !== null) curl_setopt_array($c, [CURLOPT_POSTFIELDS => $veri, CURLOPT_HTTPHEADER => ['Content-Type: text/plain', 'Expect:']]);
  $t = curl_exec($c); $k = curl_getinfo($c, CURLINFO_HTTP_CODE);
  if ($t === false || $k !== 200) exit('Baglanamadi: ' . parse_url($u, PHP_URL_HOST) . ' (' . $k . ' ' . curl_error($c) . ")\n");
  return $t;
}
header('Content-Type: text/plain; charset=utf-8');
if (trim(al($A . '?f=trafiksor&t=hosting&ad=Hosting')) !== 'BOS') exit("Tamam: bu dilimin kaydi zaten var\n");
echo strpos(al($A . '?t=hosting&ad=Hosting', base64_encode(gzencode(al($B)))), 'tamam') !== false ? "Tamam: trafik kaydedildi\n" : "Arsiv kaydi kabul etmedi\n";
