"""14 editorial beats. Independent NLA strips control each dolly and its gaze."""
from pathlib import Path
import math,bpy
from mathutils import Vector as V
D=Path(__file__).parent
s=bpy.context.scene; r=s.render
s.timeline_markers.clear()
old=bpy.data.collections.get('01  |  温江晨光 · 40 s')
if old:old.hide_render=old.hide_viewport=True
def collection(n,c):
    o=bpy.data.collections.new(n);c.children.link(o);return o
rig=collection('00  |  晨曦 · 导演版  NLA',s.collection)
def obj(n,d,c):
    o=bpy.data.objects.new(n,d);c.objects.link(o);return o
def rail(o,path,name,c,a,b,timing):
    d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.resolution_u=56;d.path_duration=b-a
    sp=d.splines.new('BEZIER');sp.bezier_points.add(len(path)-1)
    for k,p in zip(sp.bezier_points,path):
        k.co=p;k.handle_left_type=k.handle_right_type='AUTO'
    cu=obj(name,d,c);cu.show_in_front=True;cu.hide_render=True
    con=o.constraints.new('FOLLOW_PATH');con.target=cu;con.use_fixed_location=True;con.name='贝塞尔 · 行程'
    # Tangent speeds are in mean dolly speeds. Cubic Hermite segments preserve velocity.
    for j,(_,y) in enumerate(timing):
        con.offset_factor=y;con.keyframe_insert('offset_factor',frame=a+(b-a)*j/4)
    ad=o.animation_data;ac=ad.action;ac.name=name+' · 时序';slot=ad.action_slot
    for f in ac.layers[0].strips[0].channelbag(slot).fcurves:
        for key,(slope,y) in zip(f.keyframe_points,timing):
            x=key.co.x;key.interpolation='BEZIER';key.handle_left_type=key.handle_right_type='FREE'
            key.handle_left=(x-(b-a)/12,y-slope/12);key.handle_right=(x+(b-a)/12,y+slope/12)
    ad.action=None;tr=ad.nla_tracks.new();tr.name=name
    st=tr.strips.new(name,a,ac);st.action_slot=slot;st.extrapolation='HOLD';st.blend_type='REPLACE'
timings={
    'build':[(.32,0),(.65,.13),(.94,.32),(1.27,.586),(2.02,1)],
    'float':[(.48,0),(1.04,.186),(1.37,.5),(1.04,.814),(.48,1)],
    'land':[(1.78,0),(1.17,.382),(.98,.65),(.69,.865),(.37,1)],
    'rush':[(.5,0),(.91,.17),(1.92,.515),(.86,.855),(.41,1)],
    'slide':[(.77,0),(1.06,.227),(1.19,.51),(1.06,.794),(.54,1)]}
