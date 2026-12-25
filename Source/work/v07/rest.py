"""Waterfront study bay and shaded seats at the two flanks of the entry axis.
Execute after loading SICAU_Life_v06.blend. All dimensions in metres."""
from pathlib import Path
from math import *
from mathutils import Matrix,Vector as V
import bpy, random
R=random.Random(1127)
u=R.uniform
mats=bpy.data.materials
exec((Path(__file__).resolve().parents[1]/'real'/'meshkit.py').read_text(encoding='utf-8-sig'))
def center(p):return tuple((min(a)+max(a))/2 for a in zip(*p))
def surface(label,rgb,rough=.54,met=.0,timber=False):
    c=tuple((int(rgb[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1.,)
    m=mats.new('水岸 · '+label)
    if not m.node_tree:m.use_nodes=True
    t=m.node_tree;bs=t.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=met
    m.diffuse_color=bs.inputs[0].default_value=c
    if timber:
        def add(typ,x,y):
            n=t.nodes.new('ShaderNode'+typ);n.location=(x,y);return n
        a=add('NewGeometry',-1110,213)
        b=add('VectorMath',-900,213);b.operation='MULTIPLY';b.inputs[1].default_value=(.92,1.33,14.)
        t.links.new(a.outputs['Position'],b.inputs[0])
        n=add('TexNoise',-697,216);n.inputs['Scale'].default_value=7.2;n.inputs['Detail'].default_value=5.2
        t.links.new(b.outputs[0],n.inputs[0])
        d=add('MixRGB',-393,199);t.links.new(n.outputs[0],d.inputs[0])
        d.inputs[1].default_value=tuple(x*.60 for x in c[:3])+(1.,)
        d.inputs[2].default_value=tuple(x*1.36 for x in c[:3])+(1.,)
        t.links.new(d.outputs[0],bs.inputs[0])
        p=add('Bump',-259,-140);p.inputs['Strength'].default_value=.18;p.inputs['Distance'].default_value=.002
        t.links.new(n.outputs[0],p.inputs['Height']);t.links.new(p.outputs[0],bs.inputs['Normal'])
    return m.name
cedar=[surface('防腐木 · '+str(i),rgb,.48,.03,True) for i,rgb in enumerate(['986342','9F6A49','A57050','8E5F44'])]
iron=surface('氟碳深灰','343C3B',.41,.44)
rim=surface('暖铜收边','A87D50',.36,.63)
stone=surface('青灰荔枝面','777C75',.78,.05,True)
mortar=surface('阴角','343934',.78)
cove=surface('灯带','F9D19C',.33)
bs=mats[cove].node_tree.nodes.get('Principled BSDF')
bs.inputs['Emission Color'].default_value=(1,.766,.527,1);bs.inputs['Emission Strength'].default_value=.63
C=bpy.data.collections.new('景观 · 中轴树荫及水岸坐廊')
C['说明']='原有圆弧水域内侧分段休憩、保留环形步道，树池外座台朝向主轴。景观提案，非原有建筑实测。'
bpy.context.scene.collection.children.link(C)
g=Geo()
def finish(n,bev=0.):
    o=g.finish(n,C)
    if bev and o:
        b=o.modifiers.new('倒圆','BEVEL');b.width=bev;b.segments=2;b.limit_method='ANGLE';b.angle_limit=.67
    return o
def sit(x,y,z,yaw,idx):
    src=bpy.data.collections['人物原型 · 等候 · %02d'%idx]
    a=max((a for a in src.objects if a.type=='MESH'),key=lambda a:len(a.data.vertices))
    m=a.data
    vs=[v.co.copy() for v in m.vertices]
    assert abs(vs[234].z)<.01
    # Convert the existing articulated walking topology into a seated figure.
    # The first two legs have separate boot, sock and shin rings. Rotate only the
    # thigh sections, keeping all shoes flat. Bench-to-hip offset is 78 mm.
    for side in range(2):
        start=side*234;leg=vs[start:start+234];ankle=u(.394,.47);knee=u(.434,.462)
        target=ankle-(.066 if side else -.066)
        for p in leg[:144]:p.y+=target
        for p in leg[144:154]:p.y+=(ankle+knee)/2-(sum(q.y for q in vs[start+154:start+164])/20+(.033 if side else -.033))
        for base,height in [(154,.431),(164,.478),(174,.539)]:
            ring=leg[base:base+10]
            old=sum(p.y for p in ring)/10
            for p in ring:p.y+=knee-old;p.z=height
        for base,dy,h in [(184,knee+.033,.478),(194,knee-.048,.50),(204,knee*.58,.514),(214,.055,.521),(224,-.063,.53)]:
            ring=leg[base:base+10];old=sum(p.y for p in ring)/10
            for p in ring:p.z=h+p.y-old;p.y=dy
    lean=u(-.06,.14)
    for p in vs[468:]:p.z-=.388;p.y+=lean*max(p.z-.56,0)
    # Hands come to rest on an open knee unless already holding a phone.
    for i in range(2):
        arm=vs[len(vs)-364+i*182:len(vs)-364+(i+1)*182]
        if arm[-75].z>.68:continue
        de=V((-.014 if i else .014,.107,.005));dh=V((-.10 if i else .10,.276,.134))
        for p in arm[0:10]+arm[62:107]+arm[56:62]:p+=de
        for p in arm[10:20]:p+=de*.54
        for p in arm[50:56]+arm[107:]:p+=dh
    d=bpy.data.meshes.new('小憩 · 同学')
    d.from_pydata(vs,[],[tuple(p.vertices) for p in m.polygons])
    for k in m.materials:d.materials.append(k)
    d.polygons.foreach_set('material_index',[p.material_index for p in m.polygons])
    d.polygons.foreach_set('use_smooth',[True]*len(d.polygons));d.update()
    a=obj('休憩 · 同学',d,C,(x,y,z));a.rotation_euler.z=yaw-pi/2
    return a
def grow(x,y,z,label,scale):
    c=bpy.data.collections.get('园艺  •  林下花境与常绿群落')
    prototype=next((ob for ob in c.objects if ob.name.startswith(label) and ob.type=='MESH'),None) if c else None
    if prototype:
        ob=obj('水岸 · '+label,prototype.data,C,(x,y,z))
        ob.scale=(scale,)*3;ob.rotation_euler.z=u(0,tau)
def cup(p):
    a,b,z=p
    g.pipe((a,b,z),(a,b,z+.111),.028,'white',.039,12)
    g.pipe((a,b,z+.035),(a,b,z+.082),.034,cedar[0],.038,12)
    g.pipe((a,b,z+.113),(a,b,z+.123),.041,iron,.04,12)
def axis(s):
    label='树荫南席' if s<0 else '树荫北席'
    for i,xx in enumerate((-78.92,-72.91,-66.92,-61.76)):
        L=3.34 if i<3 else 2.39
        y=1+s*5.718;z=.092
        # Straight timber seats sit proud of the existing tree bed and face the walk.
        for a in (-1.,1.):
            x=xx+(L*.5-.227)*a
            g.slab(x-.119,y-.20,x+.119,y+.20,z-.002,z+.045,mortar)
            g.slab(x-.16,y-.229,x+.16,y+.229,z+.042,z+.356,stone)
        for j in (-1,1):
            d=y+j*.172
            g.slab(xx-L*.5+.126,d-.024,xx+L*.5-.126,d+.024,z+.347,z+.402,iron)
        count=round(L/.126)
        for j in range(count):
            x=xx-.5*L+j*L/count
            g.slab(x+.004,y-.265,x+L/count-.004,y+.265,z+.402,z+.445,R.choice(cedar))
        if i==1:
            for j in [0,1]:
                sit(xx+(-.395 if not j else .437),y+.053*s,z,-s*pi/2+(-.25 if j else .29)*s,(5,13,8,25)[2*int(s>0)+j])
            cup((xx+1.06,y,z+.445))
        if i==2 and s>0:sit(xx-.21,y+.053*s,z,-s*pi/2-.22,9)
        if i==0 and s<0:sit(xx+.42,y+.053*s,z,-s*pi/2+.28,44)
    finish(label+' · 四组木石坐台',.005)
def shore(s):
    label='南岸' if s<0 else '北岸'
    z=.035
    def p(t,r,h):return (-24+r*cos(radians(t)),1+s*r*sin(radians(t)),z+h)
    def block(a,b,r0,r1,l,h,m,step=.56):
        n=max(1,ceil((b-a)/step))
        for j in range(n):
            t=a+(b-a)*j/n;u=a+(b-a)*(j+1)/n
            # CCW perimeter at each level.
            if s<0:t,u=u,t
            g.add([p(q,r,ht) for ht in (l,h) for q,r in [(t,r0),(t,r1),(u,r1),(u,r0)]],cube,m)
    a0=134 if s>0 else 132
    for seg,(a,b) in enumerate(((a0-5.1,a0+5.1),(149.8,156.12))):
        # A concealed curb holds the cast aggregate planter; butt joints follow the arc.
        block(a,b,37.34,37.934,-.008,.123,mortar)
        n=round((b-a)/1.17)
        for i in range(n):
            t=a+(b-a)*i/n;tt=a+(b-a)*(i+1)/n
            for r in [37.285,37.90]:
                block(t+.009,tt-.009,r,r+.082,.107,.616,stone)
                block(t+.009,tt-.009,r-.012,r+.094,.616,.653,'lip')
        block(a+.023,b-.023,37.366,37.901,.152,.581,'mulch')
        for t in (a,b):
            block(t-.056,t+.056,37.27,37.986,.09,.649,stone)
        for k in range(int((b-a)*1.88)):
            t=a+.18+.53*k
            if seg==0 and min(abs(t-v) for v in (a+.22,(a+b)/2,b-.22))<.32:continue
            grow(*p(t,u(37.54,37.69),.573),R.choice(['沿阶草','肾蕨','映山红']),u(.39,.66))
        # Curved slatted seat, voided plinth, recessed light line.
        block(a+.14,b-.14,38.05,38.415,.002,.078,mortar)
        block(a+.084,b-.084,38.005,38.469,.077,.344,stone)
        block(a+.09,b-.09,38.049,38.431,.343,.392,iron)
        block(a+.139,b-.139,38.432,38.442,.373,.383,cove)
        n=round((b-a)/.152)
        for j in range(n):
            t=a+j*(b-a)/n
            block(t+.006,t+(b-a)/n-.006,37.99,38.544,.392,.446,R.choice(cedar))
        for t in (a+.45,b-.45):
            g.pipe(p(t,38.08,.445),p(t,38.08,.66),.026,iron)
            g.pipe(p(t,38.08,.66),p(t,38.451,.66),.026,iron)
            g.pipe(p(t,38.451,.66),p(t,38.451,.445),.026,iron)
        finish(label+' · 弧形花池及木格坐台')
        if seg==0:
            for t in (a+.22,(a+b)/2,b-.22):
                block(t-.194,t+.194,37.472,37.757,.573,.718,iron)
                block(t-.105,t+.105,37.544,37.687,.67,2.688,iron)
                block(t-.079,t+.079,37.686,37.701,.87,2.357,cedar[1])
                block(t-.097,t+.097,37.16,39.297,2.56,2.713,iron)
                g.pipe(p(t,37.609,2.137),p(t,38.31,2.596),.037,iron)
                for h in (.821,2.319,2.606):
                    g.pipe(p(t,37.689,h),p(t,37.709,h),.018,rim)
            for j in (37.27,38.22,39.207):
                block(a-.13,b+.13,j-.038,j+.038,2.696,2.815,iron)
            for j in range(41):
                t=a-.17+(b-a+.34)*j/40
                block(t-.061,t+.061,37.197,39.314,2.816,2.919,R.choice(cedar))
            block(a-.18,b+.18,39.219,39.268,2.717,2.738,rim)
            block(a+.21,b-.21,38.176,38.261,2.679,2.695,cove)
            finish(label+' · 分段挑檐、斜撑及遮阳百叶')
            for j in (0,1):
                t=a+2.01+1.23*j
                sit(*p(t,38.19,0),s*radians(t)+s*(.29 if j==0 else -.275),((11,29),(62,10))[int(s>0)][j])
            cup(p(a+1.39,38.315,.446))
            if s>0:sit(*p(b-2.25,38.19,0),s*radians(b-2.25)-.17,6)
        elif s<0:
            sit(*p(b-2.34,38.19,0),s*radians(b-2.34)-.22,14)
        finish(label+' · 随身物件')
    # Three low path lights mark the clear walking gaps between the seats.
    for t in (121.9,144.8,159.7):
        g.pipe(p(t,37.55,-.006),p(t,37.55,.057),.131,iron,n=16)
        g.pipe(p(t,37.55,.057),p(t,37.55,.602),.092,iron,.084,16)
        g.pipe(p(t,37.55,.602),p(t,37.55,.715),.083,cove,.079,16)
        g.pipe(p(t,37.55,.715),p(t,37.55,.75),.105,iron,.101,16)
        for h in (.63,.664,.702):g.pipe(p(t,37.55,h-.005),p(t,37.55,h+.005),.085,iron,.085,16)
    finish(label+' · 低位庭院灯')
for sign in (1,-1):
    axis(sign);shore(sign)
bpy.context.view_layer.update()
print('REST',len(C.objects),sum(len(o.data.polygons) for o in C.objects if o.type=='MESH'),flush=True)
