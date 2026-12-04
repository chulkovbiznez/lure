from PIL import Image, ImageDraw
import numpy as np, sys, os
D=sys.argv[1]
N=768
def bgimg():
    y,x=np.mgrid[0:N,0:N]; c=N/2
    d=np.sqrt((x-c)**2+(y-c*0.95)**2)/(N*0.5)
    g=np.clip(1-d,0,1)**1.5
    base=np.array([7,7,8],float); gold=np.array([120,82,14],float)
    return Image.fromarray((base+(gold-base)*g[...,None]).astype('uint8'),'RGB').convert('RGBA')
def mask():
    S=4; m=Image.new('L',(N*S,N*S),0); ImageDraw.Draw(m).rounded_rectangle((0,0,N*S-1,N*S-1),radius=int(N*S*0.16),fill=255)
    return m.resize((N,N),Image.LANCZOS)
# fraction of logo height kept (eagle + title, slogan cut)
cut={'kontakty':0.80,'lure':0.70,'eyrie':0.75,'obuchenie':0.75,'karty':0.70}
out={}
for k,f in cut.items():
    src=[x for x in os.listdir(D) if x.startswith(k+'.')][0]
    lg=Image.open(os.path.join(D,src)).convert('RGBA')
    lg=lg.crop((0,0,lg.width,int(lg.height*f)))
    bb=lg.getchannel('A').point(lambda a:255 if a>20 else 0).getbbox(); lg=lg.crop(bb)
    im=bgimg()
    w=int(N*0.92); h=int(w*lg.height/lg.width)
    if h>N*0.80: h=int(N*0.80); w=int(h*lg.width/lg.height)
    im.alpha_composite(lg.resize((w,h),Image.LANCZOS),((N-w)//2,(N-h)//2))
    im.putalpha(mask()); im.save(os.path.join(D,'icon-'+k+'.png')); out[k]=im
pv=Image.new('RGBA',(6*130+20,180),(70,90,110,255))
ks=['eagles']+list(cut)
for i,k in enumerate(ks):
    im=Image.open(os.path.join(D,'eagles192.png')).convert('RGBA') if k=='eagles' else out[k]
    pv.alpha_composite(im.resize((110,110),Image.LANCZOS),(20+i*130,20))
pv.save(os.path.join(D,'preview.png'))
