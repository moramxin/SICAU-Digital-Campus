"""Apartment glazing and lived-in balconies. Keyed to the existing V06 utility bays."""
from pathlib import Path
from math import *
from mathutils import Vector as V
import bpy,random
def center(p):return tuple((min(t)+max(t))*.5 for t in zip(*p))
def area(p):return sum(x*v-y*u for (x,y),(u,v) in zip(p,p[1:]+p[:1]))*.5
exec((Path(__file__).resolve().parent.parent/'real'/'meshkit.py').read_text(encoding='utf8'))
sc=bpy.context.scene;mats=bpy.data.materials
C=bpy.data.collections.new('V07 · 公寓反射玻璃、帘与生活阳台')
sc.collection.children.link(C)
glasses={}
for k in ['g0','g1','g2','g3','g4','g5','glass']:
    m=mats['B04 · '+k].copy();m.name='公寓 · 天光反射 '+k
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Emission Strength'].default_value=.245
    b.inputs['Coat Weight'].default_value=.178
    glasses[k]=m
drapes=[]
for i,(a,b) in enumerate([('9C9484','665F56'),('688692','414E5C'),('BCBEAC','787F76'),('83978D','536560'),('BBB5AC','686F77')]):
    m=glasses['g5'].copy();m.name='公寓 · 窗纱 '+str(i);drapes.append(m.name)
    nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
    def node(k,x,y):
        n=nt.nodes.new('ShaderNode'+k);n.location=x,y;return n
    def rgb(h):return tuple((int(h[k:k+2],16)/255.)**2.2 for k in (0,2,4))+(1.,)
    m.diffuse_color=rgb(a)
    geo=node('NewGeometry',-1370,-740)
    v=node('VectorMath',-1120,-742);v.operation='DOT_PRODUCT'
    nt.links.new(geo.outputs['Position'],v.inputs[0]);v.inputs[1].default_value=(38.,52.,.19)
    w=node('Math',-912,-731);w.operation='SINE';nt.links.new(v.outputs['Value'],w.inputs[0])
    p=node('Math',-693,-733);p.operation='MULTIPLY_ADD';nt.links.new(w.outputs[0],p.inputs[0]);p.inputs[1].default_value=.45;p.inputs[2].default_value=.5
    n=node('MixRGB',-480,-737);n.inputs[1].default_value=rgb(a);n.inputs[2].default_value=rgb(b);nt.links.new(p.outputs[0],n.inputs[0])
    q=node('MixRGB',-221,-730);q.inputs[0].default_value=.52;nt.links.new(bs.inputs[0].links[0].from_socket,q.inputs[1]);nt.links.new(n.outputs[0],q.inputs[2]);nt.links.new(q.outputs[0],bs.inputs[0])
    bs.inputs['Emission Strength'].default_value=.207
for name,h in [('盆陶','79543C'),('土','352E25'),('浅棕','AF936C'),('棉麻','D8CDB6'),('丹宁','365272'),('雪青','91809B'),('墨绿','4C7567'),('浅灰','B3B6BB'),('愈蓝','718B99')]:
    m=mats.new('阳台 · '+name)
    if m.node_tree is None:m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF');b.inputs[0].default_value=m.diffuse_color=rgb(h);b.inputs['Roughness'].default_value=.81
def pot(x,d,z):
    r=U(.118,.168)
    for a,b,u,v,m in [(0,.195,.7,1,'盆陶'),(.19,.225,1.08,1.08,'盆陶'),(.218,.232,.86,.85,'土')]:
        g.pipe(e.p(x,d,z+a),e.p(x,d,z+b),r*u,'阳台 · '+m,r*v,n=8)
    for i in range(9):
        ang=i*2.4;w=U(.14,.315);h=U(.36,.62)
        mid=V(e.p(x+cos(ang)*w*.52,d+sin(ang)*w*.52,z+h))
        side=V(e.p(-sin(ang)*.062,cos(ang)*.062,0))-V(e.p(0,0,0))
        g.add([e.p(x,d,z+.194),mid-side,mid+V((0,0,.03)),mid+side,e.p(x+cos(ang)*w,d+sin(ang)*w,z+h-.049)],[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],'greenery'+str(R.randint(1,6)))
def hanging(a,b,l,h,dep):
    z=h-U(.39,.62);d=dep-.348
    g.pipe(e.p(a+.12,d,z),e.p(b-.12,d,z),.021,'silver',n=6)
    count=R.choice([1,2,3])
    for j in range(count):
        x=a+.56+(b-a-1.12)*(j+.22)/(count-.57) if count>1 else (a+b)*.5
        w=U(.176,.246);drop=U(.52,.87)
        mat='阳台 · '+R.choice(['棉麻','丹宁','雪青','墨绿','浅灰','愈蓝'])
        g.pipe(e.p(x,d,z),e.p(x,d,z-.097),.012,'steel',n=4)
        for sign in (-1,1):g.pipe(e.p(x,d,z-.092),e.p(x+sign*w,d,z-.173),.009,'阳台 · 浅棕',n=4)
        vs=[]
        for k in range(6):
            u=x-w+k*w*.4;t=abs(k-2.5)/2.5
            vs.extend([e.p(u,d,z-.098-t*.072),e.p(u,d+.047*sin(k*2.18),z-drop+.021*cos(k))])
        g.add(vs,[(k,k+1,k+3,k+2) for k in range(0,10,2)],mat)
