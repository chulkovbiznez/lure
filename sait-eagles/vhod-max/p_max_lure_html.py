# 06.12.2026 LURE: окно входа понимает «код пришёл в МАКС» (сервер LURE менять не нужно: emailHint пустой = МАКС).
# Запуск: python3 p_max_lure_html.py путь/к/index.html LURE
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('FAIL count %d != %d for: %s' % (c, n, a[:100]))
    s = s.replace(a, b)
rep("showPin('rec','Код отправлен на '+(r.emailHint||'твою почту')+'. Введи его и придумай новый ПИН.')",
    "showPin('rec',(r.emailHint==='МАКС'?'Код отправлен в МАКС':'Код отправлен на '+(r.emailHint||'твою почту'))+'. Введи его и придумай новый ПИН.')")
rep("$('lHint').innerHTML=(old?'Код уже отправлен на <b></b>, он ещё действует.':'Отправили на <b></b>.')+' Письмо от kod@eaglesteam.ru';$('lHint').querySelector('b').textContent=hint||'твою почту';",
    "if(hint==='МАКС'){$('lHint').innerHTML=old?'Код уже отправлен в МАКС, он ещё действует.':'Код отправлен в МАКС, в чат с ботом «EAGLES Вход».'}else{"
    "$('lHint').innerHTML=(old?'Код уже отправлен на <b></b>, он ещё действует.':'Отправили на <b></b>.')+' Письмо от kod@eaglesteam.ru';$('lHint').querySelector('b').textContent=hint||'твою почту'}")
rep("if(r.ok){lid=r.id;lLog=v;vhStep2(r.emailHint);return}", "if(r.ok){lid=r.id;lLog=v;window.__lh=r.emailHint||'МАКС';vhStep2(window.__lh);return}")
rep("vhStep2('',1);return}", "vhStep2(window.__lh||'',1);return}")
rep("'Неверный код. Проверь письмо.'", "'Неверный код. Проверь последнее сообщение с кодом.'")
open(p, 'w', encoding='utf-8').write(s)
print('OK LURE index patched')
