"""Check a complete, real-frame sequence before packaging the movie."""
from pathlib import Path
import struct,subprocess,os,sys,shutil
D=Path(__file__).resolve().parent
O=Path(__file__).resolve().parents[3]
R=D.parent/'real'
FF = os.getenv("SICAU_FFMPEG") or shutil.which("ffmpeg")
if not FF:
    raise FileNotFoundError("Install FFmpeg on PATH or set SICAU_FFMPEG to its executable.")
imgs=O/'work'/'frames'
for i in range(1,961):
    with (imgs/f'F{i:04d}.png').open('rb') as fp:
        assert struct.unpack('>II',fp.read(24)[16:24])==(960,540)
        fp.seek(-8,2);assert fp.read(4)==b'IEND'
out=O/'SICAU_V07_Preview.mp4'
cmd=[FF,'-hide_banner','-nostdin','-v','error','-xerror','-y','-framerate','24','-start_number','1','-i',str(imgs/'F%04d.png'),'-i',str(O/'Audio/mix5.wav'),'-f','ffmetadata','-i',str(D.parent/'film'/'chapters.ffmeta'),'-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-metadata','title=温江晨光 · 雾晨  |  四川农业大学成都校区','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','h264_nvenc','-preset','p6','-tune','hq','-rc','vbr','-cq','14','-b:v','0','-g','48','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-c:a','aac','-b:a','288k','-t','40',str(out)]
subprocess.run(cmd,check=True)
print('Encoded',out,out.stat().st_size)
subprocess.run([sys.executable,str(D/'moviecheck.py')],check=True)
