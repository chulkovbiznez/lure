# 06.12.2026 Российская почта + выбор «почта или МАКС» (после p_max_server.py).
# Запуск: python3 p_mail_server.py путь/к/server.js   (правит на месте; при любом несовпадении якоря — STOP, файл не трогает)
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

# 1. регистрация по почте: только российские почты
rep("    if (!validEmail_(email)) return jsonOut_({ ok: false, error: 'bad_email' });\n",
    "    if (!validEmail_(email)) return jsonOut_({ ok: false, error: 'bad_email' });\n"
    "    if (!ruEmail_(email)) return jsonOut_({ ok: false, error: 'foreign_email' });\n")

# 2. «me»: российская ли почта у человека (для плашки в кабинете)
rep("maxLinked: !!mu.maxId,", "maxLinked: !!mu.maxId, emailRu: !!mu.email && ruEmail_(mu.email),")

# 3. добавить или сменить почту в кабинете (с ключом входа)
rep("  if (action === 'max_link_start') {\n",
    "  if (action === 'mail_add_start') {\n"
    "    var maEmail = normEmail_(p.email);\n"
    "    if (!validEmail_(maEmail)) return jsonOut_({ ok: false, error: 'bad_email' });\n"
    "    if (!ruEmail_(maEmail)) return jsonOut_({ ok: false, error: 'foreign_email' });\n"
    "    var maU = findUserById_(me);\n"
    "    if (!maU) return noAuth_();\n"
    "    if (maU.email === maEmail) return jsonOut_({ ok: false, error: 'same_email' });\n"
    "    var maOwn = findUserByEmail_(maEmail);\n"
    "    if (maOwn && maOwn.id !== me) return jsonOut_({ ok: false, error: 'email_taken' });\n"
    "    if (tooOften_(maEmail) || mailTooOften_('A' + me)) return jsonOut_({ ok: false, error: 'too_often' });\n"
    "    if (MailApp.getRemainingDailyQuota() <= MAIL_RESERVE) return jsonOut_({ ok: false, error: 'mail_limit' });\n"
    "    var maCode = makeOtp_();\n"
    "    var maErr = sendMailCode_(maEmail, maCode, maU.maxId ? 'Почта для восстановления доступа к EAGLES' : 'Подтверди почту в EAGLES');\n"
    "    if (maErr) return jsonOut_({ ok: false, error: maErr });\n"
    "    mailTicketPut_(me, { e: maEmail, c: maCode, at: Date.now(), n: 0 });\n"
    "    return jsonOut_({ ok: true, emailHint: maEmail.replace(/^(.{2}).*(@.*)$/, '$1•••$2') });\n"
    "  }\n"
    "  if (action === 'mail_add_verify') {\n"
    "    var mvT = mailTicketGet_(me);\n"
    "    if (!mvT || (Date.now() - mvT.at) / 60000 > CODE_MINUTES) return jsonOut_({ ok: false, error: 'expired' });\n"
    "    if (String(p.code || '').trim() !== mvT.c) {\n"
    "      mvT.n = (mvT.n || 0) + 1;\n"
    "      if (mvT.n >= 5) { mailTicketDel_(me); return jsonOut_({ ok: false, error: 'expired' }); }\n"
    "      mailTicketPut_(me, mvT);\n"
    "      return jsonOut_({ ok: false, error: 'bad_code', left: 5 - mvT.n });\n"
    "    }\n"
    "    var mvLock = LockService.getScriptLock();\n"
    "    mvLock.waitLock(15000);\n"
    "    try {\n"
    "      var mvU = findUserById_(me);\n"
    "      if (!mvU) return noAuth_();\n"
    "      var mvOwn = findUserByEmail_(mvT.e);\n"
    "      if (mvOwn && mvOwn.id !== me) { mailTicketDel_(me); return jsonOut_({ ok: false, error: 'email_taken' }); }\n"
    "      usersSheet_().getRange(mvU.row, 4).setValue(safe_(mvT.e));\n"
    "      mailTicketDel_(me);\n"
    "    } finally {\n"
    "      mvLock.releaseLock();\n"
    "    }\n"
    "    return jsonOut_({ ok: true, email: mvT.e });\n"
    "  }\n"
    "  if (action === 'max_link_start') {\n")

