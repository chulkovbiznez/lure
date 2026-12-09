# 09.12.2026 Подготовка сайта к ЮKassa: Prodamus -> ЮKassa, телефон, адрес, без плашки СКОРО
import sys, os
d = sys.argv[1]
tel = '<p>Телефон: <a href="tel:+79525583236">8 952 558-32-36</a></p>'
mail = '<p>Почта: <a href="mailto:chulkovbiznez@yandex.ru">chulkovbiznez@yandex.ru</a></p>'
date = ('редакция от 06.12.2026', 'редакция от 09.12.2026', 1)
Y = 'ЮKassa (ООО НКО «ЮМани»)'
R = {
 'oferta.html': [('Оплата проходит через платёжный сервис Prodamus.', 'Оплата проходит через платёжный сервис ' + Y + '.', 1), (mail, mail + ' ' + tel, 1), date],
 'soglashenie.html': [(mail, mail + ' ' + tel, 1), date],
 'soglasie.html': [('платёжному сервису Prodamus,', 'платёжному сервису ' + Y + ',', 1), (mail, mail + ' ' + tel, 1), date],
 'politika.html': [('оплата проходит через платёжный сервис Prodamus:', 'оплата проходит через платёжный сервис ' + Y + ':', 1), date],
 'kassa.html': [('в кабинете Продамуса', 'в кабинете ЮKassa', 1)],
 'index.html': [('<h3>Обучение <span class="tg soon">СКОРО</span></h3>', '<h3>Обучение</h3>', 1),
   ('ОГРНИП 326310000094011<br>Подписка PRO: 499 ₽ в месяц</p>', 'ОГРНИП 326310000094011<br>Белгородская обл., г. Старый Оскол · <a href="tel:+79525583236">8 952 558-32-36</a> · <a href="mailto:chulkovbiznez@yandex.ru">chulkovbiznez@yandex.ru</a><br>Подписка PRO: 499 ₽ в месяц</p>', 1)],
}
bad = 0
for f, reps in R.items():
    t = open(os.path.join(d, 'do-' + f), encoding='utf-8').read()
    for a, b, n in reps:
        c = t.count(a)
        if c != n:
            print('STOP', f, 'нашёл', c, 'раз:', a[:50]); bad = 1
        t = t.replace(a, b)
    open(os.path.join(d, 'new-' + f), 'w', encoding='utf-8').write(t)
sys.exit(bad)
