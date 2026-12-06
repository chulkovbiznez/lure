# 06.12.2026 Подпись контакта: «Один контакт. Обязательно», шрифт 13px, не обрезается. python3 p_contact_label2.py index.html
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
for a,b in [('<span class="opL">Один из контактов (обязательно)</span>','<span class="opL">Один контакт. Обязательно</span>'),
 ('font:500 12.5px var(--f);color:#6f6a64;white-space:nowrap;max-width:calc(100% - 86px)','font:500 13px var(--f);color:#6f6a64;white-space:nowrap;max-width:calc(100% - 80px)')]:
    if s.count(a)!=1: print('STOP: anchor',a[:40],s.count(a)); sys.exit(1)
    s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s); print('OK label2')
