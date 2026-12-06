#!/bin/bash
# 06.12.2026 Регистрация на одной странице + без обязательных контактов + кнопки в стиле EAGLES.
# Cloud Shell: bash deploy-mail3.sh go | page   (go = сервер, page = страница index.html). Откат: ~/kmail/rollback3.txt
set -e
BR=${BR:-claude/project-thread-fdyrqx}; R=https://raw.githubusercontent.com/chulkovbiznez/lure/$BR/sait-eagles/vhod-max
FID=d4e7hbmkhkj14dq3e8ip; OLD=d4eg0rrvr0p47eitfr2f; B=app.eaglesteam.ru; FOLDER=b1gdk9v2q7ufbktofk7o
mkdir -p ~/kmail && cd ~/kmail
cur_ver(){ yc serverless function version get-by-tag --function-id $FID --tag '$latest' --format json | jq -r .id; }
if [ "$1" = go ]; then
  [ "$(cur_ver)" = "$OLD" ] || { echo "STOP: живая версия $(cur_ver), а ждали $OLD"; exit 1; }
  curl -fsS "$R/p_nocontact_server.py?nc=$RANDOM" -o p_nocontact_server.py
  rm -rf pkg3 && mkdir pkg3 && cp -r pkg/. pkg3/
  python3 p_nocontact_server.py pkg3/server.js && node --check pkg3/server.js && node --check pkg3/index.js && echo "синтаксис ok"
  yc serverless function version get $OLD --format json > old3.json
  SA=$(jq -r .service_account_id old3.json)
  ENVS=$(jq -r '.environment|to_entries|map("\(.key)=\(.value)")|join(",")' old3.json)
  SECS=$(jq -r '.secrets[]|"--secret environment-variable=\(.environment_variable),id=\(.id),version-id=\(.version_id),key=\(.key)"' old3.json | tr '\n' ' ')
  MEM=$(( $(jq -r .resources.memory old3.json) / 1048576 ))m; TO=$(jq -r .execution_timeout old3.json); CC=$(jq -r '.concurrency // 1' old3.json); RT=$(jq -r .runtime old3.json); EP=$(jq -r .entrypoint old3.json)
  echo "ОТКАТ сервера: yc serverless function version create --function-id $FID --source-version-id $OLD (env и секреты как в ~/kmail/old3.json)" > rollback3.txt
  yc serverless function version create --function-id $FID --runtime $RT --entrypoint $EP --memory $MEM --execution-timeout $TO --concurrency $CC \
    --service-account-id $SA --log-folder-id $FOLDER --source-path pkg3 --environment "$ENVS" $SECS --format json | jq -r '"NEW " + .id + " " + .status'
  echo GO_DONE; exit 0
fi
if [ "$1" = page ]; then
  for f in p_mail_btn.py p_onepage.py; do curl -fsS "$R/$f?nc=$RANDOM" -o $f; done
  curl -s "https://$B/index.html?nc=$RANDOM" -o do-index3.html
  grep -q 'id="chMail"' do-index3.html || { echo "STOP: на сайте нет окна выбора"; exit 1; }
  grep -q 'id="onePage"' do-index3.html && { echo "STOP: одностраничная уже выложена"; exit 1; }
  M=$(md5sum < do-index3.html | cut -c1-32); cp do-index3.html new-index3.html
  python3 p_mail_btn.py new-index3.html && python3 p_onepage.py new-index3.html
  [ "$(curl -s "https://$B/index.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$M" ] || { echo "STOP: страница изменилась"; exit 1; }
  echo "ОТКАТ страницы: put-object ~/kmail/do-index3.html как index.html в бакет $B" >> rollback3.txt
  yc storage s3api put-object --bucket $B --key index.html --body new-index3.html --content-type 'text/html; charset=utf-8' --cache-control no-cache >/dev/null
  [ "$(curl -s "https://$B/index.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$(md5sum < new-index3.html | cut -c1-32)" ] && echo "index.html выложена, md5 совпал" || echo MISMATCH
  exit 0
fi
echo "Использование: bash deploy-mail3.sh go|page"
