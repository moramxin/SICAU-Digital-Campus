"""Field-mounted condensers, split line sets and roof plant for the 54 modeled campus footprints.
Fits existing slab elevations and utility bays. Designed fittings, not a utility survey.
All new objects follow their existing building parents. No external assets are required.
"""
from pathlib import Path
from math import *
from mathutils import Vector as V
import bpy,random
def center(p):return tuple((min(t)+max(t))*.5 for t in zip(*p))
def area(p):return sum(x*v-y*u for (x,y),(u,v) in zip(p,p[1:]+p[:1]))*.5
exec((Path(__file__).resolve().parent.parent/'real'/'meshkit.py').read_text(encoding='utf8'))
sc=bpy.context.scene
C=bpy.data.collections.new('V07 · 楼宇机电与冷凝系统')
sc.collection.children.link(C)
mats=bpy.data.materials
for nam,col,met,rough in [
 ('旧瓷白','C7C5B8',.19,.56),('机房灰','A6ABA9',.29,.46),('旧暖灰','B4AB96',.22,.6),('银白','D9D9D1',.22,.48),
 ('换热翅片','2B3A40',.42,.54),('护网','7C8485',.52,.52),('铝箔','9EA19B',.5,.33),('网内遮蔽','141E20',.12,.77),
 ('支架','6B6F68',.58,.41),('绝热套','D6D1BF',.03,.71),('暗锈','714938',.21,.84),('插座','597A88',.09,.44),('铭牌','365469',.16,.49),('警标','D6902A',.03,.6)]:
    m=mats.new('机电 · '+nam)
    if m.node_tree is None:m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    m.diffuse_color=b.inputs[0].default_value=tuple((int(col[k:k+2],16)/255.)**2.2 for k in (0,2,4))+(1,)
    b.inputs['Metallic'].default_value=met;b.inputs['Roughness'].default_value=rough
def M(k):return '机电 · '+k
def box(x,y,z,l,w,h,key):
    g.strip(E,x-l/2,x+l/2,z-h/2,z+h/2,y+w/2,M(key),w)
def line(pts,r,mat,n=6):
    for a,b in zip(pts,pts[1:]):g.pipe(E.p(*a),E.p(*b),r,M(mat),n=n)
def hoop(x,y,z,r,dr,n,mat,flat=False,filled=False):
    vertices=[];fs=[]
    for j in range(n):
        a=tau*j/n;c=cos(a);s=sin(a)
        for u in (r-dr,r):vertices.append(E.p(x+u*c,y-u*s if flat else y,z if flat else z+u*s))
        k=2*j;fs.append((k,k+1,(k+3)%(2*n),(k+2)%(2*n)))
    if filled:fs.append(tuple(range(0,2*n,2)))
    g.add(vertices,fs,M(mat))
def fan(x,y,z,r,flat=False,n=16):
    def p(a,R,d):
        u=cos(a)*R;v=sin(a)*R
        return E.p(x+u,y-v if flat else y+d,z+d if flat else z+v)
    def ring(depth,R,width,mat,fill=False):
        hoop(x,y if flat else y+depth,z+depth if flat else z,R,width,n,mat,flat,fill)
    ring(.003,r,.018,'网内遮蔽',True)
    for k in range(5):
        a=k*tau/5
        pts=[p(a+t,q*r,.006) for t,q in ((0,.08),(.16,.68),(.59,.89),(1.05,.78),(.56,.36))]
        g.add(pts,[(0,1,2,3,4)],M('护网'))
    ring(.007,r*.194,.013,'换热翅片',True)
    ring(.009,r*.993,.017,'护网')
    ring(.011,r*.715,.008,'换热翅片')
    ring(.011,r*.444,.008,'换热翅片')
    for j in range(5):
        a=pi*j/5
        pts=[p(a+ang,q*r,.015) for ang,q in ((-.018,1),(.018,1),(-.018,-1),(.018,-1))]
        g.add(pts,[(0,1,2,3)],M('机房灰'))
    ring(.017,r*.14,.007,'机房灰',True)
