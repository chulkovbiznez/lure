# 06.12.2026 Мастер регистрации, часть 2: подпись к полю контакта, «Назад/На главную» на каждом шаге,
# системная кнопка «назад» = шаг назад (history), официальный значок МАКС (/egpwa/ic-max.png).
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('FAIL count %d != %d for: %s' % (c, n, a[:100]))
    s = s.replace(a, b)

# значок МАКС: настоящий файл
i0 = s.index("M:'<svg viewBox=\"0 0 24 24\"><path fill=\"#fff\" d=\"M12 2.800C6.800")
i1 = s.index("W:'<svg", i0)
s = s[:i0] + "M:'<img src=\"/egpwa/ic-max.png\" alt=\"\" style=\"width:100%;height:100%;display:block;border-radius:11px\">'," + s[i1:]
rep("['M',SV.M,'linear-gradient(135deg,#3d9bff,#7a3dff)','MAX']", "['M',SV.M,'transparent','MAX']")
rep(".g-tl i svg{width:22px;height:22px;display:block}", ".g-tl i svg{width:22px;height:22px;display:block}\n.g-tl i{overflow:hidden}\n.g-fl{margin:2px 4px 8px;font:700 13px/1.4 var(--f);color:var(--gold1)}")

# подпись к полю ввода контакта
rep("w2.appendChild(tiles);w2.appendChild($('cont'));", "w2.appendChild(tiles);var fl=el('div','g-fl','');w2.appendChild(fl);w2.appendChild($('cont'));")
rep("function marks(){", "function marks(){var FL={T:'Напиши свой ник в Telegram (с @) или номер телефона',M:'Вставь свою ссылку МАКС (max.ru/u/…): наставник напишет тебе туда',W:'Напиши номер, на котором у тебя WhatsApp',P:'Напиши свой номер телефона'};fl.textContent=FL[sel]||'';")

# «Назад» на каждом шаге; на первом ведёт на главную
rep("next.hidden=n===2;back.hidden=n===0;msg.textContent='';", "next.hidden=n===2;back.hidden=false;back.textContent=n===0?'← На главную':'← Назад';msg.textContent='';")
rep("back.onclick=function(){show(step-1)};",
    "back.onclick=function(){if(hpush>0)history.back();else if(step>0)show(step-1);else $('regX').click()};")

# системная кнопка «назад» = шаг назад
rep("function show(n){step=n;", "var hpush=0,popping=0;function pushStep(n){try{history.pushState({egReg:n},'');hpush=n+1}catch(e){}}\n  function show(n){var pv=step;step=n;if(n>pv&&!popping&&!reg.hidden)pushStep(n);")
rep("try{new MutationObserver(function(){if(!reg.hidden)show(0)}).observe(reg,{attributes:true,attributeFilter:['hidden']})}catch(e){}",
    "try{new MutationObserver(function(){if(!reg.hidden){show(0);pushStep(0)}else if(hpush>0){var k=hpush;hpush=0;history.go(-k)}}).observe(reg,{attributes:true,attributeFilter:['hidden']})}catch(e){}\n"
    "  window.addEventListener('popstate',function(e){if(reg.hidden)return;var st=e.state;if(st&&typeof st.egReg==='number'){hpush=st.egReg+1;popping=1;show(st.egReg);popping=0}else{hpush=0;$('regX').click()}});")
open(p, 'w', encoding='utf-8').write(s)
print('OK wizard fix 2')
