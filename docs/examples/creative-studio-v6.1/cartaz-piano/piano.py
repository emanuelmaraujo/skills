import sys;sys.path.insert(0,r"D:/Dev/skills/.claude/worktrees/creative-v6/skills/3d-scene-and-motion-production/scripts")
import bpy,math,studio
sc=studio.reset(size=(1600,2134))
W,G,L=.0225,.0012,.150
studio.world(sc,(1,1,1),.42)
iv=studio.material('marfim',(.80,.79,.76),.28,vary=.05); eb=studio.material('ebano',(.004,.004,.005),.3,bump=.05,bump_scale=300)
felt=studio.material('feltro',(.95,.015,.02),.95)
studio.box('fundo',(1,1,.002),felt,.0002,(0,0,-.024))
sunk=3
for i in range(-1,8):
    x=(i-3)*W+ .0
    b=studio.box(f'b{i}',(W-G,L*1.6,.02),iv,.0011,(x,-L*.0,0))
    if i==sunk: b.location.z=-.0125
    if i in(0,1,3,4,5,7): # pretas à direita de dó, ré, fá, sol, lá
        studio.box(f'p{i}',(.0118,.098,.022),eb,.0016,(x+W/2,L*.8-.049+ .012,.0125))
import mathutils
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
cam.type='ORTHO';cam.ortho_scale=.1534;co.location=(.0,.006,1);co.rotation_euler=(0,0,0)
l=bpy.data.lights.new('s','AREA');l.energy=3.0;l.size=.07;lo=bpy.data.objects.new('s',l);sc.collection.objects.link(lo)
lo.location=(-.42,.30,.36);lo.rotation_euler=(mathutils.Vector((0,0,0))-lo.location).to_track_quat('-Z','Y').to_euler()
print(studio.quality(sc,samples=int(sys.argv[-1]) if sys.argv[-1].isdigit() else 40,look='AgX - Base Contrast'))
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=.62
import inspect
sc.render.filepath=r"D:/Dev/skills/.claude/worktrees/creative-v6/build/v61/grafico/img/piano.png";bpy.ops.render.render(write_still=True)
