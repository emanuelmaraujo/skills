import json,random,math,sys,pathlib
m=json.load(open('m.json'));N=33
# padroes de funcao da versao 4 e ordem oficial dos modulos (ziguezague a partir do canto inferior direito)
def fn(r,c):
    if (r<9 and c<9) or (r<9 and c>=N-8) or (r>=N-8 and c<9): return True
    if r==6 or c==6: return True
    return 24<=r<=28 and 24<=c<=28
cw={};k=0;c=N-1;up=True
while c>0:
    if c==6:c-=1
    for r in (range(N-1,-1,-1) if up else range(N)):
        for cc in (c,c-1):
            if not fn(r,cc): cw[(r,cc)]=k//8;k+=1
    up=not up;c-=2
assert k//8==100,k
def bite(r,c): # mordida em arcos, no lado direito
    x,y=c+.5,r+.5
    return any((x-a)**2+(y-b)**2<q*q for a,b,q in B)
B=[(33.4,13.2,5.2),(30.4,19.2,5.4),(29.8,25.8,5.3),(33.2,30.6,4.6)]
lost={w for p,w in cw.items() if bite(*p)}
blk=[sum(1 for w in lost if (w<36 and w%4==b) or (w>=36 and (w-36)%4==b)) for b in range(4)]
print('perdidos',len(lost),'da mensagem',len([w for w in lost if w<36]),'por bloco',blk,'(max 8)')
def mods(s,cond,fill,ox=0,oy=0,g=.4):
    d=''.join(f'M{ox+c*s-g:.1f} {oy+r*s-g:.1f}h{s+2*g:.1f}v{s+2*g:.1f}h-{s+2*g:.1f}z' for r in range(N) for c in range(N) if m[r][c] and cond(r,c))
    return f'<path d="{d}" fill="{fill}"/>'
INK,LIL,TOM,PAP='#1b0f3b','#cbb8ff','#ff4b33','#fff7ec'
CSS='''@font-face{font-family:A;src:url(../fonts-grafico/Anybody-VF.ttf);font-weight:100 900;font-stretch:50% 150%}@font-face{font-family:I;src:url(../fonts-grafico/InstrumentSans-VF.ttf);font-weight:400 700}
*{margin:0;box-sizing:border-box}body{width:1080px}.t{position:relative;width:1080px;height:1350px;overflow:hidden;color:#1b0f3b;font:500 42px/1.28 I}
.t>*{position:absolute}svg{left:0;top:0}h1,h2{font:800 104px/.98 A;font-stretch:112%;letter-spacing:-.035em}p b{font-weight:700}'''
R=random.Random(4)
def crumbs(n,x0,x1,y0,y1,fill,a=8,b=26):
    o=''
    for _ in range(n):
        s=R.uniform(a,b);x=R.uniform(x0,x1);y=R.uniform(y0,y1)
        o+=f'<rect x="{-s/2:.1f}" y="{-s/2:.1f}" width="{s:.1f}" height="{s:.1f}" fill="{fill}" transform="translate({x:.0f} {y:.0f}) rotate({R.uniform(0,90):.0f})"/>'
    return o
S=[]
# 1 capa
s=23.5;ox,oy=92,500
arc=lambda s,ox,oy:''.join(f'<circle cx="{ox+a*s:.0f}" cy="{oy+b*s:.0f}" r="{q*s:.0f}"/>' for a,b,q in B)
def paper(s,ox,oy,q=3):
    w=(N+2*q)*s
    return f'<defs><mask id="bm{ox}"><rect width="1080" height="1350" fill="#fff"/><g fill="#000">{arc(s,ox,oy)}<rect x="{ox+33.2*s}" y="{oy+10.2*s}" width="300" height="{22*s}"/></g></mask></defs>'
