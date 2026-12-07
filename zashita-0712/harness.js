// Тест блока «Защита» на подставной таблице (в памяти). Ничего не трогает в облаке.
// Запуск: node harness.js <server.js уже с патчем>
'use strict';
const fs = require('fs'), vm = require('vm');
const file = process.argv[2];
if (!file) { console.error('нужен путь к server.js'); process.exit(2); }

// ---- мини-таблица ----
function mkSheet(name) {
  const s = { name, rows: [] };
  s.appendRow = r => { s.rows.push(r.slice()); };
  s.getDataRange = () => ({ getValues: () => s.rows.map(r => r.slice()) });
  s.getRange = (r, c, nr, nc) => {
    if (typeof r === 'string') return { setNumberFormat() {} };
    nr = nr || 1; nc = nc || 1;
    return {
      getValue: () => (s.rows[r - 1] || [])[c - 1] === undefined ? '' : s.rows[r - 1][c - 1],
      setValue: v => { while (s.rows.length < r) s.rows.push([]); const row = s.rows[r - 1]; while (row.length < c) row.push(''); row[c - 1] = v; },
      getValues: () => { const out = []; for (let i = 0; i < nr; i++) { const row = s.rows[r - 1 + i] || [], o = []; for (let j = 0; j < nc; j++) o.push(row[c - 1 + j] === undefined ? '' : row[c - 1 + j]); out.push(o); } return out; },
      setNumberFormat() {},
    };
  };
  s.getLastRow = () => s.rows.length;
  return s;
}
const sheets = {};
const ss = {
  getSheetByName: n => sheets[n] || null,
  insertSheet: n => (sheets[n] = mkSheet(n)),
  getId: () => 'test',
};
const props = {};
const notes = [];
let uuid = 0;
const ctx = {
  console, JSON, Math, Date, String, Number, Object, Array, RegExp, parseInt, parseFloat, isNaN, encodeURIComponent, decodeURIComponent, Error,
  SpreadsheetApp: { openById: () => ss, create: () => ss },
  PropertiesService: { getScriptProperties: () => ({ getProperty: k => (k in props ? props[k] : null), setProperty: (k, v) => { props[k] = String(v); }, deleteProperty: k => { delete props[k]; }, getProperties: () => Object.assign({}, props) }) },
  LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) },
  CacheService: { getScriptCache: () => ({ get: () => null, put() {}, remove() {} }) },
  Utilities: { getUuid: () => 'uuid-' + (++uuid) + '-aaaa-bbbb-cccc-dddddddddddd', base64EncodeWebSafe: s => Buffer.from(String(s)).toString('base64'), computeDigest: () => [1, 2, 3], DigestAlgorithm: { SHA_256: 1 }, Charset: { UTF_8: 1 }, formatDate: () => '' },
  ContentService: { MimeType: { JSON: 'json' }, createTextOutput: t => ({ text: t, setMimeType() { return this; } }) },
  MailApp: { sendEmail() {}, getRemainingDailyQuota: () => 100 },
  UrlFetchApp: { fetch: () => { throw new Error('нет сети в тесте'); } },
  Notify: { send: t => notes.push(t) },
  Logger: { log() {} },
};
ctx.ss = ss; ctx.sheets = sheets;
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(file, 'utf8') + '\n;this.__api = { zashitaGet_, doGet, findUserById_, usersSheet_, getSheet_, OWNER_ID, writeData_, candidatesSheet_, auditLog_ };', ctx, { filename: 'server.js' });
const A = ctx.__api;
const PROPS = ctx.PropertiesService.getScriptProperties();
const J = o => JSON.parse(o.text);

let fail = 0;
const ok = (c, m) => { if (!c) { fail++; console.log('  ✗ ' + m); } else console.log('  ✓ ' + m); };

