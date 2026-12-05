# 06.12.2026 Мастер регистрации, часть 3: крестик «убрать контакт» у заполненного поля; без белой подложки автозаполнения Chrome.
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('FAIL count %d != %d for: %s' % (c, n, a[:100]))
    s = s.replace(a, b)

rep(".g-fl{margin:2px 4px 8px;",
    "#reg .cont .ci input:-webkit-autofill,#reg .cont .ci input:-webkit-autofill:focus,#reg .cont .ci input:-webkit-autofill:hover{-webkit-box-shadow:0 0 0 1000px #141217 inset!important;box-shadow:0 0 0 1000px #141217 inset!important;-webkit-text-fill-color:#f4f4f2!important;caret-color:#f4f4f2;transition:background-color 99999s}\n"
    "#reg .cont .ci input{background:transparent!important;color:#f4f4f2}\n"
    ".g-clr{display:none;flex:none;width:30px;height:30px;border:0;border-radius:50%;background:#26232a;color:#cfc6b4;font:700 14px/30px var(--f);text-align:center;cursor:pointer;margin:0 4px 0 6px;padding:0}\n"
    "#reg .cont .ci.has .g-clr{display:block}\n"
    ".g-fl{margin:2px 4px 8px;")
rep("w2.appendChild(fl);w2.appendChild($('cont'));",
    "w2.appendChild(fl);w2.appendChild($('cont'));\n"
    "  ['T','M','W','P'].forEach(function(k){var row=$('ci'+k),inp=$('c'+k);if(!row||!inp)return;var x=el('button','g-clr','✕');x.type='button';x.setAttribute('aria-label','Убрать контакт');"
    "row.insertBefore(x,row.querySelector('.q-btn'));x.onclick=function(){inp.value='';['input','change'].forEach(function(ev){inp.dispatchEvent(new Event(ev,{bubbles:true}))});try{inp.focus()}catch(e){}}});")
rep("fl.textContent=FL[sel]||'';", "fl.textContent=FL[sel]||'';['T','M','W','P'].forEach(function(k){var r=$('ci'+k);if(r)r.classList.toggle('has',!!$('c'+k).value)});")
open(p, 'w', encoding='utf-8').write(s)
print('OK wizard fix 3')
