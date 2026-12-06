# 06.12.2026 Кружок наставника: пока имя «Проверяю…» — серое поле без буквы и фото. python3 p_mentor_grey.py index.html
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
R=[("@keyframes mldBar{to{background-position:150% 0,0 0}}",
    "@keyframes mldBar{to{background-position:150% 0,0 0}}\n#gl .hero .mentor.ld .av{background:#3a3641!important;color:transparent!important;box-shadow:0 0 0 3px #070708,0 0 0 4px rgba(255,255,255,.10)!important}"),
   ("function chk(){var nm=(($('mName')||{}).textContent||'').trim();\n if(!fin(nm)){",
    "function chk(){var nm=(($('mName')||{}).textContent||'').trim();\n m.classList.toggle('ld',!fin(nm));\n if(!fin(nm)){")]
for a,b in R:
    if s.count(a)!=1: print('STOP anchor',a[:45],s.count(a)); sys.exit(1)
    s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s); print('OK grey')