def condenser(z,dep,old,variant,near):
    # Old apartment bays have an existing louvred box 44 cm deep. Enclose this as the back casing.
    front=.504 if old else dep+.386
    mat=['旧瓷白','机房灰','旧暖灰','银白'][variant]
    mid=(front+.048)/2
    box(0,mid,z+.273,.815,front-.048,.546,mat)
    box(0,mid,z+.546,.853,front-.026,.031,mat)
    box(.25,front+.007,z+.271,.014,.009,.486,'护网')
    box(.331,front+.009,z+.413,.108,.011,.055,'铭牌')
    box(.331,front+.016,z+.418,.074,.006,.009,'银白')
    box(.328,front+.007,z+.354,.089,.01,.027,'警标')
    box(-.411,mid,z+.286,.012,.27,.39,'换热翅片')
    for j in range(4):box(-.42,mid,z+.141+j*.097,.012,.27,.016,mat)
    fan(-.091,front,z+.273,.232,n=20 if near else 12)
    for sx in [-.30,.30]:
        box(sx,mid,z-.024,.057,front+.051,.046,'支架')
        if not old:
            box(sx,dep-.027,z+.058,.056,dep+.077,.161,'支架')
        if near:box(sx,front-.043,z+.001,.042,.055,.028,'暗锈')
    # Refrigerant sleeve and a dark power return to the vertical line set.
    line([(.385,front-.15,z+.244),(.481,front-.15,z+.244),(.543,front-.17,z+.173),(.553,dep-.022,z+.087)],.025,'绝热套',5)
    if near:
        line([(.388,front-.211,z+.326),(.481,front-.212,z+.28),(.504,dep+.035,z+.204),(.59,dep-.023,z+.222)],.012,'换热翅片',5)
def stack(step,n,dep,old,variant,near):
    end=(n-1)*step+.74
    line([(.553,dep-.022,-.086),(.553,dep-.022,end),(.553,.007,end+.082)],.036,'绝热套',7)
    line([(.596,dep-.018,-.071),(.596,dep-.018,end),(.596,.005,end+.061)],.014,'换热翅片',5)
    for j in range(n):
        z=j*step
        condenser(z,dep,old,variant if j%4!=1 else (variant+1)%4,near)
        box(.56,dep*.5,z+.429,.122,dep+.062,.036,'支架')
        if j:box(.557,dep*.5,z-step*.446,.117,dep+.057,.034,'支架')
def drain(baseH,dep,warm):
    colour='旧暖灰' if warm else '机房灰'
    line([(0,.03,.04),(0,dep,.14),(0,dep,baseH-.24),(0,dep-.03,baseH-.1),(0,.02,baseH-.031)],.062,colour)
    n=max(2,round(baseH/2.9))
    for i in range(n+1):
        z=.37+(baseH-.9)*i/n
        box(0,dep/2,z,.07,dep,.052,'支架')
        line([(0,dep,z-.025),(0,dep,z+.038)],.073,'护网',7)
    box(0,dep-.04,baseH-.232,.265,.224,.22,'旧瓷白')
    line([(0,dep,.07),(0,dep,.815)],.067,'支架')
def plant(variant):
    for u in (-1.12,0,1.12):
        box(u,0,.098,1.04,1.43,.196,'机房灰')
        box(u,0,.806,.938,1.26,1.22,['旧瓷白','银白','机房灰'][variant])
        box(u,0,1.418,.978,1.306,.066,'银白')
        fan(u,0,1.453,.429,True,24)
        for side in (1,-1):
            box(u,side*.636,.849,.814,.023,.873,'换热翅片')
            for k in range(12):box(u,side*.667,.471+.071*k,.842,.045,.032,'护网')
            box(u-.281,side*.644,1.343,.165,.032,.05,'铭牌')
        for d in [-.076,.076]:
            line([(u+.32,d-.583,.46),(u+.32,d-.706,.46),(u+.362,d-.712,.321),(u+.362,d-.712,.226)],.026,'绝热套',5)
    for d in (.72,.798):line([(-1.62,-d,.215),(1.689,-d,.215),(1.689,.379,.215),(1.689,.379,.018)],.035,'铝箔',7)
    for x in [-1.6,-.524,.524,1.6]:
        box(x,-.733,.11,.084,.291,.22,'支架')
def booth():
    box(0,.12,1.67,.66,.28,.93,'机房灰')
    box(0,.274,1.67,.587,.035,.857,'银白')
    box(0,.126,2.16,.738,.374,.069,'旧瓷白')
    for k in range(5):box(0,.302,1.409+.057*k,.494,.027,.024,'护网')
    box(-.21,.318,1.847,.054,.052,.173,'支架')
    box(.077,.303,1.865,.23,.022,.124,'警标')
    for x in (-.14,.14):line([(x,.17,1.24),(x,.17,.52),(x,.177,.03)],.038,'护网')
def shape(key,fn,*args):
    global g
    if key in blocks:return blocks[key]
    g=Geo();fn(*args)
    me=bpy.data.meshes.new('机电 · '+str(key))
    me.from_pydata(g.v,[],g.f)
    for m in g.slots:me.materials.append(mats[m])
    me.polygons.foreach_set('material_index',g.mi);me.update()
    assert not me.validate(),key
    blocks[key]=me
    return me
