"""Blender -b --factory-startup --app-template Video_Editing -P edit.py -- Preview"""
import bpy,sys,ast,shutil
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parent/'real'
O=Path(__file__).resolve().parents[3]
for name in ('score.wav','foley5.wav','mix5.wav'):
    (O/'Audio').mkdir(exist_ok=True)
    assert (O/'Audio'/name).is_file()
source=(R/'edit.py').read_text(encoding='utf8')
source=source.replace("D.parents[1]/'outputs'",'O').replace('SICAU_Director_','SICAU_V07_').replace('SICAU_Edit_','SICAU_V07_Edit_').replace('str(D/(','str(O/(').replace('//../../outputs/','//').replace('str(D/\'score.wav\')','str(O/\'Audio/score.wav\')').replace('//score.wav','//Audio/score.wav').replace('s.frame_set(166)',"""sound=q.strips.new_sound('温江 · 环境声',str(O/'Audio/foley5.wav'),4,1)
sound.sound.filepath='//Audio/foley5.wav'
sound.show_waveform=True
sound.color_tag='COLOR_07'
sound.select=False
q.channels[4].name='环境声'
s.frame_set(443)""")
exec(compile(source,'cut.py','exec'),{'__file__':str(R/'edit.py'),'__name__':'__main__','O':O})
