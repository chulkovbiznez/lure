# 06.12.2026 Кружок наставника: вместо вшитого фото серый кружок, наливающийся золотым, пока не пришла настоящая аватарка. python3 p_mentor_av.py index.html
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
R=[
("#gl .hero .mentor.ld .av{background:#3a3641!important;color:transparent!important;box-shadow:0 0 0 3px #070708,0 0 0 4px rgba(255,255,255,.10)!important}",
 "#gl .hero .mentor.ld .av{background:#3a3641!important;color:transparent!important;box-shadow:0 0 0 3px #070708,0 0 0 4px rgba(255,255,255,.10)!important}\n"
 "#gl .hero .mentor:not(.avok) .av{background-color:#3a3641!important;background-image:linear-gradient(90deg,#ffd23f,#f0a830)!important;background-repeat:no-repeat!important;background-position:0 0!important;background-size:0% 100%;color:transparent!important;animation:mAvFill 1.5s ease-in-out infinite;box-shadow:0 0 0 3px #070708,0 0 0 4px rgba(255,255,255,.10)!important}\n"
 "@keyframes mAvFill{0%{background-size:0% 100%}85%,100%{background-size:100% 100%}}"),
("if(id === OWNER) setMentor({ id:OWNER, name:'Андрей Чулков', plan:'pro' });",
 "if(id === OWNER){ window.egMFast = 1; setMentor({ id:OWNER, name:'Андрей Чулков', plan:'pro', noPhoto:true }); }"),
("return lookup(id).then(function(r){\n        if(r && r.ok) setMentor(r);",
 "return lookup(id).then(function(r){\n        window.egMFast = 0;\n        if(r && r.ok) setMentor(r);"),
("}).catch(function(){ if(id !== OWNER) $('mName')",
 "}).catch(function(){ window.egMFast = 0; if(id !== OWNER) $('mName')"),
("pic = m.avatar || (own ? SM.photo : '');","pic = m.avatar || (own && !m.noPhoto ? SM.photo : '');"),
("if(C){put(C);ok()}","if(C){put(C);ok();if(C.bg)m.classList.add('avok')}"),
("if(has)ok();else if(!wait)wait=setTimeout(ok,1500)}",
 "if(has){m.classList.add('avok');ok()}else if(!wait)wait=setTimeout(function(){if(!window.egMFast)m.classList.add('avok');ok()},1500)}"),
("chk();setTimeout(chk,60);setTimeout(chk,200);setTimeout(ok,5000);",
 "chk();setTimeout(chk,60);setTimeout(chk,200);setTimeout(ok,5000);setTimeout(function(){m.classList.add('avok')},12000);"),
]
for a,b in R:
    if s.count(a)!=1: print('STOP anchor',a[:50],s.count(a)); sys.exit(1)
    s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s); print('OK av')
