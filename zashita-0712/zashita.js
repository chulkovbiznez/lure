/* EAGLES · защита v1 (07.12.2026): 1) не даём чужим сайтам встроить EAGLES в рамку (кликджекинг),
   2) в Профиле карточка «Мои данные»: скачать всё, что о тебе хранится, и удалить аккаунт навсегда (по коду из почты или МАКС).
   (Жалоб нет: решение Андрея 08.12. Заморозка остаётся у Андрея в админке.)
   Подключается одной строкой из /egpwa/pwa.js. Все тексты людей вставляются через textContent, не через innerHTML. */
(function () {
  'use strict';
  if (window.__egZashita) return;
  window.__egZashita = 1;
  var API = 'https://functions.yandexcloud.net/d4e7hbmkhkj14dq3e8ip';
  var OK_HOST = /(^|\.)eaglesteam\.ru$/;

  /* ---------- 1. рамки: если страницу встроил чужой сайт, прячем её ---------- */
  try {
    if (window.top !== window.self) {
      var ao = window.location.ancestorOrigins;          // есть в Chrome и Safari; в Firefox нет — тогда ничего не делаем
      if (ao && ao.length) {
        var bad = false;
        for (var i = 0; i < ao.length; i++) {
          var h = ''; try { h = new URL(ao[i]).hostname; } catch (e) { h = ''; }
          if (!OK_HOST.test(h)) bad = true;
        }
        if (bad) { document.documentElement.style.display = 'none'; try { window.top.location.replace(window.location.href); } catch (e2) {} return; }
      }
    }
  } catch (e) {}

  /* ---------- общее ---------- */
  function sess() { try { return localStorage.getItem('eaglesfree_session') || ''; } catch (e) { return ''; } }
  function call(params) {
    var q = Object.keys(params).map(function (k) { return k + '=' + encodeURIComponent(params[k]); }).join('&');
    // страницы EAGLES сами добавляют ключ входа к запросам на сервер; если вдруг нет — добавляем
    if (!window.__egFreeFetchWrapped) q += '&sess=' + encodeURIComponent(sess());
    return fetch(API + '?' + q + '&_=' + Date.now()).then(function (r) { return r.json(); });
  }
  function el(tag, css, text) { var e = document.createElement(tag); if (css) e.style.cssText = css; if (text != null) e.textContent = text; return e; }
  function btn(text, primary) {
    var b = el('button', 'font:700 14px/1.2 inherit;border-radius:12px;padding:11px 14px;cursor:pointer;margin:4px 6px 4px 0;border:1px solid ' +
      (primary ? '#ffd23f;background:#ffd23f;color:#1a1300' : 'rgba(255,255,255,.25);background:transparent;color:#fff'), text);
    b.type = 'button'; return b;
  }
  
  /* ---------- 2. карточка «Мои данные» в Профиле ---------- */
  function profileCard() {
    if (!/\/profile(\.html)?$/.test(location.pathname) || !sess()) return;
    var anchor = document.getElementById('planBox');
    if (!anchor || document.getElementById('egZash')) return;
    var card = el('div', 'margin-top:14px'); card.className = 'card'; card.id = 'egZash';
    card.appendChild(el('div', 'font-weight:800;font-size:16px;margin-bottom:6px', 'Мои данные'));
    card.appendChild(el('div', 'opacity:.75;font-size:13px;line-height:1.45;margin-bottom:10px',
      'Ты можешь скачать всё, что EAGLES о тебе хранит, или удалить аккаунт.'));
    var row = el('div'); var dl = btn('Скачать мои данные', true), del = btn('Удалить аккаунт навсегда');
    row.appendChild(dl); row.appendChild(del); card.appendChild(row);
    var info = el('div', 'margin-top:8px;font-size:13px;line-height:1.45'); card.appendChild(info);
    var panel = el('div', 'display:none;margin-top:10px;padding:12px;border-radius:12px;background:rgba(255,80,60,.10);border:1px solid rgba(255,120,100,.35)');
    var warn = el('div', 'background:#b3140a;color:#fff;border-radius:10px;padding:10px 12px;margin-bottom:10px;font-weight:800;font-size:15px;line-height:1.35',
      '⛔ ВНИМАНИЕ! УДАЛЕНИЕ НЕЛЬЗЯ ОТМЕНИТЬ. ВОССТАНОВИТЬ АККАУНТ БУДЕТ НЕВОЗМОЖНО НИКОГДА.');
    panel.appendChild(warn);
    var lst = el('div', 'font-size:13px;line-height:1.55;margin-bottom:10px');
    ['🔴 Сразу и навсегда сотрутся: имя, почта, МАКС, фото, контакты, ролики, карты, ключи входа.',
     '🔴 Начисления и оплаченные дни PRO не сохранятся. Нужен возврат за неиспользованные дни? Оформи его ДО удаления: после удаления мы не найдём твой платёж.',
     '🔴 Твоё место в команде останется пустым навсегда. Занять его снова нельзя, а вернуться можно только новым аккаунтом с нуля.',
     '🔴 Всё, что есть в Копилке, и все деньги, накопленные за бинар и команду, сгорят. Выплат после удаления не будет. Если там есть деньги, сначала выведи их (вывод доступен только ИП и самозанятым).',
     '🔴 Записи об оплатах останутся без твоего имени (так требует закон о бухучёте).',
     'Код придёт тем же способом, каким ты входишь (почта или МАКС).'].forEach(function (t) { lst.appendChild(el('div', 'margin-bottom:4px', t)); });
    panel.appendChild(lst);
    var cbw = el('label', 'display:flex;gap:8px;align-items:flex-start;font-size:13px;line-height:1.4;margin-bottom:8px;font-weight:700');
    var cb = document.createElement('input'); cb.type = 'checkbox'; cb.style.cssText = 'margin-top:2px;width:20px;height:20px;flex:none';
    cbw.appendChild(cb); cbw.appendChild(el('span', '', 'Я удаляю аккаунт сам, добровольно, осознанно и в трезвом уме. Я понимаю, что восстановить аккаунт, данные, место в команде и все накопленные деньги (Копилка, бинар) будет невозможно.')); panel.appendChild(cbw);
    var codeBtn = btn('Отправить код'); codeBtn.disabled = true; codeBtn.style.opacity = '.5'; panel.appendChild(codeBtn);
    cb.onchange = function () { codeBtn.disabled = !cb.checked; codeBtn.style.opacity = cb.checked ? '1' : '.5'; };
    var step2 = el('div', 'display:none;margin-top:8px');
    var inp = el('input', 'width:100%;box-sizing:border-box;padding:10px;margin-bottom:6px;border-radius:10px;border:1px solid rgba(255,255,255,.25);background:rgba(0,0,0,.25);color:#fff;font-size:16px');
    inp.type = 'text'; inp.inputMode = 'numeric'; inp.autocomplete = 'one-time-code'; inp.placeholder = 'Код из сообщения'; step2.appendChild(inp);
    var inp2 = el('input', 'width:100%;box-sizing:border-box;padding:10px;border-radius:10px;border:1px solid rgba(255,255,255,.25);background:rgba(0,0,0,.25);color:#fff;font-size:16px');
    inp2.type = 'text'; inp2.autocomplete = 'off'; inp2.placeholder = 'Напиши слово УДАЛИТЬ'; step2.appendChild(inp2);
    var go = btn('Удалить навсегда'); go.style.cssText += ';background:#b3140a;border-color:#b3140a;color:#fff'; step2.appendChild(go); panel.appendChild(step2);
    var no = btn('Отмена'); panel.appendChild(no); card.appendChild(panel);
    anchor.parentNode.insertBefore(card, anchor.nextSibling);
    var ERR = { rec_limit: 'Сегодня код уже просили несколько раз. Попробуй завтра.', too_often: 'Код уже отправлен, подожди минуту.', owner: 'Аккаунт владельца удалить нельзя.',
                bad_code: 'Код неверный.', expired: 'Код устарел. Запроси новый.', need_confirm: 'Напиши слово УДАЛИТЬ.', no_email: 'Не нашёл, куда отправить код. Напиши в поддержку.' };

    del.onclick = function () { panel.style.display = panel.style.display === 'none' ? 'block' : 'none'; };
    no.onclick = function () { panel.style.display = 'none'; step2.style.display = 'none'; inp.value = ''; inp2.value = ''; cb.checked = false; cb.onchange(); };
    codeBtn.onclick = function () {
      codeBtn.disabled = true; info.textContent = 'Отправляю код…';
      call({ action: 'acc_del_code' }).then(function (r) {
        codeBtn.disabled = false;
        if (r && r.ok) { info.textContent = 'Код отправлен' + (r.emailHint ? ' на ' + r.emailHint : '') + '. Введи его ниже.'; step2.style.display = 'block'; }
        else info.textContent = ERR[r && r.error] || 'Не получилось отправить код. Попробуй позже.';
      }).catch(function () { codeBtn.disabled = false; info.textContent = 'Нет связи с сервером.'; });
    };
    go.onclick = function () {
      if (inp2.value.trim().toUpperCase() !== 'УДАЛИТЬ') { info.textContent = ERR.need_confirm; return; }
      go.disabled = true;
      call({ action: 'acc_del_do', code: inp.value.trim(), confirm: 'DELETE' }).then(function (r) {
        go.disabled = false;
        if (r && r.ok) {
          try { localStorage.clear(); } catch (e) {}
          document.body.textContent = 'Аккаунт удалён. Спасибо, что был с нами.';
          setTimeout(function () { location.href = '/'; }, 2500);
        } else info.textContent = ERR[r && r.error] || 'Не получилось. Попробуй позже.';
      }).catch(function () { go.disabled = false; info.textContent = 'Нет связи с сервером.'; });
    };
    dl.onclick = function () {
      dl.disabled = true; info.textContent = 'Собираю данные…';
      call({ action: 'acc_export' }).then(function (r) {
        dl.disabled = false;
        if (!r || !r.ok) { info.textContent = 'Не получилось собрать данные. Попробуй позже.'; return; }
        var blob = new Blob([JSON.stringify(r, null, 2)], { type: 'application/json' }), a = document.createElement('a');
        a.href = URL.createObjectURL(blob); a.download = 'eagles-moi-dannye-' + (r.id || '') + '.json';
        document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 2000);
        info.textContent = 'Файл скачан. Он содержит только твои данные.';
      }).catch(function () { dl.disabled = false; info.textContent = 'Нет связи с сервером. Попробуй позже.'; });
    };
  }

  function boot() {
    profileCard();
    var n = 0, mo = new MutationObserver(function () { if (n++ > 4000) { mo.disconnect(); return; } profileCard(); });
    mo.observe(document.body, { childList: true, subtree: true });
  }
  if (document.body) boot(); else document.addEventListener('DOMContentLoaded', boot);
})();
