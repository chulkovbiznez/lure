# 06.12.2026 Подпись контакта мельче, чтобы влезала целиком. python3 p_contact_font.py index.html
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
a='top:19px;font:600 15.5px var(--f);color:#6f6a64;white-space:nowrap'
b='top:22px;font:500 12.5px var(--f);color:#6f6a64;white-space:nowrap;max-width:calc(100% - 86px);overflow:hidden;text-overflow:ellipsis'
if s.count(a)!=1: print('STOP: anchor',s.count(a)); sys.exit(1)
open(p,'w',encoding='utf-8').write(s.replace(a,b)); print('OK font')
