"""Blender 5.3. Create the final V07 edit, or verify a reopened edit.

blender -b --factory-startup --app-template Video_Editing --python-exit-code 1 -P vse_hd.py -- main
blender -b SICAU_V07_Edit_1080p.blend --python-exit-code 1 -P vse_hd.py -- main verify
For the roof edit use roof instead of main. Add samples for optional PNG spot checks.
An optional --dir PATH after the mode overrides the location of the delivery directory.
"""
from pathlib import Path
import sys
import wave
import bpy

args = sys.argv[sys.argv.index('--')+1:]
assert args and args[0] in ('main', 'roof'), 'Pass -- main or -- roof'
main = args[0] == 'main'
verify = 'verify' in args
root = Path(__file__).resolve().parents[1]
if verify and bpy.data.filepath:
    root = Path(bpy.data.filepath).parent
if '--dir' in args:
    root = Path(args[args.index('--dir') + 1]).resolve()
prefix = 'SICAU_V07' if main else 'Roof_V07'
movie = root / (prefix + '_1080p.mp4')
edit = root / (prefix + '_Edit_1080p.blend')
frames = 960 if main else 144

# The film starts at frame 1. Roof frames 433–576 become 1–144 in the standalone clip.
shots = [
    (1, '01a · 平原初光', 5), (97, '01b · 校园中轴', 5),
    (145, '02a · 惠民路', 3), (199, '02b · 越门而入', 3),
    (289, '03a · 一教', 6), (337, '03b · 二教', 6), (385, '03c · 三教', 6),
    (433, '04a · 连廊', 4), (515, '04b · 图书馆', 4),
    (577, '05a · 实验庭院', 2), (649, '05b · 西康楼与麦立方', 2),
    (721, '06a · 跑道', 7), (787, '06b · 林荫路', 7), (841, '07 · 远望', 5)
] if main else [(1, '01 · 西康楼通信塔', 5), (73, '02 · 五教供水机组', 2)]
ends = [item[0] for item in shots[1:]] + [frames + 1]  # Right handle is exclusive.
stems = [(1, '配乐', 'score.wav', 4), (4, '环境声', 'foley5.wav', 7)] if main else []
assert movie.is_file() and movie.stat().st_size, movie
for _, _, filename, _ in stems:
    with wave.open(str(root / 'Audio' / filename), 'rb') as f:
        assert (f.getframerate(), f.getnchannels(), f.getnframes()) == (48000, 2, 1920000)

s = bpy.context.scene
r = s.render
if not verify:
    assert not bpy.data.filepath, 'Build from a fresh Video_Editing template'
    s.name = ('温江雾晨 · 校园漫游' if main else '温江雾晨 · 楼顶特写') + '  |  1080p'
    s.frame_start, s.frame_end = 1, frames
    r.fps, r.fps_base = 24, 1
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
    r.pixel_aspect_x = r.pixel_aspect_y = 1.0
    r.use_sequencer = True
    s.sync_mode = 'AUDIO_SYNC' if main else 'FRAME_DROP'
    s.view_settings.view_transform = 'Standard'
    r.image_settings.media_type = 'VIDEO'
    r.image_settings.file_format = 'FFMPEG'
    r.ffmpeg.format = 'MPEG4'
    r.ffmpeg.codec = 'H264'
    r.ffmpeg.audio_codec = 'AAC' if main else 'NONE'
    if main:
        r.ffmpeg.audio_bitrate = 320
        r.ffmpeg.audio_mixrate = 48000
    r.filepath = '//' + prefix + '_Recut_1080p.mp4'
    q = s.sequence_editor or s.sequence_editor_create()
    assert not len(q.strips)
    s.timeline_markers.clear()
    for i, ((first, name, color), end) in enumerate(zip(shots, ends)):
        ch = (2 if main else 1) + i % 2
        strip = q.strips.new_movie(name, str(movie), ch, 1)
        assert strip.content_duration == frames, (name, strip.content_duration)
        strip.left_handle_offset, strip.right_handle_offset = first - 1, frames + 1 - end
        strip.filepath = '//' + movie.name
        strip.color_tag = 'COLOR_0' + str(color)
        strip.select = False
        s.timeline_markers.new(name, frame=first)
    for channel, label, filename, color in stems:
        clip = q.strips.new_sound(label, str(root / 'Audio' / filename), channel, 1)
        clip.sound.filepath = '//Audio/' + filename
        clip.color_tag = 'COLOR_0' + str(color)
        clip.show_waveform = True
        clip.volume = 1.0
        clip.select = False
        q.channels[channel].name = label
    q.channels[2 if main else 1].name = '主镜头' if main else '西康楼'
    q.channels[3 if main else 2].name = '衔接镜头' if main else '五教'
    s.frame_set(443 if main else 36)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(edit), compress=True, relative_remap=False)

assert (r.resolution_x, r.resolution_y, r.resolution_percentage) == (1920, 1080, 100)
assert (r.fps, r.fps_base, s.frame_start, s.frame_end) == (24, 1, 1, frames)
assert r.use_sequencer and r.ffmpeg.audio_codec == ('AAC' if main else 'NONE')
q = s.sequence_editor
videos = sorted((x for x in q.strips if x.type == 'MOVIE'), key=lambda x: x.left_handle)
sounds = sorted((x for x in q.strips if x.type == 'SOUND'), key=lambda x: x.channel)
assert len(videos) == len(shots) and len(sounds) == len(stems)
assert len(q.strips) == len(videos) + len(sounds)
assert sorted((m.frame, m.name) for m in s.timeline_markers) == [(a, n) for a, n, _ in shots]
for v, (first, name, _), end in zip(videos, shots, ends):
    assert (v.left_handle, v.right_handle, v.content_duration) == (first, end, frames), name
    assert (v.left_handle_offset, v.right_handle_offset) == (first - 1, frames + 1 - end)
    assert v.filepath.startswith('//') and Path(bpy.path.abspath(v.filepath)).samefile(movie)
    assert not v.mute
for sound, (ch, _, filename, _) in zip(sounds, stems):
    assert (sound.channel, sound.left_handle, sound.right_handle, sound.volume) == (ch, 1, frames + 1, 1.0)
    path = sound.sound.filepath
    assert not sound.mute and path.startswith('//')
    assert Path(bpy.path.abspath(path)).samefile(root / 'Audio' / filename)
if 'samples' in args:
    r.image_settings.media_type = 'IMAGE'
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    for frame in ((166, 443, 514, 515, 681, 817) if main else (1, 72, 73, 144)):
        s.frame_set(frame)
        r.filepath = str(root / 'QA' / f'{prefix}_VSE_{frame:04d}.png')
        r.use_stamp_filename = False
        bpy.ops.render.render(write_still=True)
print(f'VERIFIED {edit.name} · 1920x1080 · {frames} frames · {len(videos)} shots · {len(sounds)} WAV tracks', flush=True)
