# 06.12.2026 Карточка «Способ входа»: почта переносится и не вылезает за край. python3 p_maxlink_wrap.py eg-maxlink.js
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
a="#egML .row{margin:0 0 8px;color:#f4efe6}"
b="#egML .row{display:block!important;margin:0 0 8px;color:#f4efe6;max-width:100%;overflow-wrap:anywhere;word-break:break-word}#egML .row b{display:block;margin-top:3px;max-width:100%;overflow-wrap:anywhere;word-break:break-all}#egML .row .ok,#egML .row .warn{display:inline}"
if s.count(a)!=1: print('STOP anchor',s.count(a)); sys.exit(1)
open(p,'w',encoding='utf-8').write(s.replace(a,b)); print('OK wrap')
