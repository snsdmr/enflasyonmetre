#!/bin/sh
# Enflasyonmetre trafik kaydi. Modem (OpenWrt, Keenetic/Entware, Asus Merlin), Raspberry Pi, NAS, Mac ve Linux icin.
# AD: ekranda gorunecek ad (bosluksuz yaz). Cron satiri:  */15 * * * * sh /yol/trafik.sh
A='https://script.google.com/macros/s/AKfycbyiiJOo6ZJDfAXb45pddrzmYA3g0PpN3FSL-J15sDXfd9A_yV-6NuEMuSIiYq-I3RUtGQ/exec'
B='https://tkmservices.ibb.gov.tr/web/api/TrafficData/v4/SegmentData'
AD=${AD:-Modem}
U='enflasyonmetre-bot/1.0 (+https://enflasyonmetre.online)'
sleep "${BEKLE:-20}"
D=$(curl -sL -m 60 -A "$U" "$A?f=trafiksor&t=modem&ad=$AD") || exit 1
[ "$D" = BOS ] || exit 0
T=$(mktemp /tmp/trafik.XXXXXX) || exit 1
trap 'rm -f "$T"' EXIT
curl -sf -m 90 --compressed -A "$U" -o "$T" "$B" || curl -sf -m 90 -A "$U" -o "$T" "$B" || exit 1
curl -sL -m 90 -A "$U" -H 'Content-Type: text/plain' --data-binary "@$T" "$A?t=modem&ad=$AD"
echo
