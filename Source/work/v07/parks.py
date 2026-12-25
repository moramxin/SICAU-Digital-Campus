"""Three planted courtyards on the V06 campus. Local dimensions in metres."""
from pathlib import Path
import bpy,random,numpy as np
from math import *
from mathutils import Vector as V,Matrix
exec((Path(__file__).resolve().parent.parent/'real/meshkit.py').read_text(encoding='utf8'))
def center(p):return tuple((min(a)+max(a))/2 for a in zip(*p))
R=random.Random(52847);u=R.uniform;pick=R.choice
s=bpy.context.scene;mats=bpy.data.materials
root=bpy.data.collections.new('游园 · 树下口袋公园');s.collection.children.link(root)
root['设计说明']='依据原地坪与步行路线设计，口袋公园为方案，不作实地记录。'
g=Geo()
def rgb(h):return tuple((int(h[i:i+2],16)/255.)**2.2 for i in (0,2,4))+(1.,)
def mat(k,h,wood=False,met=0.0,lamp=0.):
    m=mats.new('游园 · '+k);t=m.node_tree
    if not t:m.use_nodes=True;t=m.node_tree
    b=t.nodes.get('Principled BSDF')
    c=m.diffuse_color=b.inputs['Base Color'].default_value=rgb(h)
    b.inputs['Roughness'].default_value=.59 if not met else .42;b.inputs['Metallic'].default_value=met
    if lamp:b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=lamp
    if wood:
        pos=t.nodes.new('ShaderNodeNewGeometry');pos.location=(-1140,70)
        scale=t.nodes.new('ShaderNodeVectorMath');scale.location=(-940,70);scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(.72,17.,12.);t.links.new(pos.outputs['Position'],scale.inputs[0])
        ng=t.nodes.new('ShaderNodeTexNoise');ng.location=(-715,76);ng.inputs['Scale'].default_value=2.6;ng.inputs['Detail'].default_value=4.4
        t.links.new(scale.outputs[0],ng.inputs[0])
        mx=t.nodes.new('ShaderNodeMixRGB');mx.location=(-430,106)
        mx.inputs[1].default_value=tuple(v*.54 for v in c[:3])+(1,)
        mx.inputs[2].default_value=tuple(v*1.49 for v in c[:3])+(1,)
        t.links.new(ng.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[0],b.inputs[0])
        bm=t.nodes.new('ShaderNodeBump');bm.location=(-420,-134);bm.inputs['Strength'].default_value=.31;bm.inputs['Distance'].default_value=.002
        t.links.new(ng.outputs[0],bm.inputs['Height']);t.links.new(bm.outputs[0],b.inputs['Normal'])
    return m.name
wood=[mat('木作 '+str(i+1),h,True) for i,h in enumerate(('95623E','926144','8A5432','A87146','82533B'))]
steel=mat('氟碳灰','333D3D',False,.65)
brass=mat('黄铜','AA8660',False,.72)
light=mat('磨砂柱灯','F3DEA5',False,0,.84)
stone='lip';bg='mulch';paper=mat('笔记纸','EACDA5')
smallleaf=[mat('攀援新叶'+str(j),col) for j,col in enumerate(('536D32','445A32','334C26','64843E','849847'))]
pollen=[mat('花穗'+str(j),col) for j,col in enumerate(('DAB675','D0AF81','E0CA8E','BEC271'))]
def place(tag,ox,oy):
    global C,dx,dy
    dx=ox;dy=oy
    C=bpy.data.collections.new(tag);root.children.link(C)
def L(x,y,z):return (dx+x,dy+y,z)
def box(x,y,z,a,b,c,m):
    g.slab(dx+x-a/2,dy+y-b/2,dx+x+a/2,dy+y+b/2,z-c/2,z+c/2,m)
def rod(a,b,r,m,top=None,n=8):g.pipe(L(*a),L(*b),r,m,top,n)
def emit(k,bevel=0.):
    o=g.finish(k,C)
    if bevel:
        mod=o.modifiers.new('钝化棱角','BEVEL');mod.width=bevel;mod.segments=2;mod.limit_method='ANGLE'
    return o
