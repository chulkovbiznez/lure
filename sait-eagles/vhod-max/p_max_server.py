# 06.12.2026 Вход и регистрация через МАКС (бот «EAGLES Вход»): правка server.js eagles-server.
# Запуск: python3 p_max_server.py путь/к/server.js   (правит файл на месте; при любом несовпадении якоря — STOP, файл не трогает)
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
FAILS = []
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n:
        FAILS.append('FAIL count %d != %d for: %s' % (c, n, a[:90].replace('\n', ' / '))); return
    s = s.replace(a, b)

# 1. колонка MaxId у людей
rep("'Tax','Inn'];", "'Tax','Inn','MaxId'];")
rep("tax: String(data[i][15] || ''), inn: String(data[i][16] || '') };",
    "tax: String(data[i][15] || ''), inn: String(data[i][16] || ''), maxId: String(data[i][17] || '') };")

# 2. сам блок МАКС: перед регистрацией по почте
BLOCK = r'''
  // ===== МАКС: вход и регистрация через бота «EAGLES Вход» (06.12.2026) =====
  // Регистрация: сайт → max_start (имя, согласие, наставник) → ссылка на бота с одноразовым ключом → человек жмёт «Начать»
  // → бот присылает ему в МАКС 6 цифр → человек вводит их на сайте → max_verify создаёт аккаунт и вход.
  // Вход: login_request по ID шлёт код в МАКС (если МАКС привязан). Привязка к старому аккаунту: max_link_start (с ключом входа).
  if (action === 'max_start') {
    if (typeof PREVIEW_MODE !== 'undefined' && PREVIEW_MODE) return jsonOut_({ ok: false, error: 'reg_closed' });   // витрина: регистрация закрыта до декабря
    if (PropertiesService.getScriptProperties().getProperty('REG_CLOSED_MAX') === '1') return jsonOut_({ ok: false, error: 'reg_closed' });
    var mxFirst = cleanName_(p.first), mxLast = cleanName_(p.last);
    var mxTg = cleanTg_(p.tg), mxMx = cleanMax_(p.max), mxWa = cleanPhone_(p.wa), mxPh = cleanPhone_(p.phone);
    if (mxTg === null || mxMx === null || mxWa === null || mxPh === null) return jsonOut_({ ok: false, error: 'bad_contact' });
    if (!mxFirst || !mxLast) return jsonOut_({ ok: false, error: 'bad_name' });
    if (String(p.consent) !== '1') return jsonOut_({ ok: false, error: 'no_consent' });
    var mxRef = normRef_(p.ref) || OWNER_ID;
    if (!validId_(mxRef) || !findUserById_(mxRef) || frozenAt_(mxRef)) return jsonOut_({ ok: false, error: 'ref_not_found' });
    if (regHourFull_()) return jsonOut_({ ok: false, retryAfterMin: 60 - new Date().getMinutes(), error: REG_BUSY });
    var mxContact = mxTg ? (mxTg[0] === '+' ? mxTg : '@' + mxTg) : (mxPh || mxWa || '');
    var mxKey = Utilities.getUuid().replace(/-/g, '').slice(0, 24);
    maxTicketPut_(mxKey, { m: 'reg', f: mxFirst, l: mxLast, tg: mxTg, mx: mxMx, wa: mxWa, ph: mxPh, c: mxContact, ref: mxRef,
                           s: (p.s === 'R' || p.s === 'L') ? p.s : 'A', cat: new Date().toISOString(), uid: '', code: '', at: 0, n: 0 });
    return jsonOut_({ ok: true, id: mxKey, link: MAX_BOT_LINK + '?start=' + mxKey });
  }
  if (action === 'max_hook') {   // события бота; index.js пускает сюда только запросы с верным секретом МАКС
    if (String(p.trusted) !== '1') return jsonOut_({ ok: false, error: 'auth' });
    var hUid = String(p.uid || '').replace(/\D/g, '').slice(0, 20);
    if (!hUid) return jsonOut_({ ok: true });
    var hKey = String(p.payload || '').replace(/[^a-f0-9]/g, '').slice(0, 40);
    var hT = hKey ? maxTicketGet_(hKey) : null;
    if (!hT) {
      if (p.ut === 'bot_started' || p.ut === 'message_created') maxSay_(hUid, 'Это бот входа в EAGLES. Откройте сайт app.eaglesteam.ru, нажмите «Войти» или «Регистрация», и код придёт сюда.');
      return jsonOut_({ ok: true });
    }
    var hOwner = findUserByMax_(hUid);
    if (hT.m === 'reg' && hOwner) { maxSay_(hUid, 'Этот МАКС уже привязан к ID ' + hOwner.id + '. Вернитесь на сайт, нажмите «Войти», впишите этот ID, и код придёт сюда.'); return jsonOut_({ ok: true }); }
    if (hT.m === 'link' && hOwner && hOwner.id !== hT.id) { maxSay_(hUid, 'Этот МАКС уже привязан к другому ID EAGLES.'); return jsonOut_({ ok: true }); }
    if (hT.at && Date.now() - hT.at < 30000) return jsonOut_({ ok: true });   // повторная доставка того же события
    var hCode = makeOtp_();
    hT.uid = hUid; hT.code = hCode; hT.at = Date.now(); hT.n = 0;
    maxTicketPut_(hKey, hT);
    maxSay_(hUid, 'Код для ' + (hT.m === 'link' ? 'привязки МАКС к EAGLES' : 'регистрации в EAGLES') + ': ' + hCode + '\nОн действует ' + CODE_MINUTES + ' минут. Никому его не сообщайте.');
    return jsonOut_({ ok: true });
  }
  if (action === 'max_resend') {
    var rsKey = String(p.id || '').replace(/[^a-f0-9]/g, '');
    var rsT = maxTicketGet_(rsKey);
    if (!rsT) return jsonOut_({ ok: false, error: 'expired' });
    if (!rsT.uid) return jsonOut_({ ok: false, error: 'max_not_started', link: MAX_BOT_LINK + '?start=' + rsKey });
    if (rsT.at && Date.now() - rsT.at < 60000) return jsonOut_({ ok: false, error: 'too_often' });
    rsT.code = makeOtp_(); rsT.at = Date.now(); rsT.n = 0; maxTicketPut_(rsKey, rsT);
    var rsR = maxSay_(rsT.uid, 'Новый код для входа в EAGLES: ' + rsT.code + '\nОн действует ' + CODE_MINUTES + ' минут. Никому его не сообщайте.');
    return jsonOut_(rsR.ok ? { ok: true, id: rsKey } : { ok: false, error: 'max_failed' });
  }
  if (action === 'max_verify') {
    var vKey = String(p.id || p.key || '').replace(/[^a-f0-9]/g, '');
    var vCode = String(p.code || '').trim();
    var vT = maxTicketGet_(vKey);
    if (!vT) return jsonOut_({ ok: false, error: 'expired' });
    if (!vT.uid || !vT.code) return jsonOut_({ ok: false, error: 'max_not_started', link: MAX_BOT_LINK + '?start=' + vKey });
    if ((Date.now() - vT.at) / 60000 > CODE_MINUTES) return jsonOut_({ ok: false, error: 'expired' });
    if (vCode !== vT.code) {
      vT.n = (vT.n || 0) + 1;
      if (vT.n >= 5) { CacheService.getScriptCache().remove('MX_' + vKey); return jsonOut_({ ok: false, error: 'expired' }); }
      maxTicketPut_(vKey, vT);
      return jsonOut_({ ok: false, error: 'bad_code', left: 5 - vT.n });
    }
    var vLock = LockService.getScriptLock();
    vLock.waitLock(15000);
    var vId = '';
    try {
      var vOwner = findUserByMax_(vT.uid);
      if (vT.m === 'link') {
        var vu = findUserById_(vT.id);
        if (!vu) return noAuth_();
        if (vOwner && vOwner.id !== vu.id) return jsonOut_({ ok: false, error: 'max_taken' });
        usersSheet_().getRange(vu.row, 18).setValue(String(vT.uid));
        CacheService.getScriptCache().remove('MX_' + vKey);
        return jsonOut_({ ok: true, id: vu.id, name: fullName_(vu), session: makeSession_(vu.id), linked: true });
      }
      if (vOwner) return jsonOut_({ ok: false, error: 'max_taken', id: vOwner.id });
      vId = nextId_();
      usersSheet_().appendRow([vId, safe_(vT.f), safe_(vT.l), '', new Date().toISOString(), '', 'free', '', safe_(vT.c || ''), vT.cat || '', '',
                               safe_(vT.tg || ''), safe_(vT.mx || ''), safe_(vT.wa || ''), safe_(vT.ph || ''), '', '', safe_(vT.uid)]);
      CacheService.getScriptCache().remove('MX_' + vKey);
    } finally {
      vLock.releaseLock();
    }
    var vRef = normRef_(vT.ref) || OWNER_ID, vPlaced = false;
    if (vRef) { try { vPlaced = !!binJoin_(vId, vRef, String(vT.s || 'A')).placed; } catch (errMx) {} }
    notify_('🦅 Новый партнёр (МАКС): ID ' + vId + ' ' + String(vT.f || '').slice(0, 40) + ', пригласил ID ' + (vRef || '—') + (vPlaced ? ', встал в бинар' : ''));
    maxSay_(vT.uid, 'Готово! Ваш ID в EAGLES: ' + vId + '. Для входа на сайт вписывайте этот ID, код будет приходить сюда.');
    return jsonOut_({ ok: true, id: vId, name: (vT.f + ' ' + vT.l).trim(), session: makeSession_(vId), binar: vPlaced });
  }

'''
ANCH = "  // ===== регистрация: шаг 1 — проверить данные и выслать код =====\n"
rep(ANCH, BLOCK + ANCH)

