"""Stream the director's edition through FFmpeg and compare it with the approved edit.
Usage: python work/real/verify_video.py outputs/SICAU_Director_Preview.mp4 [outputs/SICAU_Director_4K.mp4 ...]
The only third party Python requirement is NumPy. Set SICAU_FFMPEG to override the executable.
"""
from pathlib import Path
import os,sys,shutil,subprocess as sp,ast,tempfile,re,wave
import numpy as np

HERE=Path(__file__).resolve().parent
FF = os.getenv("SICAU_FFMPEG") or shutil.which("ffmpeg")
if not FF:
    raise FileNotFoundError("Install FFmpeg on PATH or set SICAU_FFMPEG to its executable.")
tree=ast.parse((HERE/'motion.py').read_text('utf8'))
shots=ast.literal_eval(next(x.value for x in tree.body if isinstance(x,ast.Assign) and any(getattr(i,'id','')=='shots' for i in x.targets)))
cuts=np.array([i[1] for i in shots[1:]])
assert len(shots)==14 and shots[0][1]==1 and shots[-1][2]==960 and all(b+1==d for (_,_,b,*_),(_,d,*_) in zip(shots,shots[1:]))
base=[FF,'-hide_banner','-xerror','-nostdin','-nostats','-threads','3','-filter_threads','2']
W,H=160,90

def pipe(args,chunk,consume):
    # Redirect verbose frame info to a spool to keep FFmpeg from blocking its stderr pipe.
    with tempfile.TemporaryFile() as log:
        with sp.Popen(base+args,stdout=sp.PIPE,stderr=log) as p:
            try:
                while True:
                    data=p.stdout.read(chunk)
                    if not data:break
                    consume(data)
            except BaseException:
                p.kill();raise
            p.wait()
        log.seek(0)
        text=log.read().decode('utf-8',errors='replace')
    if p.returncode:raise RuntimeError(text[-1800:])
    return text

def frames(src):
    buf=np.empty((960,H,W),dtype='u1')
    k=0
    def consume(data):
        nonlocal k
        if k>=960:raise RuntimeError('Extra video frames after F0960')
        buf[k]=np.frombuffer(data,'u1').reshape(H,W)
        k+=1
    log=pipe(['-i',str(src),'-map','0:v:0','-an','-vf',f'scale={W}:{H}:flags=area,format=gray,showinfo','-fps_mode','passthrough','-f','rawvideo','-'],W*H,consume)
    if k!=960:raise RuntimeError(f'Expected 960 video frames, decoded {k}')
    return buf,log

