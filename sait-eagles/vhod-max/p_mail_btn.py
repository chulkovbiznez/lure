# 06.12.2026 Кнопки выбора в стиле EAGLES (золотая, как «ДАЛЬШЕ») с подписями «Вход через почту / через МАКС». Применять к живой index.html после p_mail_index_html.py.
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('FAIL count %d != %d for: %s' % (c, n, a[:100]))
    s = s.replace(a, b)
rep('<button class="cta chb" id="chMail" type="button">', '<button class="g-next chb" id="chMail" type="button">')
rep('<span>КОД НА ПОЧТУ</span>', '<span>ВХОД ЧЕРЕЗ ПОЧТУ</span>')
rep('<button class="cta chb" id="chMax" type="button" style="margin-top:16px">', '<button class="g-next chb" id="chMax" type="button" style="margin-top:16px">')
rep('<span>КОД В МАКС</span>', '<span>ВХОД ЧЕРЕЗ МАКС</span>')
rep('<button class="cta" id="chEmGo" type="button">ПОЛУЧИТЬ КОД НА ПОЧТУ</button>', '<button class="g-next" id="chEmGo" type="button">ПОЛУЧИТЬ КОД НА ПОЧТУ</button>')
rep('#chn .chb{display:flex;', '#chn{--f:"Montserrat",system-ui,-apple-system,"Segoe UI",sans-serif}#chn .g-next{display:block;margin:0}#chn .chb{display:flex;')
open(p, 'w', encoding='utf-8').write(s)
print('OK index.html patched (btn)')
