"""Rooftop communications. runpy.run_path(... )['prototypes'] returns unlinked collections.
Local origin = roof plane at base centre. The offset dish faces +X. Geometry in metres.
"""
import bpy
from math import sin,cos,pi,tau,sqrt,hypot
from mathutils import Vector as V

prototypes={}
Z=V((0,0,1)); X=V((1,0,0)); Y=V((0,1,0))
def R(a):return V((cos(a),sin(a),0))
def at(x=0,y=0,z=0):return V((x,y,z))
def shader(title,h,metal=.18,rough=.5,age=0.0):
    m=bpy.data.materials.new('天馈 · '+title)
    if not m.node_tree:m.use_nodes=True
    t=m.node_tree;bs=t.nodes.get('Principled BSDF')
    rgb=tuple((int(h[i:i+2],16)/255.)**2.2 for i in (0,2,4))
    m.diffuse_color=(*rgb,1);bs.inputs[0].default_value=(*rgb,1)
    bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    if age:
        g=t.nodes.new('ShaderNodeTexCoord');g.location=(-920,140)
        n=t.nodes.new('ShaderNodeTexNoise');n.location=(-696,155)
        n.inputs['Scale'].default_value=4.35;n.inputs['Detail'].default_value=4
        t.links.new(g.outputs['Object'],n.inputs['Vector'])
        mix=t.nodes.new('ShaderNodeMixRGB');mix.location=(-375,104)
        mix.inputs[1].default_value=tuple(a*(1-age) for a in rgb)+(1.,)
        mix.inputs[2].default_value=tuple(a*(1+age) for a in rgb)+(1.,)
        t.links.new(n.outputs[0],mix.inputs[0]);t.links.new(mix.outputs[0],bs.inputs[0])
    return m
silver=shader('热镀锌钢','A1AAA9',.69,.4,.43)
slate=shader('氧化钢','6A7474',.62,.57,.36)
dark=shader('连接夹','485559',.61,.43)
white=shader('抗紫外线罩','F4F2EA',.09,.37,.21)
ivory=shader('背面涂层','CACDC6',.2,.49,.32)
orange=shader('防锈漆','C64A32',.18,.5,.37)
rubber=shader('同轴线','303639',.04,.63)
concrete=shader('预制混凝土','999791',.02,.87,.79)
yellow=shader('接地标记','F3C93C',.24,.39)
lamp=shader('示位灯','D72E22',.15,.29)
ls=lamp.node_tree.nodes.get('Principled BSDF')
ls.inputs['Emission Color'].default_value=(1.,.065,.015,1.)
ls.inputs['Emission Strength'].default_value=1.75
def start(tag,name):
    global group
    group=bpy.data.collections.new('天馈原型 · '+name)
    prototypes[tag]=group
verts=[];faces=[];indices=[];palette={};smooth=[]
def add(vs,fs,m,n=0):
    k=len(verts);verts.extend(vs)
    faces.extend(tuple(k+i for i in f) for f in fs)
    indices.extend([palette.setdefault(m,len(palette))]*len(fs))
    smooth.extend([True]*n+[False]*(len(fs)-n))
def part(label):
    name='天馈 · '+label;me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    for m in palette:me.materials.append(m)
    me.polygons.foreach_set('material_index',indices)
    me.polygons.foreach_set('use_smooth',smooth);me.update()
    ob=bpy.data.objects.new(name,me);group.objects.link(ob)
    verts.clear();faces.clear();indices.clear();palette.clear();smooth.clear()
def tube(p,q,r,m,n=8,end=None):
    v=V(q)-V(p);assert v.length>1e-5
    d=v.normalized();a=d.orthogonal().normalized();b=d.cross(a)
    s=[a*cos(tau*i/n)+b*sin(tau*i/n) for i in range(n)]
    vs=[V(p)+u*r for u in s]+[V(q)+u*(end if end else r) for u in s]
    fs=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    add(vs,fs+[tuple(reversed(range(n))),tuple(range(n,2*n))],m,n if n>=8 else 0)
def pipe(seq,r,m,n=6):
    for a,b in zip(seq,seq[1:]):tube(a,b,r,m,n)
