# 06.12.2026 Регистрация: выбор «код на почту или в МАКС» + уведомление про российскую почту (после p_max_index_html.py и p_wiz_fix*.py).
# Запуск: python3 p_mail_index_html.py путь/к/index.html   (при любом несовпадении якоря — STOP, файл не меняется)
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('FAIL count %d != %d for: %s' % (c, n, a[:100]))
    s = s.replace(a, b)

# --- окно «Как подтвердим тебя?» (перед окном кода) ---
RU_NOTE = ('<b>Почта только российская.</b> Подойдут: Яндекс (yandex.ru, ya.ru), Mail (mail.ru, inbox.ru, list.ru, bk.ru), '
           'Рамблер (rambler.ru), а также российская почта на своём домене (.ru). Gmail и другие зарубежные не принимаются.')
CHN = '''  <!-- как подтвердим: почта или МАКС -->
  <div class="ov sheet" id="chn" hidden>
    <div class="dim" id="chnDim"></div>
    <div class="box"><button class="x" id="chnX" type="button">✕</button>
      <div class="in"><div class="grab"></div>
        <h3>Как подтвердим тебя?</h3>
        <p class="hint">Выбери, куда прислать код из 6 цифр. Пароль не нужен.</p>
        <button class="cta" id="chMail" type="button">✉ КОД НА ПОЧТУ</button>
        <div class="small" style="margin:6px 0 0">Нужна российская почта: Яндекс, Mail, Рамблер.</div>
        <button class="cta ghost" id="chMax" type="button" style="margin-top:16px">Ⓜ КОД В МАКС</button>
        <div class="small" style="margin:6px 0 0">Откроется бот «EAGLES Вход». Нажми «Начать», и код придёт в чат.</div>
        <div id="chMailBox" hidden style="margin-top:14px">
          <div id="chRu" style="background:#1d1a10;border:1px solid #5a4a1c;border-radius:12px;padding:10px 12px;font-size:13px;line-height:1.5;color:#e9e3d6;margin-bottom:10px">__RU__</div>
          <input class="fld" id="chEm" type="email" placeholder="name@yandex.ru" autocomplete="email" autocapitalize="none" spellcheck="false" inputmode="email">
          <button class="cta" id="chEmGo" type="button">ПОЛУЧИТЬ КОД НА ПОЧТУ</button>
        </div>
        <div class="prog" id="chProg"><div class="pf"></div><div class="pl">Отправляю код…</div></div>
        <div class="st" id="chSt"></div>
        <div class="small">Потом способ входа можно поменять в кабинете: с почты на МАКС или добавить почту для восстановления.</div>
        <div class="lnk"><button type="button" id="chBack">Назад</button></div>
      </div>
    </div>
  </div>

'''.replace('__RU__', RU_NOTE)
rep("  <!-- код из письма -->\n", CHN + "  <!-- код из письма -->\n")

# --- ошибки ---
rep("    if(e === 'reg_closed') return 'Регистрация сейчас закрыта.';\n",
    "    if(e === 'reg_closed') return 'Регистрация сейчас закрыта.';\n"
    "    if(e === 'foreign_email') return 'Нужна российская почта: Яндекс, Mail, Рамблер или свой домен .ru. Gmail и другие зарубежные не принимаются.';\n")

