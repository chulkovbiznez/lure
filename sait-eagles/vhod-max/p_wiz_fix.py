# 06.12.2026 Правка мастера регистрации: кнопка «Дальше» сразу под полями, настоящие значки мессенджеров, без «просвета» соседнего шага.
# Запуск: python3 p_wiz_fix.py index.html   (несовпадение якоря = STOP, файл не меняется)
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('FAIL count %d != %d for: %s' % (c, n, a[:100]))
    s = s.replace(a, b)

# CSS: слайды не тянутся по самому высокому; соседний шаг скрыт
rep(".g-ws{flex:0 0 100%;min-width:0;padding:18px 2px 4px}",
    ".g-ws{flex:0 0 100%;min-width:0;padding:18px 2px 4px;visibility:hidden;transition:visibility 0s .5s}\n"
    ".g-ws.act{visibility:visible;transition-delay:0s}\n.g-wzt{align-items:flex-start}\n.g-wz{transition:height .3s ease}\n"
    ".g-tl i svg{width:22px;height:22px;display:block}\n#reg .cont .ci .ic,#reg .cont .ci .cl{display:none!important}\n#reg .cont .ci input{padding-left:4px}")
# JS: высота окна = высота текущего шага
rep("function show(n){step=n;wzt.style.transform=",
    "function fit(){var c=wzt.children[step];if(c)wz.style.height=c.offsetHeight+'px'}\n"
    "  try{var ro=new ResizeObserver(fit);[].forEach.call(wzt.children,function(c){ro.observe(c)})}catch(e){}\n"
    "  window.addEventListener('resize',fit);\n"
    "  function show(n){step=n;[].forEach.call(wzt.children,function(c,i){c.classList.toggle('act',i===n)});setTimeout(fit,0);wzt.style.transform=")
# значки мессенджеров
rep("var T=[['T','TG','#2aa3df','Telegram'],['M','M','#7a55ff','MAX'],['W','W','#25d366','WhatsApp'],['P','☎','#9a8f80','Телефон']];",
    "var SV={T:'<svg viewBox=\"0 0 24 24\"><path fill=\"#fff\" d=\"M20.7 4.1 3.2 10.9c-1.200.5-1.200 1.200-.2 1.500l4.500 1.400 1.700 5.300c.2.600.1.800.7.800.5 0 .7-.2 1-.5l2.200-2.100 4.500 3.300c.8.500 1.400.2 1.700-.8l3-14.200c.3-1.200-.5-1.800-1.400-1.400zM8.500 13.500l9.800-6.200c.5-.3.9-.1.5.2l-8.100 7.300-.3 3.400z\"/></svg>',"
    "M:'<svg viewBox=\"0 0 24 24\"><path fill=\"#fff\" d=\"M12 2.800C6.800 2.800 3 6.500 3 11.200c0 2.100.8 4 2.100 5.400L4.600 21l4.200-1.400c1 .4 2.100.6 3.200.6 5.200 0 9-3.700 9-8.400S17.200 2.800 12 2.800z\"/><path d=\"M8 14.200V9.200l4 3.700 4-3.700v5\" fill=\"none\" stroke=\"#6a4bff\" stroke-width=\"1.900\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/></svg>',"
    "W:'<svg viewBox=\"0 0 24 24\"><path fill=\"none\" stroke=\"#fff\" stroke-width=\"1.800\" d=\"M12 3.500a8.500 8.500 0 0 0-7.300 12.800L3.500 20.500l4.300-1.100A8.500 8.500 0 1 0 12 3.500z\"/><path fill=\"#fff\" d=\"M9.100 8.100c.3-.5.700-.5 1-.4l.7 1.600c0 .3-.5.900-.6 1.100.6 1.100 1.600 2.100 2.800 2.600.3-.2.700-.8 1-.8l1.600.8c0 .7-.5 1.600-1.400 1.800-1.700.4-5.600-1.700-6.100-4.700-.1-.7.300-1.700 1-2z\"/></svg>',"
    "P:'<svg viewBox=\"0 0 24 24\"><path fill=\"#fff\" d=\"M6.600 3.600h2.200l1.500 4-2 1.300a11 11 0 0 0 6.800 6.800l1.300-2 4 1.500v2.200a2 2 0 0 1-2.100 2C10.500 19.300 4.700 13.500 4.600 5.600a2 2 0 0 1 2-2z\"/></svg>'};\n"
    "  var T=[['T',SV.T,'#2aa3df','Telegram'],['M',SV.M,'linear-gradient(135deg,#3d9bff,#7a3dff)','MAX'],['W',SV.W,'#25d366','WhatsApp'],['P',SV.P,'#8a8070','Телефон']];")
open(p, 'w', encoding='utf-8').write(s)
print('OK wizard fix')
