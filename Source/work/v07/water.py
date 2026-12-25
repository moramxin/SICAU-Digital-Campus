"""Wenjiang rooftop water service. Three freestanding collection assets in local metres."""
import bpy
from mathutils import Vector as V
from math import pi, tau, sin, cos, radians
from random import Random

rand=Random(2143)
prototypes={}
mats={}
def finish_material(k,title,c,metal,rough,patina=0):
    m=bpy.data.materials.new('给排水 | '+title)
    if m.node_tree is None:m.use_nodes=True
    mats[k]=m
    t=m.node_tree;b=t.nodes.get('Principled BSDF')
    col=tuple((int(c[i:i+2],16)/255)**2.2 for i in [0,2,4])
    b.inputs['Base Color'].default_value=m.diffuse_color=col+(1.,)
    b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
    if not patina:return
    def node(typ,x,y):
        n=t.nodes.new('ShaderNode'+typ);n.location=(x,y);return n
    pos=node('TexCoord',-1260,240).outputs['Object']
    sc=node('VectorMath',-1030,240);sc.operation='MULTIPLY';sc.inputs[1].default_value=(4.18,4.18,.83);t.links.new(pos,sc.inputs[0])
    tex=node('TexNoise',-801,240);tex.inputs['Scale'].default_value=2.22;tex.inputs['Detail'].default_value=5.3;tex.inputs['Roughness'].default_value=.636;t.links.new(sc.outputs[0],tex.inputs[0])
    mask=node('MapRange',-568,202);mask.inputs[1].default_value=.39;mask.inputs[2].default_value=.69;t.links.new(tex.outputs['Fac'],mask.inputs[0])
    mix=node('MixRGB',-312,204);mix.label='水迹与氧化'
    mix.inputs[1].default_value=tuple(min(1,u*1.052) for u in col)+(1.,)
    mix.inputs[2].default_value=tuple(u*(1-patina*f) for u,f in zip(col,(.81,.89,1)))+(1.,)
    t.links.new(mask.outputs[0],mix.inputs[0]);t.links.new(mix.outputs[0],b.inputs['Base Color'])
    r=node('MapRange',-323,-50)
    r.inputs[3].default_value=rough*.88;r.inputs[4].default_value=rough+.175;t.links.new(mask.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Roughness'])
for args in [
 ('steel','冷轧不锈钢','B9C0BE',.74,.303,.31),
 ('tin','镀锌板','ACB4B5',.66,.35,.34),
 ('rim','抛光压边','D2D5CD',.76,.249),
 ('iron','角钢','546164',.52,.47,.36),
 ('seal','橡胶与密封垫','202B2F',.09,.76),
 ('base','泛碱混凝土','A29F94',.02,.82,.41),
 ('pipe','给水管漆','38777D',.22,.47,.3),
 ('blue','泵体烤漆','285579',.26,.369,.25),
 ('motor','电机铸铝','697D80',.57,.41),
 ('red','阀轮','B44638',.24,.47),
 ('brass','黄铜','B08C4F',.65,.372),
 ('white','控制箱','D3D1C6',.16,.51,.27),
 ('face','仪表盘','EEEBD5',.04,.51),
 ('light','指示灯','54B894',.14,.23),
 ('roof','檐口包边','4B6475',.46,.44,.31)
]:finish_material(*args)

X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def asset(key,title):
    global C
    C=bpy.data.collections.new('屋面原型 · '+title);prototypes[key]=C
verts=[];faces=[];slots={};ids=[];smooth=[]
def geom(vs,fs,mat,sm=False):
    base=len(verts);verts.extend(map(tuple,vs))
    faces.extend(tuple(base+i for i in f) for f in fs)
    ids.extend([slots.setdefault(mat,len(slots))]*len(fs));smooth.extend([sm]*len(fs))
def emit(name):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces)
    for k in slots:me.materials.append(mats[k])
    me.polygons.foreach_set('material_index',ids);me.polygons.foreach_set('use_smooth',smooth);me.update()
    C.objects.link(bpy.data.objects.new(name,me))
    verts.clear();faces.clear();slots.clear();ids.clear();smooth.clear()