# 3. привязка МАКС к старому аккаунту — после проверки ключа входа
rep("  // ===== дальше всё только с ключом входа =====\n  var me = sessionId_(e);\n  if (!me) return noAuth_();\n",
    "  // ===== дальше всё только с ключом входа =====\n  var me = sessionId_(e);\n  if (!me) return noAuth_();\n"
    "  if (action === 'max_link_start') {\n"
    "    var lkKey = Utilities.getUuid().replace(/-/g, '').slice(0, 24);\n"
    "    maxTicketPut_(lkKey, { m: 'link', id: me, uid: '', code: '', at: 0, n: 0 });\n"
    "    return jsonOut_({ ok: true, id: lkKey, link: MAX_BOT_LINK + '?start=' + lkKey });\n"
    "  }\n")

# 4. вход по ID: если МАКС привязан — код в МАКС, иначе почта как раньше
rep("    if (tooOften_(u.email)) return jsonOut_({ ok: false, error: 'too_often' });\n    var lmh = mailHour_('l:' + u.id);",
    "    if (u.maxId) {\n"
    "      if (maxTooOften_('L' + u.id)) return jsonOut_({ ok: false, error: 'too_often' });\n"
    "      var codeM = makeOtp_();\n"
    "      var sentM = maxSay_(u.maxId, 'Код для входа в EAGLES: ' + codeM + '\\nОн действует ' + CODE_MINUTES + ' минут. Никому его не сообщайте. Если вы не входили, просто проигнорируйте.');\n"
    "      if (!sentM.ok) return jsonOut_({ ok: false, error: 'max_failed' });\n"
    "      otpCodesSheet_().appendRow([u.id, codeM, 'max', new Date().toISOString(), 'no']);\n"
    "      return jsonOut_({ ok: true, id: u.id, via: 'max', emailHint: '' });\n"
    "    }\n"
    "    if (!u.email) return jsonOut_({ ok: false, error: 'max_failed' });\n"
    "    if (tooOften_(u.email)) return jsonOut_({ ok: false, error: 'too_often' });\n    var lmh = mailHour_('l:' + u.id);")

