@echo off
title Enflasyonmetre trafik kaydi
powershell -NoProfile -ExecutionPolicy Bypass -Command "$t=[IO.File]::ReadAllText('%~f0');$i=$t.LastIndexOf('#'+'PS#');Invoke-Expression $t.Substring($i+4)"
if not defined SESSIZ pause
exit /b
#PS#
$k="$env:LOCALAPPDATA\EnflasyonmetreTrafik"; New-Item -ItemType Directory -Force $k | Out-Null
$ad=''; if(-not $env:SESSIZ){Write-Host 'Bu bilgisayara bir ad ver (ornek: Annemin bilgisayari), sonra Enter tusuna bas.'; $ad=(Read-Host 'Ad').Trim()}
if(-not $ad){$ad=$env:COMPUTERNAME}
[IO.File]::WriteAllText("$k\ad.txt",$ad)
@'
$ProgressPreference='SilentlyContinue'; [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12
$A='https://script.google.com/macros/s/AKfycbyiiJOo6ZJDfAXb45pddrzmYA3g0PpN3FSL-J15sDXfd9A_yV-6NuEMuSIiYq-I3RUtGQ/exec'
$B='https://tkmservices.ibb.gov.tr/web/api/TrafficData/v4/SegmentData'
if(Test-Path "$PSScriptRoot\test.txt"){$A,$B=Get-Content "$PSScriptRoot\test.txt"}
$K='t=bilgisayar&ad='+[uri]::EscapeDataString((Get-Content "$PSScriptRoot\ad.txt" -Encoding UTF8))
$U='enflasyonmetre-bot/1.0 (+https://enflasyonmetre.online)'; $L="$PSScriptRoot\son.txt"
try{
  $d=[string](Invoke-WebRequest "$A`?f=trafiksor&$K" -UseBasicParsing -UserAgent $U -TimeoutSec 60).Content
  if($d -notmatch 'BOS'){$s='kayit zaten vardi'}
  else{
    $g="$PSScriptRoot\veri.json"; Invoke-WebRequest $B -UseBasicParsing -UserAgent $U -TimeoutSec 90 -OutFile $g
    $s=[string](Invoke-WebRequest "$A`?$K" -Method Post -InFile $g -ContentType 'text/plain' -UseBasicParsing -UserAgent $U -TimeoutSec 90).Content; Remove-Item $g
  }
}catch{$s='hata: '+$_.Exception.Message}
"$(Get-Date -Format 'yyyy-MM-dd HH:mm') $s" | Set-Content $L
'@ | Set-Content -Encoding ASCII "$k\trafik.ps1"
$e=New-ScheduledTaskAction -Execute "$env:SystemRoot\System32\conhost.exe" -Argument "--headless powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$k\trafik.ps1`""
$n=Get-Date; $b=$n.Date.AddHours($n.Hour).AddMinutes([math]::Floor($n.Minute/15)*15+16)
$t=New-ScheduledTaskTrigger -Once -At $b -RepetitionInterval (New-TimeSpan -Minutes 15)
$o=New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 5) -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName 'EnflasyonmetreTrafik' -Action $e -Trigger $t -Settings $o -Force | Out-Null
Start-ScheduledTask -TaskName 'EnflasyonmetreTrafik'; Start-Sleep 25
Write-Host ''; Write-Host 'Kuruldu. Bilgisayar acikken 15 dakikada bir arka planda calisir.'; Write-Host 'Kaldirmak icin trafik-kaldir.bat dosyasina cift tikla.'
if(Test-Path "$k\son.txt"){Write-Host ('Ilk deneme: '+(Get-Content "$k\son.txt"))}