def box(x,y,z,a,b,c,m):
    geom([(x+i*a/2,y+j*b/2,z+k*c/2) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
        [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def meshrows(rows,m,sm=False,loop=False):
    n=len(rows[0]);N=len(rows)
    geom([p for row in rows for p in row],[(j*n+i,j*n+(i+1)%n,((j+1)%N)*n+(i+1)%n,((j+1)%N)*n+i) for j in range(N if loop else N-1) for i in range(n)],m,sm)
def tube(pts,r,m,n=12,sm=True,loop=False):
    pts=list(map(V,pts));rows=[];x=None
    for i,p in enumerate(pts):
        a=p-pts[i-1] if i or loop else V((0,0,0))
        b=pts[(i+1)%len(pts)]-p if i+1<len(pts) or loop else V((0,0,0))
        d=(a.normalized()+b.normalized()).normalized()
        if x is None or abs(x.dot(d))>.99:x=d.orthogonal().normalized()
        else:x=(x-x.dot(d)*d).normalized()
        y=d.cross(x)
        rows.append([p+(x*cos(j*tau/n)+y*sin(j*tau/n))*r for j in range(n)])
    meshrows(rows,m,sm,loop)
    if not loop:
        geom(rows[0],[tuple(range(n-1,-1,-1))],m)
        geom(rows[-1],[tuple(range(n))],m)
def pipe(a,b,r,m='steel',n=12):tube([a,b],r,m,n,n>7)
def bend(pts,r,m='pipe',n=10):
    pts=list(map(V,pts));q=[pts[0]]
    for i in range(1,len(pts)-1):
        p=pts[i];a=pts[i-1]-p;b=pts[i+1]-p;h=min(1.92*r,a.length*.43,b.length*.43)
        u=p+a.normalized()*h;v=p+b.normalized()*h
        for k in range(6):
            t=k/5;q.append((1-t)**2*u+2*t*(1-t)*p+t*t*v)
    tube(q+[pts[-1]],r,m,n)
def cyl(x,y,l,h,r,m='steel',n=24):pipe((x,y,l),(x,y,h),r,m,n)
def ring(p,d,r,w,m,n=18):
    a=d.orthogonal().normalized();b=d.cross(a)
    tube([V(p)+r*(a*cos(i*tau/n)+b*sin(i*tau/n)) for i in range(n)],w,m,6,True,True)
def shell(x,y,rows,m,n=36):
    meshrows([[V((x+r*cos(j*tau/n),y+r*sin(j*tau/n),z)) for j in range(n)] for z,r in rows],m,True)
def valve(p,axis,r,up=Z):
    p=V(p);d=axis
    for s in (-1,1):
        a=p+d*s*1.91*r
        pipe(a-.024*d,a+.024*d,r*1.55,'iron',14)
        pipe(a-.009*d,a+.009*d,r*1.58,'seal',14)
        for j in range(6):
            b=a+1.31*r*(up*cos(tau*j/6)+d.cross(up)*sin(tau*j/6))
            pipe(b-d*.034,b+d*.034,.009,'rim',5)
    pipe(p-r*d,p+r*d,r*1.34,'blue',12)
    pipe(p,p+2*r*up,r*.83,'blue',12)
    top=p+up*3.9*r
    pipe(p+r*up,top+up*.027,.022,'brass',8)
    ring(top,up,r*1.57,.012,'red')
    for a in (0,pi/2):
        arm=(d*cos(a)+up.cross(d)*sin(a))*r*1.54
        pipe(top-arm,top+arm,.009,'red',6)
def gauge(x,y,z):
    cyl(x,y,z,z+.18,.014,'brass',8)
    pipe((x,y+.024,z+.18),(x,y-.021,z+.18),.073,'iron',18)
    pipe((x,y-.02,z+.18),(x,y-.026,z+.18),.058,'face',18)
    pipe((x-.007,y-.028,z+.167),(x+.032,y-.028,z+.219),.004,'red',5)
    for j in range(7):
        a=(j-3)*pi/5
        pipe((x+.043*sin(a),y-.028,z+.18+.043*cos(a)),(x+.053*sin(a),y-.028,z+.18+.053*cos(a)),.0024,'seal',4)
def hatch(x,y,z,r):
    cyl(x,y,z,z+.11,r,'iron',28);cyl(x,y,z+.1,z+.151,r+.026,'rim',28)
    for i in range(8):
        a=i*tau/8
        cyl(x+r*cos(a),y+r*sin(a),z+.15,z+.165,.018,'iron',6)
    bend([(x-.11,y,z+.15),(x-.11,y,z+.219),(x+.11,y,z+.219),(x+.11,y,z+.15)],.013,'iron',7)
def vent(x,y,z):
    cyl(x,y,z,z+.044,.10,'iron',16)
    bend([(x,y,z),(x,y,z+.302),(x+.23,y,z+.302),(x+.23,y,z+.155)],.056,'tin')
    cyl(x+.23,y,z+.149,z+.158,.042,'seal',12)
def motor(x,y,z,r,h):
    cyl(x,y,z,z+h,r,'motor')
    for j in range(14):
        a=j*tau/14
        cyl(x+r*cos(a),y+r*sin(a),z+.04,z+h-.03,.013,'iron',5)
    cyl(x,y,z+h-.047,z+h+.044,r*1.1,'blue')
    cyl(x,y,z+h+.044,z+h+.048,r*.82,'seal')
    for i in range(-2,3):box(x+i*r*.3,y,z+h+.051,.011,r*1.24,.009,'motor')
    box(x,y+r,z+h*.43,r*1.15,.1,.13,'iron')
def panel(p,u,v,w,h,m):
    d=u.cross(v);rows=[]
    for scale,offset,depth in [(1,0,0),(.947,0,.023),(.87,0,.024),(.72,.027,.071),(.56,.061,.108),(.18,.037,.134)]:
        rows.append([p+scale*(u*a*w/2+v*b*h/2)+d*(depth-(offset if a*b else 0.)) for a,b in [(-1,-1),(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0)]])
    meshrows(rows,m);geom(rows[-1],[tuple(range(8))],m)
    for a,b in [(-1,-1),(-1,1),(1,1),(1,-1)]:
        pin=p+.453*(a*w*u+b*h*v)
        pipe(pin+d*.021,pin+d*.039,.013,'iron',6)
asset('tank','组合钢板蓄水箱')
for i in range(5):
    x=(i-2)*1.03
    box(x,0,.105,.246,2.47,.21,'base')
    for z in (.226,.386):box(x,0,z,.188,2.382,.032,'iron')
    box(x,0,.31,.021,2.382,.149,'iron')
for y in (-1.06,1.06):box(0,y,.427,4.36,.106,.063,'iron')
box(0,0,1.515,4.194,2.194,2.11,'iron')
emit('钢板箱 · 基台与承重工字梁')
for side in (-1,1):
    for k in range(2):
        z=.46+1.055*(k+.5)
        for j in range(4):panel(V(((j-1.5)*1.05,side*1.1,z)),-side*X,Z,1.043,1.048,rand.choice(['steel','steel','tin']))
        for j in (-1,1):panel(V((side*2.1,.55*j,z)),side*Y,Z,1.093,1.048,'steel')
    for j in range(4):
        box((j-1.5)*1.05,side*.55,2.58,1.043,1.093,.048,'tin' if j%2==0 else 'steel')
        for s in (-1,1):
            box((j-1.5)*1.05,side*.55+s*.365,2.612,.81,.047,.029,'rim')
for x in (-2.09,2.09):
    for y in (-1.09,1.09):box(x,y,1.516,.055,.055,2.185,'rim')
hatch(-1.55,-.54,2.604,.315)
vent(1.39,.58,2.604)
emit('钢板箱 · 压筋板、检修口与通风弯管')
for side in (-1,1):
    x=-1.55+side*.239
    bend([(x,-1.43,.31),(x,-1.43,3.09),(x,-1.02,3.09),(x,-1.02,2.59)],.025,'tin')
    for z in (.46,1.516,2.57):pipe((x,-1.43,z),(x,-1.08,z),.021,'iron')
for i in range(9):pipe((-1.79,-1.43,.365+i*.272),(-1.31,-1.43,.365+i*.272),.02,'rim')
for sy in (-1,1):
    x=2.486*sy
    bend([(2.04*sy,.79,2.32),(x,.79,2.32),(x,.79,.23),(x,1.43,.23),(x,1.43,.04)],.078,'tin')
    for z in (.73,1.9):
        pipe((2.09*sy,.79,z),(x,.79,z),.02,'iron')
        cyl(x,.79,z-.038,z+.038,.087,'iron')
    cyl(x,1.43,.0,.099,.16,'base')
for side in (-1,1):
    x=side*.505
    bend([(x,-1.09,.772),(x,-1.559,.772),(2.43*side,-1.559,.772),(2.43*side,-1.559,.05)],.062,'pipe')
    valve((side*1.02,-1.559,.772),X,.062,-Y)
    gauge(side*1.83,-1.559,.772)
    cyl(2.43*side,-1.559,0,.123,.156,'base')
    for j in (1.29,2.02):
        box(j*side,-1.559,.362,.062,.062,.724,'iron')
        box(j*side,-1.559,.036,.154,.18,.072,'base')
        ring((j*side,-1.559,.772),X,.065,.011,'iron',10)
emit('钢板箱 · 双路进出水、阀轮和固定爬梯')

asset('round','并联环肋水桶')
for x,h in [(-.847,2.25),(.847,2.064)]:
    y=.318;r=.687
    box(x,y,.075,1.426,1.463,.15,'base')
    for s in (-1,1):
        box(x+s*.377,y,.242,.117,1.262,.188,'iron')
        box(x,y+s*.48,.342,1.187,.087,.078,'iron')
    cyl(x,y,.372,.424,r+.008,'iron',36)
    shell(x,y,[(.412,r-.021),(.43,r),(.491,r),(h-.08,r),(h,r-.019),(h+.092,.539),(h+.142,.28),(h+.146,.01)],'steel',40)
    for i in range(10):
        z=.492+(h-.569)*i/9
        ring((x,y,z),Z,r,.018,'rim' if i not in (2,7) else 'iron',32)
    hatch(x,y,h+.143,.23)
    vent(x-.483,y,h+.086)
    bend([(x,y+.64,h-.26),(x,1.184,h-.26),(x,1.184,.057)],.052,'tin')
    cyl(x,1.184,0,.102,.11,'iron',14)
    bend([(x,y-.62,.618),(x,-.756,.618),(x,-.756,.356)],.056)
    valve((x,-.756,.47),Z,.051,-Y)
    gauge(x,-.658,.618)
emit('双筒 · 环肋、封头和支墩')
bend([(-.847,-.756,.356),(-.847,-.756,.26),(.847,-.756,.26),(.847,-.756,.356)],.056)
box(0,-.884,.074,.661,.732,.148,'base')
box(0,-.84,.16,.513,.579,.032,'iron')
cyl(0,-.756,.175,.443,.177,'blue')
motor(0,-.756,.431,.125,.267)
bend([(0,-.82,.359),(0,-1.183,.359),(1.522,-1.183,.359),(1.522,-1.183,.06)],.047)
valve((.515,-1.183,.359),X,.047)
cyl(1.522,-1.183,0,.115,.115,'base')
emit('双筒 · 小型增压泵与总管')

asset('plant','变频增压机房')
box(0,0,.063,4.425,3.03,.126,'base')
for x in (-2.06,2.06):
    for y in (-1.376,1.376):
        box(x,y,.177,.231,.231,.102,'iron')
        box(x,y,1.485,.114,.114,2.595,'iron')
        pipe((x,y,2.176),(x*.717,y,2.704),.048,'iron',4)
    box(x,0,2.793,.125,3.155,.141,'iron')
    box(x,0,.459,.077,2.739,.071,'iron')
for y in (-1.376,-.45,.45,1.376):
    box(0,y,2.89,4.564,.081,.083,'tin')
box(0,0,2.943,4.68,3.315,.047,'roof')
for i in range(27):box((i-13)*.174,0,2.979,.033,3.296,.042,'tin')
for s in (-1,1):
    box(s*2.326,0,2.919,.065,3.369,.168,'roof')
    box(0,1.637*s,2.908,4.711,.068,.185,'roof')
box(0,1.394,1.47,4.03,.04,2.629,'tin')
for i in range(23):box((i-11)*.175,1.394,1.47,.037,.096,2.629,'steel')
for i in range(12):box(-2.061,0,.45+i*.185,.064,2.705,.153,'roof')
bend([(-2.197,1.469,2.87),(-2.197,1.469,.273),(-2.197,1.618,.273),(-2.197,1.618,.099)],.042,'tin')
emit('泵房 · 雨棚与百叶围护')
box(-.575,-.018,.215,2.48,1.331,.178,'iron')
for x in (-1.3,-.586,.128):
    box(x,-.013,.314,.548,.778,.09,'motor')
    cyl(x,0,.346,.586,.21,'blue')
    cyl(x,0,.568,1.18,.15,'steel')
    for z in (.579,.744,.906,1.067,1.17):cyl(x,0,z-.017,z+.017,.165,'iron')
    for i in range(4):
        a=i*pi/2+pi/4
        cyl(x+.158*cos(a),.158*sin(a),.575,1.187,.011,'rim',6)
    motor(x,0,1.178,.181,.418)
    pipe((x,-.843,.464),(x,.735,.464),.069,'pipe')
    valve((x,-.519,.464),Y,.065)
    gauge(x,-.711,.464)
    bend([(x,.719,.464),(x,.719,2.046),(x,.93,2.046)],.068,'pipe')
    valve((x,.719,1.364),Z,.065,-Y)
    bend([(x,.18,1.364),(x,.386,1.364),(x,.386,2.403),(1.66,.386,2.403)],.019,'seal',7)
bend([(-1.763,-.845,.14),(-1.763,-.845,.464),(.451,-.845,.464)],.087,'pipe')
bend([(-1.657,.936,2.046),(1.728,.936,2.046),(1.728,.936,.132)],.097,'pipe')
for x in (-1.71,.5,1.728):
    box(x,.977,1.998,.049,.774,.044,'iron')
    ring((x,.936,2.046),X,.102,.015,'rim')
for x in (-1.451,-.148):
    box(x,-.845,.26,.054,.084,.269,'iron');ring((x,-.845,.464),X,.092,.014,'iron',14)
emit('泵房 · 三机并联与上下集水器')
x=.948;y=.025
cyl(x,y,.126,.304,.341,'iron')
shell(x,y,[(.276,.204),(.352,.319),(.451,.367),(1.68,.367),(1.8,.327),(1.898,.203),(1.926,.021)],'red')
ring((x,y,1.069),Z,.368,.011,'iron',30)
hatch(x,y,1.916,.095)
bend([(.444,-.845,.464),(.946,-.845,.464),(.946,-.269,.464)],.068,'pipe')
gauge(.931,-.485,.464)
box(1.7,-.75,.213,.624,.491,.168,'iron')
box(1.7,-.75,1.058,.604,.445,1.541,'white')
box(1.7,-.978,1.064,.564,.029,1.443,'iron')
box(1.7,-.998,1.064,.545,.026,1.422,'white')
box(1.7,-1.019,1.471,.34,.036,.217,'seal')
box(1.7,-1.04,1.471,.272,.007,.141,'pipe')
for i in range(4):pipe((1.55+i*.1,-1.012,1.212),(1.55+i*.1,-1.046,1.212),.029,['light','brass','light','red'][i],10)
for i in range(6):box(1.7,-1.015,.484+i*.038,.361,.023,.012,'iron')
box(1.933,-1.036,1.011,.027,.055,.196,'iron')
box(1.7,-.75,1.831,.65,.486,.038,'iron')
bend([(1.704,-.75,1.809),(1.704,-.75,2.402),(1.704,.387,2.402),(1.612,.387,2.402)],.053,'iron')
emit('泵房 · 气囊稳压罐与自动控制柜')

for k,c in prototypes.items():
    dims={'tank':(5.8,3.8),'round':(3.8,2.8),'plant':(4.8,3.5)}[k]
    pts=[v.co[:] for ob in c.objects for v in ob.data.vertices]
    lo=list(map(min,zip(*pts)));hi=list(map(max,zip(*pts)))
    count=sum(len(ob.data.polygons) for ob in c.objects)
    print('ROOF WATER',k,count,'bbox',lo,hi,flush=True)
    assert abs(lo[2])<.0001 and all(max(abs(a),abs(b))<=d*.5 for a,b,d in zip(lo,hi,dims))
    assert count<30000