def place(label,mesh,e,x,dist,z):
    o=obj(label+' | '+bid,mesh,C,e.p(x,dist,z),parent)
    o.rotation_euler.z=atan2(e.s,e.c)
    return o
def footprint(name):
    m=bpy.data.objects[bid+' | '+name]
    return [tuple((m.matrix_world@v.co).xy) for v in list(m.data.vertices)[:len(m.data.vertices)//2]]
def clear_roof(e,x,d,z):
    for u in (-1.87,0,1.87):
        for v in (-.93,0,.93):
            pt=V(e.p(x+u,d+v,z+12.))
            hit,co,_,_,ob,_=sc.ray_cast(dg,pt,V((0,0,-1)),distance=12.06)
            if not hit or abs(co.z-z)>.041:return False
    return True
def roof(p,z,group_count):
    made=[]
    for e in sorted(edges(p),key=lambda x:-x.w):
        if e.w<8.4:continue
        for f in (.38,.62,.26,.75,.51):
            a=e.w*f
            pt=V(e.p(a,-2.052,z))
            if not (3.2<a<e.w-3.2) or any((pt-prev).length<5.9 for prev in made):continue
            if not clear_roof(e,a,-2.052,z):continue
            r=R.randrange(3)
            place('屋面机组',shape(('屋面机柜',r),plant,r),e,a,-2.052,z)
            made.append(pt)
            if len(made)>=group_count:return len(made)
    return len(made)
def pipes(e,x,bottom,h,depth=.389):
    global drains
    h=round(h,3)
    warm=R.random()<.23
    mesh=shape(('雨落管',h,depth,warm),drain,h,depth,warm)
    place('雨水斗及管箍',mesh,e,x,0.,bottom)
    drains+=1
def bank(e,u,start,step,count,dep,old=False,near=False):
    global units,stacks
    step=round(step,4)
    k=R.randrange(4)
    me=shape(('分体机',step,count,dep,old,k,near),stack,step,count,dep,old,k,near)
    place('室外机与冷凝立管',me,e,u,0.,start)
    units+=count;stacks+=1
def room_edge(e,depth=.465,top=None):
    # Recessed concrete cores between punched window bays.
    if e.w<5:return
    n=max(1,round(e.w/4))
    for j in range(1,n,max(1,n//2)):
        bank(e,j*e.w/n,base+first+.422,step,nfl-1,depth,False,True)
    pipes(e,.472,base+.02,(top or H)-.04,depth+.074)
def flats(poly):
    fac='教师' in title
    for e in edges(poly):
        if e.w<7.05:continue
        n=max(1,round(e.w/(3.15 if fac else 3.65)))
        w=e.w/n
        if w<2.54:continue
        bays=[]
        for i in range(n):
            if (fac or yblock) and (i%3==1 or i==n-2):continue
            if not fac and not yblock and i%4!=0:continue
            # The modeled even-numbered non-balcony bays have a shallow pre-existing casing.
            if i%2==0:bays.append(i)
        if len(bays)>3:bays=bays[::2]
        for j in bays:
            if j==0 and e.w<11 and R.random()<.28:continue
            bank(e,j*w+.47,base+first+.134,step,nfl-1,.341,True,False)
        if e.w>15 or (e.w>10.2 and R.random()<.45):
            pipes(e,e.w-.087,base+.12,H-.15,.392)
def service(poly):
    eligible=sorted((e for e in edges(poly) if e.w>5.3),key=lambda e:-e.w)
    if not eligible:return
    for e in eligible[:2]:
        n=max(1,round(e.w/4.45));w=e.w/n
        if w>2.6:
            for j in ([0,n-1] if n>4 else [0]):
                bank(e,(j+.5)*w,base+first+.16,step,nfl-1,.278,False,True)
        pipes(e,.225,base+.15,H-.15,.31)
def spectator():
    # Eaves downpipes using the six concrete canopy posts of the stand, above the upper seating row.
    def local(u,v):return (-50.12+.483*v-.875*u,348.58+.875*v+.483*u)
    for j in [50,74,98]:
        for s in [j,j+23]:
            e=Edge(local(13,s),local(13,s-1))
            pipes(e,0.,base+6.1,8.88,.556)
            if s==j:
                global boxes
                place('看台 · 遮雨设备箱',shape(('配电箱',),booth),e,0.,.461,base+7.67)
                boxes+=1
blocks={}
parents={x.name:x for x in sc.objects if 'height_m' in x and 'floors' in x and x.get('id')==x.name}
assert len(parents)==54
dg=bpy.context.evaluated_depsgraph_get()
records={}
for bid,parent in sorted(parents.items()):
    R=random.Random('HVAC_0719_'+bid)
    base=parent.location.z
    title=parent['name_cn'];step=parent['typical_m'];first=parent['first_m'];nfl=parent['floors'];H=parent['height_m']
    yblock=bid in ('W932406946','W932406947','W932406948')
    units=stacks=drains=roofcount=boxes=0
    if '公寓' in title:
        p=footprint('主体');flats(p)
    elif bid=='STAND':spectator()
    elif bid in ('LIB','WHEAT','SCI','HALL'):
        body={'LIB':'中庭','SCI':'凸出体','WHEAT':'主体','HALL':'大跨屋面'}[bid]
        p=footprint(body)
        roofcount=roof(p,base+H+{'SCI':2.11,'HALL':2}.get(bid,0),2)
        if bid=='HALL':
            for e in edges(footprint('主体')):
                if e.w>40:pipes(e,.595,base+.1,H-.15,.73)
        if bid=='SCI':
            for e in edges(p)[1:3]:
                _,y=e.xy(.596,.327)
                low=base+1.20+(H-1)*(y-91.7)/159
                pipes(e,.596,low,base+H+2.08-low,.327)
        if bid=='LIB':
            e=edges(footprint('北馆'))[1];pipes(e,1.,base+.03,(base+H)*.65-base-.055,.325)
    elif bid in ('FOOD','RICE','VET'):
        p=footprint('主体')
        roofcount=roof(p,base+H,3 if bid=='FOOD' else 1)
        if bid=='FOOD':
            for e in edges(p):
                pipes(e,2.1,base+.03,H-.035,.82)
        else:service(p)
    elif bid.startswith('B'):
        name={'B01':'北翼','B02':'北侧高层','B03':'南侧主楼','B05':'北翼','B06':'南侧退台','B07':'西康楼 · 弧形高层'}.get(bid,'主体')
        p=footprint(name);es=edges(p)
        roofcount=roof(p,base+H,2)
        if bid=='B01':
            room_edge(es[1],.32);room_edge(es[3],.32)
        elif bid=='B02':
            room_edge(es[3],.37);pipes(es[2],12.,base+.1,H-.11,.743)
        elif bid=='B03':room_edge(es[3],.326);room_edge(es[5],.326)
        elif bid.startswith('B04'):
            for e in (es[1],es[-1]):
                if e.w<24:room_edge(e,.355)
                else:
                    n=round(e.w/4.45)
                    for j in range(1,n,max(1,n//3)):
                        bank(e,j*e.w/n,base+first+.156,step,nfl-1,.543,False,True)
                    pipes(e,.66,base+.12,H-.17,.541)
        elif bid=='B05':
            for e in [es[2],es[1]]:
                n=round(e.w/4.45)
                for j in range(1,n,max(1,n//3)):
                    bank(e,j*e.w/n,base+first+.12,step,nfl-1,.485,False,True)
                pipes(e,.62,base+.1,H-.11,.81)
        elif bid=='B06':
            for e in [edges(footprint('围合裙楼'))[2],edges(footprint('围合裙楼'))[9]]:
                n=max(2,round(e.w/4))
                bank(e,e.w/n,base+first+.29,step,3,.422,False,True)
                pipes(e,.51,base+.1,16.68,.526)
        elif bid=='B07':
            for e in es[34:37]:room_edge(e,.332)
    else:service(footprint('主体'))
    records[bid]={'hvac_units':units,'hvac_stacks':stacks,'hvac_roof':roofcount,'hvac_downpipes':drains,'hvac_cases':boxes}
    for k,v in records[bid].items():parent[k]=v
    print('MEP',bid,title,'wall',units,'banks',stacks,'roof',roofcount,'downpipes',drains,'cabinets',boxes,flush=True)
totals={k:sum(p[k] for p in records.values()) for k in records['LIB']}
for k,v in totals.items():C[k]=v
C['说明']='独立外机、支架、冷凝立管、雨水斗和屋面机柜按楼体和现有开间布置。屋面计数为三联机组数。作为外观设计补充，设备型号及实际位置未经核实。'
print('MEP TOTAL',totals,'objects',len(C.objects),'mesh faces',sum(len(m.polygons) for m in blocks.values()),'drawn',sum(len(o.data.polygons) for o in C.objects),flush=True)
assert all(sum(x.values())>0 for x in records.values())
