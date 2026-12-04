import sys
src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding='utf-8').read()
def rep(old, new, cnt=1):
    global t
    n = t.count(old)
    assert n == cnt, (old[:80], n)
    t = t.replace(old, new)
rep('''<div class="chk" id="pol"><span class="cb" id="polCb">✓</span><span>Мне есть 18 лет. Принимаю <a href="/soglashenie.html" target="_blank">Пользовательское соглашение</a>, <a href="/partner.html" target="_blank">Соглашение с партнёром</a>, <a href="/politika.html" target="_blank">Политику конфиденциальности</a> и даю <a href="/soglasie.html" target="_blank">Согласие на обработку персональных данных</a></span></div>''',
'''<div class="chk" id="pol"><span class="cb" id="polCb">✓</span><span>Мне есть 18 лет. Принимаю <a href="/soglashenie.html" target="_blank">Пользовательское соглашение</a> и <a href="/partner.html" target="_blank">Соглашение с партнёром</a>, с <a href="/politika.html" target="_blank">Политикой конфиденциальности</a> ознакомлен</span></div>
        <div class="chk" id="pdn"><span class="cb" id="pdnCb">✓</span><span>Я даю <a href="/soglasie.html" target="_blank">Согласие на обработку персональных данных</a></span></div>
        <div class="chk" id="nws"><span class="cb" id="nwsCb">✓</span><span>Хочу получать новости и предложения EAGLES (<a href="/rassylki.html" target="_blank">Согласие на рассылки</a>), по желанию</span></div>''')
rep("var mentor = null, polOk = false,", "var mentor = null, polOk = false, pdnOk = false, nwsOk = false,")
rep("$('pol').onclick = function(e){ if(e.target.closest('a')) return; polOk = !polOk; $('polCb').classList.toggle('on', polOk); check(); };",
"$('pol').onclick = function(e){ if(e.target.closest('a')) return; polOk = !polOk; $('polCb').classList.toggle('on', polOk); check(); };\n    $('pdn').onclick = function(e){ if(e.target.closest('a')) return; pdnOk = !pdnOk; $('pdnCb').classList.toggle('on', pdnOk); check(); };\n    $('nws').onclick = function(e){ if(e.target.closest('a')) return; nwsOk = !nwsOk; $('nwsCb').classList.toggle('on', nwsOk); };")
rep("else if(!polOk) why = 'Отметь галочку согласия';",
"else if(!polOk) why = 'Отметь галочку про 18 лет и соглашения';\n      else if(!pdnOk) why = 'Отметь согласие на обработку данных';")
rep("m($('pol'), !polOk);", "m($('pol'), !polOk); m($('pdn'), !pdnOk);")
rep("['fN','fF','fE','cont','pol'].forEach", "['fN','fF','fE','cont','pol','pdn'].forEach")
rep("id === 'pol' ? polOk :", "id === 'pol' ? polOk : id === 'pdn' ? pdnOk :")
rep("phone:$('cP').value.trim(), consent:'1',",
"phone:$('cP').value.trim(), consent:(polOk && pdnOk) ? '1' : '0', terms:'1', news:nwsOk ? '1' : '0', cver:'2026-12-04',")
rep("if(e === 'no_consent') return 'Поставь галочку согласия.';", "if(e === 'no_consent') return 'Поставь галочки про соглашения и согласие на обработку данных.';")
# cookie notice
rep("['pol'].forEach(function(id){w3.appendChild($(id))});", "['pol','pdn','nws'].forEach(function(id){w3.appendChild($(id))});")
cookie = '''<div id="ckBar" style="display:none;position:fixed;left:12px;right:12px;bottom:12px;z-index:99999;max-width:520px;margin:0 auto;background:rgba(20,17,14,.96);border:1px solid #3a3226;border-radius:14px;padding:12px 14px;gap:12px;align-items:center;font:500 12.5px/1.45 system-ui,sans-serif;color:#cfc6b8;box-shadow:0 8px 30px rgba(0,0,0,.5)"><span style="flex:1">Сайт использует только технические cookie: для входа и чтобы помнить, кто тебя пригласил. Счётчиков и рекламы нет. <a href="/politika.html" style="color:#f0c060">Подробнее</a></span><button id="ckOk" type="button" style="flex-shrink:0;border:0;border-radius:10px;padding:9px 14px;font:800 12.5px system-ui,sans-serif;background:linear-gradient(180deg,#ffe9a3,#f0a830);color:#1a0d05;cursor:pointer">Понятно</button></div>
<script>(function(){try{if(localStorage.getItem('eg_ck')==='1')return;}catch(e){}var b=document.getElementById('ckBar');if(!b)return;b.style.display='flex';document.getElementById('ckOk').onclick=function(){b.style.display='none';try{localStorage.setItem('eg_ck','1');}catch(e){}};})();</script>
</body>'''
assert t.count('</body>') == 1
t = t.replace('</body>', cookie)
open(dst, 'w', encoding='utf-8').write(t)
print('ok')
