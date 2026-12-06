#!/bin/bash
# 06.12.2026 Подпись контакта Один контакт. Обязательно. Cloud Shell: bash deploy-mail8.sh   (только index.html; откат ~/kmail/do-index8.html)
set -e
BR=${BR:-claude/project-thread-fdyrqx}; R=https://raw.githubusercontent.com/chulkovbiznez/lure/$BR/sait-eagles/vhod-max; B=app.eaglesteam.ru
mkdir -p ~/kmail && cd ~/kmail
curl -fsS "$R/p_contact_label2.py?nc=$RANDOM" -o p_contact_label2.py
curl -s "https://$B/index.html?nc=$RANDOM" -o do-index8.html
grep -q 'id="contMenu"' do-index8.html || { echo "STOP: на сайте нет меню контакта"; exit 1; }
M=$(md5sum < do-index8.html | cut -c1-32); cp do-index8.html new-index8.html
python3 p_contact_label2.py new-index8.html
[ "$(curl -s "https://$B/index.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$M" ] || { echo "STOP: страница изменилась"; exit 1; }
echo "ОТКАТ: put-object ~/kmail/do-index8.html как index.html в бакет $B" >> rollback3.txt
yc storage s3api put-object --bucket $B --key index.html --body new-index8.html --content-type 'text/html; charset=utf-8' --cache-control no-cache >/dev/null
[ "$(curl -s "https://$B/index.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$(md5sum < new-index8.html | cut -c1-32)" ] && echo "index.html выложена, md5 совпал (откат: do-index8.html)" || echo MISMATCH
