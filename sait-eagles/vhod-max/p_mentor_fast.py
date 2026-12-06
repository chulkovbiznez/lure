# 06.12.2026 Наставник по умолчанию (Андрей, 11111) показывается сразу из данных страницы, сервер проверяет в фоне. python3 p_mentor_fast.py index.html
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
R=[("$('mName').textContent = 'Проверяю…'; $('mId').textContent = id;\n      return lookup(id)",
    "$('mName').textContent = 'Проверяю…'; $('mId').textContent = id;\n      if(id === OWNER) setMentor({ id:OWNER, name:'Андрей Чулков', plan:'pro' });   /* сразу, без ожидания сервера */\n      return lookup(id)"),
   ("}).catch(function(){ $('mName').textContent = 'Нет связи, обнови страницу'; });\n    }\n    function cleanId",
    "}).catch(function(){ if(id !== OWNER) $('mName').textContent = 'Нет связи, обнови страницу'; });\n    }\n    function cleanId")]
for a,b in R:
    if s.count(a)!=1: print('STOP: anchor',a[:50],s.count(a)); sys.exit(1)
    s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s); print('OK mentor-fast')
