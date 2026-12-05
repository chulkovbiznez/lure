#!/bin/bash
# task 144 iPhone: uploads ios pages/icons, then pwa.js last. Run in Cloud Shell. Backup of live pwa.js first.
set -e
B=https://raw.githubusercontent.com/chulkovbiznez/lure/claude/project-thread-vqje2l/sait-eagles/ikonki-menyu-144
mkdir -p ~/k144c && cd ~/k144c
curl -fsSL $B/egpwa/pwa.js -o pwa-v3.js
for s in kontakty karty lure eyrie obuchenie; do curl -fsSL $B/ios/ios-$s.html -o ios-$s.html; curl -fsSL $B/ios/png/ic180-$s.png -o ic180-$s.png; done
[ "$(wc -c < pwa-v3.js)" = "24615" ] || { echo BAD-SIZE; exit 1; }
yc storage s3 cp s3://app.eaglesteam.ru/egpwa/pwa.js pwa-v2-backup.js >/dev/null
for s in kontakty karty eyrie obuchenie; do
  yc storage s3api put-object --bucket app.eaglesteam.ru --key egpwa/ios-$s.html --body ios-$s.html --content-type "text/html; charset=utf-8" --cache-control no-cache >/dev/null
  yc storage s3api put-object --bucket app.eaglesteam.ru --key egpwa/ic180-$s.png --body ic180-$s.png --content-type image/png >/dev/null
  echo up-$s
done
yc storage s3api put-object --bucket lure.eaglesteam.ru --key ios-lure.html --body ios-lure.html --content-type "text/html; charset=utf-8" --cache-control no-cache >/dev/null
yc storage s3api put-object --bucket lure.eaglesteam.ru --key ic180-lure.png --body ic180-lure.png --content-type image/png >/dev/null
echo up-lure
yc storage s3api put-object --bucket app.eaglesteam.ru --key egpwa/pwa.js --body pwa-v3.js --content-type "application/javascript; charset=utf-8" --cache-control no-cache >/dev/null
echo up-pwa
for u in https://eaglesteam.ru/egpwa/ios-karty.html https://eaglesteam.ru/egpwa/ic180-karty.png https://lure.eaglesteam.ru/ios-lure.html https://lure.eaglesteam.ru/ic180-lure.png; do echo "$(curl -s -o /dev/null -w '%{http_code}' $u) $u"; done
echo "pwa bytes: $(curl -s https://eaglesteam.ru/egpwa/pwa.js | wc -c)"
