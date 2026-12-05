process.env.MAXLOGIN_TOKEN='tok-test'; process.env.MAXLOGIN_HOOK_SECRET='s'.repeat(24);
const m = require('./index.js');
const ev = (q, extra) => Object.assign({ httpMethod: 'GET', queryStringParameters: q, headers: {} }, extra || {});
async function call(q, extra) { const r = await m.handler(ev(q, extra)); let b = r.body; try { b = JSON.parse(b); } catch (e) {} return b; }
function hook(upd, secret) { return m.handler({ httpMethod: 'POST', queryStringParameters: { action: 'max_hook' }, headers: { 'X-Max-Bot-Api-Secret': secret || 's'.repeat(24), 'content-type': 'application/json' }, body: JSON.stringify(upd) }); }
const lastText = () => { const x = global.__sent.filter(a => a.url); return x.length ? JSON.parse(x[x.length-1].payload).text : null; };
const lastUid = () => { const x = global.__sent.filter(a => a.url); return x.length ? x[x.length-1].url.split('user_id=')[1] : null; };
const assert = (c, msg) => { console.log((c ? 'PASS ' : 'FAIL ') + msg); if (!c) process.exitCode = 1; };
(async () => {
  // 1. регистрация
  let r = await call({ action: 'max_start', first: 'Иван', last: 'Петров', consent: '1', ref: '11111', tg: '@ivan_test' });
  assert(r.ok && /^https:\/\/max\.ru\/id312821386151_1_bot\?start=[a-f0-9]{24}$/.test(r.link), 'max_start -> link ' + JSON.stringify(r));
  const key = r.id;
  r = await call({ action: 'max_verify', id: key, code: '123456' });
  assert(r.error === 'max_not_started', 'verify before start -> max_not_started');
  // чужой секрет
  await hook({ update_type: 'bot_started', payload: key, user: { user_id: 777001, first_name: 'Иван' } }, 'wrong-secret-xxxxxxxxxxxxxxxxx');
  assert(global.__sent.filter(a => a.url).length === 0, 'hook with wrong secret ignored');
  // подделка trusted в обычном запросе
  r = await call({ action: 'max_hook', trusted: '1', uid: '5', payload: key, ut: 'bot_started' });
  assert(global.__sent.filter(a => a.url).length === 0, 'trusted param from client ignored');
  await hook({ update_type: 'bot_started', payload: key, user: { user_id: 777001, first_name: 'Иван' } });
  const code = (lastText() || '').match(/\b(\d{6})\b/);
  assert(code && lastUid() === '777001', 'bot sent code to MAX user 777001: ' + lastText());
  r = await call({ action: 'max_verify', id: key, code: code[1] === '000000' ? '111111' : '000000' });
  assert(r.error === 'bad_code', 'wrong code rejected');
  r = await call({ action: 'max_verify', id: key, code: code[1] });
  assert(r.ok && r.id && r.session, 'verify creates account ' + JSON.stringify(r).slice(0, 120));
  const id1 = r.id, sess = r.session;
  r = await call({ action: 'me', sess });
  assert(r.ok && r.maxLinked === true && r.email === '', 'me: maxLinked, no email');
  // 2. тот же МАКС снова регистрируется
  r = await call({ action: 'max_start', first: 'Иван', last: 'Петров', consent: '1', ref: '11111' });
  await hook({ update_type: 'bot_started', payload: r.id, user: { user_id: 777001, first_name: 'Иван' } });
  assert(/уже привязан к ID /.test(lastText()), 'duplicate MAX registration blocked: ' + lastText());
  // 3. вход по ID
  global.__sent.length = 0;
  r = await call({ action: 'login_request', login: id1 });
  assert(r.ok && r.via === 'max', 'login_request via max');
  const lc = lastText().match(/\b(\d{6})\b/)[1];
  assert(lastUid() === '777001', 'login code goes to user MAX');
  r = await call({ action: 'login_request', login: id1 });
  assert(r.error === 'too_often', 'resend limit');
  r = await call({ action: 'login_verify', id: id1, code: lc });
  assert(r.ok && r.session, 'login_verify ok');
  // 4. восстановление ПИН
  global.__sent.length = 0;
  r = await call({ action: 'pin_rec_request', sess: r.session });
  assert(r.ok && r.via === 'max' && /ПИН/.test(lastText()), 'pin recovery code via MAX');
  // 5. нет без регистрации
  r = await call({ action: 'login_request', login: 'zzzzzz' });
  assert(r.error === 'not_found', 'unknown id -> not_found');
  // 6. привязка к старому аккаунту: владелец без МАКС
  r = await call({ action: 'max_link_start' });
  assert(r.error === 'auth', 'link_start requires session');
})().catch(e => { console.error('ERR', e); process.exit(2); });