// ---- подготовка: хозяин + 2 человека ----
const OWNER = A.OWNER_ID;
const us = A.usersSheet_();
const now = Date.now();
us.appendRow(['11112', 'Иван', 'Петров', 'ivan@example.test', '', 'data:image/png;base64,AAA', 'pro', 'Иван П', '@ivan', '', now + 86400000 * 30, '@ivan', 'max.ru/ivan', '+79990000001', '+79990000002', 'npd', '123456789012']);
us.appendRow(['11113', 'Анна', 'Смирнова', 'anna@example.test', '', '', 'free', '', '@anna', '', 0, '', '', '', '', '', '']);
A.getSheet_('videos', ['Id', 'DataJson', 'UpdatedAt']);
A.getSheet_('vlinks', ['Code', 'OwnerId', 'CandidateId', 'CreatedAt', 'Device', 'DataJson', 'UpdatedAt']).appendRow(['vc1', '11112', 'c1', 1, '', '{}', 1]);
A.getSheet_('otp_codes', ['Id', 'Code', 'Email', 'CreatedAt', 'Used']).appendRow(['11112', '111111', 'ivan@example.test', new Date().toISOString(), 'no']);
A.writeData_(A.candidatesSheet_(), -1, '11112', JSON.stringify({ list: [{ name: 'Кандидат', phone: '+7999' }] }));
A.getSheet_('partners', ['Id', 'CandidateId', 'PartnerName', 'MarkedAt', 'Touches']).appendRow(['11112', 'c1', 'Кандидат Партнёров', 1, 2]);
A.getSheet_('payments', ['ProdamusOrderId', 'Id', 'Email', 'Sum', 'Status', 'At', 'PaidUntil']).appendRow(['o1', '11112', 'ivan@example.test', 499, 'paid', 1, 2]);
A.getSheet_('sessions', ['Token', 'Id', 'CreatedAt']).appendRow(['t'.repeat(64), '11112', new Date().toISOString()]);
A.getSheet_('map_11112', ['Json', 'At']).appendRow(['{"maps":1}', 'x']);
A.getSheet_('img_11112', ['x']).appendRow(['big']);
A.getSheet_('c_11112_11113', ['At', 'From', 'Text']).appendRow([1, '11113', 'привет']);

console.log('Выгрузка');
let r = J(A.zashitaGet_('11112', 'acc_export', {}));
ok(r.ok && r.profile.email === 'ivan@example.test' && r.profile.hasAvatar === true && !('avatar' in r.profile), 'профиль, без самой картинки');
ok(r.contacts && r.contacts.list[0].name === 'Кандидат', 'контакты выгружены');
ok(r.partners.length === 1 && r.payments.length === 1 && r.payments[0].sum === 499, 'партнёры и оплаты');
ok(r.sheets && r.sheets['map_11112'], 'карты в выгрузке');
ok(!JSON.stringify(r).includes('anna@example.test') && !JSON.stringify(r).includes('привет'), 'чужих данных и чужой переписки нет');
r = J(A.zashitaGet_('11113', 'acc_export', {}));
ok(r.ok && r.contacts === null, 'у человека без данных — пустые разделы, без ошибки');

console.log('Журнал');
A.auditLog_(OWNER, 'adm_freeze', { id: '11112', on: '1', secret: 'НЕ ДОЛЖНО ПОПАСТЬ' });
A.auditLog_(OWNER, 'adm_users', {});
A.auditLog_(OWNER, 'adm_pro', { id: '11113', mode: 'month' });
r = J(A.zashitaGet_('11112', 'adm_audit', {}));
ok(!r.ok && r.error === 'not_owner', 'чужой не видит журнал');
if (typeof ctx.pinOkHas_ === 'function') { r = J(A.zashitaGet_(OWNER, 'adm_audit', {})); ok(!r.ok && r.error === 'pin_needed', 'журнал без ПИНа не открывается (живой сервер)'); ctx.pinOkHas_ = function () { return true; }; }
r = J(A.zashitaGet_(OWNER, 'adm_audit', {}));
ok(r.ok && r.list.length === 2, 'в журнале 2 записи (чтение списка не пишется)');
ok(r.list[0].action === 'adm_pro' && r.list[0].params.mode === 'month' && r.list[1].action === 'adm_freeze' && r.list[1].params.id === '11112', 'видно, что и над кем');
ok(!JSON.stringify(r).includes('НЕ ДОЛЖНО'), 'в журнал попадают только разрешённые поля');
ok(A.zashitaGet_('11112', 'adm_freeze', {}) === null && A.zashitaGet_('11112', 'rep_add', {}) === null && A.zashitaGet_('11112', 'acc_del_req', {}) === null, 'жалоб и админского удаления в блоке нет');


