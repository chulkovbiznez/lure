#!/bin/bash
# 06.12.2026 Документы LURE: вход через МАКС или российскую почту. Cloud Shell: bash deploy-lure-docs.sh  (откат: ~/kmail/ldocs-do/*.html в бакет lure.eaglesteam.ru)
set -e
BR=${BR:-claude/project-thread-fdyrqx}; R=https://raw.githubusercontent.com/chulkovbiznez/lure/$BR/sait-eagles/vhod-max; B=lure.eaglesteam.ru
mkdir -p ~/kmail/ldocs-do ~/kmail/ldocs-new && cd ~/kmail
curl -fsS "$R/p_lure_docs.py?nc=$RANDOM" -o p_lure_docs.py
for f in politika soglasie oferta; do curl -fsS "https://$B/$f.html?nc=$RANDOM" -o ldocs-do/$f.html; cp ldocs-do/$f.html ldocs-new/$f.html; done
python3 p_lure_docs.py ldocs-new
for f in politika soglasie oferta; do
  yc storage s3api put-object --bucket $B --key $f.html --body ldocs-new/$f.html --content-type 'text/html; charset=utf-8' --cache-control no-cache >/dev/null
  [ "$(curl -s "https://$B/$f.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$(md5sum < ldocs-new/$f.html | cut -c1-32)" ] && echo "$f: md5 совпал" || echo "$f: MISMATCH"
done
echo "ОТКАТ LURE-документов: put-object ~/kmail/ldocs-do/*.html в бакет $B" >> rollback3.txt