def box(o,l,w,h,m,x=X,y=Y,z=Z,bevel=0):
    a=l*.5;b=w*.5;c=h*.5
    path=((-a,-b),(a,-b),(a,b),(-a,b))
    if bevel:
        u=a-bevel;v=b-bevel
        path=((-u,-b),(u,-b),(a,-v),(a,v),(u,b),(-u,b),(-a,v),(-a,-v))
    vs=[V(o)+i*x+j*y+k*z for k in (-c,c) for i,j in path]
    n=len(path);fs=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    add(vs,fs+[tuple(reversed(range(n))),tuple(range(n,2*n))],m)
def hoop(o,r,m,t=.018,n=20,x=X,y=Y):
    vs=[o+r*(x*cos(tau*i/n)+y*sin(tau*i/n)) for i in range(n)]
    pipe(vs+vs[:1],t,m,6)
def slab(o,a=.52,b=.52):
    box(o+Z*.012,a+.04,b+.04,.024,rubber,bevel=.025)
    box(o+Z*.116,a,b,.19,concrete,bevel=.036)
    box(o+Z*.22,a*.76,b*.76,.024,slate,bevel=.021)
    for ix in (-1,1):
        for iy in (-1,1):
            p=o+at(.287*a*ix,.287*b*iy,.232)
            tube(p,p+Z*.036,.024,silver,6)
def beacon(o):
    tube(o,o+Z*.065,.096,slate,12)
    tube(o+Z*.065,o+Z*.195,.079,lamp,16,.057)
    tube(o+Z*.191,o+Z*.214,.064,silver,12)
def radio(o,a,l,w,reach):
    """Slightly down-tilted panel on two triangular stand-offs with a remote radio unit."""
    d=R(a);t=R(a+pi/2);u=cos(.058)*d-sin(.058)*Z;up=u.cross(t)
    c=o+d*reach
    box(c,w*.51,w,l,white,u,t,up,.046)
    box(c-u*w*.262,w*.091,w*.85,l*.994,ivory,u,t,up,.012)
    for s in (-1,1):
        p=c+up*(s*l*.37)-u*(w*.31);q=o+Z*(s*l*.37)
        box(p,.086,w*.73,.089,silver,u,t,up)
        tube(q,p,.032,slate)
        tube(q-Z*.127,p,.017,silver,6)
        tube(q-Z*.027,q+Z*.027,.07,silver)
    b=o+d*.17-Z*.08
    box(b,.163,.242,.46,ivory,d,t,Z,.018)
    for j in range(7):
        box(b+t*(j-3)*.031+d*.095,.04,.012,.38,silver,d,t)
    for s in (-1,1):
        feed=c-up*(l*.5)+t*(s*.071)
        tube(feed,feed-up*.056,.023,slate)
        pipe([feed-up*.05,feed-up*.13,feed-up*.15-d*.091,b-Z*.33+t*.061*s,b-Z*.22+t*.061*s],.011,rubber)
    pipe([b-Z*.21,b-Z*.39,o-Z*.61,o-Z*.75],.015,rubber)
def microwave(o,a,reach=.65,diam=.83):
    d=R(a);t=R(a+pi/2);p=o+reach*d;r=diam/2
    for sign in (-1,1):tube(o+.215*sign*Z,p-d*.113,.026,silver)
    tube(p-d*.151,p+d*.08,r,ivory,28)
    tube(p+d*.078,p+d*.103,r*.988,white,28)
    tube(p-d*.236,p-d*.15,r*.39,slate,16)
    hoop(p+d*.077,r,silver,.014,24,t,Z)
    pipe([p-d*.213,p-d*.228-Z*.38,p-d*.29-Z*.47,o-Z*.36],.012,rubber)

start('tower','四柱角钢通信塔')
legs=[R(pi/4+i*pi/2) for i in range(4)]
levels=[.232,1.67,3.11,4.55,5.97,7.22,8.36,9.42]
def corner(i,k):
    z=levels[k];return legs[i%4]*(1.552-.117*(z-.232))+z*Z
