# 06.12.2026 У почты вместо одной галочки «✓ привязана», как у МАКС. python3 p_maxlink_priv.py eg-maxlink.js
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
a='<span class="ok">✓</span>'
if s.count(a)!=2: print('STOP anchor',s.count(a)); sys.exit(1)
open(p,'w',encoding='utf-8').write(s.replace(a,'<span class="ok">✓ привязана</span>')); print('OK priv')
