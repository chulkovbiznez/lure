#!/bin/bash
# 06.12.2026 Подпись поля контакта. Cloud Shell: bash deploy-mail6.sh   (только index.html; откат ~/kmail/do-index6.html)
set -e
BR=${BR:-claude/project-thread-fdyrqx}; R=https://raw.githubusercontent.com/chulkovbiznez/lure/$BR/sait-eagles/vhod-max; B=app.eaglesteam.ru
mkdir -p ~/kmail && cd ~/kmail
curl -fsS "$R/p_contact_label.py?nc=$RANDOM" -o p_contact_label.py
curl -s "https://$B/index.html?nc=$RANDOM" -o do-index6.html
grep -q 'id="contMenu"' do-index6.html || { echo "STOP: на сайте нет меню контакта"; exit 1; }
M=$(md5sum < do-index6.html | cut -c1-32); cp do-index6.html new-index6.html
python3 p_contact_label.py new-index6.html
[ "$(curl -s "https://$B/index.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$M" ] || { echo "STOP: страница изменилась"; exit 1; }
echo "ОТКАТ: put-object ~/kmail/do-index6.html как index.html в бакет $B" >> rollback3.txt
yc storage s3api put-object --bucket $B --key index.html --body new-index6.html --content-type 'text/html; charset=utf-8' --cache-control no-cache >/dev/null
[ "$(curl -s "https://$B/index.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$(md5sum < new-index6.html | cut -c1-32)" ] && echo "index.html выложена, md5 совпал (откат: do-index6.html)" || echo MISMATCH