# 5. восстановление ПИН: код в МАКС, если привязан
rep("    if (!u || !u.email) return jsonOut_({ ok: false, error: 'no_email' });\n    if (tooOften_(u.email))",
    "    if (u && u.maxId) {\n"
    "      if (maxTooOften_('P' + u.id)) return jsonOut_({ ok: false, error: 'too_often' });\n"
    "      var codeP = makeOtp_();\n"
    "      var sentP = maxSay_(u.maxId, 'Код для сброса ПИН в EAGLES: ' + codeP + '\\nОн действует ' + CODE_MINUTES + ' минут. Никому его не сообщайте.');\n"
    "      if (!sentP.ok) return jsonOut_({ ok: false, error: 'max_failed' });\n"
    "      R.n += 1; R.c = codeP; R.at = Date.now(); R.t = 0; pinRecPut_(me, R);\n"
    "      return jsonOut_({ ok: true, via: 'max', emailHint: 'МАКС', recLeft: Math.max(0, PIN_REC_PER_DAY - R.n) });\n"
    "    }\n"
    "    if (!u || !u.email) return jsonOut_({ ok: false, error: 'no_email' });\n    if (tooOften_(u.email))")

# 6. вспомогательные функции (перед doGet)
HELP = r'''
// ---------- МАКС: билеты, поиск человека по МАКС-ID, отправка (06.12.2026) ----------
var MAX_BOT_LINK = 'https://max.ru/id312821386151_1_bot';
function maxTicketGet_(k) {
  k = String(k || '').replace(/[^a-f0-9]/g, '');
  if (!k) return null;
  var raw = CacheService.getScriptCache().get('MX_' + k);
  if (!raw) return null;
  try { return JSON.parse(raw); } catch (eT) { return null; }
}
function maxTicketPut_(k, o) { CacheService.getScriptCache().put('MX_' + k, JSON.stringify(o), 900); }
function findUserByMax_(uid) {
  uid = String(uid || '');
  if (!uid) return null;
  var d = usersSheet_().getDataRange().getValues();
  for (var i = 1; i < d.length; i++) if (String(d[i][17] || '') === uid) return findUserById_(normId_(d[i][0]));
  return null;
}
function maxSay_(uid, text) {
  try { if (typeof Max !== 'undefined') return Max.send(String(uid), String(text)); } catch (eM) {}
  return { ok: false, error: 'no_max' };
}
// не чаще раза в минуту на человека (код во входе и восстановлении ПИН)
function maxTooOften_(key) {
  var cache = CacheService.getScriptCache();
  if (cache.get('MXO_' + key)) return true;
  cache.put('MXO_' + key, '1', RESEND_SECONDS);
  return false;
}
'''
rep("\nfunction doGet(e) {\n  ensureOwner_();", "\n" + HELP + "\nfunction doGet(e) {\n  ensureOwner_();")

# 7. «me» сообщает, привязан ли МАКС
rep("tg: mu.tg, max: mu.maxUrl,", "maxLinked: !!mu.maxId, tg: mu.tg, max: mu.maxUrl,")
if FAILS:
    print('\n'.join(FAILS)); sys.exit('STOP: якоря не совпали, файл не изменён')
open(p, 'w', encoding='utf-8').write(s)
print('OK server.js patched')
