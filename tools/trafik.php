<?php
/* Enflasyonmetre İstanbul trafik toplayıcısı. Türkiye'deki bir hostinge yüklenir, 15 dakikada bir çalıştırılır (cron: her 15 dakikada, dakika 0,15,30,45).
   Gece 22.00-06.00 arası yarım saatte bir kayıt tutulur; fazlasını arşiv kendisi eler. Şifre ya da kişisel bilgi içermez. */
date_default_timezone_set('Europe/Istanbul');
const SITE = 'https://enflasyonmetre.online', IBB = 'https://tkmservices.ibb.gov.tr/web/api/TrafficData/';
const ARSIV = 'https://script.google.com/macros/s/AKfycbyiiJOo6ZJDfAXb45pddrzmYA3g0PpN3FSL-J15sDXfd9A_yV-6NuEMuSIiYq-I3RUtGQ/exec';
const CH = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
function al($u, $veri = null) {
  for ($i = 0; $i < 3; $i++) {
    $c = curl_init($u);
    curl_setopt_array($c, [CURLOPT_RETURNTRANSFER => true, CURLOPT_FOLLOWLOCATION => true, CURLOPT_TIMEOUT => 40, CURLOPT_ENCODING => '', CURLOPT_USERAGENT => 'enflasyonmetre-bot/1.0 (+https://enflasyonmetre.online)']);
    if ($veri !== null) curl_setopt($c, CURLOPT_POSTFIELDS, $veri);
    $t = curl_exec($c); $k = curl_getinfo($c, CURLINFO_HTTP_CODE);
    if ($t !== false && $k === 200) return $t;
    sleep(3);
  }
  exit("alinamadi: $u ($k)\n");
}
function hesap($L, $D) {
  $t = $y = $h = $ht = 0;
  foreach ($L as [$s, $u]) { $x = $D[$s] ?? null; if (!$x || empty($x['C'])) continue; $t += $u; if ($x['C'] >= 4) $y += $u; if (($x['V'] ?? 0) > 0) { $h += $x['V'] * $u; $ht += $u; } }
  return $t ? [(int) floor($y / $t * 100 + .5), $ht ? (int) floor($h / $ht + .5) : -1] : [-1, -1];
}
$sor = json_decode(al(ARSIV, json_encode(['is' => 'trafik', 'sor' => 1])), true);
if (empty($sor['bos'])) exit("bu dilimin kaydi var\n");
[$ilce, $yapi] = explode("\n#\n", trim(al(SITE . '/assets/trafik-harita.txt')));
$D = []; foreach (json_decode(al(IBB . 'v4/SegmentData'), true)['Data'] as $x) $D[$x['S']] = $x;
$T = json_decode(al(IBB . 'v1/TrafficIndex_Sc1_Cont'), true);
$d = $y = $S = [];
foreach (explode("\n", $ilce) as $l) {
  $L = []; foreach (explode(' ', substr($l, strpos($l, ':') + 1)) as $p) { preg_match('/^(\w+)\.(\w+)(\+?)$/', $p, $m); $s = intval($m[1], 36); $u = intval($m[2], 36); $L[] = [$s, $u]; if ($m[3]) $L[] = [$s + 10000, $u]; }
  foreach ($L as $q) $S[] = $q[0];
  array_push($d, ...hesap($L, $D));
}
foreach (explode("\n", $yapi) as $l) {
  $L = []; foreach (explode(' ', explode(';', $l)[2]) as $p) { preg_match('/^(\w+)[<>](\w+)$/', $p, $m); $L[] = [intval($m[1], 36), intval($m[2], 36)]; }
  array_push($y, ...hesap($L, $D));
}
$h = ''; foreach ($S as $s) { $x = $D[$s] ?? []; $n = ((($x['C'] ?? 0) & 7) * 256) + max(0, min(255, $x['V'] ?? 0)); $h .= CH[$n >> 6] . CH[$n & 63]; }
echo al(ARSIV, json_encode(['is' => 'trafik', 'i' => [(int) $T['TI'], (int) $T['TI_Av'], (int) $T['TI_An']], 'd' => $d, 'y' => $y, 'h' => $h])), "\n";
