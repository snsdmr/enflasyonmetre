#!/bin/bash
# Kullanim: yap.sh cikti.apk [deneme]   (deneme: sahte sunucuya bakan surum)
set -e; cd "$(dirname "$0")"; C="$(realpath -m "$1")"; T=$(mktemp -d); cp -r src res AndroidManifest.xml "$T"; cd "$T"
if [ "$2" = deneme ]; then sed -i -E 's#ARSIV = "[^"]+"#ARSIV = "http://10.0.2.2:8099/arsiv"#; s#IBB = "[^"]+"#IBB = "http://10.0.2.2:8099/ibb"#' src/online/enflasyonmetre/trafik/Is.java; sed -i 's#android:allowBackup#android:usesCleartextTraffic="true" android:allowBackup#' AndroidManifest.xml; fi
B=$(ls -d "$ANDROID_HOME"/build-tools/3[4-6]* | sort -V | tail -1); P=$(ls -d "$ANDROID_HOME"/platforms/android-3[4-6] | sort -V | head -1)/android.jar
"$B/aapt2" compile --dir res -o r.zip; "$B/aapt2" link -I "$P" --manifest AndroidManifest.xml -o a.apk r.zip
mkdir s d; javac -encoding UTF-8 -source 8 -target 8 -bootclasspath "$P" -d s $(find src -name '*.java') 2>&1 | grep -v warning || true
"$B/d8" --release --min-api 23 --lib "$P" --output d $(find s -name '*.class'); (cd d; zip -q ../a.apk classes.dex)
"$B/zipalign" -f 4 a.apk b.apk
keytool -genkeypair -keystore k.jks -storepass gecici1 -keypass gecici1 -alias k -keyalg RSA -keysize 2048 -validity 20000 -dname CN=Enflasyonmetre 2>/dev/null
"$B/apksigner" sign --ks k.jks --ks-pass pass:gecici1 --out "$C" b.apk; "$B/apksigner" verify --print-certs "$C" | head -2; ls -l "$C"
