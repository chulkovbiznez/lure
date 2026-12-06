#!/bin/bash
# 06.12.2026 Карточка «Способ входа»: почта переносится. Cloud Shell: bash deploy-maxlink2.sh  (откат: ~/kmail/do-maxlink2.js как egpwa/eg-maxlink.js)
set -e
BR=${BR:-claude/project-thread-fdyrqx}; R=https://raw.githubusercontent.com/chulkovbiznez/lure/$BR/sait-eagles/vhod-max; B=app.eaglesteam.ru
mkdir -p ~/kmail && cd ~/kmail
curl -fsS "$R/p_maxlink_wrap.py?nc=$RANDOM" -o p_maxlink_wrap.py
curl -s "https://$B/egpwa/eg-maxlink.js?nc=$RANDOM" -o do-maxlink2.js
grep -q "eg-maxlink.js v2" do-maxlink2.js || { echo "STOP: на сайте не тот eg-maxlink.js"; exit 1; }
cp do-maxlink2.js new-maxlink2.js
python3 p_maxlink_wrap.py new-maxlink2.js
echo "ОТКАТ: put-object ~/kmail/do-maxlink2.js как egpwa/eg-maxlink.js в бакет $B" >> rollback3.txt
yc storage s3api put-object --bucket $B --key egpwa/eg-maxlink.js --body new-maxlink2.js --content-type 'application/javascript; charset=utf-8' --cache-control no-cache >/dev/null
[ "$(curl -s "https://$B/egpwa/eg-maxlink.js?nc=$RANDOM" | md5sum | cut -c1-32)" = "$(md5sum < new-maxlink2.js | cut -c1-32)" ] && echo "eg-maxlink.js выложен, md5 совпал (откат: do-maxlink2.js)" || echo MISMATCH
