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

MAILIC = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAGAAAABgCAYAAADimHc4AAAKaElEQVR42u2de6wcVR3HP+cxMzu7vW3pg0cLpaUFTBFaaIFgDAQDWIogIolBoGosEQQKLQFN+oeEv4yJvIz6D9E/lBIeIlEJaSD85x8mBmLCS1AJLW1te1/d3dmdnZ2Z4x9n9nbvbQvevXe3e++dX7Ltdm73zjnfz/k9zm9m7hXmrzcbcjtpJnMJcgA5gNxyADmA3HIAOYDccgA5gNxyADmA3HIAOYDccgA5gNxyADmA3HIAOYDcume6a9/ZjP0xC0yAmAkATCa4lKAFiO4NvGdmsnklBtI04yH6DEBrtXvarpYggkoDwhiSdOZCMICSUNAw4EHJtQcb8bR5hZ6WVa8lSA3/GYJ3D8CBEQgakJqjXjFjo48AKaDkwRkLYe0yOGcxpAnE6ZS9YWoA0mzVlxvw5jvwr//aY448GoZmfAzKPKFah/cCeH8/nHs6XH0+LPCsN0hxEgC0xD8YwCtvw5EqFFyrtzFZ7JxF5YqSoJV9/+F+OFiGmy+G00pTgiA7XhGOgtEQ/vgWVGvge1b41Mwu4dvnnGbz8z0755ffgpHQatHhnGXnoxHw+gdQDsB1jlYIc8HS1M65EsAb72dh1vQIQGqg4MA/D8HHB8F355b47RB8Fz4+ZLUoOFabrgMQ2Jr4nX3203P51l6TKfjOPquJ6IUHKAE1YDi0iWmum5JWi1qmTXcBCDBNUncZRpXAJDkAk2BUidRdBqY56bJ78gDiiHTJGtKlqyCOZkedP5UeURyRLl1FumRNR3pMDoAQkMSY4iLiDTdC1ASp5q7+UkHUJN5wI6a4CJJ40jtj2clJRVghvvpO0uVrIKzYNsScE19DWCFdvob46jsRYaWjxSg7cTuZNBELFxBu/ZUdSLM+tzxBqmzOmnDrLxELFyCTycf/DgEYUBodG8z6awl2vIDx5kFYBTUHPEFpCKsYr0Sw/XnM+uvQscnm3ot9QMZZaoHTqMLG66nu3E2y7HyoDs9uCEpDdZjkjPOo7tyNuXQzTlhFaoEQvewFCYEElOPihAFy1UVUd+4mWr8ZyoPWRcUsqo6EsHMqDxKt20R1527kqnW4YQ3lulO6rtuxBwhACIl0CzhxHWf+IoIdL1C/fhsEI7YxJ2bBRk1IO5fqMPVN9xE89BJ6wWKcZh3pegghmUrTvWOFBCCkQAqBdDy0SfGEIfzuU1S3PGFr4rgxs5OzVHYOcUR1y+OE33saTxgckyBdDykEQoop7YSmtEStF1gIynHQWuFFFZqbt3HkgedJ/QW2TJ2JeUFlZaY/nyPbnqN5w4N4URWtFMpxrfhCTHkbKqceHsXYSymNdj28sIzZsJnRH71K88wvQnVoZkHIkm1z+VpGH3kVs/FrFMIy2vVQWo+bMycbwLEQFNrz8aIAuWItow//ifCSm2ZGcm5LtuHFNzD6yF+QZ1+AF1VRBR+l1LSKP20AjoUgUV4BL41wBxZSvvf3VDdvh2AUTNqfyVlIO7ZghOqmByjf9yzuwEK8NEJ5PkrKaRd/WgEYY2w+yAaqpES5Hq6AgkgIvv1TRrY8iUkSaPZZcs6SrUliRu94guD2n1EQKa4A5Xpj4rfmZqbxTo9p9YDWwMY8QUqU4+A4Dn4UEF37Awbve45k3iKo90lyVhrqFZLSKQzdu4vGdffgx1Ucx0E5zriV377Q+g5AO4TWapFSopRCaY1TKOA3Kph113Boxys0VqyzyflkNvKkTbbRigs5vOMV0vXX4UcVHM9HaY1Samwe7XOb1iFMfx4Tx+QFpRRaa5yCjx/X0MvPZfDBlwg2fAOqgzb+9jI5C2HPWR0kuOTrHH7wZeTy8/DjGk7BR2fiT4z3ogtj7Ho2lG3xU2uN9nwKJHilAYbveobR6x+Cetle5JY9SM5S2nPVy4xu2s7wXc/glQbwidGeFb99zF0fTrdPYIw5DoQCnpYURUz51kc5fMeTGAxEYXdDktQQhRhjOHz745RvfYyiTPC0RLuFY8Q3PbitUnff28WYJ7QmpAHhenYvHQbUrvoOBxav4NTfbUOP7IPiAnt1abqTbe0I8cJlHLrzaZILv0KpGeAWfBzXPSbedyvk9NwDWl7QSmCt1aWUQjsOrl+k2AxI1l7JvvtfpL5yg21rT6MnmCzZhmdfwv77XyS54CqKzQDXL44TvzW+1nh7Ugf0JueJceGo9dJa42QQSkmIPm0lB+55lvLGb0IwNPXknCVbEQxR3nAL+3+4C3X6OZSSENcvjiXb9jG1l9K9sJ7VgO0ra2KCM8aAX8SEdYRf5NCWXxAtWcmS158CpwDKsbeDT+qECtImRHUGv7qD0RsepqgMnkhwCkVb5x+nzOyl+D0F8FkQdNbgAqDRQEQNRm/8MdGSlZz+h53IqIZxi4j/E4KRChHVMdrlwG2PU/vSbZTSEFd7uJ7XN+L3HMDneUL73oF6QHDFt9iz6CyW7dqOO7wHU1yA+JzkbJRG1I7QXHQm+257gvgLX6aU1PAKRVzPOybsnEzxe5YDTtS4a70f2zFnGzbX8/CKJebFNZJzL+eTe3ZRO+cyRGUQhLBJtZUfsjhvsk6rqAxSW3UZn9z9HMl5VzAvruH5pXHityfdieOZEwCO18Rr7ZjHILgubrFEyUToJWey9/u/ZeiquzBJjAiGIaplV90iiGqIYASTNBm+cit7t/4GtfQsSibCLZZwXXec+O3Vzsm2k94Nm9hjaYWkcaszDFF+gcFbHqN88U3Mf/vPFPf+A10dAiCet5jaWRdRXn8T0eqN+KaJpwRuoYTjOOPCTrv4og+uTfTFZaqJTbyJIUoIgYwidNSgsXojg6svg3oFUa9YL/IHwB/AJWXANHE8D8d1+178vgHweZ4wlie0RjcjCnFEUvAwhYL9PxgUkf26U7LtjuzVnmz7Tfy+AnAiCMfsnrUmTVPSNMVkT+aIto1Ue5KdeAmx38TvEIAAEx9932UIEzuqSqmxMnbiBaD26xDtx7orfvY9TdyRHpMEkD2c1yz3zBNOtG9oP3a80rabV7GOa80ynTysNzkAxoB0oLbHEhe66xAmVkRjrYvP6Dmd6PPdGai0WtT3WG0mWdrKSXuAdKH+KVQ/sv82aVchHG9VtzfP2l8TV37XN1gmtRpUP4Lap1YbugogI5424cBrTOX52NlhWUg+8JrVpIPbbSb/CZOAngeH3oTKB7brOBcf1jOJnXvlA6uFnteRDh3fng4GPvw5xOW5B6ElflyxGoxp0qtekElB+VDbC+8+Cs2RDEJ6NC7OxnDTmp9Qds7v/sRqoAod50IxpV9jJRTEVfCXw+q74ZRLjzPoWfDzgibW9yN/h3//Gur7Og490wOglZSTBpDCosvh1Gtg/lpwT5ldDhCNQOU9OPgGDP/NBg/lTbkKFNPzi9yyFZLU7Kp3l4C3FJz52V5hpnpBtutvlqFxCKIhe0wV26qgvugFZQPRJft3XLUxclbkg+wuOuHYcDNW//djM641MKFm38Pbpjubzi6pNAuSb48s/3kzOYAcQG45gBxAbjmAHEBuOYAcQG45gBxAbjmAHEBuOYAcQG45gBxAbjmAHEBuXbT/ATj28dqHqmtQAAAAAElFTkSuQmCC'
CHCSS = '<style>#chn .chb{display:flex;align-items:center;justify-content:center;gap:12px}#chn .chb img{border-radius:8px;display:block;flex:none}</style>\n'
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
        <button class="cta chb" id="chMail" type="button"><img src="__MAILIC__" alt="" width="30" height="30"><span>КОД НА ПОЧТУ</span></button>
        <div class="small" style="margin:6px 0 0">Нужна российская почта: Яндекс, Mail, Рамблер.</div>
        <button class="cta chb" id="chMax" type="button" style="margin-top:16px"><img src="/egpwa/ic-max.png" alt="" width="30" height="30"><span>КОД В МАКС</span></button>
        <div class="small" style="margin:6px 0 0">Откроется бот «EAGLES Вход». Нажми «Начать», и код придёт в чат.</div>
        <div id="chMailBox" hidden style="margin-top:14px">
          <div id="chRu" style="background:#1d1a10;border:1px solid #5a4a1c;border-radius:12px;padding:10px 12px;font-size:13px;line-height:1.5;color:#e9e3d6;margin-bottom:10px">__RU__</div>
          <input class="fld" id="chEm" type="email" placeholder="name@yandex.ru" autocomplete="email" autocapitalize="none" spellcheck="false" inputmode="email">
          <button class="cta" id="chEmGo" type="button">ПОЛУЧИТЬ КОД НА ПОЧТУ</button>
        </div>
        <div class="prog" id="chProg"><div class="pf"></div><div class="pl">Отправляю код…</div></div>
        <div class="st" id="chSt"></div>
        <div class="small">Выбирай, как удобнее. Потом в кабинете можно добавить второй способ.</div>
        <div class="lnk"><button type="button" id="chBack">Назад</button></div>
      </div>
    </div>
  </div>

'''.replace('__RU__', RU_NOTE)
CHN = CHN.replace('__MAILIC__', MAILIC)
rep("  <!-- код из письма -->\n", CHN + "  <!-- код из письма -->\n" + CHCSS)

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
