process.env.MAXLOGIN_TOKEN='tok-test'; process.env.MAXLOGIN_HOOK_SECRET='s'.repeat(24);
const m = require('./index.js');
async function call(q){ const r = await m.handler({ httpMethod:'GET', queryStringParameters:q, headers:{} }); try{return JSON.parse(r.body)}catch(e){return r.body} }
const hook = u => m.handler({ httpMethod:'POST', queryStringParameters:{action:'max_hook'}, headers:{'X-Max-Bot-Api-Secret':'s'.repeat(24),'content-type':'application/json'}, body:JSON.stringify(u) });
const ok=(c,t)=>{console.log((c?'PASS ':'FAIL ')+t); if(!c) process.exitCode=1};
(async()=>{
  let r = await call({action:'login_request',login:'11111'});
  ok(r.ok && !r.via, 'owner (no MAX) login by email path: '+JSON.stringify(r));
  const mail = global.__sent.filter(a=>a.mail).pop(); const code = (mail.mail.body.match(/\b(\d{6})\b/)||[])[1];
  r = await call({action:'login_verify',id:'11111',code}); ok(r.ok&&r.session,'owner email login ok'); const sess=r.session;
  r = await call({action:'me',sess}); ok(r.maxLinked===false,'me.maxLinked false');
  r = await call({action:'max_link_start',sess}); ok(r.ok&&r.link,'link_start'); const key=r.id;
  await hook({update_type:'bot_started',payload:key,user:{user_id:555111,first_name:'Андрей'}});
  const c2 = JSON.parse(global.__sent.filter(a=>a.url).pop().payload).text.match(/\b(\d{6})\b/)[1];
  r = await call({action:'max_verify',id:key,code:c2}); ok(r.ok&&r.linked&&r.id==='11111','verify links MAX to owner: '+JSON.stringify(r).slice(0,90));
  r = await call({action:'me',sess}); ok(r.maxLinked===true,'me.maxLinked true');
  global.__sent.length=0;
  r = await call({action:'login_request',login:'11111'}); ok(r.ok&&r.via==='max','now login via MAX'); 
  ok(global.__sent.some(a=>a.url&&a.url.endsWith('user_id=555111')),'code sent to 555111');
  // другой человек пытается привязать тот же МАКС
  r = await call({action:'max_start',first:'Вор',last:'Вор',consent:'1',ref:'11111'});
  await hook({update_type:'bot_started',payload:r.id,user:{user_id:555111,first_name:'Андрей'}});
  ok(/уже привязан к ID 11111/.test(JSON.parse(global.__sent.filter(a=>a.url).pop().payload).text),'same MAX cannot register second account');
})();
