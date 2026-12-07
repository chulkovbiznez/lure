#!/usr/bin/env python3
"""Дописывает в конец /egpwa/pwa.js загрузку zashita.js (той же строкой, как уже подключён eg-maxlink.js).
Использование: python3 patch-pwa-zashita.py ЖИВОЙ_pwa.js НОВЫЙ_pwa.js
Откат: вернуть старый pwa.js (копия лежит в eagles-backup-chulkov перед выкладкой) и удалить /egpwa/zashita.js."""
import sys, hashlib
src, dst = sys.argv[1], sys.argv[2]
code = open(src, encoding='utf-8').read()
if 'egpwa/zashita.js' in code:
    sys.exit('ОТКАЗ: загрузка уже есть')
line = "\n;(function(){var s=document.createElement('script');s.src='/egpwa/zashita.js?v=1';s.defer=true;document.head.appendChild(s)})();\n"
out = code.rstrip('\n') + '\n' + line
open(dst, 'w', encoding='utf-8').write(out)
print('готово', dst, hashlib.md5(out.encode('utf-8')).hexdigest())