def panes(a,b,l,h,d,nt,bal):
    global curtain_count,sash_count
    pitch=(b-a)/nt
    if R.random()<.535:
        split=R.choice([1,-1]);t=R.choice(drapes);k=U(.18,.87)
        x0,x1=(a,a+k*(b-a)) if split==1 else (b-k*(b-a),b)
        if R.random()<.13:x0,x1=a,b
        for j in range(nt):
            low=max(a+j*pitch+.033,x0);high=min(a+(j+1)*pitch-.033,x1)
            if high-low<.059:continue
            g.panel(e,[(low,l+.043),(high,l+.043),(high,h-.045),(low,h-.045)],d+.036,t)
            curtain_count+=1
    if R.random()<.56:
        z=h-U(.351,.544)
        g.strip(e,a,b,z-.023,z+.023,d+.071,'silver',.065)
        if R.random()<.19:
            j=R.randrange(nt);u=a+j*pitch+.038;v=u+pitch-.076
            vs=[e.p(u,d+.25,z),e.p(v,d+.25,z),e.p(v,d+.082,h-.025),e.p(u,d+.082,h-.025)]
            g.add(vs,[(0,1,2,3)],glasses['g1'].name)
            for i in [0,1,3]:g.pipe(vs[i],vs[(i+1)%4],.020,'silver',n=4)
            sash_count+=1
    if not bal and R.random()<.48:
        j=R.choice([0,nt-1]);u=a+j*pitch
        g.strip(e,u+.04,u+pitch-.04,l+.034,h-.042,d+.049,'night',.004)
        g.strip(e,u+.03,u+pitch-.03,l,l+.065,d+.1,'silver',.074)
g=Geo();curtain_count=sash_count=hanging_count=plant_count=0
homes={o.name:o for o in sc.objects if 'height_m' in o and '公寓' in o.get('name_cn','')}
for k,p in sorted(homes.items()):
    R=random.Random('WJ-Residence-'+k);U=R.uniform
    for ob in p.children:
        if ob.type!='MESH' or ' · 主体 · ' not in ob.name or not ob.name.endswith('F'):continue
        for slot in ob.material_slots:
            if slot.material and slot.material.name in glasses:
                key=slot.material.name;slot.link='OBJECT';slot.material=glasses[key]
    base=p.location.z;first=p['first_m'];step=p['typical_m'];n=p['floors']
    o=bpy.data.objects[k+' | 主体'];poly=[tuple((o.matrix_world@v.co).xy) for v in list(o.data.vertices)[:len(o.data.vertices)//2]]
    yblock=k in ['W932406946','W932406947','W932406948']
    teacher='教师' in p['name_cn']
    for e in edges(poly):
        if e.w<2.5 or yblock and e.w<7:continue
        nb=max(1,round(e.w/(3.15 if teacher else 3.65)));s=e.w/nb
        for fl in range(n):
            l=base if fl==0 else base+first+step*(fl-1);h=l+(first if not fl else step)
            for j in range(nb):
                a=j*s;b=a+s;u=(a+b)/2
                if not fl and abs(u-e.w/2)<4.2:continue
                bal=fl>0 and e.w>6.3 and ((j%3==1 or j==nb-2) if teacher or yblock else j%4!=0)
                if bal:
                    dep=1.05 if teacher or yblock else 1.32
                    panes(a+.34,b-.34,l+.15,h-.48,.071,3,True)
                    if R.random()<(.094 if teacher else .145):
                        hanging(a,b,l,h,dep);hanging_count+=1
                    elif R.random()<(.177 if teacher else .068):
                        x=R.choice([a+.51,b-.51]);pot(x,dep-.34,l+.16);plant_count+=1
                        if R.random()<.48:pot(x+(.42 if x<u else -.42),dep-.35,l+.16);plant_count+=1
                else:
                    half=min(1.28,s*.3)
                    panes(u-half,u+half,l+(h-l)*.275,h-.58,.08,2 if s<3.3 else 3,False)
    ob=g.finish('公寓窗组 · '+k,C,p)
print('WINDOWS',len(homes),'residences',curtain_count,'curtained panes',sash_count,'vents',hanging_count,'laundry',plant_count,'pot plants',sum(len(o.data.polygons) for o in C.objects),'faces',flush=True)
