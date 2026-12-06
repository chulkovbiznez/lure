# 06.12.2026 Профиль, окно «Забыли код?»: код восстановления ПИН приходит в МАКС или на почту (на выбор, если есть оба способа).
# Запуск: python3 p_mail_profile.py путь/к/profile.html   (несовпадение якоря = STOP, файл не меняется)
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('FAIL count %d != %d for: %s' % (c, n, a[:100]))
    s = s.replace(a, b)

rep("    dlg('Забыли код?', 'Пришлём код на твою почту, и ты придумаешь новый код входа. Он заработает на всех твоих телефонах.<br><br>Сегодня осталось восстановлений: <b>' + left + ' из 3</b>.', 'ПРИСЛАТЬ КОД', recStart, 'Отмена');",
    "    var both = ST.recMax && ST.recMail, where = ST.recMax ? 'в МАКС' : 'на твою почту';\n"
    "    dlg('Забыли код?', 'Пришлём код ' + (both ? 'в МАКС или на почту, куда удобнее' : where) + ', и ты придумаешь новый код входа. Он заработает на всех твоих телефонах.<br><br>Сегодня осталось восстановлений: <b>' + left + ' из 3</b>.',\n"
    "      both ? 'ПРИСЛАТЬ В МАКС' : 'ПРИСЛАТЬ КОД', function(){ recStart(''); }, both ? 'Прислать на почту' : 'Отмена', both ? function(){ recStart('email'); } : null);")
rep("  function recStart(){\n    api('pin_rec_request').then(function(r){",
    "  var recVia = '';\n  function recStart(via){\n    recVia = via === 'email' ? 'email' : '';\n    api('pin_rec_request' + (recVia ? '&via=email' : '')).then(function(r){")
rep("if(e === 'too_often'){ codeStep('Письмо уже отправлено. Новое можно запросить через минуту.'); return; }",
    "if(e === 'too_often'){ codeStep('Код уже отправлен. Новый можно запросить через минуту.'); return; }")
rep("dlg('Не получилось', 'Письмо не отправилось. Попробуй чуть позже или напиши в поддержку.', 'Понятно');",
    "dlg('Не получилось', 'Код не отправился. Попробуй чуть позже или напиши в поддержку.', 'Понятно');")
rep("$('egpH').textContent = 'Код из письма'; var s = $('egpS'); s.className = 'pn-sub' + (msg ? ' pn-err' : ''); s.innerHTML = msg || ('Отправили 6 цифр на <b>' + (hint || 'твою почту') + '</b>. Письма нет? Загляни в «Спам».');",
    "var viaMax = hint === 'МАКС'; $('egpH').textContent = viaMax ? 'Код из МАКС' : 'Код из письма'; var s = $('egpS'); s.className = 'pn-sub' + (msg ? ' pn-err' : ''); s.innerHTML = msg || (viaMax ? 'Отправили 6 цифр в <b>МАКС</b>, в чат с ботом «EAGLES Вход».' : 'Отправили 6 цифр на <b>' + (hint || 'твою почту') + '</b>. Письма нет? Загляни в «Спам».');")
rep("$('egpCR').onclick = function(){ if(ST.recLeft <= 0){ forgot(); return; } recStart(); };",
    "$('egpCR').onclick = function(){ if(ST.recLeft <= 0){ forgot(); return; } recStart(recVia); };")
rep("Чтобы войти снова, понадобится код из письма.", "Чтобы войти снова, понадобится код из МАКС или письма.")
rep("'Неверный код из письма. Попыток: '", "'Неверный код. Попыток: '")
open(p, 'w', encoding='utf-8').write(s)
print('OK profile.html patched (mail)')
