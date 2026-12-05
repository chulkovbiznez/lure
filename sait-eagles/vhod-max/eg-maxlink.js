/* eg-maxlink.js v1 (06.12.2026): карточка «Привяжи МАКС» в Профиле для аккаунтов, созданных до входа через МАКС.
   Показывается только если сервер говорит maxLinked:false. Код приходит в МАКС от бота «EAGLES Вход», вводится здесь. */
(function(){
  if(window.egMaxLink) return; window.egMaxLink = 1;
  var API = 'https://functions.yandexcloud.net/d4e7hbmkhkj14dq3e8ip';
  function ls(k){ try{ return localStorage.getItem(k) || ''; }catch(e){ return ''; } }
  var sess = ls('eaglesfree_session'); if(!sess) return;
  function api(p){ p.sess = sess; var q = Object.keys(p).map(function(k){ return k + '=' + encodeURIComponent(p[k]); }).join('&');
    return fetch(API + '?' + q + '&_=' + Date.now()).then(function(r){ return r.json(); }); }
  function el(h){ var d = document.createElement('div'); d.innerHTML = h; return d.firstChild; }
  var CSS = '#egML{margin:14px 16px;padding:16px;border-radius:18px;background:linear-gradient(160deg,#1c1710,#120f0a);border:1px solid rgba(255,210,63,.35);color:#f4efe6;font:600 14px/1.4 Montserrat,system-ui,sans-serif}'
    + '#egML b{display:block;font-size:16px;color:#ffd23f;margin-bottom:4px}#egML p{margin:0 0 10px;color:#cfc6b4;font-weight:500}'
    + '#egML button,#egML a.b{display:flex;align-items:center;justify-content:center;width:100%;min-height:46px;border:0;border-radius:14px;background:linear-gradient(135deg,#ffd23f,#ff6a2b);color:#1a1205;font:800 14px Montserrat,system-ui,sans-serif;text-decoration:none;cursor:pointer;margin-top:8px}'
    + '#egML input{width:100%;box-sizing:border-box;height:48px;border-radius:14px;border:1px solid #3a342a;background:#0e0c09;color:#fff;font:800 22px Montserrat,system-ui,sans-serif;letter-spacing:6px;text-align:center;margin-top:8px}'
    + '#egML .st{margin-top:8px;min-height:18px;font-weight:600;color:#cfc6b4}#egML .st.err{color:#ff8a6a}#egML .st.ok{color:#7be08f}';
  function put(box){
    var host = document.getElementById('planBox'); var par = host && host.parentNode;
    if(par) par.insertBefore(box, host.nextSibling); else (document.querySelector('main') || document.body).insertBefore(box, (document.querySelector('main') || document.body).firstChild);
  }
  function build(){
    var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
    var box = el('<div id="egML"><b>Привяжи МАКС</b><p>Вход в EAGLES переходит на МАКС: код будет приходить туда, а не на почту. Привяжи сейчас, это минута.</p><button type="button" id="egMLgo">ПРИВЯЗАТЬ МАКС</button><div class="st" id="egMLst"></div></div>');
    put(box);
    var go = box.querySelector('#egMLgo'), msg = box.querySelector('#egMLst'), key = '';
    function say(t, c){ msg.textContent = t || ''; msg.className = 'st' + (c ? ' ' + c : ''); }
    go.onclick = function(){
      go.disabled = true; say('Готовлю…');
      api({ action: 'max_link_start' }).then(function(r){
        go.disabled = false;
        if(!r.ok){ say('Не получилось. Попробуй ещё раз.', 'err'); return; }
        key = r.id;
        go.outerHTML = '<a class="b" id="egMLgo" target="_blank" rel="noopener" href="' + r.link + '">ОТКРЫТЬ МАКС</a>';
        var inp = el('<input id="egMLc" inputmode="numeric" maxlength="6" autocomplete="one-time-code" placeholder="······">');
        box.insertBefore(inp, msg); say('В МАКС нажми «Начать» у бота. Код придёт в чат. Впиши его сюда.');
        inp.oninput = function(){
          var v = inp.value.replace(/\D/g, '').slice(0, 6); inp.value = v; if(v.length !== 6) return;
          say('Проверяю…');
          api({ action: 'max_verify', id: key, code: v }).then(function(x){
            if(x.ok){ if(x.session){ try{ localStorage.setItem('eaglesfree_session', x.session); }catch(e){} } say('МАКС привязан ✓', 'ok'); setTimeout(function(){ box.remove(); }, 1500); return; }
            inp.value = '';
            say(x.error === 'bad_code' ? 'Неверный код.' : x.error === 'max_taken' ? 'Этот МАКС уже привязан к другому ID.' : x.error === 'max_not_started' ? 'Сначала нажми «Начать» у бота в МАКС.' : 'Код устарел. Обнови страницу и начни заново.', 'err');
          }).catch(function(){ say('Нет связи. Попробуй ещё раз.', 'err'); });
        };
      }).catch(function(){ go.disabled = false; say('Нет связи. Попробуй ещё раз.', 'err'); });
    };
  }
  function start(){ api({ action: 'me' }).then(function(r){ if(r && r.ok && r.maxLinked === false && !document.getElementById('egML')) build(); }).catch(function(){}); }
  if(/profile/i.test(location.pathname) || document.getElementById('planBox')) { if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function(){ setTimeout(start, 1500); }); else setTimeout(start, 1500); }
})();
