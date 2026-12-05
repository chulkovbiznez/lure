#!/bin/bash
# 06.12.2026 Вход и регистрация через МАКС. Запуск в Cloud Shell: bash deploy-max.sh prep | go | page | hook
#   prep — только готовит и проверяет (ничего не выкладывает, живой сайт не трогает)
#   go   — создаёт новую версию eagles-server (только ПОСЛЕ «да» Андрея)
#   hook — подписывает бота на события (после go)
#   page — выкладывает новую index.html (только ПОСЛЕ проверки входа и «да»)
# Секреты (токен бота, секрет вебхука) нигде не печатаются.
set -e
MODE=${1:-prep}
BR=${BR:-claude/project-thread-sbpseo}; R=https://raw.githubusercontent.com/chulkovbiznez/lure/$BR/sait-eagles/vhod-max
FID=d4e7hbmkhkj14dq3e8ip; OLD=d4e15nkod44fs1o0331e; B=app.eaglesteam.ru; FOLDER=b1gdk9v2q7ufbktofk7o
URL="https://functions.yandexcloud.net/$FID"
mkdir -p ~/kmax && cd ~/kmax
if [ "$MODE" = prep ]; then
  CUR=$(yc serverless function version get-by-tag --function-id $FID --tag '$latest' --format json | jq -r .id)
  [ "$CUR" = "$OLD" ] || { echo "STOP: живая версия $CUR, а ждали $OLD"; exit 1; }
  PK=~/k499/pkg; [ -f $PK/server.js ] && [ -f $PK/index.js ] || { echo "STOP: нет $PK"; exit 1; }
  for f in p_max_server.py p_max_index.py p_max_index_html.py p_max_docs.py p_max_lure_html.py eg-maxlink.js; do curl -fsS "$R/$f?nc=$RANDOM" -o $f; done
  rm -rf pkg && mkdir pkg && cp -r $PK/. pkg/
  python3 p_max_server.py pkg/server.js && python3 p_max_index.py pkg/index.js
  node --check pkg/server.js && node --check pkg/index.js && echo "синтаксис ok"
  curl -s "https://$B/index.html?nc=$RANDOM" -o do-index.html
  echo "index.html на сайте: $(wc -c < do-index.html) байт md5 $(md5sum < do-index.html | cut -c1-32)"
  cp do-index.html new-index.html && python3 p_max_index_html.py new-index.html
  echo "новая index.html: $(wc -c < new-index.html) байт md5 $(md5sum < new-index.html | cut -c1-32)"
  rm -rf docs-do docs-new && mkdir docs-do docs-new
  for f in politika soglasie soglashenie oferta; do curl -s "https://$B/$f.html?nc=$RANDOM" -o docs-do/$f.html; done
  cp docs-do/* docs-new/ && { python3 p_max_docs.py docs-new || echo "ДОКУМЕНТЫ: якоря не совпали, нужна ручная правка"; }
  curl -s "https://lure.eaglesteam.ru/?nc=$RANDOM" -o lure-do.html; cp lure-do.html lure-new.html
  python3 p_max_lure_html.py lure-new.html LURE || echo "LURE: якоря не совпали, нужна ручная правка"
  yc serverless function version get $OLD --format json > old.json
  echo "env: $(jq -r '.environment|keys|join(",")' old.json); секреты: $(jq -r '[.secrets[].key]|join(",")' old.json)"
  # секрет вебхука: создаём один раз (значение не печатаем)
  if ! yc lockbox secret get --name login-max-hook >/dev/null 2>&1; then
    HK=$(openssl rand -hex 24)
    yc lockbox secret create --name login-max-hook --description "Webhook secret MAX bot EAGLES Vhod" --payload "[{'key': 'MAXLOGIN_HOOK_SECRET', 'text_value': '$HK'}]" >/dev/null && echo "секрет login-max-hook создан"
    unset HK
  else echo "секрет login-max-hook уже есть"; fi
  echo PREP_DONE
  exit 0
fi
SA=$(jq -r .service_account_id old.json 2>/dev/null || yc serverless function version get $OLD --format json | jq -r .service_account_id)
if [ "$MODE" = go ]; then
  CUR=$(yc serverless function version get-by-tag --function-id $FID --tag '$latest' --format json | jq -r .id)
  [ "$CUR" = "$OLD" ] || { echo "STOP: живая версия $CUR, а ждали $OLD"; exit 1; }
  [ -f pkg/server.js ] || { echo "STOP: сначала prep"; exit 1; }
  yc serverless function version get $OLD --format json > old.json
  ENVS=$(jq -r '.environment|to_entries|map("\(.key)=\(.value)")|join(",")' old.json)
  SECS=$(jq -r '.secrets[]|"--secret environment-variable=\(.environment_variable),id=\(.id),version-id=\(.version_id),key=\(.key)"' old.json | tr '\n' ' ')
  LM=$(yc lockbox secret get --name login-max --format json | jq -r .id); LMV=$(yc lockbox secret get --name login-max --format json | jq -r .current_version.id)
  HM=$(yc lockbox secret get --name login-max-hook --format json | jq -r .id); HMV=$(yc lockbox secret get --name login-max-hook --format json | jq -r .current_version.id)
  for S in $LM $HM; do yc lockbox secret add-access-binding --id $S --role lockbox.payloadViewer --subject serviceAccount:$SA >/dev/null 2>&1 || true; done
  MEM=$(( $(jq -r .resources.memory old.json) / 1048576 ))m; TO=$(jq -r .execution_timeout old.json); CC=$(jq -r '.concurrency // 1' old.json); RT=$(jq -r .runtime old.json); EP=$(jq -r .entrypoint old.json)
  echo "ОТКАТ сервера: yc serverless function version create --function-id $FID --source-version-id $OLD (env и секреты как в ~/kmax/old.json)" > rollback.txt
  yc serverless function version create --function-id $FID --runtime $RT --entrypoint $EP \
    --memory $MEM --execution-timeout $TO --concurrency $CC --service-account-id $SA --log-folder-id $FOLDER \
    --source-path pkg --environment "$ENVS" $SECS \
    --secret environment-variable=MAXLOGIN_TOKEN,id=$LM,version-id=$LMV,key=MAX_TOKEN \
    --secret environment-variable=MAXLOGIN_HOOK_SECRET,id=$HM,version-id=$HMV,key=MAXLOGIN_HOOK_SECRET --format json | jq -r '"NEW " + .id + " " + .status'
  sleep 5
  echo "проверка max_start: $(curl -s "$URL?action=max_start&first=Тест&last=Тест&consent=0" | cut -c1-80)"
  echo GO_DONE; exit 0
fi
if [ "$MODE" = hook ]; then
  TOK=$(yc lockbox payload get --name login-max --key MAX_TOKEN)
  HK=$(yc lockbox payload get --name login-max-hook --key MAXLOGIN_HOOK_SECRET)
  # подписка на события бота: вебхук на функцию eagles-server
  curl -sS -X POST "https://platform-api.max.ru/subscriptions" -H "Authorization: $TOK" -H "Content-Type: application/json" \
    -d "{\"url\":\"$URL?action=max_hook\",\"update_types\":[\"bot_started\",\"message_created\"],\"secret\":\"$HK\"}" | cut -c1-300; echo
  curl -sS "https://platform-api.max.ru/subscriptions" -H "Authorization: $TOK" | cut -c1-400; echo
  unset TOK HK; echo HOOK_DONE; exit 0
fi
if [ "$MODE" = page ]; then
  [ -f new-index.html ] || { echo "STOP: сначала prep"; exit 1; }
  cur=$(curl -s "https://$B/index.html?nc=$RANDOM" | md5sum | cut -c1-32); [ "$cur" = "$(md5sum < do-index.html | cut -c1-32)" ] || { echo "STOP: index.html на сайте изменился после prep"; exit 1; }
  echo "ОТКАТ страницы: yc storage s3api put-object --bucket $B --key index.html --body ~/kmax/do-index.html --content-type 'text/html; charset=utf-8' --cache-control no-cache" >> rollback.txt
  yc storage s3api put-object --bucket $B --key index.html --body new-index.html --content-type 'text/html; charset=utf-8' --cache-control no-cache >/dev/null
  [ "$(curl -s "https://$B/index.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$(md5sum < new-index.html | cut -c1-32)" ] && echo "index.html выложена, md5 совпал" || echo "MISMATCH"
  exit 0
fi
if [ "$MODE" = docs ]; then
  [ -f docs-new/politika.html ] || { echo "STOP: сначала prep"; exit 1; }
  for f in politika soglasie soglashenie oferta; do
    [ "$(curl -s "https://$B/$f.html?nc=$RANDOM" | md5sum | cut -c1-32)" = "$(md5sum < docs-do/$f.html | cut -c1-32)" ] || { echo "STOP: $f.html на сайте изменился после prep"; exit 1; }
  done
  for f in politika soglasie soglashenie oferta; do yc storage s3api put-object --bucket $B --key $f.html --body docs-new/$f.html --content-type 'text/html; charset=utf-8' --cache-control no-cache >/dev/null && echo "up $f ok"; done
  echo "ОТКАТ документов: файлы ~/kmax/docs-do/*.html залить в бакет $B обратно" >> rollback.txt; exit 0
fi
if [ "$MODE" = lure ]; then
  [ -f lure-new.html ] || { echo "STOP: сначала prep"; exit 1; }
  [ "$(curl -s "https://lure.eaglesteam.ru/?nc=$RANDOM" | md5sum | cut -c1-32)" = "$(md5sum < lure-do.html | cut -c1-32)" ] || { echo "STOP: LURE изменился после prep"; exit 1; }
  yc storage s3api put-object --bucket lure.eaglesteam.ru --key index.html --body lure-new.html --content-type 'text/html; charset=utf-8' --cache-control no-cache >/dev/null && echo "LURE index выложен"
  echo "ОТКАТ LURE: ~/kmax/lure-do.html залить в бакет lure.eaglesteam.ru как index.html" >> rollback.txt; exit 0
fi
if [ "$MODE" = link ]; then   # карточка «Привяжи МАКС» в Профиле для старых аккаунтов
  [ -f eg-maxlink.js ] || { echo "STOP: сначала prep"; exit 1; }
  curl -s "https://$B/egpwa/pwa.js?nc=$RANDOM" -o pwa-do.js
  grep -q 'eg-maxlink' pwa-do.js && { echo "STOP: pwa.js уже содержит eg-maxlink"; exit 1; }
  { cat pwa-do.js; printf "\n;(function(){var s=document.createElement('script');s.src='/egpwa/eg-maxlink.js?v=1';s.defer=true;document.head.appendChild(s)})();\n"; } > pwa-new.js
  node --check pwa-new.js || { echo "STOP: pwa.js не разбирается"; exit 1; }
  yc storage s3api put-object --bucket $B --key egpwa/eg-maxlink.js --body eg-maxlink.js --content-type 'application/javascript; charset=utf-8' --cache-control no-cache >/dev/null
  yc storage s3api put-object --bucket $B --key egpwa/pwa.js --body pwa-new.js --content-type 'application/javascript; charset=utf-8' --cache-control no-cache >/dev/null
  echo "ОТКАТ карточки: ~/kmax/pwa-do.js залить в бакет $B как egpwa/pwa.js" >> rollback.txt
  [ "$(curl -s "https://$B/egpwa/pwa.js?nc=$RANDOM" | md5sum | cut -c1-32)" = "$(md5sum < pwa-new.js | cut -c1-32)" ] && echo "pwa.js выложен, md5 совпал" || echo MISMATCH; exit 0
fi
