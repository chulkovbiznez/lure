# 06.12.2026 Документы LURE: вход через МАКС или российскую почту. python3 p_lure_docs.py <каталог с politika.html soglasie.html oferta.html>
import sys,os,re,json
E={
'politika.html':[
("ID, имя, почта, статус подписки PRO. Мы получаем их от EAGLES при входе.","ID, имя, способ входа (МАКС-ID или российская почта, как ты выбрал в EAGLES), статус подписки PRO. Мы получаем их от EAGLES при входе."),
("Твои ID, имя и почта им не передаются.","Твои ID, имя, почта и МАКС-ID им не передаются."),
("Вход только по коду из письма.","Вход только по коду из МАКС или из письма."),
("Пиши на chulkovbiznez@yandex.ru с почты аккаунта, ответим","Пиши на chulkovbiznez@yandex.ru с почты аккаунта (если ты входишь через МАКС, укажи свой ID в EAGLES), ответим")],
'soglasie.html':[
("ID в EAGLES, имя, адрес электронной почты, статус","ID в EAGLES, имя, адрес российской электронной почты или МАКС-ID (в зависимости от способа входа), статус"),
("Мои ID, имя и почта при этом не передаются.","Мои ID, имя, почта и МАКС-ID при этом не передаются."),
("письмом на chulkovbiznez@yandex.ru с почты аккаунта.","письмом на chulkovbiznez@yandex.ru с почты аккаунта (если я вхожу через МАКС, с указанием моего ID в EAGLES).")],
'oferta.html':[
("по ID или почте и коду из письма","по ID и коду, который приходит в МАКС или на российскую почту (как выбрано в EAGLES)"),
("напиши на chulkovbiznez@yandex.ru с почты аккаунта.","напиши на chulkovbiznez@yandex.ru с почты аккаунта (если входишь через МАКС, укажи свой ID в EAGLES).")]}
if __name__=='__main__':
    if sys.argv[1]=='--anchors': print(json.dumps({f:[a for a,b in R]+['редакция от 0'] for f,R in E.items()},ensure_ascii=False)); sys.exit(0)
    D=sys.argv[1]
    for f,R in E.items():
        p=os.path.join(D,f); s=open(p,encoding='utf-8').read()
        for a,b in R:
            if s.count(a)!=1: print('STOP',f,a[:50],s.count(a)); sys.exit(1)
            s=s.replace(a,b)
        s,n=re.subn(r'редакция от 0\d\.12\.2026','редакция от 06.12.2026',s)
        if n!=1: print('STOP date',f,n); sys.exit(1)
        open(p,'w',encoding='utf-8').write(s); print('OK',f,len(R),'+дата')
