"""Blender -b --factory-startup --app-template Video_Editing -P edit.py -- Preview"""
import bpy,sys,ast
from pathlib import Path
D=Path(__file__).resolve().parent
tag=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'Preview'
video=(D.parents[1]/'outputs'/('SICAU_Director_'+tag+'.mp4'))
assert video.is_file()
w,h={'4K':(3840,2160),'1080p':(1920,1080),'Preview':(960,540)}[tag]
tree=ast.parse((D/'motion.py').read_text(encoding='utf8'))
shots=ast.literal_eval(next(o.value for o in tree.body if isinstance(o,ast.Assign) and any(getattr(t,'id',None)=='shots' for t in o.targets)))
s=bpy.context.scene
s.name='晨曦 · 温江  |  '+tag
s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
s.render.fps=24;s.render.fps_base=1
s.sync_mode='AUDIO_SYNC'
s.frame_start=1;s.frame_end=960
s.view_settings.view_transform='Standard'
s.render.image_settings.media_type='VIDEO';s.render.image_settings.file_format='FFMPEG'
e=s.render.ffmpeg;e.format='MPEG4';e.codec='H264';e.audio_codec='AAC';e.audio_bitrate=320;e.audio_mixrate=48000
s.render.filepath='//ReCut_'+tag+'.mp4'
q=s.sequence_editor or s.sequence_editor_create()
track=q.strips.new_sound('晨曦 · 原创配乐  |  48 kHz',str(D/'score.wav'),1,1)
track.sound.filepath='//score.wav'
track.show_waveform=True
track.color_tag='COLOR_04'
assert track.duration==960,track.duration
q.channels[1].name='音乐';q.channels[2].name='主镜头';q.channels[3].name='衔接镜头'
for i,(name,a,b,*data) in enumerate(shots):
    k=q.strips.new_movie(name,str(video),2+i%2,1)
    assert k.content_duration==960,k.content_duration
    k.left_handle_offset=a-1;k.right_handle_offset=960-b
    k.color_tag='COLOR_0'+str([5,5,3,3,6,6,6,4,4,2,2,7,7,5][i])
    k.filepath='//../../outputs/'+video.name
    k.select=False
    assert k.left_handle==a and k.right_handle==b+1
    s.timeline_markers.new(name,frame=a)
    print(name,a,b,k.channel)
track.select=False
s.frame_set(166)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/('SICAU_Edit_'+tag+'.blend')),compress=True,relative_remap=False)
