# 06.12.2026 Регистрация: под именем и фамилией выпадающее меню «Как с тобой связаться?» (Telegram, МАКС, WhatsApp, телефон), обязателен один контакт, зелёная галочка, когда выбран и введён верно.
# Применять к живой index.html после p_onepage.py. Несовпадение якоря = STOP, файл не меняется.
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('FAIL count %d != %d for: %s' % (c, n, a[:100]))
    s = s.replace(a, b)

# 1. снова обязателен один контакт
rep("      else if(!$('fN').value.trim() || !$('fF').value.trim()) why = 'Напиши имя и фамилию';\n",
    "      else if(!$('fN').value.trim() || !$('fF').value.trim()) why = 'Напиши имя и фамилию';\n"
    "      else if(!c) why = 'Выбери, как с тобой связаться, и впиши контакт';\n")
rep("      m($('fE'), !emailOk());\n", "      m($('fE'), !emailOk());\n      var c = contacts(); m($('cont'), !c); if(!c) $('contHd').classList.add('bad');\n")

BLOCK = r'''<style id="contMenu">
#reg .opCont{margin:4px 0 14px}
#reg .opTrig{position:relative;display:flex;align-items:center;gap:12px;width:100%;min-height:58px;padding:0 54px 0 16px;border-radius:16px;border:1px solid var(--line);background:#141217;color:#f4f4f2;font:700 16px var(--f);text-align:left;cursor:pointer}
#reg .opTrig .opTx{flex:1;min-width:0}
#reg .opTrig small{display:block;font:700 11px var(--f);color:#e9a23b;margin-bottom:2px}
#reg .opTrig::before{content:"";position:absolute;right:18px;top:50%;width:9px;height:9px;margin-top:-7px;border-right:2px solid #ffd23f;border-bottom:2px solid #ffd23f;transform:rotate(45deg);transition:transform .2s}
#reg .opCont.open .opTrig::before{transform:rotate(-135deg);margin-top:-2px}
#reg .opTrig.ok{border-color:rgba(62,207,108,.5)}
#reg .opTrig.ok::before{display:none}
#reg .opTrig.ok::after{content:"✓";position:absolute;right:14px;top:50%;margin-top:-14px;width:28px;height:28px;border-radius:50%;background:#3ecf6c;color:#0b0b0d;font:900 16px/28px var(--f);text-align:center}
#reg .opTrig.bad{border-color:#ff6b5a}
#reg .opMenu{display:none;margin-top:8px;border-radius:16px;border:1px solid var(--line);background:#141217;overflow:hidden}
#reg .opCont.open .opMenu{display:block}
#reg .opItem{display:flex;align-items:center;gap:12px;width:100%;padding:12px 16px;border:0;border-bottom:1px solid #221f1b;background:none;color:#f4f4f2;font:700 15px var(--f);text-align:left;cursor:pointer}
#reg .opItem:last-child{border-bottom:0}
#reg .opItem i{flex:none;width:34px;height:34px;border-radius:10px;display:flex;align-items:center;justify-content:center;overflow:hidden;background:var(--c,#444)}
#reg .opItem i svg,#reg .opItem i img{width:22px;height:22px;display:block}
#reg .opItem i img{width:100%;height:100%;border-radius:10px}
#reg .opCont:not(.picked) #cont .ci,#reg .opCont:not(.picked) .g-fl,#reg .opCont:not(.picked) #pM{display:none!important}
#reg .opCont #contHd{display:none}
#reg .opCont #cont{margin-top:10px}
</style>
<script>
(function(){
  var $=function(i){return document.getElementById(i)};
  var cont=$('cont'),pol=$('pol'),wzt=document.querySelector('#reg .g-wzt');
  if(!cont||!pol||!wzt)return;
  var w2=wzt.children[1],tiles=w2&&w2.querySelector('.g-tiles'),fl=w2&&w2.querySelector('.g-fl');
  if(!tiles)return;
  function el(t,c,h){var e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e}
  var wrap=el('div','opCont');
  var trig=el('button','opTrig','<span class="opTx"><small>Как с тобой связаться?</small><b class="opN">Выбери контакт (обязательно один)</b></span>');trig.type='button';
  var menu=el('div','opMenu');
  [].forEach.call(tiles.children,function(b){
    var it=el('button','opItem',b.querySelector('i').outerHTML+'<span>'+b.querySelector('b').textContent+'</span>');it.type='button';
    it.onclick=function(){wrap.classList.add('picked');wrap.classList.remove('open');b.click();upd()};
    menu.appendChild(it)});
  trig.onclick=function(){wrap.classList.toggle('open')};
  wrap.appendChild(trig);wrap.appendChild(menu);if(fl)wrap.appendChild(fl);wrap.appendChild(cont);
  pol.parentNode.insertBefore(wrap,pol);
  var names={T:'Telegram',M:'МАКС',W:'WhatsApp',P:'Телефон'};
  function upd(){
    var ok=['T','M','W','P'].filter(function(k){return ($('v'+k)||{}).textContent==='✓'});
    trig.classList.toggle('ok',ok.length>0);
    var n=trig.querySelector('.opN');
    if(ok.length)n.textContent=ok.map(function(k){return names[k]}).join(', ');
    else{var sel=[].filter.call(tiles.children,function(b){return b.classList.contains('sel')})[0];
      n.textContent=wrap.classList.contains('picked')&&sel?(sel.querySelector('b').textContent+': впиши контакт'):'Выбери контакт (обязательно один)'}
    trig.classList.toggle('bad',!!$('contHd')&&$('contHd').classList.contains('bad')&&!ok.length)}
  try{new MutationObserver(upd).observe(cont,{subtree:true,childList:true,characterData:true,attributes:true})}catch(e){}
  ['cT','cM','cW','cP'].forEach(function(id){var f=$(id);if(f)['input','change','blur'].forEach(function(ev){f.addEventListener(ev,function(){setTimeout(upd,30)})})});
  upd();
})();
</script>
'''
rep("ro.observe(w1)}catch(e){}\n})();\n</script>\n", "ro.observe(w1)}catch(e){}\n})();\n</script>\n" + BLOCK)
open(p, 'w', encoding='utf-8').write(s)
print('OK index.html patched (contact menu)')
