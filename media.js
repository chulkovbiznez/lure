// LURE: картинки и видео через Polza (/api/v1/media).
// Путь: сервер LURE → шлюз Яндекса polza-api → Polza. Готовый файл функция media-saver кладёт в наше хранилище Яндекса,
// иначе при «белых списках» люди не увидят картинку с серверов Polza.
// Деньги: до запуска резервируем оценку (u.held), списываем только за готовый результат по точной цене Polza × наценка.
'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

module.exports = function media(ctx) {
  const { db, ENV, DATA_DIR, op, save, send, readBody, addSpent, spentToday, r2, dayCap } = ctx;
  const POLZA = (ENV.POLZA_URL || 'https://d5dlktk1t7njgiu965hg.764nr5vy.apigw.yandexcloud.net/api/v1').replace(/\/$/, '');
  const POLZA_KEY = ENV.POLZA_KEY || '';
  const SAVER = ENV.SAVER_URL || '';             // функция media-saver
  const SAVER_KEY = ENV.SAVER_KEY || '';
  // наценка своя у каждой модели (так LURE не дороже Syntx и Higgsfield); можно поменять в lure.env: MARKUP_NB21=1.8
  const MK = { nb21: 1.66, nbpro: 1.5, gpt26: 1.5, veof: 1.5, veo: 1.5, sd25: 1.5, sd2: 1.5, omni: 1.5, kl3: 1.5, kl26: 1.5, mc3: 1.5, mc26: 1.5, el4: 1.5, sfx: 1.5, song: 1.5 };
  const MAX_JOBS = 3;                            // одновременно у одного человека
  const REF_CHARS = 2.7e6;                       // все фото-референсы вместе, символов base64 (лимит шлюзов Яндекса ~3,5 МБ)

  // ---------- каталог: что показываем людям ----------
  // tiers — запасные цены Polza (₽) на 06.11.2026, свежие подтягиваются из каталога Polza раз в час.
  const CAT = {
    img: [
      { k: 'nb21', eta: 25, id: 'google/gemini-nano-banana-2.1', n: 'Nano Banana 2.1', d: 'Google · быстрая, лучшая цена', refs: 10,
        ar: ['auto', '1:1', '9:16', '16:9', '4:5', '3:4', '4:3', '2:3', '3:2', '21:9'], res: ['1K', '2K', '4K'],
        tiers: [{ c: [], r: 6.75 }, { c: ['image_resolution=1K'], r: 3 }, { c: ['image_resolution=2K'], r: 4.5 }, { c: ['image_resolution=4K'], r: 6.75 }] },
      { k: 'nbpro', eta: 45, id: 'google/gemini-3-pro-image-preview', n: 'Nano Banana Pro', d: 'Google · лучшая для фото и текста на картинке', refs: 8,
        ar: ['auto', '1:1', '9:16', '16:9', '4:5', '3:4', '4:3', '2:3', '3:2', '21:9'], res: ['1K', '2K', '4K'],
        tiers: [{ c: [], r: 13.5 }, { c: ['image_resolution=4K'], r: 18 }] },
      { k: 'gpt26', eta: 70, id: 'openai/gpt-image-2.6-flare', n: 'GPT Image 2.6', d: 'OpenAI · точно следует описанию', refs: 16,
        ar: ['auto', '1:1', '9:16', '16:9', '3:4', '4:3', '2:3', '3:2', '21:9'], q: ['medium', 'high'],
        tok: true, est: { medium: 9, high: 30 } }
    ],
    video: [
      { k: 'veof', eta: 100, id: 'google/veo3_fast', n: 'Veo 3.1 Fast', d: 'Google · кино со звуком, быстро', refs: 3,
        ar: ['16:9', '9:16'], dur: [8], fixed: 45 },
      { k: 'veo', eta: 200, id: 'google/veo3', n: 'Veo 3.1', d: 'Google · лучшее кино-качество со звуком и речью', refs: 2,
        ar: ['16:9', '9:16'], dur: [4, 6, 8], res: ['720p', '1080p', '4k'],
        tiers: [{ c: ['resolution=720p'], r: 187.5 }, { c: ['resolution=1080p'], r: 197.5 }, { c: ['resolution=4k'], r: 277.5 }] },
      { k: 'sd25', eta: 240, id: 'bytedance/seedance-2-5', n: 'Seedance 2.5', d: 'ByteDance · новейшая, длинные ролики до 30 сек', refs: 2, rrefs: 30, vrefs: 10, vmax: 30, vsum: 30, arefs: 10,
        ar: ['9:16', '16:9', '1:1', '4:3', '3:4', '21:9'], dur: [5, 10, 15, 20, 30], res: ['480p', '720p'], audio: true, perSec: true, durStr: true,
        tiers: [{ c: ['resolution=480p', 'has_video=false'], r: 18.9 }, { c: ['resolution=480p', 'has_video=true'], r: 137.07 }, { c: ['resolution=720p', 'has_video=false'], r: 42.525 }, { c: ['resolution=720p', 'has_video=true'], r: 306.38 }] },
      { k: 'sd2', eta: 180, id: 'bytedance/seedance-2', n: 'Seedance 2', d: 'ByteDance · живые движения людей', refs: 2, rrefs: 9, vrefs: 1, vmax: 15, arefs: 3,
        ar: ['9:16', '16:9', '1:1', '4:3', '3:4', '21:9'], dur: [5, 10, 15], res: ['480p', '720p', '1080p'], audio: true, perSec: true, durStr: true,
        tiers: [{ c: ['resolution=480p', 'has_video=false'], r: 12.825 }, { c: ['resolution=480p', 'has_video=true'], r: 15.39 }, { c: ['resolution=720p', 'has_video=false'], r: 27.675 }, { c: ['resolution=720p', 'has_video=true'], r: 33.75 }, { c: ['resolution=1080p', 'has_video=false'], r: 68.85 }, { c: ['resolution=1080p', 'has_video=true'], r: 83.7 }] },
      { k: 'kl3', eta: 200, id: 'kling/v3', n: 'Kling 3.0', d: 'Kuaishou · лучшая для движения и кино, до 15 сек', refs: 2,
        ar: ['16:9', '9:16', '1:1'], dur: [5, 10, 15], res: ['std', 'pro', '4K'], resKey: 'mode', audio: true, audioKey: 'sound', audioDef: false, perSec: true,
        tiers: [{ c: [], r: 45 }, { c: ['mode=std', 'sound=false'], r: 10 }, { c: ['mode=std', 'sound=true'], r: 14 }, { c: ['mode=pro', 'sound=false'], r: 12 }, { c: ['mode=pro', 'sound=true'], r: 18 }, { c: ['mode=4K'], r: 45 }] },
      { k: 'kl26', eta: 150, id: 'kling/v2.6', n: 'Kling 2.6', d: 'Kuaishou · качественно и дешевле', refs: 1,
        ar: ['16:9', '9:16', '1:1'], dur: [5, 10], audio: true, audioKey: 'sound', audioDef: false,
        tiers: [{ c: [], r: 42 }, { c: ['duration=5', 'sound=false'], r: 42 }, { c: ['duration=10', 'sound=false'], r: 82.5 }, { c: ['duration=5', 'sound=true'], r: 82.5 }, { c: ['duration=10', 'sound=true'], r: 165 }] },
      { k: 'mc3', eta: 300, id: 'kling/v3-motion-control', n: 'Kling 3.0 Motion Control', d: 'Персонаж с фото повторяет движения из твоего видео', mc: true, refs: 1,
        ar: ['auto'], res: ['720p', '1080p'], resKey: 'mode', perSec: true,
        tiers: [{ c: [], r: 19 }, { c: ['mode=720p'], r: 14 }, { c: ['mode=1080p'], r: 19 }] },
      { k: 'mc26', eta: 240, id: 'kling/v2.6-motion-control', n: 'Kling 2.6 Motion Control', d: 'Движения из видео, дешевле', mc: true, refs: 1,
        ar: ['auto'], res: ['720p', '1080p'], resKey: 'mode', perSec: true,
        tiers: [{ c: [], r: 13.5 }, { c: ['mode=720p'], r: 8.25 }, { c: ['mode=1080p'], r: 13.5 }] },
      { k: 'omni', eta: 120, id: 'google/gemini-omni-1.1-flash', n: 'Gemini Omni Flash', d: 'Google · быстро и недорого', refs: 7, vrefs: 1, vmax: 10, refsV: 5,
        ar: ['16:9', '9:16'], dur: [4, 6, 8, 10], res: ['720p', '1080p', '4k'], durStr: true,
        tiers: [{ c: ['duration=4', 'has_video=false'], r: 48 }, { c: ['duration=6', 'has_video=false'], r: 63 }, { c: ['duration=8', 'has_video=false'], r: 79 }, { c: ['duration=10', 'has_video=false'], r: 95 },
          { c: ['resolution=4k', 'duration=4', 'has_video=false'], r: 111 }, { c: ['resolution=4k', 'duration=6', 'has_video=false'], r: 126 }, { c: ['resolution=4k', 'duration=8', 'has_video=false'], r: 142 }, { c: ['resolution=4k', 'duration=10', 'has_video=false'], r: 158 }, { c: ['has_video=true'], r: 126 }, { c: ['has_video=true', 'resolution=4k'], r: 189 }] }
    ],
    // Звук (16.11): озвучка ElevenLabs v4 (готовые голоса, сразу через /audio/speech) и эффекты Suno Sounds (/media).
    sound: [
      { k: 'el4', eta: 25, id: 'elevenlabs/eleven-v4', n: 'ElevenLabs v4', d: 'Озвучка текста живыми голосами, 21 голос', tts: true, max: 2000,
        perChar: 9507.456 / 1e6,
        voices: ['george', 'sarah', 'adam', 'alice', 'bella', 'bill', 'brian', 'callum', 'charlie', 'chris', 'daniel', 'eric', 'harry', 'jessica', 'laura', 'liam', 'lily', 'matilda', 'river', 'roger', 'will'] },
      { k: 'song', eta: 150, id: 'suno/generate', n: 'Suno Песни', d: 'Песни с голосом и мелодии по описанию или твоему тексту', max: 5000, song: true, fixed: 15 },
      { k: 'sfx', eta: 60, id: 'suno/sounds', n: 'Suno Sounds', d: 'Звуковые эффекты, шумы и лупы по описанию', max: 500, loop: true, fixed: 2 }
    ]
  };
  const BY = {};
  for (const kind of ['img', 'video', 'sound']) for (const m of CAT[kind]) { m.kind = kind === 'sound' ? 'snd' : kind; BY[m.k] = m; }

  // свежие цены из каталога Polza
  let pricesAt = 0;
  async function refreshPrices() {
    if (Date.now() - pricesAt < 3600e3) return;
    pricesAt = Date.now();
    for (const t of ['image', 'video']) {
      try {
        const r = await fetch(POLZA + '/models?type=' + t, { signal: AbortSignal.timeout(15000) });
        const j = await r.json();
        for (const x of j.data || []) {
          const m = Object.values(BY).find(z => z.id === x.id); if (!m) continue;
          const pr = (x.top_provider && x.top_provider.pricing) || x.pricing || {};
          if (Array.isArray(pr.tiers) && pr.tiers.length) m.tiers = pr.tiers.map(z => ({ c: z.conditions || [], r: Number(z.cost_rub) })).filter(z => isFinite(z.r));
          else if (pr.per_request && isFinite(Number(pr.per_request))) m.fixed = Number(pr.per_request);
          if (pr.unitParam === 'duration') m.perSec = true;
        }
      } catch (e) { pricesAt = Date.now() - 3300e3; }  // не вышло — попробуем через 5 минут
    }
  }
  refreshPrices();

  function polzaInput(m, o) {
    if (m.mc) {
      const inp = { videos: [{ type: 'url', data: o.vurl }], mode: o.res || m.res[0], character_orientation: o.orient };
      if (o.prompt) inp.prompt = o.prompt;
      return inp;
    }
    if (m.kind === 'snd') {
      const inp = { prompt: o.prompt };
      if (m.loop) inp.soundLoop = !!o.loop;
      if (m.song) {
        if (o.custom || o.instr) { inp.customMode = true; inp.style = o.style || o.prompt.slice(0, 1000); inp.title = o.title || 'LURE'; }
        if (o.instr) inp.instrumental = true;
        else if (o.gender) inp.vocalGender = o.gender;
      }
      return inp;
    }
    const inp = { prompt: o.prompt };
    if (o.ar && m.ar.includes(o.ar) && o.ar !== 'auto') inp.aspect_ratio = o.ar;
    if (m.kind === 'img') {
      if (m.res && m.res.includes(o.res)) inp.image_resolution = o.res;
      if (m.q && m.q.includes(o.q)) inp.quality = o.q;
    } else {
      if (m.dur.length > 1 || !m.fixed) inp.duration = m.durStr ? String(o.dur) : Number(o.dur);
      if (m.res && m.res.includes(o.res)) inp[m.resKey || 'resolution'] = o.res;
      if (m.audio) inp[m.audioKey || 'generate_audio'] = o.audio !== false;
      if (o.vrefs && o.vrefs.length) inp.videos = o.vrefs.map(u => ({ type: 'url', data: u }));
      if (o.arefs && o.arefs.length) inp.audios = o.arefs.map(u => ({ type: 'url', data: u }));
      if (o.rrefs && o.rrefs.length) inp.reference_images = o.rrefs.map(u => ({ type: 'url', data: u }));
    }
    return inp;
  }
  // себестоимость Polza по условиям тарифа
  function baseCost(m, o) {
    if (m.tts) return Math.max(1, (o.prompt || '').length) * (Number(ENV.TTS_RUB_PER_CHAR) || m.perChar);
    if (m.tok) return m.est[o.q] || m.est.high;
    if (m.fixed && !m.tiers) return m.fixed;
    const r0 = o.res || (m.res && m.res[0]), snd = String(o.audio !== false && !!m.audio);
    const vals = { image_resolution: r0, resolution: r0, mode: r0, duration: String(o.dur), has_video: String(!!(o.vrefs && o.vrefs.length)), sound: snd, generate_audio: snd, audio: snd };
    if (m.k === 'omni' && !o.res) vals.resolution = '720p';
    let best = null, bestN = -1;
    for (const t of m.tiers || []) {
      const ok = t.c.every(c => { const i = c.indexOf('='); return String(vals[c.slice(0, i)]) === c.slice(i + 1); });
      if (ok && t.c.length > bestN) { best = t; bestN = t.c.length; }
    }
    // Omni: в 1080p цена как 720p (так в тарифе: без условия на разрешение)
    let r = best ? best.r : (m.tiers && m.tiers.length ? Math.max(...m.tiers.map(t => t.r)) : (m.fixed || 0));
    if (m.perSec) r *= Number(o.dur) || 5;
    return r;
  }
  const markup = m => Number(ENV['MARKUP_' + m.k.toUpperCase()] || MK[m.k] || 1.3);
  function price(m, o) { return Math.max(1, Math.ceil(baseCost(m, o) * markup(m))); }

  // свои файлы человека в нашем хранилище (загружены по подписанной ссылке); uid проверяем в create
  const UP_V = /^https:\/\/storage\.yandexcloud\.net\/[a-z0-9.-]+\/up\/[\w-]{1,40}\/[a-f0-9]{16}\.(mp4|mov|webm)$/;
  const UP_I = /^https:\/\/storage\.yandexcloud\.net\/[a-z0-9.-]+\/up\/[\w-]{1,40}\/[a-f0-9]{16}\.(jpg|png|webp)$/;
  const UP_A = /^https:\/\/storage\.yandexcloud\.net\/[a-z0-9.-]+\/up\/[\w-]{1,40}\/[a-f0-9]{16}\.(mp3|wav|m4a|flac)$/;
  function clean(m, b) {
    const o = { prompt: String(b.prompt || '').trim().slice(0, m.max || 4000) };
    if (m.kind === 'snd') {
      if (m.voices) o.voice = m.voices.includes(b.voice) ? b.voice : m.voices[0];
      if (m.loop) o.loop = b.loop === true;
      if (m.song) {
        o.custom = b.custom === true; o.instr = b.instr === true;
        o.gender = ['m', 'f'].includes(b.gender) ? b.gender : '';
        o.style = String(b.style || '').trim().slice(0, 1000); o.title = String(b.title || '').trim().slice(0, 80);
        if (!o.custom) o.prompt = (o.style && !o.instr ? o.prompt.slice(0, 2900) + '\nСтиль музыки: ' + o.style.slice(0, 90) : o.prompt).slice(0, 3000);
      }
      return o;
    }
    o.ar = m.ar.includes(b.ar) ? b.ar : m.ar[0];
    if (m.res) o.res = m.res.includes(b.res) ? b.res : m.res[0];
    if (m.q) o.q = m.q.includes(b.q) ? b.q : m.q[0];
    if (m.dur) o.dur = m.dur.includes(Number(b.dur)) ? Number(b.dur) : m.dur[0];
    if (m.audio) o.audio = b.audio === undefined ? m.audioDef !== false : b.audio !== false;
    const ups = (a, n, re) => (Array.isArray(a) ? a : []).map(String).filter(x => re.test(x)).slice(0, n || 0);
    if (m.vrefs) o.vrefs = ups(b.vrefs, m.vrefs, UP_V);
    if (m.arefs) o.arefs = ups(b.arefs, m.arefs, UP_A);
    if (m.rrefs) o.rrefs = ups(b.rrefs, m.rrefs, UP_I);
    if (m.mc) {
      o.orient = b.orient === 'image' ? 'image' : 'video';
      o.dur = Math.min(o.orient === 'image' ? 10 : 30, Math.max(1, Math.ceil(Number(b.vdur) || 0)));
      o.vurl = String(b.vurl || '');
    }
    return o;
  }

  // ---------- хранение: задания и галерея ----------
  db.jobs = db.jobs || {};
  const GAL_DIR = path.join(DATA_DIR, 'media');
  fs.mkdirSync(GAL_DIR, { recursive: true });
  const gfile = id => path.join(GAL_DIR, String(id).replace(/[^\w-]/g, '_') + '.json');
  function gal(id) { try { return JSON.parse(fs.readFileSync(gfile(id), 'utf8')); } catch (e) { return []; } }
  function galSave(id, list) { const f = gfile(id); fs.writeFileSync(f + '.tmp', JSON.stringify(list.slice(0, 500))); fs.renameSync(f + '.tmp', f); }
  const heldOf = u => r2(u.held || 0);
  const safeId = id => String(id).replace(/[^\w-]/g, '_');
  const MEDIA_BUCKET = ENV.MEDIA_BUCKET || 'lure-media';
  const pubJob = j => ({ id: j.id, kind: j.kind, model: j.n, k: j.k, prompt: j.o.prompt, ar: j.o.ar, dur: j.o.dur, res: j.o.res, voice: j.o.voice, title: j.o.title, status: j.status, price: j.price, cost: j.cost, url: j.url, at: j.at, err: j.err });

  async function polza(method, p, body) {
    const r = await fetch(POLZA + p, { method, headers: { Authorization: 'Bearer ' + POLZA_KEY, 'Content-Type': 'application/json' },
      body: body ? JSON.stringify(body) : undefined, signal: AbortSignal.timeout(120000) });
    const t = await r.text(); let j; try { j = JSON.parse(t); } catch (e) { j = { error: { message: 'HTTP ' + r.status } }; }
    if (!r.ok && !j.error) j.error = { message: 'HTTP ' + r.status };
    return j;
  }
  async function keep(src, key) {   // копия готового файла в наше хранилище
    if (!SAVER) return src;
    const r = await fetch(SAVER, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Saver-Key': SAVER_KEY },
      body: JSON.stringify({ url: src, key }), signal: AbortSignal.timeout(180000) });
    const j = await r.json().catch(() => ({}));
    if (!j.url) throw new Error('saver: ' + (j.error || r.status));
    return j.url;
  }

  function finish(j, status, extra) {
    const u = db.users[j.uid]; if (!u) { delete db.jobs[j.id]; return; }
    u.held = r2(Math.max(0, heldOf(u) - j.hold));
    j.status = status; Object.assign(j, extra || {});
    if (status === 'done') {
      addSpent(u, j.cost);
      op(u, 'spend', -j.cost, j.n + ' · ' + (j.kind === 'img' ? 'картинка' : j.kind === 'snd' ? (BY[j.k] && BY[j.k].tts ? 'озвучка ' + j.o.prompt.length + ' симв.' : BY[j.k] && BY[j.k].song ? 'песня' : 'звук') : 'видео ' + j.o.dur + ' сек'));
    }
    const list = gal(u.id); const i = list.findIndex(x => x.id === j.id);
    if (status === 'failed') { if (i >= 0) list.splice(i, 1); } else if (i >= 0) list[i] = pubJob(j); else list.unshift(pubJob(j));
    galSave(u.id, list);
    delete db.jobs[j.id];
    if (status === 'failed') {
      db.failed = db.failed || {}; db.failed[j.id] = { uid: j.uid, err: j.err, at: Date.now() };
      const ks = Object.keys(db.failed); if (ks.length > 300) ks.slice(0, ks.length - 300).forEach(k => delete db.failed[k]);
    }
    save();
  }

  const checking = new Set();
  async function check(j) {
    if (checking.has(j.id) || j.status !== 'run') return;
    if (j.tts) { if (Date.now() - j.at > 10 * 60e3) finish(j, 'failed', { err: 'нейросеть не ответила, попробуй ещё раз' }); return; }
    checking.add(j.id);
    try {
      const r = await polza('GET', '/media/' + encodeURIComponent(j.pid));
      if (r.status === 'completed') {
        const src = r.data && (r.data.url || (Array.isArray(r.data) && r.data[0] && (r.data[0].url || r.data[0])));
        if (!src) return finish(j, 'failed', { err: 'Нет файла в ответе' });
        const ext = (String(src).match(/\.(png|jpe?g|webp|gif|mp4|mov|mp3|wav|m4a)(\?|$)/i) || [, j.kind === 'img' ? 'png' : j.kind === 'snd' ? 'mp3' : 'mp4'])[1].toLowerCase();
        const url = await keep(src, j.uid.replace(/[^\w-]/g, '_') + '/' + j.id + '.' + ext);
        const polzaCost = Number(r.usage && (r.usage.cost_rub ?? r.usage.cost));
        const m = BY[j.k];
        const cost = isFinite(polzaCost) && polzaCost > 0 ? r2(Math.ceil(polzaCost * markup(m) * 100) / 100) : j.price;
        return finish(j, 'done', { url, cost, polzaCost: isFinite(polzaCost) ? polzaCost : null, doneAt: Date.now() });
      }
      if (r.status === 'failed' || r.status === 'cancelled') return finish(j, 'failed', { err: (r.error && r.error.message) || 'Не получилось' });
      if (Date.now() - j.at > (j.kind === 'video' ? 120 : 45) * 60e3) return finish(j, 'failed', { err: 'нейросеть не успела, попробуй ещё раз' });
    } catch (e) {
      j.tries = (j.tries || 0) + 1;
      if (j.tries <= 3 || j.tries % 10 === 0) console.error('media check', j.id, j.k, 'try', j.tries, e.message);
      if (j.tries > 60) finish(j, 'failed', { err: 'Нет связи с Polza' });
    } finally { checking.delete(j.id); }
  }
  setInterval(() => { for (const j of Object.values(db.jobs)) check(j); }, 8000);

  // озвучка: Polza отвечает сразу (аудио base64), кладём mp3 в наше хранилище по подписанной ссылке (папка tts/)
  async function runTts(j, m) {
    try {
      const r = await polza('POST', '/audio/speech', { model: m.id, input: j.o.prompt, voice: j.o.voice, response_format: 'mp3', user: 'lure-' + j.uid });
      if (!r.audio || r.error) {
        console.error('tts', JSON.stringify(r).slice(0, 300));
        return finish(j, 'failed', { err: (r.error && r.error.message || 'нейросеть не приняла текст').slice(0, 160) });
      }
      const buf = Buffer.from(String(r.audio).replace(/^data:[^,]*,/, ''), 'base64');
      const key = 'tts/' + safeId(j.uid) + '/' + crypto.randomBytes(8).toString('hex') + '.mp3';
      const pr = await fetch(SAVER, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Saver-Key': SAVER_KEY },
        body: JSON.stringify({ presign: true, key }), signal: AbortSignal.timeout(20000) });
      const pj = await pr.json().catch(() => ({}));
      if (!pj.put) throw new Error('presign ' + (pj.error || pr.status));
      const up = await fetch(pj.put, { method: 'PUT', body: buf, headers: { 'Content-Type': 'audio/mpeg' }, signal: AbortSignal.timeout(60000) });
      if (!up.ok) throw new Error('put ' + up.status);
      const polzaCost = Number(r.usage && (r.usage.cost_rub ?? r.usage.cost));
      const cost = isFinite(polzaCost) && polzaCost > 0 ? Math.max(1, r2(Math.ceil(polzaCost * markup(m) * 100) / 100)) : j.price;
      j.o.dur = Number(r.duration) ? Math.round(Number(r.duration)) : undefined;
      finish(j, 'done', { url: pj.url, cost, polzaCost: isFinite(polzaCost) ? polzaCost : null, doneAt: Date.now() });
    } catch (e) {
      console.error('tts', j.id, e.message);
      finish(j, 'failed', { err: 'не получилось сохранить звук, попробуй ещё раз' });
    }
  }

  // ---------- API ----------
  return async function route(req, res, p, m, u, gate) {
    if (p === '/api/media/catalog') {
      await refreshPrices().catch(() => {});
      const out = {};
      for (const kind of ['img', 'video', 'sound']) out[kind] = CAT[kind].map(x => ({ voices: x.voices || null, max: x.max || 0, loop: !!x.loop, song: !!x.song,
        perChar: x.tts ? (Number(ENV.TTS_RUB_PER_CHAR) || x.perChar) * markup(x) : 0, k: x.k, n: x.n, d: x.d, refs: x.refs, ar: x.ar, res: x.res || null, q: x.q || null, dur: x.dur || null, audio: !!x.audio, eta: x.eta || 60, mc: !!x.mc, ps: x.mc ? perSecTable(x) : null, audioDef: x.audioDef !== false,
        vrefs: x.vrefs || 0, vmax: x.vmax || 0, vsum: x.vsum || 0, arefs: x.arefs || 0, rrefs: x.rrefs || 0, refsV: x.refsV || 0,
        table: priceTable(x), tableV: x.vrefs ? priceTable(x, true) : null }));
      return send(res, 200, { ok: true, cat: out, ready: !!POLZA_KEY });
    }
    if (p === '/api/media/list') {
      const list = gal(u.id);
      const live = Object.values(db.jobs).filter(j => j.uid === u.id).map(pubJob);
      const ids = new Set(live.map(x => x.id));
      return send(res, 200, { ok: true, list: live.concat(list.filter(x => !ids.has(x.id))).slice(0, 300), held: heldOf(u) });
    }
    if (p === '/api/media/delete' && m === 'POST') {
      const b = await readBody(req);
      galSave(u.id, gal(u.id).filter(x => x.id !== String(b.id || '')));
      return send(res, 200, { ok: true });
    }
    if (p === '/api/media/upload' && m === 'POST') {   // ссылка для загрузки своего видео прямо в хранилище
      const g = gate(); if (g) return send(res, 200, { ok: false, error: g });
      if (!SAVER) return send(res, 200, { ok: false, error: 'media_off' });
      const b = await readBody(req);
      const ext = String(b.ext || '').toLowerCase();
      if (!['mp4', 'mov', 'webm', 'mp3', 'wav', 'm4a', 'flac', 'jpg', 'png', 'webp'].includes(ext)) return send(res, 200, { ok: false, error: 'bad_video' });
      if (!(Number(b.size) > 0 && Number(b.size) <= 100e6)) return send(res, 200, { ok: false, error: 'video_big' });
      const key = 'up/' + safeId(u.id) + '/' + crypto.randomBytes(8).toString('hex') + '.' + ext;
      try {
        const r = await fetch(SAVER, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Saver-Key': SAVER_KEY },
          body: JSON.stringify({ presign: true, key }), signal: AbortSignal.timeout(20000) });
        const j = await r.json();
        if (!j.put) throw new Error(j.error || r.status);
        return send(res, 200, { ok: true, put: j.put, url: j.url });
      } catch (e) { console.error('presign', e.message); return send(res, 200, { ok: false, error: 'server_error' }); }
    }
    if (p === '/api/media/create' && m === 'POST') {
      const g = gate(); if (g) return send(res, 200, { ok: false, error: g });
      if (!POLZA_KEY) return send(res, 200, { ok: false, error: 'media_off' });
      const b = await readBody(req, 4e6);
      const mod = BY[String(b.k || '')];
      if (!mod) return send(res, 200, { ok: false, error: 'bad_model' });
      const o = clean(mod, b);
      if (mod.tts && !SAVER) return send(res, 200, { ok: false, error: 'media_off' });
      if (mod.song && o.custom && o.style.length < 2) return send(res, 200, { ok: false, error: 'no_style' });
      if (o.prompt.length < 2 && !mod.mc) return send(res, 200, { ok: false, error: 'no_prompt' });
      if (mod.mc) {
        const pre = 'https://storage.yandexcloud.net/' + MEDIA_BUCKET + '/up/' + safeId(u.id) + '/';
        if (!o.vurl.startsWith(pre) || !/^[a-f0-9]{16}\.(mp4|mov|webm)$/.test(o.vurl.slice(pre.length))) return send(res, 200, { ok: false, error: 'need_video' });
        if (!(Array.isArray(b.refs) && b.refs.length)) return send(res, 200, { ok: false, error: 'need_photo' });
      }
      const mine = 'https://storage.yandexcloud.net/' + MEDIA_BUCKET + '/up/' + safeId(u.id) + '/';
      if ((o.vrefs || []).concat(o.arefs || [], o.rrefs || []).some(x => !x.startsWith(mine))) return send(res, 200, { ok: false, error: 'need_video' });
      const refs = (Array.isArray(b.refs) ? b.refs : []).slice(0, o.vrefs && o.vrefs.length && mod.refsV ? mod.refsV : mod.refs).filter(x => typeof x === 'string' && /^data:image\/(jpeg|png|webp);base64,/.test(x));
      if (refs.reduce((s, x) => s + x.length, 0) > REF_CHARS) return send(res, 200, { ok: false, error: 'refs_big' });
      if (Object.values(db.jobs).filter(j => j.uid === u.id).length >= MAX_JOBS) return send(res, 200, { ok: false, error: 'jobs_busy' });
      await refreshPrices().catch(() => {});
      const pr = price(mod, o);
      const hold = mod.tok ? Math.ceil(pr * 2) : pr;   // у GPT Image точная цена зависит от картинки — держим с запасом
      const free = r2((u.balance || 0) - heldOf(u));
      const dayRoom = dayCap(u) - spentToday(u) - heldOf(u);
      if (free < hold) return send(res, 200, { ok: false, error: 'no_money', need: hold });
      if (dayRoom < hold) return send(res, 200, { ok: false, error: 'day_limit' });
      if (mod.tts) {
        const id = crypto.randomBytes(9).toString('hex');
        u.held = r2(heldOf(u) + hold);
        const j = { id, uid: u.id, pid: null, tts: true, k: mod.k, n: mod.n, kind: mod.kind, o, price: pr, hold, at: Date.now(), status: 'run' };
        db.jobs[id] = j; save();
        runTts(j, mod);
        return send(res, 200, { ok: true, job: pubJob(j), held: heldOf(u) });
      }
      const inp = polzaInput(mod, o);
      if (refs.length) inp.images = refs.map(x => ({ type: 'base64', data: x }));
      const id = crypto.randomBytes(9).toString('hex');
      u.held = r2(heldOf(u) + hold); save();
      let r;
      try { r = await polza('POST', '/media', { model: mod.id, input: inp, async: true, user: 'lure-' + u.id }); }
      catch (e) { r = { error: { message: e.message } }; }
      if (!r.id || r.error) {
        u.held = r2(Math.max(0, heldOf(u) - hold)); save();
        console.error('media create', mod.id, JSON.stringify(r).slice(0, 300));
        return send(res, 200, { ok: false, error: 'engine_error', msg: (r.error && r.error.message || '').slice(0, 200) });
      }
      const j = { id, uid: u.id, pid: r.id, k: mod.k, n: mod.n, kind: mod.kind, o, price: pr, hold, at: Date.now(), status: 'run' };
      db.jobs[id] = j; save();
      return send(res, 200, { ok: true, job: pubJob(j), held: heldOf(u) });
    }
    if (p === '/api/media/status') {
      const ids = String(new URL(req.url, 'http://x').searchParams.get('ids') || '').split('.').slice(0, 10);
      const out = [];
      for (const id of ids) {
        const j = db.jobs[id];
        if (j && j.uid === u.id) check(j);   // не ждём: копирование видео идёт в фоне
        const live = db.jobs[id];
        if (live && live.uid === u.id) out.push(pubJob(live));
        else { const g = gal(u.id).find(x => x.id === id); if (g) out.push(g); else if (db.failed && db.failed[id] && db.failed[id].uid === u.id) out.push({ id, status: 'failed', err: db.failed[id].err }); }
      }
      return send(res, 200, { ok: true, jobs: out, balance: u.balance, held: heldOf(u) });
    }
    return null;
  };

  function perSecTable(m) { const t = {}; for (const res of m.res) t[res] = baseCost(m, { res, dur: 1 }) * markup(m); return t; }
  // таблица цен для витрины: человек видит цену до нажатия
  function priceTable(m, hv) {
    const t = {}, vr = hv ? ['x'] : [];
    const rs = m.res || [null], qs = m.q || [null], ds = m.dur || [null], as = m.audio ? [true, false] : [null];
    for (const res of rs) for (const q of qs) for (const dur of ds) for (const audio of as) {
      const o = { res, q, dur, audio: audio !== false, vrefs: vr };
      t[[res || '', q || '', dur || '', audio === null ? '' : audio ? 1 : 0].join('|')] = price(m, o);
    }
    return t;
  }
};
