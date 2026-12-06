# 06.12.2026 Поле «ID или почта» больше не объявлено как логин: Chrome не предлагает сохранённый пароль (eagles_admin от ai.eaglesteam.ru). python3 p_login_noauto.py index.html
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
a='<input class="fld" id="lId" placeholder="Твой ID или почта" autocomplete="username" autocapitalize="none" spellcheck="false">'
b='<input class="fld" id="lId" name="eg_id_field" type="text" placeholder="Твой ID или почта" autocomplete="off" data-lpignore="true" data-form-type="other" autocapitalize="none" spellcheck="false">'
if s.count(a)!=1: print('STOP anchor',s.count(a)); sys.exit(1)
open(p,'w',encoding='utf-8').write(s.replace(a,b)); print('OK noauto')
