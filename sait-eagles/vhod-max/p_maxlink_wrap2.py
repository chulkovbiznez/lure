# 06.12.2026 Почта в карточке «Способ входа»: шрифт 13px, без разрыва посреди слова. python3 p_maxlink_wrap2.py eg-maxlink.js
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
a="#egML .row b{display:block;margin-top:3px;max-width:100%;overflow-wrap:anywhere;word-break:break-all}"
b="#egML .row b{display:block;margin-top:3px;max-width:100%;font-size:13px!important;overflow-wrap:anywhere;word-break:normal}"
if s.count(a)!=1: print('STOP anchor',s.count(a)); sys.exit(1)
open(p,'w',encoding='utf-8').write(s.replace(a,b)); print('OK wrap2')
