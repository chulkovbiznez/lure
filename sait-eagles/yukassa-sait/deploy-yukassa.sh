#!/bin/bash
# 09.12.2026 Сайт под ЮKassa. Cloud Shell: bash deploy-yukassa.sh   Откат: ~/kyk/do-*.html обратно в бакет
set -e
BR=${BR:-claude/project-thread-8i8opw}; R=https://raw.githubusercontent.com/chulkovbiznez/lure/$BR/sait-eagles/yukassa-sait; B=app.eaglesteam.ru
F="oferta.html soglashenie.html soglasie.html politika.html kassa.html index.html"
mkdir -p ~/kyk && cd ~/kyk
curl -fsS "$R/p_yukassa.py?nc=$RANDOM" -o p_yukassa.py
for f in $F; do curl -fsS "https://$B/$f?nc=$RANDOM" -o do-$f; done
python3 p_yukassa.py ~/kyk || { echo "STOP: правки не применились, ничего не выложено"; exit 1; }
echo "ОТКАТ $(date): for f in $F; do yc storage s3api put-object --bucket $B --key \$f --body ~/kyk/do-\$f --content-type 'text/html; charset=utf-8' --cache-control no-cache; done" >> rollback.txt
for f in $F; do
  yc storage s3api put-object --bucket $B --key $f --body new-$f --content-type 'text/html; charset=utf-8' --cache-control no-cache >/dev/null
  [ "$(curl -s "https://$B/$f?nc=$RANDOM" | md5sum | cut -c1-32)" = "$(md5sum < new-$f | cut -c1-32)" ] && echo "OK $f" || echo "MISMATCH $f"
done
echo ГОТОВО