# 4. ПИН: сколько способов восстановления есть; код можно запросить на почту, даже если привязан МАКС
rep("  if (action === 'pin_state') return jsonOut_({ ok: true, has: !!P,",
    "  if (action === 'pin_state') { var psU = findUserById_(me) || {}; return jsonOut_({ ok: true, recMax: !!psU.maxId, recMail: !!psU.email, has: !!P,")
rep("recLeft: Math.max(0, PIN_REC_PER_DAY - R.n) });\n  if (action === 'pin_set') {",
    "recLeft: Math.max(0, PIN_REC_PER_DAY - R.n) }); }\n  if (action === 'pin_set') {")
rep("    if (u && u.maxId) {\n      if (maxTooOften_('P' + u.id))",
    "    if (u && u.maxId && !(String(p.via || '') === 'email' && u.email)) {\n      if (maxTooOften_('P' + u.id))")

# 5. вспомогательные функции (перед doGet; МАКС-блок уже вставил свои перед ним)
HELP = r'''
// ---------- Российская почта и подтверждение почты в кабинете (06.12.2026) ----------
// Проверяем домен, а не место, где лежит ящик: свой домен в зонах .ru, .su, .рф считаем российским.
var RU_MAIL_DOMAINS = ['yandex.ru', 'ya.ru', 'yandex.com', 'yandex.by', 'yandex.kz', 'yandex.ua', 'mail.ru', 'inbox.ru', 'list.ru', 'bk.ru', 'internet.ru',
                       'rambler.ru', 'lenta.ru', 'autorambler.ru', 'myrambler.ru', 'ro.ru', 'rambler.ua'];
function ruEmail_(email) {
  var m = /@([^@\s]+)$/.exec(normEmail_(email));
  if (!m) return false;
  var d = m[1].replace(/\.$/, '');
  if (RU_MAIL_DOMAINS.indexOf(d) >= 0) return true;
  return /\.(ru|su|xn--p1ai)$/.test(d);
}
function mailTicketGet_(id) {
  var raw = CacheService.getScriptCache().get('ML_' + normId_(id));
  if (!raw) return null;
  try { return JSON.parse(raw); } catch (eM) { return null; }
}
function mailTicketPut_(id, o) { CacheService.getScriptCache().put('ML_' + normId_(id), JSON.stringify(o), 900); }
function mailTicketDel_(id) { CacheService.getScriptCache().remove('ML_' + normId_(id)); }
function mailTooOften_(key) {
  var cache = CacheService.getScriptCache();
  if (cache.get('MLO_' + key)) return true;
  cache.put('MLO_' + key, '1', RESEND_SECONDS);
  return false;
}
function sendMailCode_(email, code, title) {
  if (MailApp.getRemainingDailyQuota() < 1) return 'mail_limit';
  var html =
    '<div style="font-family:Arial,Helvetica,sans-serif;color:#222222;font-size:15px;line-height:22px;max-width:460px;">' +
    '<p style="margin:0 0 12px;">' + title + '</p>' +
    '<p style="margin:0 0 6px;">Твой код:</p>' +
    '<p style="margin:0 0 18px;font-size:30px;line-height:36px;font-weight:bold;letter-spacing:2px;white-space:nowrap;">' + code + '</p>' +
    '<p style="margin:0;font-size:13px;color:#777777;">Код действует ' + CODE_MINUTES + ' минут. Если это был не ты, просто не отвечай на письмо.</p>' +
    '</div>';
  try {
    MailApp.sendEmail({ to: email, name: 'EAGLES', subject: 'EAGLES: код подтверждения ' + code,
                        body: title + '. Твой код: ' + code + '. Код действует ' + CODE_MINUTES + ' минут.', htmlBody: html });
  } catch (mailErr2) { return 'mail_failed'; }
  return '';
}
'''
rep("\nfunction doGet(e) {\n  ensureOwner_();", "\n" + HELP + "\nfunction doGet(e) {\n  ensureOwner_();")
if FAILS:
    print('\n'.join(FAILS)); sys.exit('STOP: якоря не совпали, файл не изменён')
open(p, 'w', encoding='utf-8').write(s)
print('OK server.js patched (mail)')
