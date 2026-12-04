# Правки документов EAGLES (04.12.2026): почта, орган регистрации, поручение по «Моим контактам»,
# строка кандидату, трансграничка, фраза про доход.
# Запуск: python3 patch_docs.py INDIR OUTDIR НОВАЯ_ПОЧТА   (INDIR: faq.html oferta.html ... v.html)
import sys, os
ind, outd, mail = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(outd, exist_ok=True)
OLD = 'chulkovbiznez@gmail.com'
def rd(n): return open(os.path.join(ind, n), encoding='utf-8').read()
def wr(n, t): open(os.path.join(outd, n), 'w', encoding='utf-8').write(t)
def one(t, old, new, n):
    assert t.count(old) == 1, (n, old[:60], t.count(old))
    return t.replace(old, new)
for n in ['faq','oferta','soglashenie','politika','partner','vyplaty','rassylki','soglasie','dokumenty']:
    t = rd(n + '.html'); assert OLD in t, n
    t = t.replace(OLD, mail)
    if n == 'oferta':
        t = one(t, '<p>Адрес: Белгородская обл., г. Старый Оскол</p>',
            '<p>Адрес: Белгородская обл., г. Старый Оскол</p>\n<p>Регистрирующий орган: Управление Федеральной налоговой службы по Белгородской области</p>', n)
    if n == 'soglashenie':
        t = one(t, 'Принимая это соглашение, ты поручаешь Администрации обработку этих данных на перечисленных условиях.',
            'Принимая это соглашение, ты поручаешь Администрации обработку этих данных на перечисленных условиях. '
            'Перечень данных: имя, ник или телефон, заметки и стадия общения, которые ты вносишь. Действия: запись, хранение, извлечение, удаление. Цель: работа твоего личного кабинета. '
            'Мы защищаем эти данные теми же мерами, что и данные пользователей, и сообщим тебе об утечке в течение 24 часов. '
            'Не вноси данные о здоровье, религии, политических взглядах и паспортные данные. Если человек просит удалить его данные, удали его карточку сразу.', n)
    if n == 'politika':
        t = one(t, 'Трансграничная передача персональных данных не осуществляется: сервер, база данных и почтовый сервис находятся на территории Российской Федерации.',
            'В EAGLES трансграничная передача персональных данных не осуществляется: сервер, база данных и почтовый сервис находятся на территории Российской Федерации. '
            'Сервис LURE (lure.eaglesteam.ru) передаёт запросы и файлы зарубежным поставщикам нейросетей; это описано в <a href="https://lure.eaglesteam.ru/politika.html">Политике LURE</a>, отдельное согласие даётся при входе в LURE.', n)
    wr(n + '.html', t)
import re
t = rd('marketing.html'); t, k = re.subn(r'получай\s+доход\s+(?:<b>)?каждую\s+неделю(?:</b>)?', 'получай вознаграждение по правилам выплат', t); assert k == 1, ('marketing', k); wr('marketing.html', t)
t = rd('v.html'); assert t.count('</body>') == 1
t = t.replace('</body>', '<div style="max-width:560px;margin:18px auto 24px;padding:0 16px;font:500 11.5px/1.5 system-ui,sans-serif;color:#8d857a;text-align:center">Мы запоминаем, что ты открыл эту ссылку и сколько посмотрел, чтобы автор ссылки мог тебе написать. Подробнее: <a href="/politika.html" style="color:#c9a24a">Политика конфиденциальности</a>.</div></body>'); wr('v.html', t)
print('ok')
