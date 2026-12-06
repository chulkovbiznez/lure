#!/bin/bash
# 06.12.2026 Кружок наставника: золотая заливка вместо вшитого фото. Cloud Shell: bash deploy-mail11.sh  (только index.html; откат ~/kmail/do-index11.html)
set -e
BR=${BR:-claude/project-thread-fdyrqx}; R=https://raw.githubusercontent.com/chulkovbiznez/lure/$BR/sait-eagles/vhod-max; B=app.eaglesteam.ru
mkdir -p ~/kmail && cd ~/kmail
curl -fsS "$R/p_mentor_av.py?nc=$RANDOM" -o p_mentor_av.py
curl -s "https://$B/index.html?nc=$RANDOM" -o do-index11.html
grep -q 'id="contMenu"' do-index11.html || { echo "STOP: на сайте нет меню контакта"; exit 1; }
M=$(md5sum < do-index11.html | cut -c1-32); cp do-index11.html new-index11.html
python3 p_mentor_av.py new-index11.html
[ "$(curl -s "https://$B/index.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$M" ] || { echo "STOP: страница изменилась"; exit 1; }
echo "ОТКАТ: put-object ~/kmail/do-index11.html как index.html в бакет $B" >> rollback3.txt
yc storage s3api put-object --bucket $B --key index.html --body new-index11.html --content-type 'text/html; charset=utf-8' --cache-control no-cache >/dev/null
[ "$(curl -s "https://$B/index.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$(md5sum < new-index11.html | cut -c1-32)" ] && echo "index.html выложена, md5 совпал (откат: do-index11.html)" || echo MISMATCH
