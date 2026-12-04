# LURE soglasie.html: формулировка под отдельную галочку
import sys
t = open(sys.argv[1], encoding='utf-8').read()
old = 'Нажимая «Принимаю правила» при входе в LURE (lure.eaglesteam.ru), я'
assert t.count(old) == 1
t = t.replace(old, 'Ставя отдельную галочку «Я даю Согласие на обработку персональных данных в LURE» при входе в LURE (lure.eaglesteam.ru), я')
open(sys.argv[2], 'w', encoding='utf-8').write(t); print('ok')
