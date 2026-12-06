# 06.12.2026 Подпись поля контакта: «Один из контактов (обязательно)». Использование: python3 p_contact_label.py index.html
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
a='<span class="opL">Как с тобой связаться?</span>'; b='<span class="opL">Один из контактов (обязательно)</span>'
if s.count(a)!=1: print('STOP: anchor',s.count(a)); sys.exit(1)
open(p,'w',encoding='utf-8').write(s.replace(a,b)); print('OK label')
