#!/bin/bash
# 06.12.2026 Меню контакта под именем (обязателен один). Cloud Shell: bash deploy-mail4.sh   (только index.html; откат ~/kmail/do-index4.html)
set -e
BR=${BR:-claude/project-thread-fdyrqx}; R=https://raw.githubusercontent.com/chulkovbiznez/lure/$BR/sait-eagles/vhod-max; B=app.eaglesteam.ru
mkdir -p ~/kmail && cd ~/kmail
curl -fsS "$R/p_contact_menu.py?nc=$RANDOM" -o p_contact_menu.py
curl -s "https://$B/index.html?nc=$RANDOM" -o do-index4.html
grep -q 'id="onePage"' do-index4.html || { echo "STOP: на сайте нет одностраничной регистрации"; exit 1; }
grep -q 'id="contMenu"' do-index4.html && { echo "STOP: меню контакта уже выложено"; exit 1; }
M=$(md5sum < do-index4.html | cut -c1-32); cp do-index4.html new-index4.html
python3 p_contact_menu.py new-index4.html
[ "$(curl -s "https://$B/index.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$M" ] || { echo "STOP: страница изменилась"; exit 1; }
echo "ОТКАТ: put-object ~/kmail/do-index4.html как index.html в бакет $B" >> rollback3.txt
yc storage s3api put-object --bucket $B --key index.html --body new-index4.html --content-type 'text/html; charset=utf-8' --cache-control no-cache >/dev/null
[ "$(curl -s "https://$B/index.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$(md5sum < new-index4.html | cut -c1-32)" ] && echo "index.html выложена, md5 совпал (откат: do-index4.html)" || echo MISMATCH