# --- регистрация: после «Зарегистрироваться» открывается выбор ---
rep("      if(REF.r === mentor.id && REF.s !== 'A') lastReq.s = REF.s;\n"
    "      send($('cta'), $('rSt'), $('rProg'), function(res){\n"
    "        hide('reg'); maxLink(res.link);\n"
    "        openCode('Нажми «Открыть МАКС», затем «Начать» у бота. Код придёт в чат. Введи его здесь, и аккаунт готов.');\n"
    "      });\n    };\n",
    "      if(REF.r === mentor.id && REF.s !== 'A') lastReq.s = REF.s;\n"
    "      regBase = lastReq; hide('reg'); setSt($('chSt'), ''); $('chMailBox').hidden = true; setTimeout(function(){ show('chn'); }, 300);\n"
    "    };\n"
    "    var regBase = null, regVia = 'max';\n"
    "    var RU_DOM = /@(yandex\\.(ru|com|by|kz|ua)|ya\\.ru|(mail|inbox|list|bk|internet|rambler|lenta|autorambler|myrambler|ro)\\.ru|rambler\\.ua)$/;\n"
    "    function ruMail(v){ v = String(v || '').trim().toLowerCase(); return RU_DOM.test(v) || /@[^@\\s]+\\.(ru|su|xn--p1ai)$/.test(v); }\n"
    "    function cSmall(t){ var el = $('cSmall'); if(el) el.textContent = t; }\n"
    "    $('chMax').onclick = function(){\n"
    "      regVia = 'max'; mode = 'reg'; lastReq = regBase; $('chMailBox').hidden = true;\n"
    "      send($('chMax'), $('chSt'), $('chProg'), function(res){\n"
    "        hide('chn'); maxLink(res.link); cSmall('Кода нет? Открой в МАКС бота «EAGLES Вход» и нажми «Начать».');\n"
    "        openCode('Нажми «Открыть МАКС», затем «Начать» у бота. Код придёт в чат. Введи его здесь, и аккаунт готов.');\n"
    "      });\n"
    "    };\n"
    "    $('chMail').onclick = function(){ setSt($('chSt'), ''); $('chMailBox').hidden = false; setTimeout(function(){ try{ $('chEm').focus(); }catch(e){} }, 100); };\n"
    "    $('chEmGo').onclick = function(){\n"
    "      var em = $('chEm').value.trim().toLowerCase();\n"
    "      if(!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(em)) return setSt($('chSt'), 'Проверь почту, в ней ошибка.', true);\n"
    "      if(!ruMail(em)){ $('chRu').style.borderColor = '#ff8a6a'; return setSt($('chSt'), errText({ error:'foreign_email' }), true); }\n"
    "      $('chRu').style.borderColor = '#5a4a1c';\n"
    "      regVia = 'mail'; mode = 'reg'; var q = {}; for(var k in regBase) q[k] = regBase[k]; q.action = 'reg_request'; q.email = em; lastReq = q;\n"
    "      send($('chEmGo'), $('chSt'), $('chProg'), function(){\n"
    "        hide('chn'); maxLink(''); cSmall('Письма нет? Загляни в «Спам» или «Промоакции».');\n"
    "        openCode('Код отправлен на <b></b>. Введи его, и аккаунт готов.'); $('cHint').querySelector('b').textContent = em;\n"
    "      });\n"
    "    };\n"
    "    $('chEm').addEventListener('keydown', function(e){ if(e.key === 'Enter') $('chEmGo').click(); });\n"
    "    $('chBack').onclick = function(){ hide('chn'); setTimeout(openReg, 300); };\n"
    "    $('chnX').onclick = $('chnDim').onclick = function(){ hide('chn'); };\n")

# --- проверка кода и повторная отправка: по выбранному способу ---
rep("api({ action: mode === 'reg' ? 'max_verify' : 'login_verify', id:currentId, code:code })",
    "api({ action: mode === 'reg' ? (regVia === 'mail' ? 'reg_verify' : 'max_verify') : 'login_verify', id:currentId, code:code })")
rep("'Код: 6 цифр из МАКС.'", "'Код: 6 цифр.'")
rep("if(mode === 'reg') lastReq = { action:'max_resend', id:currentId };", "if(mode === 'reg' && regVia === 'max') lastReq = { action:'max_resend', id:currentId };")
rep('<div class="small">Кода нет? Открой в МАКС бота «EAGLES Вход» и нажми «Начать». Для входа по почте: загляни в «Спам».</div>',
    '<div class="small" id="cSmall">Кода нет? Открой в МАКС бота «EAGLES Вход» и нажми «Начать». Для входа по почте: загляни в «Спам».</div>')
# вход: подпись под окном кода зависит от способа
rep("        if(res.via === 'max'){ maxLink(BOT); openCode(", "        if(res.via === 'max'){ maxLink(BOT); cSmall('Кода нет? Открой в МАКС бота «EAGLES Вход» и нажми «Начать».'); openCode(")
rep("        maxLink('');\n        openCode('Код отправлен на ' + (res.emailHint", "        maxLink(''); cSmall('Письма нет? Загляни в «Спам» или «Промоакции».');\n        openCode('Код отправлен на ' + (res.emailHint")
# после выбора «почта» запоминаем, что вход идёт не регистрацией через МАКС
rep("    $('lBtn').onclick = function(){\n      var login", "    $('lBtn').onclick = function(){\n      regVia = 'max';\n      var login")

# --- тексты на странице ---
rep("Регистрация идёт через МАКС. Нажми кнопку: откроется бот «EAGLES Вход», нажми в нём «Начать». В чат придёт код, впиши его здесь.",
    "Нажми кнопку и выбери, куда прислать код: на российскую почту или в МАКС. Пароль не нужен.")
rep("Код из 6 цифр придёт в МАКС. Пароль не нужен.", "Код из 6 цифр придёт на почту или в МАКС. Пароль не нужен.")
rep("Впиши свой ID. Код придёт в МАКС, в чат с ботом «EAGLES Вход». Если МАКС ещё не привязан, впиши почту.",
    "Впиши свой ID. Код придёт в МАКС, а если МАКС не привязан, то на почту.")
rep("|| !$('cdo').hidden; }", "|| !$('cdo').hidden || !$('chn').hidden; }")
open(p, 'w', encoding='utf-8').write(s)
print('OK index.html patched (mail)')