def ring(x,y,r,Ri,z1,z2,m,a=0,b=tau,N=None,sy=1):
    N=N or max(4,ceil((b-a)*Ri/.195))
    # Annular strip, caps and both vertical faces, open centre.
    v=[];f=[]
    for i in range(N+1):
        t=a+(b-a)*i/N
        for k,h in [(r,z1),(Ri,z1),(Ri,z2),(r,z2)]:v.append(L(x+k*cos(t),y+k*sin(t)*sy,h))
        if i:
            o=4*(i-1)
            for j in range(4):
                j1=(j+1)%4
                f.append((o+j,o+j+4,o+j1+4,o+j1))
    f.extend([(0,1,2,3),(N*4+3,N*4+2,N*4+1,N*4)])
    g.add(v,f,m)
def disk(x,y,r,z1,z2,m,n=60):rod((x,y,z1),(x,y,z2),r,m,n=n)
def addplant(k,x,y,z,sc=1):
    o=obj('花境 · '+k,bpy.data.meshes[k],C,L(x,y,z));o.rotation_euler.z=u(-pi,pi)
    o.scale=(sc,u(.88,1.07)*sc,sc*u(.86,1.12));return o
def tree(k,x,y,z,sc):
    o=obj('庭荫 · '+k,None,C,L(x,y,z-.032));o.instance_type='COLLECTION'
    o.instance_collection=bpy.data.collections['近景 · 树冠形态 · '+k];o.empty_display_size=.26
    o.rotation_euler.z=u(-pi,pi);o.scale=(sc,sc*u(.91,1.05),sc*u(.98,1.12))
    for j in range(3):
        t=j*tau/3+.16
        rod((x+.69*cos(t),y+.69*sin(t),z),(x+.078*cos(t),y+.078*sin(t),z+1.47*sc),.030,wood[0],.024)
    disk(x,y,.123*sc,z+1.37*sc,z+1.45*sc,steel,16)
def tuft(x,y,z,k):
    # Narrow sprays of flowering grasses on the sunny edge.
    for i in range(10):
        r=u(.07,.28)*k;phi=i*2.4
        a,b=x+r*cos(phi),y+r*sin(phi);h=z+u(.27,.53)*k
        rod((x,y,z),(a,b,h),.004*k,smallleaf[0],.002*k,4)
        rod((a,b,h),(a+.05*cos(phi)*k,b+.05*sin(phi)*k,h+.108*k),.017*k,pick(pollen),.003*k,5)
def fill(x,y,r0,r1,a,b,z,kind):
    inner=(r1+r0)*.5;N=max(3,int((b-a)*inner/.64))
    for i in range(N):
        t=a+(.56+i+u(-.18,.18))*(b-a)/N
        r=u(inner-.18,inner+.19)
        addplant(pick(kind),x+r*cos(t),y+r*sin(t),z,u(.62,.97))
    for r0a in (max(.2,r0+.23),r1-.225):
        N=max(3,int((b-a)*r0a/.39))
        for i in range(N):
            t=a+(i+.5)*(b-a)/N;r=r0a+u(-.068,.068);a0=x+r*cos(t);b0=y+r*sin(t)
            addplant(pick(('沿阶草','沿阶草','肾蕨')),a0,b0,z,u(.61,1.06))
            if R.random()<.16:tuft(a0,b0,z,u(.78,1.04))
def lamp(x,y,z):
    box(x,y,z+.033,.195,.195,.066,steel)
    box(x,y,z+.29,.113,.113,.465,steel)
    box(x,y,z+.577,.11,.11,.112,light);box(x,y,z+.66,.14,.14,.058,steel)
    for h in (.54,.579,.618):box(x,y,z+h,.134,.134,.01,steel)
    for i in (-1,1):
        for j in (-1,1):disk(x+i*.073,y+j*.073,.009,z+.064,z+.075,brass,6)
def stand(n,x,y,z,yaw,sc=1.):
    o=obj('游园 · 交谈',None,C,L(x,y,z));o.instance_type='COLLECTION';o.empty_display_size=.12
    o.instance_collection=bpy.data.collections['人物原型 · 等候 · %02d'%n];o.rotation_euler.z=yaw-pi/2;o.scale=(sc,)*3
