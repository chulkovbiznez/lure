
// =====================================================================
// ЗАЩИТА v1 (07–08.12.2026): выгрузка своих данных, полное удаление аккаунта по коду, журнал действий Андрея.
// Блок вставляется в КОНЕЦ server.js; в диспетчере (doGet) заменяется один фрагмент (см. patch-zashita.py).
// Действия (GET, ключ входа sess):
//   acc_export                          → { ok, profile, contacts, videos, partners, payments, binar, income, sheets, … } (только своё)
//   acc_del_code                        → код подтверждения туда же, куда уходят коды входа (почта или МАКС); считается как «восстановление ПИН» (3 в сутки)
//   acc_del_do&code=&confirm=DELETE     → { ok } ОБЕЗЛИЧИВАНИЕ СРАЗУ И НАВСЕГДА: имя, почта, МАКС, фото, контакты, ролики, карты, ключи входа стираются.
//                                         Место в бинаре и связи остаются пустым местом «Удалён» без права восстановления; оплаты и доход остаются без имени (бухучёт).
//   adm_audit                           → { ok, list:[{at, admin, action, params}] }  (только Андрей, последние 200)
// Жалоб и админского удаления нет (решение Андрея 08.12). Журнал: каждое действие Андрея adm_* (кроме чтения списков) пишется в лист audit ДО выполнения.
// =====================================================================
var AUD_HEAD = ['At', 'Admin', 'Action', 'Params'];
var AUD_READ = { adm_users: 1, adm_gift_list: 1, adm_legs: 1, adm_kassa: 1, adm_pays: 1, adm_kop: 1, adm_wd_list: 1, adm_audit: 1 };
var AUD_KEYS = ['id', 'to', 's', 'parent', 'sponsor', 'on', 'mode', 'st', 'wid', 'sum', 'days', 'reason'];