for j in range(4):slab(legs[j]*1.552,.65,.65)
box((0,0,.062),.46,.39,.124,concrete,bevel=.035)
box((0,0,.565),.378,.326,.878,ivory,bevel=.025)
box((0,-.165,.565),.346,.017,.824,slate)
box((0,-.177,.571),.319,.015,.79,ivory)
for k in range(6):box((0,-.19,.29+.036*k),.23,.019,.009,dark)
box((0,-.19,.83),.15,.018,.078,yellow)
part('基础与馈线柜')
for k in range(len(levels)):
    for i in range(4):
        p=corner(i,k);q=corner(i+1,k)
        m=(orange if k in (4,6) else white if k==5 else silver)
        tube(p,q,.041,m)
        tube(p,p+Z*.074,.083,slate,8)
        if k==7:continue
        a=corner(i,k+1);b=corner(i+1,k+1)
        tube(p,a,.065,m,10,.055)
        tube(p,b,.027,m,6);tube(q,a,.027,m,6)
        c=(p+q+a+b)*.25
        d=R((i+1)*pi/2);tube(c-d*.033,c+d*.033,.067,slate,8)
        for u in (p,a):
            along=(q-p).normalized()
            box(u+along*.043,.157,.086,.138,m,along,-d,Z,.011)
part('塔身与交叉撑')
for y in (-.187,.187):
    tube((-.232,y,.34),(-.232,y,8.94),.025,slate)
    for k in range(1,6):
        tube((-.232,y,levels[k]),corner(1 if y>0 else 2,k),.022,slate,6)
for j in range(29):
    z=.42+j*.285
    tube((-.232,-.187,z),(-.232,.187,z),.015,silver,6)
for j in range(3):
    y=(j-1)*.079
    pipe([(.147,y,.923),(.147,y,1.214),(.257,y,1.346),(.257,y,8.81-j*.58),(.346,y,8.98-j*.58)],.023,rubber)
for j in range(12):box((.257,0,1.5+j*.572),.082,.267,.041,slate)
part('检修梯与竖向馈线')
for a in (pi*.5,pi*1.5):
    p=R(a)*.69+Z*7.236
    box(p,.87,2.211,.098,slate,R(a),R(a+pi*.5))
for a in (0,pi):box(R(a)*.686+Z*7.236,.874,.516,.098,slate)
for j in range(4):
    d=R(j*pi/2);t=R(j*pi/2+pi/2)
    for y in (-1.078,0):
        p=d*1.078+t*y+Z*7.26;tube(p,p+Z*.864,.024,silver)
    for h in (7.715,8.124):
        tube(d*1.078-t*1.078+Z*h,d*1.078+t*1.078+Z*h,.021,silver)
    for y in (-.91,.91):
        tube(d*.642+t*y*.76+Z*6.67,d*1.037+t*y+Z*7.209,.036,slate)
part('检修平台与护栏')
for j in range(3):
    a=-.11+tau*j/3;d=R(a)
    v=d*1.286+Z*8.76
    tube(v-Z*.907,v+Z*.907,.046,silver)
    for h in (8.36,9.42):
        p=d*1.286+Z*h
        for i in sorted(range(4),key=lambda j:(corner(j,5)-p).length)[:2]:
            tube(corner(i,6 if h<9 else 7),p,.032,slate)
    radio(v,a,1.68,.346,.465)
    pipe([v-Z*.701,v-Z*.821,d*.475+Z*7.69,at(.257,0,7.88)],.026,rubber)
    part('扇区面板 '+str(j+1))
microwave(at(.643,0,5.97),.19,.806,1.05)
microwave(at(0,-.703,4.55),-1.51,.76,.821)
for j in range(4):tube(corner(j,7),Z*9.42,.033,silver)
tube(Z*9.42,Z*10.2,.062,orange,10,.045)
tube(Z*10.17,Z*11.164,.026,silver,8,.007)
tube(Z*9.89,Z*9.89+X*.19,.025,slate)
beacon(Z*9.89+X*.19)
part('微波鼓面天线与塔顶')

start('dish','偏馈卫星接收碟')
for i in (-1,1):
    for j in (-1,1):slab(at(-.18+.55*i,.57*j,0),.38,.38)
    box(at(-.18,.57*i,.266),1.42,.109,.078,slate)
    box(at(-.18+.48*i,0,.266),.109,1.207,.078,slate)
box((-.18,0,.333),.54,1.254,.097,silver)
tube((-.18,0,.38),(-.18,0,1.45),.112,slate,18)
for s in (-1,1):
    for j in (-1,1):tube((-.18+.48*s,.58*j,.304),(-.18,0,1.18),.032,silver)
