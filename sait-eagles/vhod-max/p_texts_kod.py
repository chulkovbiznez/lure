# 07.12.2026 Тексты главной: код приходит в МАКС или на российскую почту. python3 p_texts_kod.py index.html
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
R=[("Код подтверждения придёт в МАКС, пароль не нужен.","Код подтверждения придёт в МАКС или на российскую почту, пароль не нужен."),
   ("Пароль не нужен, только код из МАКС.","Пароль не нужен, только код из МАКС или с почты.")]
for a,b in R:
    if s.count(a)!=1: print('STOP anchor',a[:40],s.count(a)); sys.exit(1)
    s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s); print('OK kod',len(R))