function delLogSheet_() { return getSheet_('del_log', ['Id', 'At']); }
function audSheet_() { return getSheet_('audit', AUD_HEAD); }
function zStr_(v, n) { return String(v == null ? '' : v).replace(/[\u0000-\u0008\u000B-\u001F]/g, ' ').trim().slice(0, n); }
function zJson_(s) { try { return JSON.parse(String(s || '').replace(/^'/, '') || '{}'); } catch (e) { return {}; } }

// ---- журнал: кто из админов что сделал (пишется ДО выполнения; сбой журнала не мешает работе) ----
function auditLog_(admin, action, p) {
  try {
    if (AUD_READ[action]) return;
    var o = {};
    AUD_KEYS.forEach(function (k) { if (p && p[k] !== undefined && p[k] !== '') o[k] = zStr_(p[k], 60); });
    audSheet_().appendRow([Date.now(), zStr_(admin, 20), zStr_(action, 40), JSON.stringify(o)]);
  } catch (e) {}
}

// ---- полное удаление: код + подтверждение, сразу и навсегда ----
function zBlank_(sh, row, from, to) { for (var c = from; c <= to; c++) sh.getRange(row, c).setValue(''); }
function accDelCode_(me) {
  if (me === OWNER_ID) return jsonOut_({ ok: false, error: 'owner' });
  if (!findUserById_(me)) return noAuth_();
  return pinAction_('pin_rec_request', me, {});      // тот же канал и те же лимиты, что у кодов входа и восстановления ПИН
}
function accDelDo_(me, p) {
  if (me === OWNER_ID) return jsonOut_({ ok: false, error: 'owner' });
  if (String(p.confirm || '') !== 'DELETE') return jsonOut_({ ok: false, error: 'need_confirm' });
  var R = pinRec_(me);
  if (!R.c) return jsonOut_({ ok: false, error: 'expired' });
  if ((Date.now() - R.at) / 60000 > CODE_MINUTES) return jsonOut_({ ok: false, error: 'expired' });
  if (String(p.code || '').trim() !== R.c) {
    R.t = (R.t || 0) + 1; if (R.t >= 3) R.c = ''; pinRecPut_(me, R);
    return jsonOut_({ ok: false, error: R.c ? 'bad_code' : 'expired', left: Math.max(0, 3 - R.t) });
  }
  R.c = ''; pinRecPut_(me, R);
  var u = findUserById_(me); if (!u) return noAuth_();
  var lock = LockService.getScriptLock(); lock.waitLock(15000);
  try {
    var id = me, us = usersSheet_(), r = u.row;
    us.getRange(r, 2).setValue('Удалён'); us.getRange(r, 3).setValue(''); us.getRange(r, 4).setValue('deleted-' + id + '@deleted.invalid');
    us.getRange(r, 6).setValue(''); us.getRange(r, 8).setValue('Удалён'); us.getRange(r, 9).setValue('');
    [12, 13, 14, 15, 16, 17].forEach(function (c) { us.getRange(r, c).setValue(''); });
    var hd = us.getRange(1, 18).getValue();             // в живой версии с 06.12 здесь МАКС-привязка (MaxId): стираем, если колонка так названа
    if (/max/i.test(String(hd || ''))) us.getRange(r, 18).setValue('');
    us.getRange(r, 11).setValue(0);                      // оплата на 0: доступа нет
    [[candidatesSheet_(), '{}'], [videosSheet_(), '{}']].forEach(function (x) { var rr = findRowById_(x[0], id); if (rr > 0) writeData_(x[0], rr, id, x[1]); });
    var ps = partnersSheet_(), pd = ps.getDataRange().getValues();
    for (var i = 1; i < pd.length; i++) if (normId_(pd[i][0]) === id) ps.getRange(i + 1, 3).setValue('');
    var pay = paymentsSheet_(), yd = pay.getDataRange().getValues();
    for (var j = 1; j < yd.length; j++) if (normId_(yd[j][1]) === id) pay.getRange(j + 1, 3).setValue('');
    // В таблице-прослойке Яндекса нет deleteRow/deleteSheet: строки и листы очищаем (пустая строка читателями пропускается).
    var cache = CacheService.getScriptCache(), ss = sessionsSheet_(), sd = ss.getDataRange().getValues();
    for (var k = 1; k < sd.length; k++) if (normId_(sd[k][1]) === id) { try { cache.remove('S_' + String(sd[k][0])); } catch (eC) {} zBlank_(ss, k + 1, 1, sd[k].length); }
    var vl = vlinksSheet_(), vd = vl.getDataRange().getValues();
    for (var k2 = 1; k2 < vd.length; k2++) if (normId_(vd[k2][1]) === id) zBlank_(vl, k2 + 1, 1, vd[k2].length);
    var os = otpCodesSheet_(), od = os.getDataRange().getValues();
    for (var m = 1; m < od.length; m++) if (normId_(od[m][0]) === id || normEmail_(od[m][2]) === u.email) zBlank_(os, m + 1, 1, od[m].length);
    var sp = getSpreadsheet_();
    ['map_', 'karty_', 'img_', 'hd_'].forEach(function (pf) {
      var sh = sp.getSheetByName(pf + id); if (!sh) return;
      var dd = sh.getDataRange().getValues();
      for (var q = 1; q < dd.length; q++) zBlank_(sh, q + 1, 1, dd[q].length);   // первая строка — заголовки, остаются
    });
    delLogSheet_().appendRow([id, Date.now()]);
  } finally { lock.releaseLock(); }
  notify_('🗑 Аккаунт ID ' + me + ' удалён самим человеком (обезличен, место в бинаре осталось пустым).');
  return jsonOut_({ ok: true });
}

// ---- выгрузка своих данных ----
var EXP_SHEETS = ['map_', 'karty_', 'kop_', 'kope_', 'fr_', 'in_', 'hd_'];   // img_ (картинки) не выгружаем: они уже у человека
function accExport_(me) {
  var u = findUserById_(me); if (!u) return noAuth_();
  var out = { ok: true, at: Date.now(), id: me, note: 'Это все данные, которые EAGLES хранит о тебе. Чужие переписки и данные других людей сюда не входят.' };
  out.profile = { id: u.id, firstName: u.firstName, lastName: u.lastName, displayName: u.displayName, email: u.email, tg: u.tg, max: u.maxUrl, wa: u.wa, phone: u.phone,
                  contactAtRegistration: u.contact, plan: planOf_(u), paidUntil: u.paidUntil, tax: u.tax, inn: u.inn, hasAvatar: !!u.avatar };
  function sect(k, fn) { try { out[k] = fn(); } catch (e) { out[k] = null; out[k + '_error'] = 'не удалось прочитать'; } }
  sect('contacts', function () { var sh = candidatesSheet_(), r = findRowById_(sh, me); return r > 0 ? zJson_(readData_(sh, r)) : null; });
  sect('videos', function () { var sh = videosSheet_(), r = findRowById_(sh, me); return r > 0 ? zJson_(readData_(sh, r)) : null; });
  sect('income', function () { var sh = incomeSheet_(), r = findRowById_(sh, me); return r > 0 ? zJson_(readData_(sh, r)) : null; });
  sect('partners', function () { return partnersSheet_().getDataRange().getValues().slice(1).filter(function (r) { return normId_(r[0]) === me; })
    .map(function (r) { return { candidateId: r[1], name: r[2], markedAt: r[3], touches: r[4] }; }); });
  sect('payments', function () { return paymentsSheet_().getDataRange().getValues().slice(1).filter(function (r) { return normId_(r[1]) === me; })
    .map(function (r) { return { order: r[0], sum: r[3], status: r[4], at: r[5], paidUntil: r[6] }; }); });
  sect('binar', function () { var B = loadBin_(), x = B.map[me]; return x ? { sponsor: x.sponsor || '', parent: x.parent || '', side: x.side || '' } : null; });
  sect('sheets', function () {
    var ss = getSpreadsheet_(), res = {};
    EXP_SHEETS.forEach(function (pf) {
      var sh = ss.getSheetByName(pf + me); if (!sh) return;
      res[pf + me] = sh.getDataRange().getValues().map(function (row) { return row.map(function (c) { c = String(c == null ? '' : c); return c.length > 60000 ? '[слишком длинное значение: ' + c.length + ' знаков]' : c; }); });
    });
    return res;
  });
  return jsonOut_(out);
}

function admAudit_() {
  var d = audSheet_().getDataRange().getValues(), list = [];
  for (var i = d.length - 1; i >= 1 && list.length < 200; i--) list.push({ at: d[i][0], admin: d[i][1], action: d[i][2], params: zJson_(d[i][3]) });
  return jsonOut_({ ok: true, list: list });
}

// ---- вход в блок из диспетчера doGet: вернёт null, если действие не наше ----
function zashitaGet_(me, action, p) {
  action = String(action || '');
  if (action === 'acc_export') return accExport_(me);
  if (action === 'acc_del_code') return accDelCode_(me);
  if (action === 'acc_del_do') return accDelDo_(me, p);
  if (action === 'adm_audit') {
    if (me !== OWNER_ID) return jsonOut_({ ok: false, error: 'not_owner' });
    if (typeof pinOkHas_ === 'function' && !pinOkHas_(p, me)) return jsonOut_({ ok: false, error: 'pin_needed' });
    return admAudit_();
  }
  return null;
}
