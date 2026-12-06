/* eg-maxlink.js v2 (06.12.2026): карточка «Способ входа» в Профиле.
   — вошёл по почте: «Перейти на МАКС» (код приходит в МАКС, почта остаётся для восстановления) и «Сменить почту»;
   — вошёл через МАКС: «Добавить почту для восстановления»;
   — у всех: только российская почта (уведомление перед вводом). Сервер: me, max_link_start, max_verify, mail_add_start, mail_add_verify. */
(function(){
  if(window.egMaxLink) return; window.egMaxLink = 1;
  var API = 'https://functions.yandexcloud.net/d4e7hbmkhkj14dq3e8ip';
  function ls(k){ try{ return localStorage.getItem(k) || ''; }catch(e){ return ''; } }
  var sess = ls('eaglesfree_session'); if(!sess) return;
  function api(p){ p.sess = sess; var q = Object.keys(p).map(function(k){ return k + '=' + encodeURIComponent(p[k]); }).join('&');
    return fetch(API + '?' + q + '&_=' + Date.now()).then(function(r){ return r.json(); }); }
  function el(h){ var d = document.createElement('div'); d.innerHTML = h; return d.firstChild; }
  function esc(t){ return String(t == null ? '' : t).replace(/[&<>"]/g, function(c){ return { '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;' }[c]; }); }
  var RU_NOTE = '<b>Почта только российская.</b> Подойдут: Яндекс (yandex.ru, ya.ru), Mail (mail.ru, inbox.ru, list.ru, bk.ru), Рамблер (rambler.ru) и российская почта на своём домене (.ru). Gmail и другие зарубежные не принимаются.';
  var RU_DOM = /@(yandex\.(ru|com|by|kz|ua)|ya\.ru|(mail|inbox|list|bk|internet|rambler|lenta|autorambler|myrambler|ro)\.ru|rambler\.ua)$/;
  function ruMail(v){ v = String(v || '').trim().toLowerCase(); return RU_DOM.test(v) || /@[^@\s]+\.(ru|su|xn--p1ai)$/.test(v); }
  var CSS = '#egML{margin:14px 16px;padding:16px;border-radius:18px;background:linear-gradient(160deg,#1c1710,#120f0a);border:1px solid rgba(255,210,63,.35);color:#f4efe6;font:600 14px/1.45 Montserrat,system-ui,sans-serif}'
    + '#egML h4{margin:0 0 6px;font-size:16px;color:#ffd23f;font-weight:800}#egML p{margin:0 0 10px;color:#cfc6b4;font-weight:500}#egML .row{margin:0 0 8px;color:#f4efe6}'
    + '#egML .ok{color:#7be08f}#egML .warn{color:#ffb15c}'
    + '#egML button,#egML a.b{display:flex;align-items:center;justify-content:center;width:100%;min-height:46px;border:0;border-radius:14px;background:linear-gradient(135deg,#ffd23f,#ff6a2b);color:#1a1205;font:800 14px Montserrat,system-ui,sans-serif;text-decoration:none;cursor:pointer;margin-top:8px}'
    + '#egML button.alt{background:none;border:1.5px solid rgba(255,190,50,.55);color:#ffd23f}#egML button:disabled{opacity:.55}'
    + '#egML input{width:100%;box-sizing:border-box;height:48px;border-radius:14px;border:1px solid #3a342a;background:#0e0c09;color:#fff;font:700 16px Montserrat,system-ui,sans-serif;padding:0 14px;margin-top:8px}'
    + '#egML input.code{font-size:22px;font-weight:800;letter-spacing:6px;text-align:center}'
    + '#egML .note{margin-top:8px;padding:10px 12px;border-radius:12px;background:#1d1a10;border:1px solid #5a4a1c;font-size:13px;line-height:1.5;color:#e9e3d6}'
    + '#egML .st{margin-top:8px;min-height:18px;font-weight:600;color:#cfc6b4}#egML .st.err{color:#ff8a6a}#egML .st.ok{color:#7be08f}';
  function put(box){
    var host = document.getElementById('planBox'); var par = host && host.parentNode;
    if(par) par.insertBefore(box, host.nextSibling); else (document.querySelector('main') || document.body).insertBefore(box, (document.querySelector('main') || document.body).firstChild);
  }
  var box = null, ME = null;
  function render(){
    var hasMax = !!ME.maxLinked, hasMail = !!ME.email;
    var h = '<h4>Способ входа</h4>';
    if(hasMax) h += '<div class="row">МАКС <span class="ok">✓ привязан</span></div>';
    else h += '<div class="row">Сейчас: почта <b>' + esc(ME.email) + '</b> ' + (ME.emailRu === false ? '<span class="warn">не российская</span>' : '<span class="ok">✓</span>') + '</div>';
    if(hasMax) h += '<div class="row">Почта для восстановления: ' + (hasMail ? '<b>' + esc(ME.email) + '</b> <span class="ok">✓</span>' : '<span class="warn">не добавлена</span>') + '</div>';
    if(!hasMax && hasMail && ME.emailRu === false) h += '<div class="note">Почта не российская. Новые почты принимаем только российские: Яндекс, Mail, Рамблер, свой домен .ru. Можно сменить почту или перейти на МАКС.</div>';
    if(hasMax && !hasMail) h += '<p>Если потеряешь доступ к МАКС или забудешь ПИН, вернуть вход будет сложнее. Добавь почту на такой случай.</p>';
    if(!hasMax) h += '<p>После перехода на МАКС коды входа будут приходить в МАКС, а почта останется для восстановления (забыл ПИН и т.п.).</p>';
    h += '<div id="egMLact"></div><div class="st" id="egMLst"></div>';
    box.innerHTML = h;
    var act = box.querySelector('#egMLact');
    if(!hasMax) act.appendChild(btn('ПЕРЕЙТИ НА МАКС', '', startMax));
    act.appendChild(btn(hasMail ? 'Сменить почту' : 'ДОБАВИТЬ ПОЧТУ', hasMax && !hasMail ? '' : 'alt', startMail));
  }
  function btn(t, cls, fn){ var b = document.createElement('button'); b.type = 'button'; b.textContent = t; if(cls) b.className = cls; b.onclick = fn; return b; }
  function say(t, c){ var m = box.querySelector('#egMLst'); if(!m) return; m.textContent = t || ''; m.className = 'st' + (c ? ' ' + c : ''); }
  function refresh(){ return api({ action: 'me' }).then(function(r){ if(r && r.ok){ ME = r; render(); } }).catch(function(){}); }

  /* ---- перейти на МАКС ---- */
  function startMax(){
    var act = box.querySelector('#egMLact'), key = '';
    act.innerHTML = ''; say('Готовлю…');
    api({ action: 'max_link_start' }).then(function(r){
      if(!r.ok){ say('Не получилось. Попробуй ещё раз.', 'err'); render(); return; }
      key = r.id;
      var a = el('<a class="b" target="_blank" rel="noopener" href="' + esc(r.link) + '">ОТКРЫТЬ МАКС</a>');
      var inp = el('<input class="code" inputmode="numeric" maxlength="6" autocomplete="one-time-code" placeholder="······">');
      act.appendChild(a); act.appendChild(inp);
      act.appendChild(btn('Отмена', 'alt', render));
      say('В МАКС нажми «Начать» у бота. Код придёт в чат. Впиши его сюда.');
      inp.oninput = function(){
        var v = inp.value.replace(/\D/g, '').slice(0, 6); inp.value = v; if(v.length !== 6) return;
        say('Проверяю…');
        api({ action: 'max_verify', id: key, code: v }).then(function(x){
          if(x.ok){ if(x.session){ try{ localStorage.setItem('eaglesfree_session', x.session); sess = x.session; }catch(e){} } refresh().then(function(){ say('МАКС привязан ✓ Теперь коды входа приходят в МАКС.', 'ok'); }); return; }
          inp.value = '';
          say(x.error === 'bad_code' ? 'Неверный код.' : x.error === 'max_taken' ? 'Этот МАКС уже привязан к другому ID.' : x.error === 'max_not_started' ? 'Сначала нажми «Начать» у бота в МАКС.' : 'Код устарел. Начни заново.', 'err');
        }).catch(function(){ say('Нет связи. Попробуй ещё раз.', 'err'); });
      };
    }).catch(function(){ say('Нет связи. Попробуй ещё раз.', 'err'); render(); });
  }

  /* ---- добавить или сменить почту ---- */
  function startMail(){
    var act = box.querySelector('#egMLact'); act.innerHTML = ''; say('');
    act.appendChild(el('<div class="note">' + RU_NOTE + '</div>'));
    var em = el('<input type="email" inputmode="email" autocomplete="email" autocapitalize="none" spellcheck="false" placeholder="name@yandex.ru">');
    act.appendChild(em);
    var go = btn('ПОЛУЧИТЬ КОД НА ПОЧТУ', '', function(){
      var v = em.value.trim().toLowerCase();
      if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) return say('Проверь почту, в ней ошибка.', 'err');
      if(!ruMail(v)) return say('Нужна российская почта: Яндекс, Mail, Рамблер или свой домен .ru.', 'err');
      go.disabled = true; say('Отправляю код…');
      api({ action: 'mail_add_start', email: v }).then(function(r){
        go.disabled = false;
        if(!r.ok){
          say({ foreign_email: 'Нужна российская почта: Яндекс, Mail, Рамблер или свой домен .ru.', bad_email: 'Проверь почту, в ней ошибка.', email_taken: 'Эта почта уже занята другим человеком.',
                same_email: 'Эта почта уже указана.', too_often: 'Код уже отправлен. Новый можно запросить через минуту.', mail_limit: 'Сегодня слишком много писем. Попробуй завтра.',
                mail_failed: 'Не получилось отправить письмо. Проверь почту.', auth: 'Войди заново.' }[r.error] || 'Не получилось. Попробуй ещё раз.', 'err'); return;
        }
        act.innerHTML = '';
        var ci = el('<input class="code" inputmode="numeric" maxlength="6" autocomplete="one-time-code" placeholder="······">');
        act.appendChild(ci); act.appendChild(btn('Отмена', 'alt', render));
        say('Код отправлен на ' + esc(r.emailHint || v) + '. Письма нет? Загляни в «Спам».');
        ci.focus();
        ci.oninput = function(){
          var c = ci.value.replace(/\D/g, '').slice(0, 6); ci.value = c; if(c.length !== 6) return;
          say('Проверяю…');
          api({ action: 'mail_add_verify', code: c }).then(function(x){
            if(x.ok){ refresh().then(function(){ say('Почта сохранена ✓', 'ok'); }); return; }
            ci.value = '';
            say(x.error === 'bad_code' ? 'Неверный код. Осталось попыток: ' + (x.left == null ? '—' : x.left) : x.error === 'email_taken' ? 'Эту почту только что заняли. Выбери другую.' : 'Код устарел. Запроси новый.', 'err');
          }).catch(function(){ say('Нет связи. Попробуй ещё раз.', 'err'); });
        };
      }).catch(function(){ go.disabled = false; say('Нет связи. Попробуй ещё раз.', 'err'); });
    });
    act.appendChild(go); act.appendChild(btn('Отмена', 'alt', render));
  }

  function build(){
    var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
    box = el('<div id="egML"></div>'); put(box); render();
  }
  function start(){ api({ action: 'me' }).then(function(r){ if(r && r.ok && !document.getElementById('egML')){ ME = r; build(); } }).catch(function(){}); }
  if(/profile/i.test(location.pathname) || document.getElementById('planBox')) { if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function(){ setTimeout(start, 1500); }); else setTimeout(start, 1500); }
})();
