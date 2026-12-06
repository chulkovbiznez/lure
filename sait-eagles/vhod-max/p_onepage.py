# 06.12.2026 Регистрация на одной странице: имя, фамилия, галочки, затем две кнопки «Вход через почту» / «Вход через МАКС». Контакты (Телеграм, МАКС, WhatsApp, телефон) убраны.
# Применять к живой index.html после p_mail_index_html.py и p_mail_btn.py. Несовпадение якоря = STOP, файл не меняется.
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('FAIL count %d != %d for: %s' % (c, n, a[:100]))
    s = s.replace(a, b)

# 1. контакты больше не обязательны
rep("      else if(!c) why = 'Заполни минимум один твой контакт без ошибок';\n", "")
rep("      var c = contacts(); m($('cont'), !c); if(!c) $('contHd').classList.add('bad');\n", "")

# 2. кнопка-проверка: собирает заявку и больше не открывает отдельное окно выбора
rep("      regBase = lastReq; hide('reg'); setSt($('chSt'), ''); $('chMailBox').hidden = true; setTimeout(function(){ show('chn'); }, 300);\n    };\n",
    "      regBase = lastReq; return true;\n    };\n")
rep("    $('chMax').onclick = function(){\n      regVia = 'max';", "    $('chMax').onclick = function(){\n      if(!$('cta').onclick()) return;\n      regVia = 'max';")
rep("      send($('chMax'), $('chSt'), $('chProg'), function(res){\n        hide('chn'); maxLink(res.link);", "      send($('chMax'), $('chSt'), $('chProg'), function(res){\n        hide('reg'); maxLink(res.link);")
rep("    $('chMail').onclick = function(){ setSt($('chSt'), '');", "    $('chMail').onclick = function(){ if(!$('cta').onclick()) return; setSt($('chSt'), '');")
rep("      send($('chEmGo'), $('chSt'), $('chProg'), function(){\n        hide('chn'); maxLink('');", "      send($('chEmGo'), $('chSt'), $('chProg'), function(){\n        hide('reg'); maxLink('');")
rep("    $('chEmGo').onclick = function(){\n      var em = $('chEm').value.trim().toLowerCase();\n",
    "    $('chEmGo').onclick = function(){\n      if(!$('cta').onclick()) return;\n      var em = $('chEm').value.trim().toLowerCase();\n")

# 3. вёрстка: всё на одной странице (после блока мастера)
ONE = r'''
<style id="onePage">
#reg .g-prog{display:none}
#reg .g-ws:nth-child(2),#reg .g-ws:nth-child(3){display:none}
#reg #chMail,#reg #chMax,#reg #chEmGo{width:100%}
#reg .chb{display:flex;align-items:center;justify-content:center;gap:12px}
#reg .chb img{width:30px;height:30px;border-radius:8px;display:block;flex:none}
#reg #chEmGo{display:block;margin-top:0}
#reg .g-next:disabled{opacity:.45;filter:grayscale(.6);pointer-events:none}
#reg .opHint{margin:6px 0 0;text-align:center;color:#a29b90;font:600 13px/1.4 var(--f)}
#reg .opHead{margin:18px 0 10px;font:800 15px var(--f);color:#f4efe6;text-align:center}
</style>
<script>
(function(){
  var $=function(i){return document.getElementById(i)};
  var regIn=$('regIn'),reg=$('reg'),wzt=document.querySelector('#reg .g-wzt');
  if(!regIn||!wzt||!$('chMail')||!$('chMax')||!$('cta'))return;
  var w1=wzt.children[0],w3=wzt.children[2];
  function el(t,c,h){var e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e}
  /* h4/подписи шага 1 */
  var h4=w1.querySelector('h4');if(h4)h4.remove();
  var sub=w1.querySelector('.g-sub');if(sub)sub.textContent='Впиши имя и фамилию, отметь галочки и выбери, как получить код.';
  var note=w1.querySelector('.g-note');if(note)note.remove();
  /* галочки и пояснения переезжают на первую страницу */
  ['pol','pdn','nws'].forEach(function(id){var e=$(id);if(e)w1.appendChild(e)});
  var nog=w3.querySelector('.nog:not(#maxHow)');if(nog)w1.appendChild(nog);
  w1.appendChild(el('div','opHead','Как получим код?'));
  /* две кнопки и их подписи берём из окна выбора */
  var chn=$('chn');
  var mailBtn=$('chMail'),maxBtn=$('chMax');
  w1.appendChild(mailBtn);
  var h1=el('div','opHint','Нужна российская почта: Яндекс, Mail, Рамблер.');w1.appendChild(h1);
  maxBtn.style.marginTop='14px';w1.appendChild(maxBtn);
  w1.appendChild(el('div','opHint','Откроется бот «EAGLES Вход». Нажми «Начать», и код придёт в чат.'));
  w1.appendChild($('chMailBox'));
  ['chProg','chSt','why','rSt'].forEach(function(id){var e=$(id);if(e)w1.appendChild(e)});
  var dn=$('decNote');if(dn)w1.appendChild(dn);
  /* кнопка «Далее» мастера больше не нужна */
  var nx=regIn.querySelector(':scope > .g-next');if(nx)nx.style.display='none';
  /* пока регистрация закрыта (кнопка СТАРТ В ДЕКАБРЕ отключена), новые кнопки тоже отключены */
  var cta=$('cta');
  function sync(){var off=!!cta.disabled;mailBtn.disabled=maxBtn.disabled=$('chEmGo').disabled=off}
  try{new MutationObserver(sync).observe(cta,{attributes:true,attributeFilter:['disabled']})}catch(e){}
  sync();
  /* высота окна под новое содержимое */
  try{var ro=new ResizeObserver(function(){var c=wzt.children[0];if(c)wzt.parentNode.style.height=c.offsetHeight+'px'});ro.observe(w1)}catch(e){}
})();
</script>
'''
# вставляем сразу после скрипта мастера: он заканчивается "show(0);\n})();\n</script>"
anchor = "  show(0);\n})();\n</script>"
rep(anchor, anchor + ONE)
open(p, 'w', encoding='utf-8').write(s)
print('OK index.html patched (onepage)')
