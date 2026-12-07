import re,sys
src,dst=sys.argv[1],sys.argv[2]
t=open(src,encoding='utf-8').read()
demo=open('/home/user/w/index.html',encoding='utf-8').read()
def block(tag,idv):
    s=demo.find('<%s id="%s">'%(tag,idv));e=demo.find('</%s>'%tag,s)+len(tag)+3
    assert s>0,idv;return demo[s:e]
def rep(a,b,cnt=1):
    global t
    assert t.count(a)==cnt,(a[:60],t.count(a))
    t=t.replace(a,b)
rep("return d.length >= 10 ? d : ''; }","return d.length >= 5 ? d : ''; }")
# sort
rep("else docs.sort((a,b)=> (low(a.data) - low(b.data)) || ((b.data.updatedAt||0) - (a.data.updatedAt||0)));",
"""else {
    const urg = d => (!d.locked && d.status !== 'refused' && (dueOf(d) === 'today' || dueOf(d) === 'overdue')) ? 0 : 1;
    docs.sort((a,b)=> (urg(a.data) - urg(b.data)) || (urg(a.data)===0 ? (touchISO(a.data.nextTouch) < touchISO(b.data.nextTouch) ? -1 : 1) : 0) || (low(a.data) - low(b.data)) || ((b.data.updatedAt||0) - (a.data.updatedAt||0)));
  }""")
rep("(roRow ? ' ro' : '');\n    const isOpen","(roRow ? ' ro' : '') + ((data.status !== 'refused' && (dueOf(data)==='today'||dueOf(data)==='overdue')) ? ' urgent' : '');\n    const isOpen")
rep("window.egContactIcons = function(c){\n    return links(c || {}).map(function(l){","window.egLinksFor = links; window.egIC = IC;\n  window.egContactIcons = function(c, only){\n    return links(c || {}).filter(function(l){ return !only || only.indexOf(l[0]) > -1; }).map(function(l){")
rep("${data.status==='became_partner' && window.egContactIcons ? '<div class=\"ci-ics\">'+egContactIcons(data)+'</div>' : ''}",
"${window.egContactIcons ? '<div class=\"ci-ics\" data-n=\"'+egLinksFor(data).length+'\">'+egContactIcons(data)+'</div>' : ''}")
rep('<div class="list-vmeta" data-vcid="${id}"></div>','<div class="list-vmeta" data-vcid="${id}"></div>\n          ${window.egRowExtra ? egRowExtra(data) : \'\'}')
rep("const isOpen = expandedId === id;","const isOpen = expandedId === id;\n    if(isOpen) item.classList.add('open-card');")
a="renderForm(item.querySelector('.form-holder'), data, false, id);"
rep(a,a+"\n      if(window.egFieldActions) egFieldActions(item.querySelector('.form-holder'), data);")
a="renderForm(formZone, emptyCandidate(), true, null);"
rep(a,a+"\n    if(window.egFieldActions) egFieldActions(formZone);")
rep("      nextTouch: get('f_next'), notes: get('f_notes'),\n      updatedAt: Date.now()\n    };","      nextTouch: get('f_next'), notes: get('f_notes'),\n      acts: (window.egCollectActs ? egCollectActs(zone) : ((candidate && candidate.acts) || {})),\n      photo: (zone._photo !== undefined ? zone._photo : ((candidate && candidate.photo) || '')),\n      updatedAt: Date.now()\n    };")
css=''.join(block('style',i)+'\n' for i in ['urgent-breath','compact','fa-css','photo-css','modal-css','rowx-css'])
js=block('script','field-actions')+'\n'+block('script','photo-js')+'\n'+block('script','modal-js')+'\n'+block('script','rowx-js')+'\n'
# text changes for photo
js=js.replace('<div class="ph-note">Можно скриншот аватарки из МАКС</div>','')
js=js.replace("cur?'Заменить фото':'Загрузить фото'","cur?'Заменить фото':'Добавить фото кандидата'")
js=js.replace('>Загрузить фото<input','>Добавить фото кандидата<input')
# photo painter (independent of skin)
js=js.replace("</script>","""
 function paintPhotos(){try{var st=loadStore();document.querySelectorAll('#listZone .list-row[data-id]').forEach(function(row){
  var b=row.querySelector('.bar');if(!b)return;var c=st.candidates[row.getAttribute('data-id')]||{};
  if(c.photo){if(b.getAttribute('data-ph')!==String(c.photo.length)){b.style.setProperty('--ph','url("'+c.photo+'")');b.setAttribute('data-ph',String(c.photo.length));}b.classList.add('has-photo');}
  else if(b.classList.contains('has-photo')){b.classList.remove('has-photo');b.removeAttribute('data-ph');b.style.removeProperty('--ph');}});}catch(e){}}
 function initPaint(){var z=document.getElementById('listZone');if(!z){setTimeout(initPaint,300);return;}
  new MutationObserver(paintPhotos).observe(z,{childList:true,subtree:true});paintPhotos();}
 initPaint();
</script>""",1) if False else js
js=js.replace("<script id=\"photo-js\">\n(function(){","<script id=\"photo-js\">\n(function(){\n function paintPhotos(){try{var st=loadStore();document.querySelectorAll('#listZone .list-row[data-id]').forEach(function(row){var b=row.querySelector('.bar');if(!b)return;var c=st.candidates[row.getAttribute('data-id')]||{};if(c.photo){if(b.getAttribute('data-ph')!==String(c.photo.length)){b.style.setProperty('--ph','url(\"'+c.photo+'\")');b.setAttribute('data-ph',String(c.photo.length));}b.classList.add('has-photo');}else if(b.classList.contains('has-photo')){b.classList.remove('has-photo');b.removeAttribute('data-ph');b.style.removeProperty('--ph');}});}catch(e){}}\n function initPaint(){var z=document.getElementById('listZone');if(!z){setTimeout(initPaint,300);return;}new MutationObserver(paintPhotos).observe(z,{childList:true,subtree:true});paintPhotos();}\n initPaint();")
assert 'paintPhotos' in js
css+='<style id="dotfix">html.ktn .list-row .bar::after{right:-5px !important;bottom:-3px !important;width:10px !important;height:10px !important}</style>\n'
rep("</head>",css+"</head>")
rep("<script src=\"/eye.js?v=2\" defer></script></body>",js+"<script src=\"/eye.js?v=2\" defer></script></body>")
open(dst,'w',encoding='utf-8').write(t)
print('ok',len(t))
