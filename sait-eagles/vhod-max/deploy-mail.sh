#!/bin/bash
# 06.12.2026 Российская почта + выбор «почта или МАКС» + карточка «Способ входа» + ПИН на выбор.
# Cloud Shell: bash deploy-mail.sh prep | go | page   (prep ничего не выкладывает; go и page — только после «да» Андрея)
# Секреты нигде не печатаются.
set -e
MODE=${1:-prep}
BR=${BR:-claude/project-thread-fdyrqx}; R=https://raw.githubusercontent.com/chulkovbiznez/lure/$BR/sait-eagles/vhod-max
FID=d4e7hbmkhkj14dq3e8ip; OLD=d4eq3hm3r4kmbgp9c9qh; B=app.eaglesteam.ru; FOLDER=b1gdk9v2q7ufbktofk7o
IDX_MD5=1a752c424cd7be428f5d45c5b32af132; PRF_MD5=306abbf167ffe40ce0239fba79a97876   # страницы на сайте 06.12.2026 (сверяются)
mkdir -p ~/kmail && cd ~/kmail
cur_ver(){ yc serverless function version get-by-tag --function-id $FID --tag '$latest' --format json | jq -r .id; }
if [ "$MODE" = prep ]; then
  [ "$(cur_ver)" = "$OLD" ] || { echo "STOP: живая версия $(cur_ver), а ждали $OLD"; exit 1; }
  PK=~/kmax/pkg; [ -f $PK/server.js ] && [ -f $PK/index.js ] && grep -q max_start $PK/server.js || { echo "STOP: нет $PK с МАКС-правками"; exit 1; }
  for f in p_mail_server.py p_mail_index_html.py p_mail_profile.py eg-maxlink.js; do curl -fsS "$R/$f?nc=$RANDOM" -o $f; done
  rm -rf pkg && mkdir pkg && cp -r $PK/. pkg/
  python3 p_mail_server.py pkg/server.js && node --check pkg/server.js && node --check pkg/index.js && echo "сервер: синтаксис ok"
  curl -s "https://$B/index.html?nc=$RANDOM" -o do-index.html; curl -s "https://$B/profile.html?nc=$RANDOM" -o do-profile.html
  [ "$(md5sum < do-index.html | cut -c1-32)" = "$IDX_MD5" ] || { echo "STOP: index.html на сайте изменился ($(md5sum < do-index.html | cut -c1-32))"; exit 1; }
  [ "$(md5sum < do-profile.html | cut -c1-32)" = "$PRF_MD5" ] || { echo "STOP: profile.html на сайте изменился ($(md5sum < do-profile.html | cut -c1-32))"; exit 1; }
  cp do-index.html new-index.html && python3 p_mail_index_html.py new-index.html
  cp do-profile.html new-profile.html && python3 p_mail_profile.py new-profile.html
  node --check eg-maxlink.js && echo "eg-maxlink.js ok"
  yc serverless function version get $OLD --format json > old.json
  echo "новая index: $(wc -c < new-index.html) байт; новый profile: $(wc -c < new-profile.html) байт"
  echo PREP_DONE; exit 0
fi
SA=$(jq -r .service_account_id old.json)
if [ "$MODE" = go ]; then
  [ "$(cur_ver)" = "$OLD" ] || { echo "STOP: живая версия изменилась"; exit 1; }
  [ -f pkg/server.js ] || { echo "STOP: сначала prep"; exit 1; }
  ENVS=$(jq -r '.environment|to_entries|map("\(.key)=\(.value)")|join(",")' old.json)
  SECS=$(jq -r '.secrets[]|"--secret environment-variable=\(.environment_variable),id=\(.id),version-id=\(.version_id),key=\(.key)"' old.json | tr '\n' ' ')
  MEM=$(( $(jq -r .resources.memory old.json) / 1048576 ))m; TO=$(jq -r .execution_timeout old.json); CC=$(jq -r '.concurrency // 1' old.json); RT=$(jq -r .runtime old.json); EP=$(jq -r .entrypoint old.json)
  echo "ОТКАТ сервера: yc serverless function version create --function-id $FID --source-version-id $OLD (env и секреты как в ~/kmail/old.json)" > rollback.txt
  yc serverless function version create --function-id $FID --runtime $RT --entrypoint $EP --memory $MEM --execution-timeout $TO --concurrency $CC \
    --service-account-id $SA --log-folder-id $FOLDER --source-path pkg --environment "$ENVS" $SECS --format json | jq -r '"NEW " + .id + " " + .status'
  sleep 5
  echo "проверка: foreign_email -> $(curl -s "https://functions.yandexcloud.net/$FID?action=reg_request&first=Т&last=Т&email=t@gmail.com&tg=@test_user&consent=1" | cut -c1-80)"
  echo GO_DONE; exit 0
fi
if [ "$MODE" = page ]; then
  [ -f new-index.html ] && [ -f new-profile.html ] || { echo "STOP: сначала prep"; exit 1; }
  [ "$(curl -s "https://$B/index.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$IDX_MD5" ] || { echo "STOP: index.html на сайте изменился после prep"; exit 1; }
  [ "$(curl -s "https://$B/profile.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$PRF_MD5" ] || { echo "STOP: profile.html на сайте изменился после prep"; exit 1; }
  curl -s "https://$B/egpwa/eg-maxlink.js?nc=$RANDOM" -o do-maxlink.js
  { echo "ОТКАТ страниц: залить обратно ~/kmail/do-index.html (index.html), ~/kmail/do-profile.html (profile.html), ~/kmail/do-maxlink.js (egpwa/eg-maxlink.js) в бакет $B командой yc storage s3api put-object --bucket $B --key ... --body ... --content-type ... --cache-control no-cache"; } >> rollback.txt
  put(){ yc storage s3api put-object --bucket $B --key "$1" --body "$2" --content-type "$3" --cache-control no-cache >/dev/null; }
  put egpwa/eg-maxlink.js eg-maxlink.js 'application/javascript; charset=utf-8'
  put profile.html new-profile.html 'text/html; charset=utf-8'
  put index.html new-index.html 'text/html; charset=utf-8'
  for f in index profile; do [ "$(curl -s "https://$B/$f.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$(md5sum < new-$f.html | cut -c1-32)" ] && echo "$f.html выложена, md5 совпал" || echo "MISMATCH $f"; done
  exit 0
fi