def audio(src):
    n=0;peak=0;sum_sq=0;windows=[];correl=[];reference=HERE/'score.wav'
    wav=wave.open(str(reference),'rb') if reference.exists() else None
    def consume(data):
        nonlocal n,peak,sum_sq
        x=np.frombuffer(data,'<f4').astype('float64')
        n+=x.size//2;peak=max(peak,float(np.max(abs(x))));sum_sq+=x@x
        if x.size==96000:windows.append(float(np.sqrt(np.mean(x*x))))
        if wav:
            y=np.frombuffer(wav.readframes(x.size//2),'<i2').astype('float64')
            if y.size==96000:correl.append((x@y)/max(1e-10,np.sqrt((x@x)*(y@y))))
    try:
        pipe(['-v','error','-i',str(src),'-map','0:a:0','-vn','-ar','48000','-ac','2','-f','f32le','-'],96000*4,consume)
    finally:
        if wav:wav.close()
    db=lambda a:20*np.log10(max(a,1e-12))
    return n,db(peak),db(np.sqrt(sum_sq/(n*2))),db(min(windows)),min(correl) if correl else None

def verify(src):
    src=src.resolve()
    report=HERE/(src.stem+'_QA.txt')
    lines=[];issues=[]
    def note(message):
        print(message,flush=True);lines.append(message)
    def check(ok,reason):
        if not ok:issues.append(reason)
    try:
        note('SICAU | '+src.name)
        pixels,log=frames(src)
        info=log.split('Stream mapping:')[0]
        video=next(i.strip() for i in info.splitlines() if 'Video:' in i)
        snd=next(i.strip() for i in info.splitlines() if 'Audio:' in i)
        note(video);note(snd)
        duration=re.search(r'Duration: (\d+):(\d+):([\d.]+)',info)
        runtime=sum(float(x)*s for x,s in zip(duration.groups(),(3600,60,1)))
        check(abs(runtime-40)<.012,'Container duration')
        check('24 fps' in video,'Video frame rate')
        sizes={'4K':'3840x2160','1080p':'1920x1080','Preview':'960x540'}
        check(sizes.get(src.stem.split('_')[-1],'') in video,'Frame dimensions')
        check('48000 Hz' in snd and 'stereo' in snd,'Audio layout')
        den=re.search(r'config in time_base:\s*(\d+)/(\d+)',log)
        pts=np.asarray([int(v) for v in re.findall(r'\bn:\s*\d+\s+pts:\s*(-?\d+)',log)])
        if den and len(pts)==960:
            timestamps=pts*float(den[1])/float(den[2])
            timing=max(abs(timestamps-np.arange(960)/24))
            note(f'Video 960/960 frames, {runtime:.3f} s, worst PTS error {timing*1000:.4f} ms.')
            check(timing<.0015,'Presentation timestamps drift')
        else:issues.append(f'Missing PTS data ({len(pts)})')
        chapters=[(float(a),float(b)) for a,b in re.findall(r'Chapter #\S+: start ([\d.]+), end ([\d.]+)',info)]
        note('Chapter times [s] '+str(chapters))
        check(chapters==list(zip([0,6,12,18,24,30,35],[6,12,18,24,30,35,40])),'Chapter mismatch')
        n,pk,rms,quiet,cor=audio(src)
        note(f'Audio {n:,} stereo samples, {n/48000:.5f} s decoded, peak {pk:.2f} dBFS, RMS {rms:.2f} dBFS, quietest second {quiet:.2f} dBFS.')
        if cor is not None:
            note(f'Lowest one-second waveform correlation with score.wav {cor:.5f}.')
            check(cor>.87,'Audio alignment or waveform differs from score')
        check(abs(n-1920000)<=1024,'Audio length outside AAC block tolerance')
        check(pk<0 and quiet>-55,'Audio clipping or silence')
        note('Image tests use 160x90 area-averaged luminance (0-255). First frame is F0001.')
        change=np.array([np.abs(b.astype('i2')-a).mean() for a,b in zip(pixels,pixels[1:])])
        luma=np.mean(pixels,axis=(1,2))
        dark=np.where(luma<2)[0]+1
        dup=np.where(change==0)[0]+2
        note('Black frames '+str(dark.tolist())+' | identical adjacent frames '+str(dup.tolist()))
        note('Fade samples F930..F960 step 3 '+str(np.round(luma[929::3],1).tolist()))
        check(not any(dark<951) and luma[-1]<2 and luma[929]>40 and np.max(np.diff(luma[929:]))<2,'Black frames or fade')
        check(not any(dup<951),'Repeated frame before fade')
        unexpected=[]
        for name,a,b,*_ in shots:
            segment=change[a-1:b-1]
            med=float(np.median(segment));mad=float(np.median(abs(segment-med)))
            outliers=np.flatnonzero(segment>max(24,med+9*mad))+a+1
            unexpected.extend(outliers.tolist())
            note(f'F{a:04d}-{b:04d} {name} | internal delta median {med:.2f}, max {segment.max():.2f} at F{a+1+segment.argmax():04d}.')
        note('Edit boundaries / adjacent-frame luminance differences')
        for c in cuts:
            v=change[c-2]
            around=change[c-5:c+2]
            note(f'F{c:04d}  {v:.2f}   strongest within +/-3 frames F{c-3+around.argmax():04d}')
            if c!=199:check(v>=13 and v>=around.max()*.92,'Weak or shifted cut F'+str(c))
            else:note('F0199 follows the previous gate axis. A low matching-cut delta is expected.')
        note('Unexpected in-shot spikes '+str(unexpected))
        check(not unexpected,'Outlier change inside shot')
        ref=src.with_name('SICAU_Director_Preview.mp4')
        if not ref.exists():ref=HERE.parents[1]/'outputs'/ref.name
        if src==ref.resolve():
            note('This file serves as the preview baseline.')
        elif ref.is_file():
            prev,_=frames(ref)
            diff=np.array([abs(a.astype('i2')-b).mean() for a,b in zip(pixels,prev)])
            note(f'Compared with {ref.name}: per-frame MAE mean {diff.mean():.3f}, P95 {np.percentile(diff,95):.3f}, max {diff.max():.3f} at F{diff.argmax()+1:04d}.')
            for name,a,b,*_ in shots:
                vals=diff[a-1:b]
                note(f'{name} | preview MAE mean {vals.mean():.2f}, max {vals.max():.2f}.')
            note('Boundary delta deviation from preview '+str(np.round(change[cuts-2]-np.array([abs(prev[c-1].astype("i2")-prev[c-2]).mean() for c in cuts]),2).tolist()))
            check(diff.mean()<9 and diff.max()<20,'Review differences against preview')
        else:issues.append('No preview reference found')
    except Exception as e:
        issues.append(str(e) or type(e).__name__)
    note('REVIEW: '+' | '.join(issues) if issues else 'PASS')
    report.write_text('\n'.join(lines)+'\n',encoding='utf8')
    return not issues

if __name__=='__main__':
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf8')
    files=sys.argv[1:] or [HERE.parents[1]/'outputs'/'SICAU_Director_Preview.mp4']
    sys.exit(0 if all([verify(Path(s)) for s in files]) else 1)
