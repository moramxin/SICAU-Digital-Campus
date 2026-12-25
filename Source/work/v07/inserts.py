"""Photographic survey from auxiliary cameras. The movie cameras and animation are unchanged."""
from pathlib import Path
from mathutils import Vector as V
import bpy,sys
S=bpy.context.scene;r=S.render;D=Path(__file__).resolve().parent
O=Path(__file__).resolve().parents[3]
args=sys.argv[sys.argv.index('--')+1:]
full='full' in args
op=O/('Details' if full else 'work/photos');op.mkdir(exist_ok=True,parents=True)
# frame, eye, aim, focal length, f-number
views=[
(681,(48.3,-202.6,77.1),(23.5,-179.8,62.35),37,4),
(681,(39,-207,67.35),(25,-180,63.8),36,4),
(681,(43,-176,68.6),(25,-179,60.8),42,4),
(623,(-256,-167,45.7),(-276,-146,36.85),33,5),
(623,(-267.9,-159.42,38.74),(-276.54,-146.3,34.6),42,4),
(309,(-55.8,99.8,39.7),(-61.6,113.6,33.23),33,4.6),
(380,(-119.23,6.41,55.68),(-133.56,20.57,45.51),34,5),
(620,(62.6,179.4,34.7),(32,194,22.62),32,4.8),
(681,(-42.5,-203,30.4),(-55.75,-184.5,18),39,4.3),
(433,(-119.43,170.94,10.5),(-109.39,173.8,8.5),35,4),
(751,(-237.08,412.11,14),(-247.29,414.29,12),28,3.2),
(751,(29.74,573.03,23),(27.85,562.76,21),28,3.5),
(445,(-93.7,191.85,1.67),(-104.,194.2,4.32),27,3.4),
(455,(-97.1,194.,1.62),(-103.1,197.7,2.42),38,3.1),
(808,(-143,144,1.52),(-138.2,159,.48),28,3.5),
(802,(-129.2,129.6,3.86),(-120.1,129.5,1.35),29,4),
(808,(-118.3,140.3,3.26),(-120.23,129.7,.85),33,3.4),
(805,(-126.3,170.1,1.63),(-116.1,170.96,1.37),30,3.6),
(808,(-86.5,129.28,2.13),(-73.5,137.42,1.48),28,3.2),
(808,(-77.7,127.14,3.58),(-74.01,137.31,1.6),32,3.5),
(249,(-62.5,12.8,1.64),(-51.9,27.2,1.46),37,3.6),
(249,(-68,24.4,1.52),(-50.5,28.6,1.4),43,3),
(248,(-57,1.8,1.40),(-71.9,5.9,1.15),51,2.8),
(604,(-280.3,-215.7,3.1),(-296.6,-227.32,4.39),29,3.2),
(166,(15,-26,2.4),(33.57,-15,4.4),27,4),
(816,(-137.7,163.2,1.61),(-144.4,135.,1.37),39,3.5),
(620,(-129.4,545.1,55.8),(-149,565,49),44,3.5),
(681,(36.,-190.,64.),(27.,-179.84,60.4),39,4.3),
(541,(-165.6,120.,37.5),(-191.,143.8,28.14),44,4),
(300,(-58,106.1,35.21),(-62.8,113.7,33.49),36,3.6),
(681,(59.,-256.,34.),(29,-224,18.),43,4.5),
(236,(-40.1,18.86,2.05),(-50.9,26.9,1.57),35,3.1),
(477,(-127.1,173.,15.),(-109.38,173.9,11.27),40,3.7),
(751,(20.1,600.21,32.52),(6.1,551.13,20.4),61,3.8),
(751,(-244.1,446.93,12.46),(-242.45,456.27,11.11),28,3.5),
(751,(-257.89,451.82,12.46),(-259.54,442.47,11.11),28,3.5),
(751,(-373.83,108.69,28.84),(-372.19,118.03,27.49),28,3.5)
]
r.image_settings.media_type='IMAGE';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=13
r.use_motion_blur=False;r.resolution_percentage=100 if full else 24
S.eevee.taa_render_samples=32 if full else 6;S.eevee.shadow_ray_count=2 if full else 1
S.timeline_markers.clear()
for j,(fr,pos,target,focal,fstop) in enumerate(views,1):
    code='D%02d'%j
    if any(i.startswith('D') for i in args) and code not in args:continue
    S.frame_set(fr);cam=bpy.data.cameras.new(code);o=bpy.data.objects.new(code,cam);S.collection.objects.link(o);o.location=pos;S.camera=o;look=V(target)-V(pos);o.rotation_euler=look.to_track_quat('-Z','Y').to_euler()
    cam.lens=focal;cam.clip_start=.065;cam.clip_end=5300;cam.dof.use_dof=True;cam.dof.aperture_fstop=fstop;cam.dof.aperture_blades=8;cam.dof.focus_distance=look.length
    r.use_stamp_filename = False
    r.filepath=str(op/(code+'.png'));bpy.ops.render.render(write_still=True)
