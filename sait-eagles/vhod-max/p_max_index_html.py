# 06.12.2026 Вход и регистрация через МАКС: правка страницы app.eaglesteam.ru/index.html (почта больше не нужна).
# Запуск: python3 p_max_index_html.py путь/к/index.html   (при любом несовпадении якоря — STOP, файл не меняется)
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('FAIL count %d != %d for: %s' % (c, n, a[:100]))
    s = s.replace(a, b)

# --- тексты на странице ---
rep("<b>Имя, почта и один контакт</b><span>Код подтверждения придёт на почту, пароль не нужен.</span>",
    "<b>Имя и один контакт</b><span>Код подтверждения придёт в МАКС, пароль не нужен.</span>")
rep("Пароль не нужен, только код из письма.", "Пароль не нужен, только код из МАКС.")
rep("Придумай свой ID, впиши имя, фамилию и почту.", "Придумай свой ID, впиши имя и фамилию.")
rep("На почту придёт код из 6 цифр: впиши его, и ты внутри.",
    "Откроется МАКС: нажми «Начать» у бота, и в чат придёт код из 6 цифр. Впиши его на сайте, и ты внутри.")

# --- окно входа и окно кода ---
rep('<p class="hint">Впиши свой ID или почту. Пришлём код на почту.</p>',
    '<p class="hint">Впиши свой ID. Код придёт в МАКС, в чат с ботом «EAGLES Вход». Если МАКС ещё не привязан, впиши почту.</p>')
rep('<h3>Код из письма</h3>\n        <p class="hint" id="cHint">Код отправлен на твою почту.</p>',
    '<h3>Код подтверждения</h3>\n        <p class="hint" id="cHint">Код отправлен.</p>\n'
    '        <a class="cta" id="cMax" target="_blank" rel="noopener" style="display:none;align-items:center;justify-content:center;text-decoration:none;margin-bottom:10px">ОТКРЫТЬ МАКС</a>')
rep('<div class="small">Письма нет? Загляни в «Спам» или «Промоакции».</div>',
    '<div class="small">Кода нет? Открой в МАКС бота «EAGLES Вход» и нажми «Начать». Для входа по почте: загляни в «Спам».</div>')

# --- общий код: ссылка на бота и тексты ошибок ---
rep("  function errText(res){\n    var e = res && res.error;\n",
    "  var BOT = 'https://max.ru/id312821386151_1_bot';\n"
    "  function maxLink(u){ var a = $('cMax'); if(!a) return; if(u){ a.href = u; a.style.display = 'flex'; } else a.style.display = 'none'; }\n"
    "  function errText(res){\n    var e = res && res.error;\n"
    "    if(e === 'max_not_started'){ if(res.link) maxLink(res.link); return 'Сначала открой МАКС и нажми «Начать» у бота «EAGLES Вход». Код придёт туда.'; }\n"
    "    if(e === 'max_failed') return 'Не получилось отправить код в МАКС. Открой бота «EAGLES Вход» и нажми «Начать», потом попробуй ещё раз.';\n"
    "    if(e === 'max_taken') return 'Этот МАКС уже зарегистрирован. Нажми «Войти» и впиши свой ID.';\n"
    "    if(e === 'reg_closed') return 'Регистрация сейчас закрыта.';\n")

# --- регистрация ---
rep("function emailOk(){ return /^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test($('fE').value.trim()); }",
    "function emailOk(){ return true; }  /* почта больше не нужна: код приходит в МАКС */")
rep("      var email = $('fE').value.trim().toLowerCase();\n      mode = 'reg';\n      lastReq = { action:'reg_request', first:$('fN').value.trim(), last:$('fF').value.trim(), email:email,\n",
    "      mode = 'reg';\n      lastReq = { action:'max_start', first:$('fN').value.trim(), last:$('fF').value.trim(),\n")
rep("      send($('cta'), $('rSt'), $('rProg'), function(){\n        hide('reg');\n        openCode('Код отправлен на <b></b>. Введи его, и аккаунт готов.');\n        $('cHint').querySelector('b').textContent = email;\n      });",
    "      send($('cta'), $('rSt'), $('rProg'), function(res){\n        hide('reg'); maxLink(res.link);\n        openCode('Нажми «Открыть МАКС», затем «Начать» у бота. Код придёт в чат. Введи его здесь, и аккаунт готов.');\n      });")
