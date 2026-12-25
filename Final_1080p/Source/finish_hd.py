"""Encode native 16-bit EEVEE frames to MP4 and ProRes, preserving the V07 shot timing."""
from pathlib import Path
import argparse,os,subprocess as sp,shutil,time,struct
D=Path(__file__).resolve().parent
O=Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('mode', choices=('main', 'roof'))
parser.add_argument('trial', nargs='?', choices=('trial',), help='Encode 12 frames under work/ only.')
parser.add_argument('--silent', action='store_true', help='Render the campus film without its WAV mix. The rooftop clip is always silent.')
args = parser.parse_args()
FF = os.getenv("SICAU_FFMPEG") or shutil.which("ffmpeg")
if not FF:
    raise FileNotFoundError("Install FFmpeg on PATH or set SICAU_FFMPEG to its executable.")
mode = args.mode
roof = mode == 'roof'
trial = args.trial is not None
audio = not roof and not args.silent
first,n=(433,144) if roof else (1,960)
name='Roof_V07' if roof else 'SICAU_V07'
if not roof and args.silent:
    name += '_silent'
keyframes=[1,73] if roof else [1,97,145,199,289,337,385,433,515,577,649,721,787,841]
if trial:n=12
start=str(n/24)
stage=O/'work'
stem=name+('_test' if trial else '')+'_1080p'
tmp=stage/(stem+'.mp4');pro=stage/(stem+'_ProRes4444XQ.mov')
chapters = D / 'chapters.ffmeta'
stage.mkdir(exist_ok=True, parents=True)
if audio and not (O/'Audio/mix5.wav').is_file():
    raise FileNotFoundError("Place the 40-second stereo mix in Final_1080p/Audio/mix5.wav or pass --silent.")
if not roof and not chapters.is_file():
    raise FileNotFoundError(chapters)
if not trial and any((O / p.name).exists() for p in (tmp, pro)):
    raise FileExistsError("Move the existing video outputs to a backup before encoding.")
title='西康楼与第五教学楼 · 屋面晨光' if roof else '温江雾晨 · 四川农业大学成都校区'
def shared():
    spec=['-map','0:v:0']
    spec += ['-map','1:a:0'] if audio else ['-an']
    if not roof:
        chapter_input = '2' if audio else '1'
        spec += ['-map_metadata', chapter_input, '-map_chapters', chapter_input]
    else:
        spec += ['-metadata','comment=Campus model based on © OpenStreetMap contributors / ODbL 1.0. https://www.openstreetmap.org/copyright']
    return spec+['-metadata','title='+title,'-t',start,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-video_track_timescale','24000']
sws='scale=out_color_matrix=bt709:in_range=full:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int:sws_dither=ed,format='
cmd=[FF,'-nostdin','-hide_banner','-loglevel','error','-xerror','-y','-threads','3','-filter_threads','3','-f','image2pipe','-framerate','24','-vcodec','png','-i','pipe:0']
if audio:cmd+=['-i',str(O/'Audio/mix5.wav')]
if not roof:cmd+=['-f','ffmetadata','-i',str(chapters)]
cmd+=shared()+['-vf',sws+'yuv420p','-c:v','h264_nvenc','-preset','p7','-tune','hq','-multipass','fullres','-rc','vbr','-cq','11','-b:v','0','-g','48','-bf','3','-rc-lookahead','24','-spatial-aq','1','-aq-strength','6','-temporal-aq','1','-profile:v','high','-forced-idr','1','-force_key_frames',','.join(f'{(i-1)/24:.7f}' for i in keyframes if i<=n),'-movflags','+faststart+write_colr']
if audio:cmd+=['-c:a','aac','-b:a','320k']
cmd+=[str(tmp)]+shared()+['-vf',sws+'yuv444p10le','-c:v','prores_ks','-profile:v','5','-alpha_bits','0','-threads:v','5','-movflags','+write_colr']
if audio:cmd+=['-c:a','pcm_s24le']
cmd+=[str(pro)]
def wait_for(i):
    f=stage/mode/(('R' if roof else 'F')+f'{i:04d}.png')
    deadline=time.monotonic()+540
    while True:
        if f.exists() and f.stat().st_size>=48:
            try:
                with f.open('rb') as img:
                    h=img.read(26)
                    img.seek(-12,2)
                    if img.read(12)==b'\x00\x00\x00\x00IEND\xaeB\x60\x82':
                        assert h[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>IIBB',h[16:])==(1920,1080,16,2),f
                        img.seek(0)
                        return img.read()
            except (OSError,PermissionError):pass
        if time.monotonic()>deadline:raise RuntimeError('No valid frame after 9 min: '+str(f))
        time.sleep(.28)
print('Stream',mode,n,flush=True)
initial=wait_for(first)
proc=sp.Popen(cmd,stdin=sp.PIPE)
try:
    for i in range(n):
        proc.stdin.write(initial if not i else wait_for(first+i))
        if not i or (i+1)%24==0:print(mode,'streamed',i+1,'/',n,flush=True)
finally:
    proc.stdin.close()
    code=proc.wait()
if code:raise sp.CalledProcessError(code,cmd)
for file in (tmp,pro):
    if not trial:
        dst=O/file.name
        if dst.exists():raise FileExistsError(dst)
        file.rename(dst)
        file=dst
    print('Encoded',file.name,file.stat().st_size,flush=True)
