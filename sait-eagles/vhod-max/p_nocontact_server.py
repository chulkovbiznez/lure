# 06.12.2026 Регистрация без обязательных контактов (Телеграм, МАКС, WhatsApp, телефон убраны со страницы). Применять к server.js после p_mail_server.py.
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
a = "    if (!cMax && !validContact_(contact)) return jsonOut_({ ok: false, error: 'bad_contact' });\n"
if s.count(a) != 1: sys.exit('STOP: якорь контакта: %d совпадений' % s.count(a))
s = s.replace(a, "    // контакты больше не обязательны (06.12.2026): код приходит на почту или в МАКС\n")
open(p, 'w', encoding='utf-8').write(s)
print('OK server.js patched (nocontact)')
