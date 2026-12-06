// Проверка патчей почты на заглушке Google-сервисов: node test-mail.js путь/к/server.js (server.js уже с p_max_server.py и p_mail_server.py)
const vm = require('vm'), fs = require('fs');
const code = fs.readFileSync(process.argv[2], 'utf8');
const props = {}, cache = {}, sheets = {}, mails = [], sentMax = [];
class Sheet { constructor(){ this.rows = []; }
  getDataRange(){ return { getValues: () => this.rows.map(r => r.slice()) }; }
  getRange(r, c){ const t = this; return { getValue: () => (t.rows[r-1]||[])[c-1], setValue: v => { t.rows[r-1] = t.rows[r-1] || []; t.rows[r-1][c-1] = v; } }; }
  appendRow(a){ this.rows.push(a.slice()); } }
const ctx = vm.createContext({
  console, Date, JSON, Math, String, Number, Object, Array, parseInt, parseFloat, isNaN, RegExp, Buffer,
  PropertiesService: { getScriptProperties: () => ({ getProperty: k => props[k] === undefined ? null : props[k], setProperty: (k, v) => { props[k] = String(v); }, deleteProperty: k => { delete props[k]; }, getProperties: () => Object.assign({}, props) }) },
  CacheService: { getScriptCache: () => ({ get: k => cache[k] === undefined ? null : cache[k], put: (k, v) => { cache[k] = String(v); }, remove: k => { delete cache[k]; } }) },
  LockService: { getScriptLock: () => ({ waitLock(){}, releaseLock(){} }) },
  Utilities: { getUuid: () => require('crypto').randomUUID(), computeDigest: (a, s) => Array.from(require('crypto').createHash('sha256').update(String(s)).digest()).map(b => b > 127 ? b - 256 : b), DigestAlgorithm: { SHA_256: 1 }, base64EncodeWebSafe: a => Buffer.from(a).toString('base64url') },
  MailApp: { getRemainingDailyQuota: () => 100, sendEmail: o => mails.push(o) },
  ContentService: { createTextOutput: s => ({ s, setMimeType(){ return this; } }), MimeType: { JSON: 1 } },
});
vm.runInContext(code, ctx);
ctx.getSheet_ = n => sheets[n] || (sheets[n] = new Sheet());
ctx.usersSheet_ = () => ctx.getSheet_('users');
ctx.Max = { send: (u, t) => { sentMax.push({ u, t }); return { ok: true }; } };
ctx.binJoin_ = () => ({ placed: false }); ctx.notify_ = () => {};
ctx.sessionsSheet_ = () => ctx.getSheet_('sessions');
ctx.sessionIdRaw_ = e => { const t = e.parameter.sess; return t ? (cache['S_' + t] || '') : ''; };
ctx.regHourFull_ = () => false;
['pending','otp','sessions'].forEach(n => ctx.getSheet_(n).rows.push(['h']));
ctx.pendingSheet_ = () => ctx.getSheet_('pending'); ctx.otpCodesSheet_ = () => ctx.getSheet_('otp');
const U = ctx.getSheet_('users'); U.rows.push(['id','fn','ln','email','at','av','plan']);
const row = (id, email, maxId) => { const r = [id,'Имя','Фам',email,'2026-01-01','', 'free','','','','','','','','','','', maxId || '']; U.rows.push(r); };
row('11111', 'andrey@yandex.ru'); row('20001', 'old@gmail.com'); row('20002', '', '555'); row('20003', 'ru@mail.ru');
const call = q => { const r = ctx.doGet({ parameter: q }); return JSON.parse(r.s); };
const sess = id => ctx.makeSession_(id);
let fails = 0; const t = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };
const lastCode = () => (mails[mails.length-1].subject.match(/\d{6}/) || [])[0];
// без контактов
let r0 = call({ action: 'reg_request', first: 'Без', last: 'Контакта', email: 'nc@yandex.ru', consent: '1', ref: '11111' });
t(r0.ok, 'reg_request без контактов проходит: ' + JSON.stringify(r0)); mails.length = 0; Object.keys(cache).filter(k => /^(M_)/.test(k)).forEach(k => delete cache[k]);
// домены
const ru = ctx.ruEmail_;
t(ru('a@yandex.ru') && ru('a@ya.ru') && ru('A@Mail.RU') && ru('a@bk.ru') && ru('a@rambler.ru') && ru('a@firma.ru') && ru('a@xn--p1ai'.replace('@','@x.')), 'российские домены приняты');
t(!ru('a@gmail.com') && !ru('a@outlook.com') && !ru('a@proton.me') && !ru('a@icloud.com') && !ru('a@evilmail.ru.com') && !ru('a@ru') && !ru('plain'), 'зарубежные отклонены');
// регистрация по почте: зарубежная отклоняется
let r = call({ action: 'reg_request', first: 'И', last: 'П', email: 'x@gmail.com', tg: '@ivan_test', consent: '1', ref: '11111' });
t(r.error === 'foreign_email', 'reg_request gmail -> foreign_email');
r = call({ action: 'reg_request', first: 'И', last: 'П', email: 'x@yandex.ru', tg: '@ivan_test', consent: '1', ref: '11111' });
t(r.ok && mails.length === 1, 'reg_request yandex -> письмо ушло');
r = call({ action: 'reg_verify', key: r.key, code: lastCode() });
t(r.ok && r.id && r.session, 'reg_verify создаёт аккаунт по почте');
// me
r = call({ action: 'me', sess: sess('20001') });
t(r.ok && r.emailRu === false && r.maxLinked === false, 'me: gmail -> emailRu=false');
r = call({ action: 'me', sess: sess('20002') });
t(r.ok && r.emailRu === false && r.maxLinked === true && r.email === '', 'me: МАКС без почты');
// добавить почту (МАКС-человек)
let s2 = sess('20002'); mails.length = 0;
t(call({ action: 'mail_add_start', sess: s2, email: 'q@gmail.com' }).error === 'foreign_email', 'mail_add: gmail отклонён');
t(call({ action: 'mail_add_start', sess: s2, email: 'плохая' }).error === 'bad_email', 'mail_add: плохой адрес');
t(call({ action: 'mail_add_start', sess: s2, email: 'ru@mail.ru' }).error === 'email_taken', 'mail_add: чужая почта занята');
t(call({ action: 'mail_add_start', email: 'm@mail.ru' }).error === 'auth', 'mail_add: нужен ключ входа');
r = call({ action: 'mail_add_start', sess: s2, email: 'Maria@Mail.ru' });
t(r.ok && mails.length === 1 && mails[0].to === 'maria@mail.ru', 'mail_add_start: код ушёл на почту');
t(call({ action: 'mail_add_start', sess: s2, email: 'maria@mail.ru' }).error === 'too_often', 'mail_add: не чаще раза в минуту');
const good = lastCode(), bad = good === '111111' ? '222222' : '111111';
t(call({ action: 'mail_add_verify', sess: s2, code: bad }).error === 'bad_code', 'mail_add_verify: неверный код');
r = call({ action: 'mail_add_verify', sess: s2, code: good });
t(r.ok && r.email === 'maria@mail.ru', 'mail_add_verify: почта сохранена');
r = call({ action: 'me', sess: s2 });
t(r.email === 'maria@mail.ru' && r.emailRu === true && r.maxLinked === true, 'me после: МАКС + почта');
t(call({ action: 'mail_add_verify', sess: s2, code: good }).error === 'expired', 'код одноразовый');
// 5 неверных → код сгорает
call({ action: 'mail_add_start', sess: sess('20003'), email: 'new@yandex.ru' });
const g2 = lastCode(); let last; for (let i = 0; i < 5; i++) last = call({ action: 'mail_add_verify', sess: sess('20003'), code: g2 === '123456' ? '654321' : '123456' });
t(last.error === 'expired' && call({ action: 'mail_add_verify', sess: sess('20003'), code: g2 }).error === 'expired', '5 неверных кодов сжигают код');
// вход: у МАКС-человека код в МАКС, не на почту
mails.length = 0; sentMax.length = 0;
r = call({ action: 'login_request', login: '20002' });
t(r.ok && r.via === 'max' && sentMax.length === 1 && mails.length === 0, 'вход: код в МАКС, почта отключена для входа');
r = call({ action: 'login_request', login: 'maria@mail.ru' });
t(r.ok && r.via === 'max' || r.error === 'too_often', 'вход по адресу почты тоже идёт в МАКС');
// ПИН: восстановление
r = call({ action: 'pin_state', sess: s2 });
t(r.ok && r.recMax === true && r.recMail === true, 'pin_state: оба способа');
r = call({ action: 'pin_state', sess: sess('20001') });
t(r.recMax === false && r.recMail === true, 'pin_state: только почта');
mails.length = 0; sentMax.length = 0; Object.keys(cache).filter(k => /^(M_|MXO_|MLO_)/.test(k)).forEach(k => delete cache[k]);
r = call({ action: 'pin_rec_request', sess: sess('20002') });
t(r.ok && r.via === 'max' && sentMax.length === 1, 'ПИН: по умолчанию в МАКС');
Object.keys(cache).filter(k => /^(M_|MXO_|MLO_)/.test(k)).forEach(k => delete cache[k]);
r = call({ action: 'pin_rec_request', sess: sess('20002'), via: 'email' });
t(r.ok && !r.via && mails.length === 1 && mails[0].to === 'maria@mail.ru', 'ПИН: via=email — на почту восстановления');
r = call({ action: 'pin_rec_request', sess: sess('20001') });
t(r.ok && mails.length === 2, 'ПИН: у человека без МАКС — почта как раньше');
process.exit(fails ? 1 : 0);
