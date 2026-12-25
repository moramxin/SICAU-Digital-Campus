"""Add a companion scene for rooftop and street inspection without changing the 14-shot edit."""
from mathutils import Vector as V
import bpy,sys,ast,json,csv
from pathlib import Path
D=Path(__file__).resolve().parent
O=Path(bpy.data.filepath).parent
(O/'QA').mkdir(exist_ok=True)
(O/'work').mkdir(exist_ok=True)
def literal(filename,var):
    for n in ast.parse((D/filename).read_text(encoding='utf8')).body:
        if isinstance(n,ast.Assign) and any(getattr(t,'id','')==var for t in n.targets):return ast.literal_eval(n.value)
views=literal('inserts.py','views')
spots=[q for q in literal('catalog.py','pics') if q[0].startswith('D')]
main=bpy.context.scene
assert len(spots)==23 and main.frame_current==443
sec=main.copy();sec.name='02  |  楼顶与地面细部  ·  23 个机位'
sec.use_fake_user=True
sec.timeline_markers.clear()
sec.world=main.world.copy();sec.world.animation_data_clear()
sec.world.mist_settings.start=16;sec.world.mist_settings.depth=1100
for effect in sec.compositor_effects:
    effect.node_group=effect.node_group.copy()
    for n in effect.node_group.nodes:
        if n.type=='R_LAYERS':n.scene=sec
        if n.type=='R_LAYERS':print('RELINKED',effect.node_group.name,n.scene.name,flush=True)
for effect in main.compositor_effects:
    for n in effect.node_group.nodes:
        if n.type=='R_LAYERS':assert n.scene is None or n.scene==main
# Single-frame catalogue. Animation stays on the main timeline.
sec.frame_start=433;sec.frame_end=455
sec.render.use_stamp_filename=False
sec.render.use_motion_blur=False;sec.render.resolution_percentage=100
sec.render.image_settings.media_type='IMAGE';sec.render.image_settings.file_format='PNG';sec.render.image_settings.color_mode='RGB'
sec.render.filepath='//CameraStudy/V07-'
co=bpy.data.collections.new('取景 · 屋面、生活阳台、连廊与林下空间')
sec.collection.children.link(co)
rows=[]
for j,(code,bid,cat,title,desc) in enumerate(spots):
    ref,eye,aim,focal,stop=views[int(code[1:])-1]
    cam=bpy.data.cameras.new(code+'  '+title)
    ob=bpy.data.objects.new(cam.name,cam);co.objects.link(ob);ob.location=eye
    vec=V(aim)-V(eye);ob.rotation_euler=vec.to_track_quat('-Z','Y').to_euler()
    cam.lens=focal;cam.clip_start=.065;cam.clip_end=5300;cam.dof.use_dof=True;cam.dof.focus_distance=vec.length;cam.dof.aperture_fstop=stop;cam.dof.aperture_blades=8
    ob['photo_frame']=ref;ob['subject']=str(bid);ob['code']=code
    mark=sec.timeline_markers.new(code+'  '+title,frame=433+j);mark.camera=ob
    if j==0:sec.camera=ob
    rows.append((433+j,code,title,ref,focal,stop,*eye,*aim))
with (O/'QA/细节机位.csv').open('w',encoding='utf-8-sig',newline='') as file:
    w=csv.writer(file);w.writerow('巡览帧 取景编号 场景 原动效取样帧 焦距mm 光圈 X Y Z 注视X 注视Y 注视Z'.split());w.writerows(rows)
sec.frame_set(433);main.frame_set(443)
assert len(main.timeline_markers)>=14 and len([m for m in main.timeline_markers if m.camera])==14
assert len([m for m in sec.timeline_markers if m.camera])==23
assert main.render.use_motion_blur and main.render.resolution_percentage==50 and main.render.image_settings.media_type=='VIDEO'
assert sec.camera.name.startswith('D02')
assert all(x.name in sec.objects for x in main.objects)
assert bpy.context.scene==main
sec['说明']='使用左右方向键切换 433 – 455 帧的独立静态检查机位。漫游仍在原场景中。'
note=bpy.data.texts['00 · 雾晨  |  阅读说明']
note.write('\n\n从顶部场景列表选择「02  |  楼顶与地面细部」，在 433 – 455 帧逐帧查看 23 处特写。每个镜头对应 QA/细节机位.csv，与主场景共享几何体。静帧原图使用各自的原动效取样帧，行人、风动与雾可能不同。\n')
for x in ('inserts','inspection','catalog','preview','validate'):
    bpy.data.texts.new('V07 · '+x+'.py').write((D/(x+'.py')).read_text(encoding='utf8'))
bpy.context.preferences.filepaths.save_version=0
print('Main / second scene',main.name,sec.name,len(main.objects),len(sec.objects),main.frame_current,sec.frame_current,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(O/'work/WithAtlas.blend'),compress=True,relative_remap=False)
