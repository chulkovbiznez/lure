#!/bin/bash
# 06.12.2026 Почта в карточке «Способ входа» мельче. Cloud Shell: bash deploy-maxlink3.sh  (откат: ~/kmail/do-maxlink3.js как egpwa/eg-maxlink.js)
set -e
BR=${BR:-claude/project-thread-fdyrqx}; R=https://raw.githubusercontent.com/chulkovbiznez/lure/$BR/sait-eagles/vhod-max; B=app.eaglesteam.ru
mkdir -p ~/kmail && cd ~/kmail
curl -fsS "$R/p_maxlink_wrap2.py?nc=$RANDOM" -o p_maxlink_wrap2.py
curl -s "https://$B/egpwa/eg-maxlink.js?nc=$RANDOM" -o do-maxlink3.js
grep -q "egML .row b{display:block;margin-top:3px;max-width:100%;overflow-wrap:anywhere;word-break:break-all}" do-maxlink3.js || { echo "STOP: на сайте не тот eg-maxlink.js"; exit 1; }
cp do-maxlink3.js new-maxlink3.js
python3 p_maxlink_wrap2.py new-maxlink3.js
echo "ОТКАТ: put-object ~/kmail/do-maxlink3.js как egpwa/eg-maxlink.js в бакет $B" >> rollback3.txt
yc storage s3api put-object --bucket $B --key egpwa/eg-maxlink.js --body new-maxlink3.js --content-type 'application/javascript; charset=utf-8' --cache-control no-cache >/dev/null
[ "$(curl -s "https://$B/egpwa/eg-maxlink.js?nc=$RANDOM" | md5sum | cut -c1-32)" = "$(md5sum < new-maxlink3.js | cut -c1-32)" ] && echo "eg-maxlink.js выложен, md5 совпал (откат: do-maxlink3.js)" || echo MISMATCH