sv=paper(s,ox,oy)+f'<g mask="url(#bm{ox})"><rect x="{ox-3.4*s}" y="{oy-3.4*s}" width="{39.8*s}" height="{40.4*s}" fill="{PAP}"/>{mods(s,lambda r,c:True,INK,ox,oy)}</g>'
S.append(f'<section class="t" style="background:{LIL}"><svg width="1080" height="1350">{sv}{crumbs(26,850,1100,760,1330,INK)}</svg><h1 style="left:62px;top:44px;width:980px;font-size:122px;line-height:.93">Mordi este código. Ainda funciona.</h1></section>')
# 2 o pedaco
s=54;ox,oy=1080-34.2*s,-9.2*s+40
f=lambda r,c:bite(r,c)
sv=f'<defs><clipPath id="p2">{arc(s,ox,oy)}</clipPath></defs><g clip-path="url(#p2)"><rect width="1080" height="1350" fill="{PAP}"/>{mods(s,lambda r,c:(r,c) in cw and cw[(r,c)]<36,TOM,ox,oy)}{mods(s,lambda r,c:not((r,c) in cw and cw[(r,c)]<36),INK,ox,oy)}</g>'
sv2=crumbs(12,330,620,470,900,PAP,10,30)
nm=len([w for w in lost if w<36])
S.append(f'<section class="t" style="background:{INK};color:{PAP}"><svg width="1080" height="1350">{sv}{sv2}</svg><h2 style="left:62px;top:70px;width:600px;font-size:88px">O que eu engoli foi a mensagem.</h2><p style="left:62px;bottom:74px;width:470px;font-size:44px">{nm} dos 36 blocos da frase foram embora nesta mordida. Mesmo assim a câmera mostra a frase inteira.</p></section>')
# 3 partes
s=24;oy=486
isd=lambda r,c:(r,c) in cw and cw[(r,c)]<36
sv=f'<g transform="translate(40 0)">{mods(s,lambda r,c:(r,c) in cw and cw[(r,c)]>=36,INK,0,oy)}{mods(s,lambda r,c:(r,c) not in cw,"#9a84dc",0,oy)}</g><g transform="translate(200 0)">{mods(s,isd,TOM,0,oy)}</g>'
sv=f'<g transform="translate(40 0)">{mods(s,lambda r,c:(r,c) in cw and cw[(r,c)]>=36,INK,0,oy)}{mods(s,lambda r,c:(r,c) not in cw and c<18,"#9a84dc",0,oy)}</g><g transform="translate(232 0)">{mods(s,isd,TOM,0,oy)}{mods(s,lambda r,c:(r,c) not in cw and c>=18,"#9a84dc",0,oy)}</g>'
S.append(f'<section class="t" style="background:{LIL}"><svg width="1080" height="1350">{sv}</svg><h2 style="left:62px;top:60px;width:980px;font-size:92px">Só um terço dele diz alguma coisa.</h2><p style="left:62px;top:300px;width:440px"><b>64 blocos são seguro:</b> contas feitas sobre a frase.</p><p style="left:724px;top:300px;width:330px;color:#b3200d"><b>36 blocos</b> são a frase.</p></section>')
# 4 soma
S.append(f'''<section class="t" style="background:{TOM}"><svg width="1080" height="1350"><defs><mask id="m4"><rect width="1080" height="1350" fill="#fff"/><g fill="#000"><circle cx="520" cy="395" r="70"/><circle cx="590" cy="480" r="78"/><circle cx="500" cy="545" r="74"/><circle cx="600" cy="600" r="60"/><circle cx="455" cy="460" r="54"/></g></mask></defs>
<g font-family="A" font-weight="800" fill="{INK}" text-anchor="middle" font-size="440" style="font-stretch:100%"><text x="190" y="640">7</text><text x="535" y="640" mask="url(#m4)">5</text><text x="880" y="640">8</text></g>{crumbs(14,430,660,650,760,INK,6,20)}
<g font-family="A" font-weight="800" font-size="150" fill="{PAP}" style="font-stretch:112%"><text x="62" y="880" letter-spacing="-6">soma: 20</text></g></svg>
<h2 style="left:62px;top:66px;width:960px;font-size:84px">Que número sumiu?</h2><p style="left:62px;top:946px;width:930px;font-size:46px">Você descobriu porque a soma estava anotada ao lado. O código faz igual, com contas mais difíceis: anota o bastante para refazer até 32 dos 100 blocos.</p></section>''')
# 5 olhos
s=46;ox,oy=-10*s,300-0*s
nof=lambda r,c:not(r<8 and c>=N-8)
sv=f'<g>{mods(s,nof,INK,1080-33*s-60,470)}</g><rect x="{1080-60-7*s}" y="470" width="{7*s}" height="{7*s}" fill="none" stroke="{TOM}" stroke-width="9" stroke-dasharray="26 20"/>'
S.append(f'<section class="t" style="background:#e9f56a"><svg width="1080" height="1350">{sv}</svg><h2 style="left:62px;top:60px;width:960px;font-size:92px">Só não morda o&nbsp;canto.</h2><p style="left:62px;top:262px;width:900px">Os três quadrados dos cantos dizem à câmera onde está o código. Tiramos um: o leitor do nosso teste não achou mais nada.</p></section>')
# 6 tabela
rows=[('L','7%','tela, onde nada suja'),('M','15%','papel limpo, dentro de casa'),('Q','25%','etiqueta que passa de mão'),('H','30%','rua, embalagem, logo no meio')]
h='';y=470
sv=''
for i,(a,b,cx) in enumerate(rows):
    yy=y+i*158;q=float(b[:-1])/100
    sv+=f'<rect x="62" y="{yy}" width="126" height="126" fill="{INK}"/><circle cx="188" cy="{yy+126}" r="{math.sqrt(q*126*126*4/math.pi):.0f}" fill="{LIL}"/>'
    h+=f'<div style="left:236px;top:{yy-4}px;font:800 92px/1 A;font-stretch:112%;letter-spacing:-.04em">{a}</div><p style="left:370px;top:{yy+4}px;width:680px;font-size:42px;line-height:1.2"><b>até {b} dos dados</b><br>{cx}</p>'
S.append(f'<section class="t" style="background:{LIL}"><svg width="1080" height="1350">{sv}</svg><h2 style="left:62px;top:60px;width:960px;font-size:92px">Quanto estrago o seu precisa aguentar?</h2><p style="left:62px;top:366px;width:960px;font-size:42px">Quatro níveis. Escolha ao gerar o código.</p>{h}<p style="left:62px;top:1140px;width:940px;font-size:46px;line-height:1.22"><b>Antes de imprimir mil, rasgue um e aponte a câmera.</b> Mais seguro deixa o desenho mais denso: teste no tamanho final.</p></section>')
pathlib.Path('index.html').write_text(f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Mordi este código</title><style>{CSS}</style>{"".join(S)}</html>',encoding='utf-8')
