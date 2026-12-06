# 06.12.2026 Меню контакта в стиле полей ввода (значок слева, мелкая подпись, значение в одну строку, не жирное). Заменяет блок contMenu на живой index.html.
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
a = s.find('<style id="contMenu">')
if a < 0 or s.count('<style id="contMenu">') != 1: sys.exit('STOP: нет блока contMenu')
b = s.index('</script>', a) + len('</script>\n')
BLOCK = r'''<style id="contMenu">
#reg .opCont{margin:4px 0 14px}
#reg .opTrig{position:relative;display:block;width:100%;height:58px;margin:0;padding:20px 48px 4px 46px;border-radius:16px;border:1px solid var(--line);background:#141217;color:#f4f4f2;font:600 16px var(--f);text-align:left;cursor:pointer;transition:border-color .2s,box-shadow .2s}
#reg .opTrig>svg{position:absolute;left:15px;top:18px;width:20px;height:20px;stroke:var(--gold2);fill:none;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;pointer-events:none}
#reg .opTrig .opL{position:absolute;left:46px;top:22px;font:500 12.5px var(--f);color:#6f6a64;white-space:nowrap;max-width:calc(100% - 86px);overflow:hidden;text-overflow:ellipsis;transition:all .18s;pointer-events:none}
#reg .opTrig.has .opL{top:8px;font-size:11px;font-weight:700;color:var(--gold2)}
#reg .opTrig .opN{display:block;font:600 16px var(--f);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#reg .opTrig::before{content:"";position:absolute;right:18px;top:50%;width:8px;height:8px;margin-top:-6px;border-right:2px solid #ffd23f;border-bottom:2px solid #ffd23f;transform:rotate(45deg);transition:transform .2s}
#reg .opCont.open .opTrig::before{transform:rotate(-135deg);margin-top:-2px}
#reg .opCont.open .opTrig{border-color:rgba(255,210,63,.65);box-shadow:0 0 0 4px rgba(255,210,63,.09)}
#reg .opTrig.ok{border-color:rgba(62,207,108,.5)}
#reg .opTrig.ok::before{display:none}
#reg .opTrig.ok::after{content:"✓";position:absolute;right:12px;top:50%;margin-top:-14px;width:28px;height:28px;border-radius:50%;background:#3ecf6c;color:#0b0b0d;font:900 16px/28px var(--f);text-align:center}
#reg .opTrig.bad{border-color:rgba(255,107,90,.8)}
#reg .opMenu{display:none;margin-top:8px;border-radius:16px;border:1px solid var(--line);background:#141217;overflow:hidden}
#reg .opCont.open .opMenu{display:block}
#reg .opItem{display:flex;align-items:center;gap:12px;width:100%;padding:12px 16px;border:0;border-bottom:1px solid #221f1b;background:none;color:#f4f4f2;font:600 15px var(--f);text-align:left;cursor:pointer}
#reg .opItem:last-child{border-bottom:0}
#reg .opItem i{flex:none;width:34px;height:34px;border-radius:10px;display:flex;align-items:center;justify-content:center;overflow:hidden;background:var(--c,#444)}
#reg .opItem i svg,#reg .opItem i img{width:22px;height:22px;display:block}
#reg .opItem i img{width:100%;height:100%;border-radius:10px}
#reg .opCont:not(.picked) #cont .ci,#reg .opCont:not(.picked) .g-fl,#reg .opCont:not(.picked) #pM{display:none!important}
#reg .opCont #contHd{display:none}
#reg .opCont #cont{margin-top:10px}
#reg .opCont .g-fl{font-weight:600;font-size:12.5px;color:#a29b90;margin:2px 4px 8px}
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
  var trig=el('button','opTrig','<svg viewBox="0 0 24 24"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20.5l1.4-4.6A8 8 0 1 1 21 12Z"/></svg><span class="opL">Один из контактов (обязательно)</span><span class="opN"></span>');trig.type='button';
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
    var n=trig.querySelector('.opN'),txt='';
    if(ok.length)txt=ok.map(function(k){return names[k]}).join(', ');
    else{var sel=[].filter.call(tiles.children,function(b){return b.classList.contains('sel')})[0];
      if(wrap.classList.contains('picked')&&sel)txt=sel.querySelector('b').textContent}
    n.textContent=txt;trig.classList.toggle('has',!!txt);
    trig.classList.toggle('bad',!!$('contHd')&&$('contHd').classList.contains('bad')&&!ok.length)}
  try{new MutationObserver(upd).observe(cont,{subtree:true,childList:true,characterData:true,attributes:true})}catch(e){}
  ['cT','cM','cW','cP'].forEach(function(id){var f=$(id);if(f)['input','change','blur'].forEach(function(ev){f.addEventListener(ev,function(){setTimeout(upd,30)})})});
  upd();
})();
</script>
'''
s = s[:a] + BLOCK + s[b:]
open(p, 'w', encoding='utf-8').write(s)
print('OK index.html patched (contact menu 2)')
