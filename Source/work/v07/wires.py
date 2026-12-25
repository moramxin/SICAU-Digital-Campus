"""Service spurs behind canteen and teaching blocks, and on far kerb of Huimin Road.
The routes are illustrative street furniture, not a utility survey."""
import bpy, math
from math import *
from pathlib import Path
from mathutils import Vector as V, Matrix
exec((Path(__file__).resolve().parents[1]/'real'/'meshkit.py').read_text(encoding='utf8'))
s=bpy.context.scene
mats=bpy.data.materials
def center(p):return tuple((min(a)+max(a))/2 for a in zip(*p))
C=bpy.data.collections.new('街道 · 支路架空线与地埋接驳')
C['注']='支线、电箱、落线位置是环境布景。未依据配电图，不供施工参考。'
s.collection.children.link(C)
g=Geo()
def metal(name,col,rough=.48,metal=.37,weather=False):
    m=mats.new('支线 · '+name)
    if not m.node_tree:m.use_nodes=True
    t=m.node_tree
    b=t.nodes.get('Principled BSDF')
    c=tuple((int(col[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
    b.inputs['Base Color'].default_value=m.diffuse_color=c
    b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if weather:
        p=t.nodes.new('ShaderNodeNewGeometry');p.location=(-1260,30)
        a=t.nodes.new('ShaderNodeTexNoise');a.location=(-1010,30)
        a.inputs['Scale'].default_value=4.9;a.inputs['Detail'].default_value=5;a.inputs['Roughness'].default_value=.64
        t.links.new(p.outputs['Position'],a.inputs['Vector'])
        mn=t.nodes.new('ShaderNodeMixRGB');mn.location=(-610,180)
        mn.inputs[1].default_value=tuple(v*.47 for v in c[:3])+(1,)
        mn.inputs[2].default_value=tuple(v*1.45 for v in c[:3])+(1,)
        t.links.new(a.outputs[0],mn.inputs[0]);t.links.new(mn.outputs[0],b.inputs[0])
        bump=t.nodes.new('ShaderNodeBump');bump.location=(-474,-95)
        bump.inputs['Strength'].default_value=.4;bump.inputs['Distance'].default_value=.004
        t.links.new(a.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],b.inputs['Normal'])
    return m.name
cement=metal('预应力水泥','999889',.81,0,True)
porcelain=metal('瓷白釉','C3BFB1',.19,.09)
iron=metal('氧化铁件','5E615C',.62,.57,True)
strap=metal('镀锌抱箍','A1A39B',.42,.71)
old=metal('生铁','45413B',.68,.4)
black=metal('橡胶护套','272A2D',.67,.07)
dark=metal('机柜接缝','373E3B',.65,.21)
yellow=metal('旧黄标识','D5A841',.72,.03)
red=metal('封签','93382F',.43,.24)
blue=metal('编号牌','255678',.43,.26)
mint=metal('绿灰箱体','7A948B',.59,.37,True)
stone=metal('室外箱体','AFB5AB',.51,.36,True)
def frame(x,y,t):return Edge((x,y),(x+cos(t),y+sin(t)))
def loop(points,r,m,n=7):
    pts=[V(a) for a in points];vs=[];faces=[]
    for i,u in enumerate(pts):
        a=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        v=a.orthogonal().normalized() if i==0 else (v-a.dot(v)*a).normalized()
        w=a.cross(v)
        for j in range(n):vs.append(u+r*(v*cos(tau*j/n)+w*sin(tau*j/n)))
        if i:
            k=(i-1)*n
            faces.extend((k+j,k+(j+1)%n,k+n+(j+1)%n,k+j+n) for j in range(n))
    g.add(vs,faces,m)
def bez(ctrl,r,m,steps=12):
    a,b,c,d=[V(v) for v in ctrl]
    loop([a*(1-t)**3+b*(3*t*(1-t)**2)+c*(3*t*t*(1-t))+d*t**3 for t in [j/steps for j in range(steps+1)]],r,m)
def tri(e,x,y,z,r,m):
    # Painted warning symbol, stencil and four-corner plate.
    for rad,col,d in [(r,dark,0),(r*.83,yellow,.002)]:
        g.panel(e,[(x-.89*rad,z-.61*rad),(x+.89*rad,z-.61*rad),(x,z+.92*rad)],y+d,col)
    g.panel(e,[(x+a*r,z+b*r) for a,b in [(-.086,.41),(.107,.41),(.029,.067),(.146,.075),(-.067,-.405),(-.011,-.045),(-.155,-.05)]],y+.004,black)
def cabinet(centerpt,t,body=mint,h=1.28,width=1.29,low=.16):
    x,y,z=centerpt;e=frame(x,y,t)
    def slab(a,b,l,u,front,depth,m):g.strip(e,a,b,z+l,z+u,front,m,depth)
    def p(a,b,h):return e.p(a,b,h+z)
    u=width*.5
    slab(-u-.092,u+.092,-.103,low,.353,.706,cement)
    slab(-u-.045,u+.045,low,low+.045,.3,.60,iron)
    slab(-u,u,low+.045,h-.06,.242,.484,body)
    slab(-u-.027,u+.027,h-.047,h,.277,.554,body)
    slab(-u-.016,u+.016,h-.067,h-.047,.262,.524,dark)
    slab(-u+.024,u-.024,low+.071,h-.092,.253,.014,dark)
    for k in (-1,1):
        cx=k*(u-.019)*.5
        slab(cx-u*.5+.027,cx+u*.5-.027,low+.084,h-.105,.269,.019,body)
        for d in (.133,.205,.277,.349):
            slab(cx-u*.33,cx+u*.33,low+d,low+d+.019,.273,.012,dark)
            slab(cx-u*.33-.008,cx+u*.33+.008,low+d+.019,low+d+.034,.290,.024,body)
        for d in (low+.225,h-.234):
            g.pipe(p(k*(u-.04),.275,d-.047),p(k*(u-.04),.275,d+.047),.018,iron,n=8)
        slab(.054*k-.018,.054*k+.018,h*.57,h*.57+.125,.283,.019,dark)
        g.pipe(p(.054*k,.289,h*.57+.02),p(.054*k,.289,h*.57+.122),.012,strap)
        if k==1:tri(e,cx,.273,z+h-.29,.118,yellow)
        else:
            slab(cx-.098,cx+.098,h-.31,h-.19,.272,.006,iron)
            slab(cx-.088,cx+.088,h-.30,h-.20,.275,.006,porcelain)
            for j in range(4):slab(cx-.066,cx+(.03 if j==2 else .061),h-.28+j*.019,h-.277+j*.019,.277,.003,dark)
            g.pipe(p(cx-.123,.27,h-.16),p(cx-.123,.295,h-.16),.015,red,n=9)
    for side in [-1,1]:
        for i in range(9):
            a=h-.14-i*.038
            slab(u*side-.007,u*side+.007,a,a+.012,.143,.286,iron)
    # Short grounded protective bollards at both sides.
    for k in [-1,1]:
        x=k*(u+.22)
        for a,b,r,m in [(-.04,.047,.09,iron),(.046,.553,.053,dark),(.348,.399,.055,yellow),(.465,.516,.055,yellow),(.55,.571,.054,strap)]:
            g.pipe(p(x,.21,a),p(x,.21,b),r,m,n=12)
def peg(e,z,r,x=0,y=0):
    g.pipe(e.p(x,y,z-.016),e.p(x,y,z+.016),r,strap,n=16)
    for j in [-1,1]:
        g.strip(e,x+j*r-.027,x+j*r+.027,z-.014,z+.014,y+.019,iron,.038)
        g.pipe(e.p(x+j*r,y-.033,z),e.p(x+j*r,y+.031,z),.012,old,n=6)
def pole(e,z,H,k,last,name):
    def p(x,y,h):return e.p(x,y,z+h)
    def slab(a,b,l,u,front,depth,m):g.strip(e,a,b,z+l,z+u,front,m,depth)
    def pipe(a,b,r,m,top=None,n=10):g.pipe(p(*a),p(*b),r,m,top=top,n=n)
    def R(h):return .168-h*.077/H
    pipe((0,0,-.12),(0,0,H),.168,cement,top=.091,n=22)
    pipe((0,0,H),(0,0,H+.028),.098,iron,n=18)
    slab(-.264,.264,-.079,.087,.264,.528,cement)
    for i in range(6):
        a=.135+.154*i
        pipe((0,0,a),(0,0,a+.154),R(a)+.003,yellow if i%2 else dark,top=R(a+.154)+.003,n=22)
    for a in (1.214,1.472):
        peg(e,z+a,R(a)+.009)
    slab(-.113,.113,1.209,1.486,.183,.025,porcelain)
    slab(-.101,.101,1.22,1.475,.187,.005,blue)
    for i in range(6):
        for j in range(4):
            if (k*7+i*13+j*5)%8<5:
                a=-.091+i*.031;b=1.254+j*.046
                slab(a,a+.02,b,b+.029,.189,.003,porcelain)
    # Double angle crossarm, steel braces, porcelain pin insulators.
    h=H-.58
    for y in (.114,-.114):
        slab(-1.08,1.08,h-.108,h,y+.026,.052,iron)
        slab(-1.087,1.087,h-.023,h,y+.06,.12,strap)
    for off in (-1,1):
        pipe((off*.73,.08,h-.05),(off*.082,.077,h-.72),.033,iron,n=5)
        pipe((off*.73,-.08,h-.05),(off*.082,-.077,h-.72),.033,iron,n=5)
    for off in (-.913,-.343,.343,.913):
        pipe((off,0,h-.123),(off,0,h+.136),.027,old)
        pipe((off,0,h+.074),(off,0,h+.28),.042,porcelain)
        for a in [.094,.141,.188,.235]:
            pipe((off,0,h+a),(off,0,h+a+.03),.073,porcelain,.047,n=12)
        pipe((off,0,h+.259),(off,0,h+.299),.038,dark)
        slab(off-.061,off+.061,h-.029,h+.014,.154,.308,strap)
    for a in (h-.71,h-.064,h-1.157,h-1.53):
        peg(e,z+a,R(a)+.007)
    slab(-.482,.482,h-1.206,h-1.129,-.099,.052,iron)
    for off in (-.335,.335):
        pipe((off,-.13,h-1.145),(off,-.13,h-1.024),.04,dark)
    if k in (0,last):
        side=1 if k==0 else -1
        for i,off in enumerate((-.913,-.343,.343,.913)):
            targetx=-.076+.051*i
            bez([p(off,0,h+.298),p(off,-.63*side,h+.299),p(targetx,-.71*side,h-.45),p(targetx,-.22*side,h-.87)],.014,black)
            pipe((targetx,-.22*side,h-.87),(targetx,-.22*side,h-1.41),.014,black)
        # Surge box, clamped vertical down conduit and a low junction hatch.
        slab(-.21,.21,h-1.82,h-1.39,-.221*side+.115,.23,stone)
        pipe((0,-.208*side,h-1.82),(0,-.208*side,-.025),.056,iron)
        for y in (-.335,.335):
            bez([p(y,-.13,h-1.024),p(y,-.34,h-1.05),p(y*.43,-.41*side,h-1.25),p(0,-.224*side,h-1.514)],.013,black)
        for i in range(7):
            d=.41+i*(h-2.53)/6
            peg(e,z+d,R(d)+.006)
            slab(-.033,.033,d-.02,d+.02,-.133*side+.143,.286,strap)
        slab(-.237,.237,2.42,2.981,.328,.208,stone)
        slab(-.215,.215,2.44,2.956,.335,.01,dark)
        slab(-.208,.208,2.452,2.945,.339,.009,stone)
        tri(e,.02,.344,z+2.73,.134,yellow)
        slab(-.254,.254,2.974,3.016,.348,.256,iron)
        for j in range(4):slab(-.11,.11,2.502+j*.026,2.512+j*.026,.344,.008,dark)
        for j in [-1,1]:
            bez([p(j*.14,-.16,2.26),p(j*.29,-.19,2.1),p(j*.34,.17,2.12),p(j*.147,.186,2.432)],.021,black)
    if k==1:
        # Coiled reserve and fibre splice closure, fixed to the side arm.
        slab(-.58,-.20,h-1.44,h-1.349,-.117,.055,iron)
        for j in range(3):
            loop([p(-.431+.227*cos(tau*i/24),-.155-.024*j,h-1.603+.245*sin(tau*i/24)) for i in range(25)],.014,black)
        pipe((.231,-.13,h-1.13),(.231,-.13,h-1.535),.061,dark)
        for a in (1.17,1.25,1.46):
            pipe((.231,-.13,h-a),(.231,-.13,h-a-.023),.064,strap)
        bez([p(-.335,-.13,h-1.024),p(-.285,-.25,h-1.22),p(-.12,-.25,h-1.52),p(-.215,-.167,h-1.578)],.012,black)
    return g.finish('支线 · '+name+' · '+str(k+1).zfill(2),C,origin=p(0,0,0))
def spur(name,pts,H):
    dx=pts[-1][0]-pts[0][0];dy=pts[-1][1]-pts[0][1]
    t=atan2(dy,dx)
    axes=[frame(x,y,t+pi/2) for x,y,z in pts]
    kmax=len(pts)-1
    for k,e in enumerate(axes):
        pole(e,pts[k][2],H,k,kmax,name)
    for k,(e,f) in enumerate(zip(axes,axes[1:])):
        for i,a in enumerate([-.913,-.343,.343,.913,-.335,.335]):
            low=i>=4
            h=H-.58+(-1.024 if low else .298)
            d=-.13 if low else 0
            u=V(e.p(a,d,pts[k][2]+h));v=V(f.p(a,d,pts[k+1][2]+h))
            sag=(u-v).length*(.029 if low else .018)+.011*i
            loop([u.lerp(v,j/22)-V((0,0,4*sag*j/22*(1-j/22))) for j in range(23)],.021 if low else .016,black)
        g.finish('垂弧 · '+name+' · '+str(k+1).zfill(2),C)
    for k in [0,kmax]:
        sign=1 if k==0 else -1
        e=axes[k];z=pts[k][2]
        loc=e.p(0,1.224*sign,z)
        cabinet(loc,t+(0 if name=='后勤通道' else pi),body=stone if k else mint,h=1.42,width=1.237)
        g.finish('馈线箱 · '+name+' · '+str(k+1).zfill(2),C)
spur('惠民路外侧',[(33.57,y,.03) for y in (-43.,-13.,15.,44.)],9.72)
spur('实验楼支路',[(x,-227.32,.023) for x in (-299.,-265.,-244.8)],9.23)
rear=Edge((-337.,231.),(-235.,176.))
spur('后勤通道',[rear.p(i,-5.22,.062) for i in (4.,28.,54.)],9.59)
for name,pt,t,b in [('三教北',(-79.,-75.7,.023),pi,stone),('林荫路西',(-147.91,173.47,.026),pi/2,mint)]:
    cabinet(pt,t,b,h=1.237,width=1.13)
    g.finish('照明控制箱 · '+name,C,origin=pt)
print('POWER service spurs',len(C.objects),sum(len(o.data.polygons) for o in C.objects),'faces',flush=True)