shots=[
('01a · 平原初光',1,96,32,0,80,910,2300,'build',[(920,-48,871),(875,-1,812),(816,64,747),(753,106,669)],[(-106,221,8),(-110,208,8),(-109,187,9)]),
('01b · 校园中轴',97,144,41,0,9,156,1510,'land',[(197,-52,114),(178,-37,104),(159,-22,94)],[(-87,24,7),(-80,14,7),(-75,4,7)]),
('02a · 惠民路',145,198,24,.027,.21,15,1020,'slide',[(21.5,-10,2.09),(20.5,-6,2.07),(19.6,-1.2,2.08)],[(-1,-1.2,2.16),(-1,-.2,2.14),(-1,1,2.2)]),
('02b · 越门而入',199,288,22,.054,.28,32,1200,'rush',[(19.53,-1.13,2.096),(15,-.22,2.85),(4,1,5.4),(-10,1.1,6.3),(-28,.6,5.4),(-46,-.4,4.25)],[(-18,2.71,2.32),(-47,1,6.3),(-85,2,10),(-114,6,19.6)]),
('03a · 一教',289,336,29,.063,.4,42,1210,'slide',[(-19,41,7),(-26,38,6.1),(-35,34.2,5.1)],[(-70,93,10),(-74,92,10),(-79,93,10)]),
('03b · 二教',337,384,29,.078,.5,50,1260,'float',[(-38,-20,9.7),(-40,-29,9),(-43,-37,8.2)],[(-108,20,15),(-109,19,15),(-112,16,15.5)]),
('03c · 三教',385,432,27,.037,.48,46,1420,'build',[(-40,-23,7),(-33,-31,6),(-24,-42,5)],[(-80,-95,11),(-73,-95,10),(-63,-95,9)]),
('04a · 连廊',433,514,20,.05,.19,16,980,'rush',[(-76,193,3.2),(-88,193.2,2.64),(-99,193.24,2.23),(-108,193.1,2.24),(-117,192.4,2.6),(-126,191.1,3.6)],[(-109,193.4,4.8),(-123,193,3.18),(-137,191,3.68),(-155,182,7.3),(-166,166,12.2)]),
('04b · 图书馆',515,576,23,.08,.32,32,1130,'land',[(-128,76,4.8),(-132,79,4.18),(-136,83,3.1),(-139,88,2.54)],[(-182,126,9),(-179,127,9.2),(-173,128,10.6)]),
('05a · 实验庭院',577,648,22,0,6,86,1570,'float',[(-143,-241,60),(-153,-230,54),(-165,-220,49),(-176,-209,43)],[(-269,-211,13),(-272,-213,12),(-275,-217,12)]),
('05b · 西康楼与麦立方',649,720,32,0,5,103,1510,'slide',[(-156,-280,57),(-141,-292,53),(-119,-302,49),(-100,-309,43)],[(-22,-193,27),(-16,-192,28),(-11,-191,29)]),
('06a · 跑道',721,786,27,0,4,50,1420,'build',[(113,399,53),(98,386,47),(82,374,39),(66,364,30)],[(26,390,2),(17,392,3),(1,397,5)]),
('06b · 林荫路',787,840,28,.031,.24,18,1050,'land',[(-140.7,127,2.9),(-140.3,139,2.7),(-140.4,151,2.59),(-140.64,162,3.1)],[(-139,176,3.05),(-139.8,191,3.56),(-140.6,212,4.2)]),
('07 · 远望',841,960,29,0,80,720,2360,'land',[(716,492,448),(756,456,524),(816,432,614),(883,389,716)],[(-106,339,13),(-105,311,8),(-114,282,5)])]
s.world.animation_data_clear()
for n,a,b,lens,shift,clip,start,depth,curve,pts,aim in shots:
    c=collection(n,rig)
    cd=bpy.data.cameras.new(n);cam=obj('CINE '+n,cd,c);cd.lens=lens;cd.clip_start=clip;cd.clip_end=5700;cd.shift_y=shift
    target=obj('注视 '+n,None,c)
    rail(cam,pts,'移动 '+n,c,a,b,timings[curve]);rail(target,aim,'摇移 '+n,c,a,b,timings[curve])
    tr=cam.constraints.new('TRACK_TO');tr.target=target;tr.track_axis='TRACK_NEGATIVE_Z';tr.up_axis='UP_Y'
    cd.dof.use_dof=True;cd.dof.focus_object=target;cd.dof.aperture_fstop=1.85 if clip<1 else 5.6;cd.dof.aperture_blades=9
    if a==199:
        for fr,mm,sh in [(199,24,.027),(231,22,.054)]:
            cd.lens=mm;cd.shift_y=sh;cd.keyframe_insert("lens",frame=fr);cd.keyframe_insert("shift_y",frame=fr)
        cd.dof.focus_object=None
        for f,d in [(199,17),(217,10),(234,40),(258,92),(288,71)]:
            cd.dof.focus_distance=d;cd.dof.keyframe_insert('focus_distance',frame=f)
    s.timeline_markers.new(n,frame=a).camera=cam
    if a==1:s.camera=cam
    m=s.world.mist_settings
    for f in (a,b):
        m.start=start;m.depth=depth
        for attr in ['start','depth']:m.keyframe_insert(attr,frame=f)
s.frame_set(1);r.use_motion_blur=True;r.motion_blur_shutter=.365
s.eevee.motion_blur_max=31
s.eevee.taa_render_samples=24;s.eevee.shadow_ray_count=2
s.eevee.fast_gi_distance=4.6;s.eevee.fast_gi_thickness_near=.4;s.eevee.fast_gi_quality=.6
s.eevee.ray_tracing_options.screen_trace_quality=.63
s.view_settings.exposure=.045
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.59
light=bpy.data.objects['日光'];light.data.energy=6.85;light.data.color=(1,.794,.555);light.data.angle=math.radians(2.9)
t=s.compositor_effects[0].node_group
t.nodes['薄雾浓度'].inputs[1].default_value=.48
t.nodes['暖光柔晕'].inputs['Strength'].default_value=.167
t.nodes['暖光柔晕'].inputs['Threshold'].default_value=1.2
# Cool low values slightly and let late highlights stay warm.
cg=t.nodes.new('CompositorNodeCurveRGB');cg.location=(80,-340);cg.label='晨曦 · 分色'
for j,xy in enumerate([[(.105,.092),(.63,.659)],[(.17,.17),(.65,.662)],[(.0,.007),(.11,.118),(.68,.661)],[(.18,.177),(.73,.745)]]):
    for x,y in xy:
        if x:cg.mapping.curves[j].points.new(x,y)
        else:cg.mapping.curves[j].points[0].location=(0,y)
cg.mapping.update()
t.links.new(t.nodes['暖光柔晕'].outputs[0],cg.inputs['Image']);t.links.new(cg.outputs[0],t.nodes['片尾渐隐'].inputs[6])
print('CINEMA',len(shots),flush=True)
