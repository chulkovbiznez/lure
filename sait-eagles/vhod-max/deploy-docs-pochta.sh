#!/bin/bash
# 06.12.2026 Документы: вход через МАКС или российскую почту. Cloud Shell: bash deploy-docs-pochta.sh  (откат: ~/kmail/docs10-do/*.html)
set -e
BR=${BR:-claude/project-thread-fdyrqx}; R=https://raw.githubusercontent.com/chulkovbiznez/lure/$BR/sait-eagles/vhod-max; B=app.eaglesteam.ru
mkdir -p ~/kmail/docs10-do ~/kmail/docs10-new && cd ~/kmail
curl -fsS "$R/p_docs_pochta.py?nc=$RANDOM" -o p_docs_pochta.py
for f in politika soglasie soglashenie; do curl -fsS "https://$B/$f.html?nc=$RANDOM" -o docs10-do/$f.html; cp docs10-do/$f.html docs10-new/$f.html; done
python3 p_docs_pochta.py docs10-new
for f in politika soglasie soglashenie; do
  yc storage s3api put-object --bucket $B --key $f.html --body docs10-new/$f.html --content-type 'text/html; charset=utf-8' --cache-control no-cache >/dev/null
  [ "$(curl -s "https://$B/$f.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$(md5sum < docs10-new/$f.html | cut -c1-32)" ] && echo "$f: md5 совпал" || echo "$f: MISMATCH"
done
echo "ОТКАТ: put-object ~/kmail/docs10-do/*.html в бакет $B" >> rollback3.txt
