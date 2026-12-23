"""Carrossel feito só de recortes de uma gravura de 11,8 x 7,5 cm (Met 391212, CC0). Coordenadas na foto de 939 px de largura."""
import pathlib
SRC="met-391212.webp";o=[]
def tela(cor,zoom,ox,oy,textos,topo=0,fim=1500):
    # zoom: px da tela por px da foto; (ox,oy): canto da foto que cai no canto da tela
    t="".join(f'<p style="{e}">{x}</p>' for e,x in textos)
    o.append(f'<section class="t" style="background:{cor}"><img src="{SRC}" style="width:{939*zoom:.1f}px;left:{-ox*zoom:.1f}px;top:{topo-oy*zoom:.1f}px;clip-path:inset({max(0,oy)*zoom:.1f}px 0 {(1500-fim)*zoom:.1f}px 0)">{t}</section>')
G="font-size:116px;line-height:.93;letter-spacing:-.045em;"
tela("#ff9dba",3.95,392,404,[(G+"left:52px;top:46px;width:1000px","Ela olha para você desde 1514.")],350)
tela("#93e0ae",3.75,42,782,[(G+"left:52px;bottom:52px;width:900px","Veio dançar de faca na cintura.")],0,1057)
tela("#8ec9ff",3.3,60,205,[(G+"left:52px;bottom:56px;width:660px","Ele veio de manga rasgada.")])
tela("#ffe14d",4.7,322,200,[(G+"left:52px;top:46px;width:960px","E não olha para ninguém: está cantando.")],392)
tela("#cbb5ff",3.9,625,838,[(G+"left:52px;bottom:52px;width:880px","Tem tacha até na sola do sapato.")],0,1096)
tela("#fff",1.226,29,46,[])
tela("#fff",1.226,29,1147,[("left:52px;top:480px;width:960px;"+G,"No papel, é deste tamanho."),
 ("left:52px;bottom:56px;width:930px;font-size:42px;line-height:1.24;letter-spacing:-.015em;font-weight:500","A gravura inteira mede 7,5 por 11,8 centímetros: menor que um celular. Volte uma tela e procure a faca.<br><br>Albrecht Dürer, <i>Casal de camponeses dançando</i>, 1514. Buril sobre metal. The Met, domínio público.")])
pathlib.Path(__file__).with_name("index.html").write_text('<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Desde 1514</title><style>@font-face{font-family:F;src:url(../fonts-grafico/FamiljenGrotesk-VF.ttf);font-weight:400 700}*{margin:0}body{width:1080px}.t{position:relative;width:1080px;height:1350px;overflow:hidden;color:#17130f;font:700 42px F}.t>*{position:absolute}.t img{mix-blend-mode:multiply;filter:grayscale(1) contrast(1.5) brightness(1.32)}.t:nth-of-type(n+6) img{filter:none;mix-blend-mode:normal}</style>'+"\n".join(o)+"</html>",encoding="utf-8")
