adb install deneme.apk
adb shell am start -n online.enflasyonmetre.trafik/.Ana; sleep 4
adb exec-out screencap -p > out/ekran1.png
adb shell cmd wifi status | head -3; adb shell dumpsys jobscheduler online.enflasyonmetre.trafik | grep -m12 -E "JOB|periodic|PERIODIC|Required|Unsatisfied|PERSIST"
adb logcat -d -s TRAFIK; echo "--- arka plan"; adb shell input keyevent HOME; sleep 1
adb shell cmd jobscheduler run -f online.enflasyonmetre.trafik 1; sleep 8; adb logcat -d -s TRAFIK
adb shell am start -n online.enflasyonmetre.trafik/.Ana; sleep 3; adb exec-out screencap -p > out/ekran2.png
adb logcat -d | grep -E "AndroidRuntime|FATAL" | head
cp deneme.apk out/ || true
