# recorta o pão da capa pelo azul do fundo, tira o vazamento azul e salva o miolo ampliado
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
D=Path(__file__).resolve().parent; I=D.parents[1]/"img"
im=Image.open(I/"pao-capa-1.png").convert("RGB"); a=np.asarray(im).astype(float)
m=((a[...,2]-a[...,0]<18)*255).astype("uint8"); m[1316:]=0            # azul manda no fundo; no pão, vermelho manda
fora=Image.fromarray(m).copy()
for p in ((2,2),(1020,2),(1020,1300)): ImageDraw.floodfill(fora,p,128)  # só o azul ligado à borda é fundo
m=Image.fromarray(((np.asarray(fora)!=128)*255).astype("uint8")).filter(ImageFilter.MedianFilter(5))
k=np.asarray(m).copy(); k[1316:]=0; m=Image.fromarray(k)
al=m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
edge=np.asarray(m.filter(ImageFilter.MinFilter(15)))==0
b=a.copy(); b[...,2]=np.where(edge,np.minimum(a[...,2],a[...,1]*.92),a[...,2])
o=Image.fromarray(b.astype("uint8")).convert("RGBA"); o.putalpha(al); o=o.crop(al.getbbox()); o.save(I/"pao-recorte.png"); print(o.size)
im.crop((500,470,950,1033)).resize((1080,1351),3).filter(ImageFilter.UnsharpMask(2,60,3)).save(I/"pao-miolo.png")
