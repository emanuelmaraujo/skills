"""Recorta as gravuras (CC0, Met) como quem usa tesoura: sobra uma beirada de papel em volta do traço.
Durer 1514 (met:391212) + Posada c. 1904 (met:735303). Coordenadas na foto reduzida (939 e 1000 de largura)."""
from PIL import Image,ImageDraw,ImageFilter,ImageChops,ImageOps
def tinta(p,w,lo,hi):
    im=ImageOps.grayscale(Image.open(p).convert('RGB'));k=im.width/w
    return im.point(lambda v:max(0,min(255,round((v-lo)*255/(hi-lo))))),k
def recorte(g,r,fora,furos=()):
    """fundo = o que se alcança de fora sem cruzar o traço engrossado"""
    s=4;q=g.resize((g.width//s,g.height//s),Image.BOX).point(lambda v:0 if v<165 else 255).filter(ImageFilter.MinFilter(r))
    d=ImageDraw.Draw(q);[d.polygon([(x*1/s,y*1/s) for x,y in p],fill=255) for p in fora];d.rectangle((0,0,q.width-1,q.height-1),outline=255,width=4)
    ImageDraw.floodfill(q,(1,1),128);[ImageDraw.floodfill(q,(int(x/s),int(y/s)),128) for x,y in furos];m=q.point(lambda v:0 if v==128 else 255)
    m=m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.ModeFilter(9))
    return m
def maior(m,semente):
    m=m.copy();ImageDraw.floodfill(m,semente,77);return m.point(lambda v:255 if v==77 else 0)
def solta(g,m,cores,k,saida,papel=(250,247,238)):
    m=m.resize(g.size,Image.BICUBIC).filter(ImageFilter.GaussianBlur(5)).point(lambda v:max(0,min(255,(v-118)*18)))
    base=Image.new('RGB',g.size,papel);d=ImageDraw.Draw(base)
    for c,p in cores:d.polygon([(x*k,y*k) for x,y in p],fill=c)
    im=ImageChops.multiply(base,Image.merge('RGB',[g.point(lambda v,t=t:t+(255-t)*v//255) for t in(26,20,34)]));im.putalpha(m)
    b=im.getbbox();im.crop(b).save(saida);print(saida,b,[round(x/k) for x in b])
R,V,A,Z=(238,62,52),(0,140,92),(255,196,0),(255,140,178)
g,k=tinta('img/col/met-391212.jpg',939,70,190)
K=lambda p:[(x*k,y*k) for x,y in p]
fora=[K(p) for p in([(0,0),(939,0),(939,62),(0,62)],[(0,0),(42,0),(42,1500),(0,1500)],[(900,0),(939,0),(939,1500),(900,1500)],[(370,80),(530,80),(530,199),(370,199)],
 [(325,199),(560,199),(560,350),(520,372),(360,372),(325,330)],
 [(0,1500),(0,1300),(47,1296),(62,1335),(120,1376),(163,1388),(172,1368),(135,1300),(140,1262),(228,1240),(300,1245),(296,1282),(206,1316),(210,1346),(262,1354),(392,1346),(410,1322),(408,1255),(560,1235),(600,1318),(939,1318),(939,1500)])]
m=maior(recorte(g,9,fora,K([(690,525)])),(int(300*k/4),int(900*k/4)))
solta(g,m,[(V,[(230,345),(850,395),(850,520),(640,600),(760,820),(560,900),(240,560)]),(Z,[(425,415),(560,425),(605,500),(470,480),(470,580),(415,520)]),
 (A,[(120,560),(330,540),(610,610),(800,500),(840,560),(640,720),(560,790),(240,840),(110,730)]),((250,205,170),[(470,470),(600,480),(612,600),(560,640),(440,610),(455,520)]),(R,[(230,840),(560,790),(680,1080),(560,1130),(330,1210),(60,1110)]),
 (V,[(520,1090),(690,1100),(745,1180),(745,1300),(560,1310)]),(R,[(640,880),(830,850),(910,980),(900,1070),(740,1040)])],k,'img/bloco-par.png')
g,k=tinta('img/col/met-735303.jpg',1000,60,170)
K=lambda p:[(x*k,y*k) for x,y in p]
pesc=[(1000,0),(1000,1070),(0,1070),(0,0)]
fora=[K(p) for p in([(0,0),(1000,0),(1000,34),(0,34)],[(0,0),(40,0),(40,1070),(0,1070)],[(500,60),(1000,60),(1000,1070),(0,1070),(0,470),(66,486),(120,340),(150,300),(196,300),(200,470),(225,528),(262,470),(300,455),(330,480),(352,440),(388,468),(425,420),(428,330),(400,190),(490,170)])]
m=recorte(g,9,fora);ImageDraw.Draw(m).polygon([(x*k/4,y*k/4) for x,y in[(0,287),(150,279),(190,296),(199,318),(204,540),(0,540)]],fill=0)
m=maior(m,(int(290*k/4),int(300*k/4)))
solta(g,m,[(R,[(230,30),(500,60),(500,180),(380,190),(330,110),(240,90)]),(R,[(120,200),(215,150),(300,190),(300,310),(200,310),(120,280)]),(A,[(150,60),(240,80),(260,190),(200,150)]),(Z,[(200,320),(300,240),(440,200),(440,520),(200,540)])],k,'img/bloco-galo.png')
