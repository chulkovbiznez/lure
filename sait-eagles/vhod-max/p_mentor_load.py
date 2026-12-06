# 06.12.2026 Карточка «Тебя пригласил»: пока наставник проверяется — надпись и бегущая полоска вместо пустоты. python3 p_mentor_load.py index.html
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
a='#gl .hero .mentor>*{opacity:0;transition:opacity .3s ease}#gl .hero .mentor.mok>*{opacity:1}'
b=a+'''
#gl .hero .mentor:not(.mok)::before{content:"Проверяю, кто тебя пригласил…";position:absolute;left:16px;right:16px;top:14px;color:var(--dim);font:600 13px var(--f);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#gl .hero .mentor:not(.mok)::after{content:"";position:absolute;left:16px;right:16px;bottom:14px;height:4px;border-radius:4px;background-image:linear-gradient(90deg,transparent,#ffd23f,transparent),linear-gradient(rgba(255,255,255,.10),rgba(255,255,255,.10));background-size:40% 100%,100% 100%;background-repeat:no-repeat;background-position:-50% 0,0 0;animation:mldBar 1.1s linear infinite}
@keyframes mldBar{to{background-position:150% 0,0 0}}'''
if s.count(a)!=1: print('STOP: anchor',s.count(a)); sys.exit(1)
open(p,'w',encoding='utf-8').write(s.replace(a,b)); print('OK mentor-load')