def seated(n,x,y,z,yaw,shift=0):
    # Re-pose the students in a seated position using calf, knee and thigh loops, retaining shoes and bags.
    co=bpy.data.collections['人物原型 · 等候 · %02d'%n]
    ob=max(co.objects,key=lambda a:len(a.data.vertices));m=ob.data
    xyz=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',xyz);v=xyz.reshape((-1,3))
    for side in range(2):
        leg=v[side*234:(side+1)*234]
        shoe_y=(.066 if side else -.066)
        foot=.401+shift+shoe_y*.63
        leg[:124,1]+=foot-shoe_y
        for j,sy,sz,ang in [(124,foot,.129,0),(134,foot,.158,0),(144,(foot+.402)*.5,.278,0),(154,.405,.414,.08),
                           (164,.399,.46,.335),(174,.389,.499,.81),(184,.399,.46,.335),(194,.389,.499,.81),
                           (204,.24,.509,1.32),(214,.049,.511,1.54),(224,-.024,.51,1.55)]:
            w=leg[j:j+10];d=w[:,1]-w[:,1].mean()
            w[:,1]=sy+cos(ang)*d;w[:,2]=sz+sin(ang)*d
    torso=v[468:]
    oldz=torso[:,2].copy();torso[:,2]-=.411
    torso[:,1]+=.1*np.maximum(0,oldz-.905)
    # Raise hanging wrists forwards to rest above the thighs.
    arms=torso[-364:]
    for it in (0,1):
        a=arms[it*182:(it+1)*182]
        if a[-35:,2].mean()<.52:
            a[-75:,1]+=.187;a[-75:,2]+=.119
            a[-132:-126,1]+=.187;a[-132:-126,2]+=.119
    me=bpy.data.meshes.new('小坐 · '+str(n));me.from_pydata(v.tolist(),[],[tuple(f.vertices) for f in m.polygons])
    for ma in m.materials:me.materials.append(ma)
    mi=np.empty(len(me.polygons),'i');m.polygons.foreach_get('material_index',mi);me.polygons.foreach_set('material_index',mi)
    me.polygons.foreach_set('use_smooth',np.ones(len(mi),bool));me.update()
    o=obj('小坐 · 林下',me,C,L(x,y,z));o.rotation_euler.z=yaw-pi/2
def curvebench(x,y,r,a,b,z):
    # Radially cut, spaced wood battens atop two dark metal trimmers.
    for rr in (r-.165,r+.165):ring(x,y,rr-.025,rr+.025,z+.339,z+.403,steel,a,b)
    n=max(2,ceil((b-a)*r/1.15))
    for j in range(n+1):
        t=a+(.05+.90*j/n)*(b-a)
        for rr in (r-.16,r+.16):
            cx=x+rr*cos(t);cy=y+rr*sin(t);disk(cx,cy,.035,z+.015,z+.36,steel,8)
            disk(cx,cy,.069,z,z+.035,steel,8)
    n=ceil(r*(b-a)/.098)
    for j in range(n):
        t=a+(b-a)*(j+.5)/n
        q=(b-a)/n*.446
        ring(x,y,r-.26,r+.26,z+.402,z+.452,pick(wood),t-q,t+q,1)
        for rr in (r-.165,r+.165):
            disk(x+rr*cos(t),y+rr*sin(t),.006,z+.451,z+.454,steel,6)
def gardenarc(x,y,r,R,a,b,z,h=.38):
    ring(x,y,r,R,z-.024,z+h-.048,stone,a,b)
    ring(x,y,r+.132,R-.131,z+h-.057,z+h-.03,bg,a,b)
    for rr in (r,R-.148):
        count=max(2,ceil((b-a)*rr/.68))
        for j in range(count):
            ring(x,y,rr,rr+.148,z+h-.05,z+h,stone,a+j*(b-a)/count+.001,b-(count-j-1)*(b-a)/count-.001,4)