rep("progDone(prog, 'Код отправлен ✓', function(){", "progDone(prog, lastReq.action === 'max_start' ? 'Готово ✓' : 'Код отправлен ✓', function(){")

# --- вход ---
rep("        hide('lgn');\n        openCode('Код отправлен на ' + (res.emailHint ? '<b></b>' : 'твою почту') + '. Введи его ниже.');\n        if(res.emailHint) $('cHint').querySelector('b').textContent = res.emailHint;\n",
    "        hide('lgn');\n        if(res.via === 'max'){ maxLink(BOT); openCode('Код отправлен в МАКС, в чат с ботом «EAGLES Вход». Введи его ниже.'); return; }\n"
    "        maxLink('');\n        openCode('Код отправлен на ' + (res.emailHint ? '<b></b>' : 'твою почту') + '. Введи его ниже.');\n        if(res.emailHint) $('cHint').querySelector('b').textContent = res.emailHint;\n")

# --- проверка и повторная отправка кода ---
rep("api({ action: mode === 'reg' ? 'reg_verify' : 'login_verify', id:currentId, code:code })",
    "api({ action: mode === 'reg' ? 'max_verify' : 'login_verify', id:currentId, code:code })")
rep("'Код: 6 цифр из письма.'", "'Код: 6 цифр из МАКС.'")
rep("$('cResend').onclick = function(){ if(!lastReq) return; send($('cBtn'), $('cSt'), $('cProg'), function(){ setSt($('cSt'), 'Новый код отправлен ✓'); }); };",
    "$('cResend').onclick = function(){ if(!lastReq) return; if(mode === 'reg') lastReq = { action:'max_resend', id:currentId };\n"
    "      send($('cBtn'), $('cSt'), $('cProg'), function(){ setSt($('cSt'), 'Новый код отправлен ✓'); }); };")

# --- «Золотой» вход: перехватчик запросов должен знать новые действия ---
rep("(login_verify|reg_verify|login_request|reg_request)(&|$)", "(login_verify|reg_verify|login_request|reg_request|max_verify|max_start|max_resend)(&|$)")

# --- мастер регистрации в 3 шага: поле почты прячем ---
rep("lE=field('fE','Почта',IC_M);", "lE=field('fE','Почта',IC_M);lE.style.display='none';")
rep("el('p','g-note','Сюда придёт код из 6 цифр. Пароль не нужен.')", "el('p','g-note','Код из 6 цифр придёт в МАКС. Пароль не нужен.')")
rep("<div><span>Почта</span><b>'+esc($('fE').value.trim())+'</b></div>", "")
rep("if(!okE()){msg.textContent='Проверь почту: на неё придёт код';$('fE').focus();return}", "")

# --- страница регистрации: кнопка ЗАРЕГИСТРИРОВАТЬСЯ и пояснение про МАКС ---
rep('<button class="cta off" id="cta" type="button">НАЧАТЬ БЕСПЛАТНО</button>',
    '<div class="nog" id="maxHow" style="color:#f4efe6">Регистрация идёт через МАКС. Нажми кнопку: откроется бот «EAGLES Вход», нажми в нём «Начать». В чат придёт код, впиши его здесь.</div>\n'
    '        <button class="cta off" id="cta" type="button">ЗАРЕГИСТРИРОВАТЬСЯ</button>')
rep("['cta','rProg','why','rSt'].forEach(", "['maxHow','cta','rProg','why','rSt'].forEach(")
rep("Проверь и жми «Начать бесплатно».", "Проверь и жми «Зарегистрироваться».")
rep("Отметь галочку и нажми «Начать бесплатно». Откроется МАКС:", "Отметь галочки и нажми «Зарегистрироваться». Откроется МАКС:")
rep("      else if(!emailOk()) why = 'Нужна почта: на неё придёт код';\n", "")
rep("Впиши свой ID или почту.', true)", "Впиши свой ID.', true)")
rep("'Такого ID или почты нет. Сначала зарегистрируйся.'", "'Такого ID нет. Сначала зарегистрируйся.'")
open(p, 'w', encoding='utf-8').write(s)
print('OK index.html patched')
