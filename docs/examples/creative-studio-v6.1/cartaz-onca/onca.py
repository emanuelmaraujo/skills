"""Pelagem por reação-difusão em dois tempos (manchas, depois rosetas), como no modelo de Turing para a onça.
python onca.py SEMENTE saida.png [fundo tinta miolo]   Cada semente é um animal: nenhum cartaz repete o outro."""
import sys
import numpy as np
from PIL import Image, ImageFilter
seed=int(sys.argv[1]);out=sys.argv[2];cores=sys.argv[3:6] or['#f4b81c','#17110c','#d98a14']
W,H=450,600;r=np.random.default_rng(seed)
def gb(a,s):
    fy=np.fft.fftfreq(a.shape[0])[:,None];fx=np.fft.rfftfreq(a.shape[1])[None]
    return np.fft.irfft2(np.fft.rfft2(a)*np.exp(-2*(np.pi*s)**2*(fx*fx+fy*fy)),a.shape).astype(np.float32)
def blur(shape,s):
    im=Image.fromarray((r.random(shape)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(s));a=np.asarray(im).astype(np.float32);return (a-a.min())/(a.max()-a.min())
def gs(U,V,F,k,Du,Dv,n,mask=None):
    for _ in range(n):
        lu=lap(U);lv=lap(V);uvv=U*V*V
        U+=Du*lu-uvv+F*(1-U);V+=Dv*lv+uvv-(F+k)*V
        if mask is not None:V*=mask
    return U,V
def lap(a):
    p=np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1);return .25*p-a
# 1o tempo: as ilhas. o corpo escoa numa direção (difusão anisotrópica pela malha esticada)
w1,h1=150,200
U=np.ones((h1,w1),np.float32);V=np.zeros_like(U)
for _ in range(190):
    y,x=r.integers(0,h1),r.integers(0,w1);V[y-2:y+2,x-2:x+2]=.5;U[y-2:y+2,x-2:x+2]=.5
U,V=gs(U,V,.030,.0615,.95,.42,5200)
S=np.asarray(Image.fromarray(V/V.max()).resize((W,H),Image.BICUBIC))
S=gb(S,2.5)
yy,xx=np.mgrid[:H,:W].astype(np.float32)   # a pele dobra e estica: nenhuma ilha fica redonda
dx=(blur((H,W),13)-.5)*58+(blur((H,W),5)-.5)*15;dy=(blur((H,W),13)-.5)*58+(blur((H,W),5)-.5)*15
S=S[(yy*.86+dy).astype(int)%H,(xx*1.0+dx).astype(int)%W];S=gb(S,1.5)
borda=yy+(blur((H,W),22)-.5)*70                       # a barriga fica limpa para o texto
S=S*np.clip((478-borda)/12,0,1)
# 2o tempo: a borda de cada ilha se parte em manchas
t=.30;anel=np.exp(-((S-t)/.12)**2)
falha=blur((H,W),4.5)
U=np.ones((H,W),np.float32);V=(anel*(r.random((H,W))<.5)).astype(np.float32)*.55;U-=V
pontos=(r.random((H,W))<.0011)&(S>.5)
for y,x in np.argwhere(pontos):V[max(0,y-2):y+3,max(0,x-2):x+3]=.5
m=np.clip(anel*1.9+.62*(S>.5),0,1);m=.975+.025*np.clip(m*1.25,0,1)
U,V=gs(U,V,.040,.0605,.85,.36,int(900),m.astype(np.float32))
V*=np.clip((492-yy)/8,0,1)                        # a malha emenda em cima e embaixo; a sobra de baixo sai
K=4
g=lambda a,s:gb(np.asarray(Image.fromarray(a.astype(np.float32)).resize((W*K,H*K),Image.BICUBIC)),s)
v=g(V,2.2);s=g(S,8)
hx=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)],np.float32)
f,ti,mi=map(hx,cores)
# pelo: ruído esticado na direção do corpo mexe na borda e na luz
pelo=np.asarray(Image.fromarray((r.random((H*K,W*K//1))*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.0)).resize((W*K,H*K//9)).resize((W*K,H*K),Image.BICUBIC)).astype(np.float32)/255-.5
a=np.clip((v+pelo*.14-.10-.9*np.clip(g(falha,1)-.53,0,1))/.045,0,1)[...,None];b=np.clip((s-.42)/.12,0,1)[...,None]
img=f*(1-b)+mi*b;img=img*(1-a)+ti*a;img=img*(1+pelo[...,None]*.30)
Image.fromarray(np.clip(img,0,255).astype('uint8')).save(out);print(out,'cobertura',round(float(a.mean()),2))