def closedbed(x,y,r,h):
    disk(x,y,r,.018,h-.047,stone);disk(x,y,r-.123,h-.052,h-.025,bg)
    ring(x,y,r-.13,r+.011,h-.05,h,stone)
def bench(x,y,w,z):
    for side in [-1,1]:
        q=x+(w*.5-.23)*side
        for r in [-.17,.17]:
            box(q,y+r,z+.175,.081,.065,.375,steel)
            box(q,y+r,z+.019,.15,.125,.038,steel)
        box(q,y,z+.372,.083,.5,.062,steel)
    for i in range(5):box(x,y+(i-2)*.102,z+.427,w,.094,.05,pick(wood))
def book(x,y,z):
    box(x,y,z+.012,.242,.175,.023,paper)
    box(x,y,z+.027,.247,.179,.005,steel)
    box(x-.046,y,z+.031,.021,.17,.004,brass)
    disk(x+.28,y,.037,z,z+.145,paper,12);disk(x+.28,y,.042,z+.145,z+.159,steel,12)
def path(x1,y1,x2,y2,w,z):
    e=Edge((dx+x1,dy+y1),(dx+x2,dy+y2));g.strip(e,0,e.w,-.022,z,w*.5,'stone',w)
    for side in (-1,1):g.strip(e,0,e.w,-.02,z+.003,side*w*.5+.061,stone,.122)
# A. A narrow lane from the tree-lined avenue joins a cut-through beside the lecture hall.
place('01 · 一教 / 桂荫转角',-120.2,129.5)
path(-4.80,0,-.5,0,2.7,.042);path(0,.56,0,4.31,2.3,.042)
disk(0,0,3.26,-.01,.049,'stone')
for a,b in [(radians(113),radians(152)),(radians(209),radians(320)),(radians(-29),radians(65))]:
    gardenarc(0,0,3.08,4.46,a,b,.024,.284)
    fill(0,0,3.21,4.33,a,b,.264,('木绣球','海桐','山茶','海桐'))
curvebench(0,0,2.7,3.86,5.27,.049)
curvebench(0,0,2.7,-.33,.73,.049)
for a in (2.25,4.06,5.34,.206):
    tree(pick(['榉树','香樟1','银杏']),3.82*cos(a),3.82*sin(a),.281,u(.53,.72))
for a in (2.61,3.718,.989):lamp(3.15*cos(a),3.15*sin(a),.29)
emit('一教 · 道口弧形花境与拼木环座')
for num,t in [(8,4.19),(24,4.58),(62,.323)]:seated(num,2.71*cos(t),2.71*sin(t),.049,t+pi)
stand(13,.75,1.26,.049,-1.06,.96)
# B. A raised reading bay buffered by the original trees along the avenue.
place('02 · 四教 / 林下书台',-117.04,170.76)
box(0,0,.037,7.23,5.29,.054,steel)
for j in range(37):box(0,(j-18)*.142,.082,7.186,.136,.041,pick(wood))
for j in (-1,1):
    for k in range(3):box(j*(3.63+.118*k),0,.076-.023*k,.12,2.94,.049,stone)
for x,y,r,typ in [(-3.88,-2.55,1.12,'银杏'),(-3.67,2.55,1.28,'香樟2'),(3.81,2.73,1.2,'榉树'),(3.92,-2.62,1.02,'香樟3')]:
    closedbed(x,y,r,.39);tree(typ,x,y,.376,u(.54,.69));fill(x,y,.16,r-.14,0,tau,.359,('映山红','山茶','木绣球'))
for y in (-3.17,3.17):
    box(0,y,.169,5.9,1.05,.299,stone);box(0,y,.324,5.68,.85,.036,bg)
    for i in range(9):addplant(pick(('红叶石楠','映山红','海桐')),i*.626-2.5,y,.337,u(.7,1.15))
    for i in range(14):addplant(pick(('沿阶草','肾蕨')),i*.4-2.6,y-.29,.34,u(.63,.89))
