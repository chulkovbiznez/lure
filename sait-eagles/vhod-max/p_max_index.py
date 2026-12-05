# 06.12.2026 Вход через МАКС: правка index.js eagles-server (отправка в МАКС от имени бота «EAGLES Вход» + приём событий бота).
# env функции: MAXLOGIN_TOKEN (из Lockbox login-max), MAXLOGIN_HOOK_SECRET (секрет вебхука, из Lockbox login-max-hook)
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('FAIL count %d != %d for: %s' % (c, n, a[:90]))
    s = s.replace(a, b)

# сервис Max для server.js: синхронная отправка сообщения человеку (до 25 с; ответ МАКС обычно за доли секунды)
rep("    // переменные функции, которые можно читать серверу (ключ ИИ для тренажёра)\n",
    "    // МАКС: сообщение человеку от бота «EAGLES Вход» (коды входа). Тот же текст в одном запросе не шлём дважды (memo).\n"
    "    Max: { send(uid, text) {\n"
    "      const tok = ENV.MAXLOGIN_TOKEN; uid = String(uid || '').replace(/\\D/g, '');\n"
    "      if (!tok || !uid) return { ok: false, error: 'no_token' };\n"
    "      const r = sync('fetch', { url: 'https://platform-api.max.ru/messages?user_id=' + uid, method: 'post',\n"
    "        headers: { Authorization: tok, 'Content-Type': 'application/json' }, payload: JSON.stringify({ text: String(text || '').slice(0, 3900) }) });\n"
    "      const ok = !r.error && r.code >= 200 && r.code < 300;\n"
    "      if (!ok) console.error('max send ' + (r.error || r.code));\n"
    "      return { ok, code: r.code || 0 };\n"
    "    } },\n"
    "    // переменные функции, которые можно читать серверу (ключ ИИ для тренажёра)\n")

# приём событий бота
rep("  const { p, body, hd, method } = parseParams(event);\n",
    "  const parsed = parseParams(event);\n  const p = parsed.p, body = parsed.body, hd = parsed.hd; let method = parsed.method;\n"
    "  delete p.trusted;   // «доверенность» выдаём только мы сами, ниже, и только при верном секрете МАКС\n"
    "  if (p.action === 'max_hook') {\n"
    "    const hd0 = {}; for (const k in (event.headers || {})) hd0[k.toLowerCase()] = event.headers[k];\n"
    "    const want = Buffer.from(String(ENV.MAXLOGIN_HOOK_SECRET || '')), got = Buffer.from(String(hd0['x-max-bot-api-secret'] || ''));\n"
    "    if (want.length < 20 || want.length !== got.length || !crypto.timingSafeEqual(want, got)) return out(200, { ok: false });\n"
    "    let u = {}; try { u = JSON.parse(body || '{}'); } catch (e) { return out(200, { ok: true }); }\n"
    "    const usr = u.user || (u.message && u.message.sender) || {};\n"
    "    p.ut = String(u.update_type || ''); p.uid = String(usr.user_id || ''); p.name = String(usr.first_name || usr.name || '');\n"
    "    p.payload = String(u.payload || ''); p.text = String((u.message && u.message.body && u.message.body.text) || '');\n"
    "    if (usr.is_bot) return out(200, { ok: true });\n"
    "    if (p.ut === 'message_created' && /^\\/start\\s+[a-f0-9]{10,40}$/i.test(p.text)) p.payload = p.text.split(/\\s+/)[1];\n"
    "    p.trusted = '1'; method = 'GET';\n"
    "  }\n")
open(p, 'w', encoding='utf-8').write(s)
print('OK index.js patched')
