import sys;sys.path.insert(0,r"D:/Dev/skills/.claude/worktrees/creative-v6/skills/3d-scene-and-motion-production/scripts")
import bpy,math,studio,random,mathutils
S=int(sys.argv[-1]) if sys.argv[-1].isdigit() else 32
sc=studio.reset(size=(1600,2134)); sc.render.resolution_percentage=100 if S>60 else 50
studio.world(sc,(.9,.75,.8),.5)
P=(.85,.17,.27)
rosa=studio.material('rosa',P,.75,vary=.03); pele=studio.material('pele',(.93,.80,.76),.5,vary=.08,bump=.05); aro=studio.material('aro',(.30,.0,.02),.28)
bola=studio.material('bola',(.93,.92,.88),.38); tinta=studio.material('tinta',(.16,.0,.02),.6)
R,H=1.5,1.15; Z=H+.05
# parede e chão com curva
prof=[(-6,0),(2.6,0)]+[(2.6+1.0*math.sin(a),1.0-1.0*math.cos(a)) for a in[i*math.pi/2/16 for i in range(1,17)]]+[(3.6,14)]
v=[(x,y,z) for y,z in prof for x in(-12,12)]; f=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]
studio._object('fundo',v,f,rosa)
studio.lathe('corpo',[(R-.02,.12),(R,.14),(R,H-.02),(R-.03,H)],aro,160)
studio.lathe('pele',[(0,H+.012),(R*.6,H+.012),(R-.06,H+.03),(R-.01,H+.02)],pele,160)
for z in(.12,H-.10):
    studio.lathe('aro',[(R,z),(R+.06,z),(R+.075,z+.02),(R+.075,z+.14),(R+.06,z+.16),(R+.0,z+.16)],pele if z<.5 else pele,160)
for k in range(16):
    a=k*math.tau/16+.1; studio.box('tir',(.035,.035,H-.1),pele,.008,(math.cos(a)*(R+.05),math.sin(a)*(R+.05),H/2))
# bolinhas: queda com quique, passo a passo, sem colisão entre elas
r=random.Random(11);rb=.052;pts=[];vel=[];T=2.6;dt=1/240
for n in range(1500):
    a=r.random()*math.tau;q=R*.80*math.sqrt(r.random());x,y=q*math.cos(a),q*math.sin(a)
    z=H+.4+r.random()*17;vx=vy=0;vz=-3.0;t=0
    while t<T:
        vz-=9.8*dt;x+=vx*dt;y+=vy*dt;z+=vz*dt;t+=dt
        s=(H+.03 if math.hypot(x,y)<R+.05 else 0)+rb
        if z<s and vz<0 and s-z<.25:
            z=s;vz=-vz*r.uniform(.52,.80);k=r.uniform(.1,1.0);b=math.atan2(y,x)+r.gauss(0,.9);vx+=math.cos(b)*k;vy+=math.sin(b)*k
    if y>3.2 or y<-3.1 or (x<-.55 and 2.15<z<3.75): continue
    if all((x-p[0])**2+(y-p[1])**2+(z-p[2])**2>(2*rb)**2 for p in pts): pts.append((x,y,z));vel.append((vx,vy,vz))
print('bolas',len(pts))
bpy.ops.mesh.primitive_uv_sphere_add(radius=rb,segments=32,ring_count=16);b0=bpy.context.object;bpy.ops.object.shade_smooth();b0.data.materials.append(bola);
b0.location=(0,0,-5)
for p,v in zip(pts,vel):
    o=bpy.data.objects.new('b',b0.data);sc.collection.objects.link(o)
    for f,k in((1,-1),(3,1)): o.location=[a+b*k/24 for a,b in zip(p,v)];o.keyframe_insert('location',frame=f)
    for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for kp in c.keyframe_points: kp.interpolation='LINEAR'
# letra pintada na parede
fo=bpy.data.fonts.load(r"D:/Dev/skills/.claude/worktrees/creative-v6/build/v61/grafico/fonts/Chango-Regular.ttf")
for t,z in(('Chuva',4.72),('seca',3.36)):
    c=bpy.data.curves.new(t,'FONT');c.body=t;c.font=fo;c.size=1.74;c.align_x='LEFT';c.extrude=.012;c.materials.append(tinta);c.space_character=.94
    o=bpy.data.objects.new(t,c);sc.collection.objects.link(o);o.rotation_euler=(math.pi/2,0,0);o.location=(-2.86,3.585,z)
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.lens=62
co.location=(0,-11.4,5.2);co.rotation_euler=(mathutils.Vector((0,0,2.72))-co.location).to_track_quat('-Z','Y').to_euler()
l=bpy.data.lights.new('s','SUN');l.energy=4.6;l.angle=.012;lo=bpy.data.objects.new('s',l);sc.collection.objects.link(lo);lo.rotation_euler=(math.radians(48),0,math.radians(-34))
print(studio.quality(sc,samples=S,look='AgX - Medium High Contrast',exposure=0))
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=-.55
sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.42;sc.frame_set(2)
sc.render.filepath=r"D:/Dev/skills/.claude/worktrees/creative-v6/build/v61/grafico/img/chuva.png";bpy.ops.render.render(write_still=True)
