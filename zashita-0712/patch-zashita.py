#!/usr/bin/env python3
"""Накладывает блок «Защита» на server.js (24.11 или живую версию, снятую из облака).
Использование: python3 patch-zashita.py ВХОД.js ВЫХОД.js
Делает ровно две вещи: (1) заменяет фрагмент диспетчера adm_ (ищет ровно одно совпадение, иначе отказ),
(2) дописывает server-blok-zashita.js в конец. Повторный запуск на уже пропатченном файле — отказ (ничего не ломает)."""
import sys, os, hashlib
src, dst = sys.argv[1], sys.argv[2]
code = open(src, encoding='utf-8').read()
blk = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'server-blok-zashita.js'), encoding='utf-8').read()
if 'zashitaGet_' in code:
    sys.exit('ОТКАЗ: блок уже есть в файле')
for need in ('function pinRec_(', 'function pinRecPut_(', 'function pinAction_(', 'CODE_MINUTES', 'function sessionsSheet_(', 'function vlinksSheet_('):
    if need not in code:
        sys.exit('ОТКАЗ: в server.js нет «%s», блок рассчитан на другую версию' % need)
OLD = """  if (String(action || '').indexOf('adm_') === 0) {
    if (me !== OWNER_ID) return jsonOut_({ ok: false, error: 'not_owner' });
    return admin_(action, p);
  }"""
NEW = """  var zr_ = zashitaGet_(me, action, p); if (zr_) return zr_;
  if (String(action || '').indexOf('adm_') === 0) {
    if (me !== OWNER_ID) return jsonOut_({ ok: false, error: 'not_owner' });
    auditLog_(me, action, p);
    return admin_(action, p);
  }"""
n = code.count(OLD)
if n != 1:
    sys.exit('ОТКАЗ: фрагмент диспетчера найден %d раз (нужно ровно 1). Файл отличается от ожидаемого, правка вручную.' % n)
out = code.replace(OLD, NEW) + '\n' + blk
open(dst, 'w', encoding='utf-8').write(out)
print('готово:', dst, hashlib.md5(out.encode('utf-8')).hexdigest())