for z in (.404,1.086,1.307):tube((-.18,0,z),(-.18,0,z+.052),.139,silver,18)
part('卫星碟 · 压重钢架')
theta=.605;D=X*cos(theta)+Z*sin(theta);up=D.cross(Y);o=at(.087,0,1.487)
def surf(r,a,h=0):return o+(Y*cos(a)+up*sin(a))*r+D*(.168*r*r+h)
for side in (-1,1):
    tube(at(-.18,.09*side,1.298),o-D*.082+Y*.16*side,.042,slate)
    tube(at(-.18,.09*side,1.146),surf(.37,pi*.5,-.044)+Y*.114*side,.036,silver)
    tube(at(-.18,.09*side,1.143),surf(.43,-pi*.5,-.048)+Y*.114*side,.024,silver)
    tube(at(-.18,.09*side,1.30),at(-.18,.178*side,1.30),.066,slate,12)
tube(o-D*.126,o-D*.021,.23,slate,20)
for j in range(9):
    a=tau*j/9
    pipe([surf(.185+.139*k,a,-.047) for k in range(7)],.024,ivory)
part('卫星碟 · 支承肋与调角机构')
n=64
for m,h in ((white,0),(ivory,-.034)):
    vs=[surf(.106*i,tau*j/n,h) for i in range(1,11) for j in range(n)]
    fs=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(9) for j in range(n)]
    fs+=[tuple(range(n))]
    add(vs,[f if h==0 else tuple(reversed(f)) for f in fs],m,len(fs))
hoop(o+D*(.168*1.06**2-.017),1.06,white,.024,n,Y,up)
hoop(o+D*(.168*1.06**2-.031),1.034,ivory,.016,n,Y,up)
part('卫星碟 · 抛物面反射板')
f=o+D*.916-up*.36
arm=f-D*.115-up*.085
for j in (-1,1):tube(surf(1.02,-.5*pi+j*.308,-.041),arm,.022,slate)
tube(f-D*.144,f+D*.117,.07,ivory,16)
tube(f-D*.18,f-D*.108,.094,white,18)
tube(f-D*.041,f-D*.012,.083,dark,18)
tube(f-D*.024,arm,.027,silver)
pipe([f+D*.085,f+D*.061-up*.143,arm,surf(1.021,-.192-pi*.5,-.034),surf(.543,-.192-pi*.5,-.067),(-.293,-.154,1.17),(-.30,-.11,.404),(-.43,-.21,.104),(-.18,0,.088)],.012,rubber)
part('卫星碟 · 馈源与引下线')

start('mast','楼顶三向收发桅杆')
slab(at(),.762,.762)
tube(Z*.222,Z*3.92,.094,silver,12,.052)
tube(Z*3.842,Z*4.444,.062,orange,12)
tube(Z*4.38,Z*5.147,.024,silver,8,.008)
beacon(at(.141,0,4.139));tube(at(0,0,4.152),at(.142,0,4.152),.023,silver)
for z in (.25,.814,1.86,2.214,3.89):tube(Z*z,Z*(z+.061),.111,slate,10)
for k in range(3):
    d=R(pi*.5+k*tau/3);p=d*1.33
    slab(p,.325,.325)
    tube(p+Z*.225,p+Z*.308,.042,slate)
    a=p+Z*.293;b=d*.067+Z*2.234
    tube(a,b,.011,dark,6)
    tube(a.lerp(b,.102),a.lerp(b,.206),.024,silver)
    tube(a.lerp(b,.508),a.lerp(b,.548),.019,orange)
for z in (.75,1.4,2.05,2.7):box((0,.097,z),.138,.115,.035,dark)
pipe([(0,0,.113),(.239,0,.357),(.19,.135,.479),(0,.116,.616),(0,.116,3.213)],.029,rubber)
part('收发桅杆 · 拉索与接地点')
for k in range(3):radio(Z*3.173,k*tau/3,1.21,.295,.485)
microwave(at(0,0,1.518),-.65,.538,.64)
part('收发桅杆 · 微波与三向天线')

for tag,c in prototypes.items():
    vs=[v.co for o in c.objects for v in o.data.vertices]
    r=max(hypot(p.x,p.y) for p in vs);h=max(p.z for p in vs);lo=min(p.z for p in vs)
    faces_count=sum(len(o.data.polygons) for o in c.objects)
    print('RADIO',tag,'r',round(r,3),'height',round(h,3),'bottom',lo,'faces',faces_count,flush=True)
    assert lo>=-1e-5 and r<=(2.8 if tag=='tower' else 1.65) and faces_count<20000
    c['radius_m']=r;c['height_m']=h