console.log('Удаление самим человеком');
r = J(A.zashitaGet_(OWNER, 'acc_del_code', {}));
ok(!r.ok && r.error === 'owner', 'хозяина удалить нельзя');
r = J(A.zashitaGet_('11112', 'acc_del_do', { confirm: 'DELETE', code: '000000' }));
ok(!r.ok && r.error === 'expired', 'без запрошенного кода удалить нельзя');
r = J(A.zashitaGet_('11112', 'acc_del_code', {}));
ok(r.ok, 'код отправлен: ' + JSON.stringify(r).slice(0, 80));
const rec = JSON.parse(PROPS.getProperty('PINREC_11112'));
ok(/^\d{6}$/.test(rec.c), 'код записан на сервере');
r = J(A.zashitaGet_('11112', 'acc_del_do', { confirm: 'DELETE', code: '999999' }));
ok(!r.ok && r.error === 'bad_code', 'неверный код отклонён');
r = J(A.zashitaGet_('11112', 'acc_del_do', { confirm: 'нет', code: rec.c }));
ok(!r.ok && r.error === 'need_confirm', 'без подтверждения словом не выполняется');
ok(A.findUserById_('11112').firstName === 'Иван', 'до подтверждения данные целы');
r = J(A.zashitaGet_('11112', 'acc_del_do', { confirm: 'DELETE', code: rec.c }));
ok(r.ok, 'удаление выполнено по верному коду');
const u = us.rows.find(x => x[0] === '11112');
ok(u[1] === 'Удалён' && u[2] === '' && u[3].startsWith('deleted-') && u[5] === '' && u[7] === 'Удалён' && u[8] === '' && u[11] === '' && u[12] === '' && u[16] === '', 'личные поля стёрты');
ok(u[0] === '11112', 'место (ID) осталось');
ok(sheets['candidates'].rows[1][1].replace(/^'/, '') === '{}', 'контакты очищены');
ok(sheets['partners'].rows[1][2] === '' && sheets['payments'].rows[1][2] === '' && sheets['payments'].rows[1][3] === 499, 'имя партнёра и почта в оплате стёрты, сумма осталась');
ok(sheets['sessions'].rows[1].every(c => c === ''), 'ключи входа очищены');
ok(sheets['vlinks'].rows[1].every(c => c === '') && sheets['otp_codes'].rows[1].every(c => c === ''), 'ссылки кандидатов и коды очищены');
ok(sheets['map_11112'].rows.slice(1).every(r => r.every(c => c === '')) && sheets['img_11112'].rows.slice(1).every(r => r.every(c => c === '')), 'карты и картинки очищены');
ok(!!sheets['c_11112_11113'] && sheets['c_11112_11113'].rows[1][2] === 'привет', 'переписка собеседника осталась');
const other = us.rows.find(x => x[0] === '11113');
ok(other[1] === 'Анна' && other[3] === 'anna@example.test', 'другие люди не затронуты');
ok(sheets['del_log'].rows.length === 2 && JSON.stringify(sheets['del_log'].rows[1]).indexOf('Иван') === -1, 'в журнале удалений только ID и время');
ok(notes.some(t => t.includes('удалён самим человеком')), 'Андрею приходит оповещение');
r = J(A.zashitaGet_('11112', 'acc_del_do', { confirm: 'DELETE', code: rec.c }));
ok(!r.ok, 'повторно тем же кодом нельзя');

console.log(fail ? '\nПРОВАЛОВ: ' + fail : '\nВсе проверки прошли');
process.exit(fail ? 1 : 0);
