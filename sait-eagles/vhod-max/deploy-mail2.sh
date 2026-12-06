#!/bin/bash
# 06.12.2026 кнопки выбора в стиле EAGLES. Cloud Shell: bash deploy-mail2.sh   (только страница index.html; откат ~/kmail/do-index2.html)
set -e
BR=${BR:-claude/project-thread-fdyrqx}; R=https://raw.githubusercontent.com/chulkovbiznez/lure/$BR/sait-eagles/vhod-max; B=app.eaglesteam.ru
mkdir -p ~/kmail && cd ~/kmail
curl -fsS "$R/p_mail_btn.py?nc=$RANDOM" -o p_mail_btn.py
curl -s "https://$B/index.html?nc=$RANDOM" -o do-index2.html
grep -q 'id="chMail"' do-index2.html || { echo "STOP: на сайте нет окна выбора"; exit 1; }
M=$(md5sum < do-index2.html | cut -c1-32); cp do-index2.html new-index2.html && python3 p_mail_btn.py new-index2.html
[ "$(curl -s "https://$B/index.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$M" ] || { echo "STOP: страница изменилась"; exit 1; }
yc storage s3api put-object --bucket $B --key index.html --body new-index2.html --content-type 'text/html; charset=utf-8' --cache-control no-cache >/dev/null
[ "$(curl -s "https://$B/index.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$(md5sum < new-index2.html | cut -c1-32)" ] && echo "index.html выложена, md5 совпал (откат: do-index2.html)" || echo MISMATCH
