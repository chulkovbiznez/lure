# Патч LURE: окно «Правила LURE» — две отдельные галочки (оферта+18 и согласие на ПДн).
# Запуск: python3 lure-patch.py index.html index-new.html
import sys
t = open(sys.argv[1], encoding='utf-8').read()
def rep(old, new):
    global t
    assert t.count(old) == 1, old[:70]
    t = t.replace(old, new)
rep('''<p class="muted" style="margin:0 0 14px;font-size:13px;line-height:1.5">Нажимая «Принимаю правила», ты принимаешь <a href="/oferta.html" target="_blank" rel="noopener">оферту LURE</a>, даёшь <a href="/soglasie.html" target="_blank" rel="noopener">согласие на обработку персональных данных</a> и подтверждаешь, что тебе есть 18 лет. <a href="/politika.html" target="_blank" rel="noopener">Политика конфиденциальности</a>.</p>''',
'''<label class="muted" style="display:flex;gap:10px;align-items:flex-start;margin:0 0 10px;font-size:13px;line-height:1.5;cursor:pointer"><input type="checkbox" id="tC1" style="width:20px;height:20px;flex-shrink:0;margin:1px 0 0;accent-color:#f0a830"><span>Мне есть 18 лет. Принимаю <a href="/oferta.html" target="_blank" rel="noopener">оферту LURE</a> и правила выше, с <a href="/politika.html" target="_blank" rel="noopener">Политикой конфиденциальности</a> ознакомлен</span></label>
  <label class="muted" style="display:flex;gap:10px;align-items:flex-start;margin:0 0 14px;font-size:13px;line-height:1.5;cursor:pointer"><input type="checkbox" id="tC2" style="width:20px;height:20px;flex-shrink:0;margin:1px 0 0;accent-color:#f0a830"><span>Я даю <a href="/soglasie.html" target="_blank" rel="noopener">Согласие на обработку персональных данных в LURE</a></span></label>''')
rep("$('tOk').onclick=function(){var b=this;b.disabled=true;",
    "$('tOk').onclick=function(){var b=this;if(!$('tC1').checked||!$('tC2').checked){$('tErr').textContent='Отметь обе галочки';return}b.disabled=true;")
open(sys.argv[2], 'w', encoding='utf-8').write(t)
print('ok', len(t))