for x in (-1.69,1.69):
    for y in (-1.81,1.81):
        bench(x,y,2.55,.103)
        q=y-copysign(.74,y)
        for i in (-.74,.74):
            box(x+i,q,.459,.091,.347,.71,steel)
            box(x+i,q,.12,.28,.472,.04,steel)
        for i in range(4):box(x,q+(i-1.5)*.124,.846,2.16,.118,.057,pick(wood))
        if x*y<0:book(x,q,.875)
for j in (-1,1):
    for i in (-1,1):lamp(i*3.38,j*1.52,.105)
emit('四教 · 林下书桌与防腐木平台')
for n,x,y in [(5,-1.82,1.81),(12,-.99,1.81),(43,1.79,-1.81),(29,2.6,-1.81),(7,1.87,1.81)]:
    seated(n,x,y,.103,-copysign(pi/2,y))
# C. Small vine arbour with open sight lines under the lamps.
place('03 · 教学间庭 / 藤廊花岛',-74.,137.6)
for side in (-1,1):
    x=side*6.83
    closedbed(x,0,2.19,.387)
    tree('香樟1' if side<0 else '榉树',x,.11,.37,.798)
    fill(x,0,.52,2.07,0,tau,.363,('海桐','山茶','木绣球','映山红'))
    addplant('溪石',x+.48,.08,.37,.6)
    addplant('肾蕨',x-.4,.22,.367,.8)
    curvebench(x,0,2.53,-2.52,-.59,.023)
    curvebench(x,0,2.53,.54,2.36,.023)
    for j in (-1,1):lamp(x+side*2.36,j*.77,.023)
for side in (-1,1):
    for i in (-1,0,1):
        x=i*3.49;y=side*1.57
        box(x,y,.186,.347,.346,.336,stone)
        box(x,y,1.628,.145,.148,2.85,steel)
        box(x,y,.387,.202,.202,.083,brass)
        box(x,y,2.859,.318,.314,.119,steel)
        for j in (-1,1):
            rod((x,y,2.37),(x+j*.58,y,2.93),.041,steel,n=6)
    for k in (-1,1):
        box(0,side*1.57+k*.105,3.016,8.62,.085,.231,wood[2])
    for k in (-1,1):bench(k*1.705,side*1.34,2.69,.023)
for i in range(32):box((i-15.5)*.267,0,3.206,.083,4.45,.168,pick(wood))
emit('藤廊 · 木格栅、钢柱和坐凳',.006)
for i in (-1,0,1):
    for j in (-1,1):
        x=3.49*i;y=1.57*j
        for k in range(2):
            pts=[(x+.145*cos(.52*n+pi*k),y+.145*sin(.52*n+pi*k),.38+.148*n) for n in range(21)]
            for n in range(1,22):
                pts.append((x+.091*n*(2*k-1)+.12*sin(.6*n),y+.39*sin(n*.42)-j*n*.031,3.322+.032*cos(n*.92)))
            for n,(p0,p1) in enumerate(zip(pts,pts[1:])):
                rod(p0,p1,.013 if n<19 else .008,pick(smallleaf),n=5)
                if n<4:continue
                for l in range(2 if n<19 else 7):
                    a=u(0,tau);r=u(.061,.146)
                    v=V((cos(a),sin(a),u(-.61,.52)))*r
                    w=V((-sin(a),cos(a),.11))*.053
                    p=V(L(*p0))+v*(l//2)*.41
                    g.add([p,p+.49*v-w,p+v,p+.49*v+w,p+.59*v+V((0,0,.018))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],pick(smallleaf))
emit('藤廊 · 缠绕藤本与枝叶')
for n,x,y in [(60,-1.85,1.34),(14,-2.61,1.34),(9,.99,-1.34),(25,2.38,1.34)]:seated(n,x,y,.023,-copysign(pi/2,y))
for n,x,y,q in [(44,-.65,-2.69,-.69),(11,.184,-3.08,2.761),(39,6.45,3.29,1.87)]:stand(n,x,y,.023,q,u(.947,1.055))
print('PARKS READY',[(c.name,len(c.objects)) for c in root.children],len(root.all_objects),'objects',sum(len(o.data.polygons) for o in root.all_objects if o.type=='MESH'),'faces with linked meshes',flush=True)
