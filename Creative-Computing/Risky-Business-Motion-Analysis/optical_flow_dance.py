"""Localized sparse optical flow on actual source frames, with a scrolling
Python execution trace. Image-plane feature displacement is not anatomical
pose, physical speed, or proof of beat synchronisation.
"""
import sys, subprocess, math
from pathlib import Path
from collections import deque
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.ndimage import uniform_filter, gaussian_filter
from scipy.spatial import ConvexHull, QhullError
from PIL import Image, ImageDraw
import geometry as g
from dance_geometry_v3 import anchors
OUT=Path(__file__).resolve().parent
W,H,N,FPS=1920,1080,1965,30
SW,SH=192,120
SCALE=np.array([838/SW,512/SH])
BG='#10131B'; DARK='#0A1019'; GRID='#344052'; INK='#F8F6EE'; GOLD='#FFD36C'; CYAN='#75E6E8'; PINK='#FF668C'; MUTED='#A9B4C6'; GREEN='#82E8A6'
def text(d,xy,s,size=22,c=INK,k='normal',a='la'):g.txt(d,xy,s,size,c,k,a)
def line(d,p,c,w=2):g.line(d,p,c,w)
def dot(d,x,y,r,c):g.dot(d,x,y,r,c)
def panel(d,b,c=DARK):g.panel(d,b,c)
def arrow(d,a,b,c,w=3,head=8):
    a=np.array(a,float);b=np.array(b,float);v=b-a;n=np.linalg.norm(v)
    if n<1:return
    line(d,[a,b],c,w)
    u=v/n;v=np.array([-u[1],u[0]])
    h=min(head,n*.45)
    q=b-h*u
    d.polygon([tuple(b),tuple(q+v*h*.47),tuple(q-v*h*.47)],fill=c)
def match(src,tgt,x,y,rad=8,r=3):
    # Zero-mean normalised cross-correlation. x,y refer to the source patch.
    x=int(x);y=int(y)
    if not(r+rad<=x<SW-r-rad and r+rad<=y<SH-r-rad):return None
    a=src[y-r:y+r+1,x-r:x+r+1].astype(np.float64)
    a-=a.mean();den=np.linalg.norm(a)
    if den<.055:return None
    region=tgt[y-r-rad:y+r+rad+1,x-r-rad:x+r+rad+1]
    patches=sliding_window_view(region,(2*r+1,2*r+1)).reshape((2*rad+1,2*rad+1,-1)).astype(np.float64)
    patches-=patches.mean(axis=2,keepdims=True)
    scores=np.einsum('ijk,k->ij',patches,a.ravel())/(np.linalg.norm(patches,axis=2)*den+1e-10)
    row,col=np.unravel_index(np.argmax(scores),scores.shape);q=float(scores[row,col])
    return np.array([x+col-rad,y+row-rad]),q
def flow(cur,old,anchor):
    # Features: locally textured, changing and inside manually annotated dancer region.
    gy,gx=np.gradient(cur);texture=uniform_filter(gx*gx+gy*gy,5)
    motion=uniform_filter(np.abs(cur-old),5)
    yy,xx=np.mgrid[:SH,:SW]
    cx,cy=anchor*np.array([SW,SH])
    roi=np.exp(-.5*((xx-cx)/(SW*.16))**2-.5*((yy-cy)/(SH*.24))**2)
    score=np.sqrt(texture)*motion*roi
    score[:13]=score[-13:]=0;score[:,:13]=score[:,-13:]=0
    score[roi<.35]=0
    out=[]
    for j in range(48):
        y,x=np.unravel_index(np.argmax(score),score.shape)
        if score[y,x]<.00016:break
        score[max(0,y-5):y+6,max(0,x-6):x+7]=0
        m=match(cur,old,x,y)
        if m is None:continue
        p,q=m
        if q<.78:continue
        back=match(old,cur,*p)
        if back is None or back[1]<.74 or np.linalg.norm(back[0]-[x,y])>1.5:continue
        v=np.array([x,y])-p
        if np.linalg.norm(v)<.9:continue
        out.append((p,np.array([x,y]),q))
        if len(out)==17:break
    return out
def spark(d,arr,box,col,ylim=1):
    l,t,r,b=box;mid=(t+b)/2
    line(d,[(l,mid),(r,mid)],GRID,1)
    for j,c in enumerate(np.array_split(arr,170)):
        if len(c)==0:continue
        x=l+(r-l)*j/169
        line(d,[(x,mid-np.clip(c.max()/ylim,-1,1)*(b-t)*.48),(x,mid-np.clip(c.min()/ylim,-1,1)*(b-t)*.48)],col,2)
def color(i):
    return [CYAN,GOLD,PINK,'#9BDAAB','#B7A4EF'][i%5]
def render(rgb,k,features,vel,speed,history,log,a,rms,dt):
    im=Image.new('RGB',(W,H),BG);im.paste(rgb.resize((1248,762),Image.Resampling.BILINEAR),(38,42))
    d=ImageDraw.Draw(im)
    def pfilm(p):return np.array([38,42])+p*np.array([1248/SW,762/SH])
    # Actual source-frame feature displacements, not free-running objects.
    if features:
        # Convex hull of the actual matched points: a directly measured geometric footprint.
        pts=np.array([pfilm(q) for p,q,_ in features])
        if len(pts)>=3:
            try:
                hull=ConvexHull(pts)
                xy=pts[hull.vertices]
                line(d,np.vstack((xy,xy[0])),'#68B4BB',2)
            except QhullError:pass
        for i,(p,q,confidence) in enumerate(features):
            c=color(i);start=pfilm(p);end=pfilm(q)
            # Small dark outline for readability on any scene.
            line(d,[start,end],'#121721',5);arrow(d,start,end,c,3,8)
            dot(d,*start,3,c);d.ellipse((end[0]-5,end[1]-5,end[0]+5,end[1]+5),outline=c,width=2)
        # Annotate one high-confidence feature in source pixel coordinates.
        i=int(np.argmax(speed));p,q,_=features[i]
        end=pfilm(q);xx=min(1100,max(52,end[0]+14));yy=min(766,max(58,end[1]-34))
        lab=f'({int(q[0]*SCALE[0])}, {int(q[1]*SCALE[1])})'
        d.rounded_rectangle((xx-5,yy-3,xx+138,yy+25),5,fill='#141B25')
        text(d,(xx,yy),lab,19,color(i),'mono')
    d.rectangle((37,41,1286,804),outline=GRID,width=2)
    text(d,(38,823),'Risky Business (1983)',34,INK,'bold')
    text(d,(38,867),'Tom Cruise as Joel Goodsen  •  Directed by Paul Brickman',23,MUTED)
    text(d,(38,900),'“Old Time Rock and Roll”  •  Bob Seger  •  Source clip: @our.80s.childhood',22,MUTED)
    panel(d,(38,940,1286,1063),DARK)
    text(d,(57,949),'Audio waveform',19,CYAN,'bold')
    text(d,(1267,949),f'{k/30:05.1f} / 65.5 s   RMS {rms:.3f}',18,MUTED,'mono','ra')
    end=min(len(a),(k+1)*400);spark(d,a[max(0,end-10000):end],(57,981,1267,1050),CYAN)
    # Same frame displacement vectors displayed in velocity coordinates.
    panel(d,(1306,42,1880,569),'#101B28')
    text(d,(1327,58),'DANCE MOTION VECTORS',24,INK,'bold')
    text(d,(1327,92),'Matched image features · pixels per second',19,MUTED)
    cx,cy=1593,298
    maxv=float(speed.max()) if len(speed) else 0
    limit=next((v for v in (120,200,300,400,600,800) if v>=maxv),1000)
    sc=170/limit
    for frac in (.25,.5,.75,1):
        rad=170*frac;d.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),outline=GRID,width=1)
        text(d,(cx+rad+4,cy+5),str(int(limit*frac)),14,MUTED,'mono')
    line(d,[(cx-185,cy),(cx+185,cy)],GRID,1);line(d,[(cx,cy-185),(cx,cy+185)],GRID,1)
    text(d,(cx+197,cy-16),'+x',16,MUTED,'mono');text(d,(cx+9,cy-185),'+y',16,MUTED,'mono')
    for j,v in enumerate(vel):
        # pixel y down on source; velocity plot y upward.
        x,y=v[0],-v[1]
        a=np.array([x,y])
        b=(cx+a[0]*sc,cy-a[1]*sc);arrow(d,(cx,cy),b,color(j),3,9)
    dot(d,cx,cy,5,INK)
    mean=float(speed.mean()) if len(speed) else 0
    if len(vel):
        v=vel.mean(axis=0);heading=math.degrees(math.atan2(-v[1],v[0]))
        text(d,(1327,495),f'Mean |v| {mean:6.1f} px/s',22,GOLD,'mono')
        text(d,(1859,495),f'{len(vel):02d} matches',20,CYAN,'mono','ra')
        text(d,(1327,525),f'Direction {heading:+06.1f}°',19,MUTED,'mono')
        text(d,(1859,525),f'Range ±{limit} px/s',17,MUTED,'mono','ra')
    else:
        text(d,(1327,495),'No reliable feature match',22,MUTED,'mono')
        text(d,(1327,525),'No velocity inferred',19,MUTED)
    panel(d,(1306,582,1880,1063),DARK)
    text(d,(1327,598),'Python  /  stdout',25,CYAN,'bold');dot(d,1852,614,6,GREEN)
    line(d,[(1327,636),(1859,636)],GRID,1)
    for i,(kind,s) in enumerate(log):
        text(d,(1327,650+i*30),s,18,GREEN if kind=='out' else (GOLD if kind=='frame' else INK),'mono')
    return im
def run(path):
    audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-ac','1','-ar','12000','-f','f32le','-']),np.float32)
    audio_pad=np.pad(audio,(0,max(0,N*400-len(audio))))[:N*400]
    rms=np.sqrt(np.mean(audio_pad.reshape(-1,400)**2,axis=1))
    filt=f"removelogo={OUT/'mask_left.png'}:enable='lt(t,5)',removelogo={OUT/'mask_right.png'}:enable='gte(t,5)'"
    src=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(path),'-t','61.5','-an','-vf',filt,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    output=OUT/'LoveDataScience_Risky_Business_Motion_Analysis.mp4'
    target=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate','30','-i','-','-i',str(path),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-threads','4','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','copy','-t','65.5','-movflags','+faststart',str(output)],stdin=subprocess.PIPE)
    prevs=[];log=deque(maxlen=13);history=deque(maxlen=90);previous_frame=None;features=[];vel=np.zeros((0,2));speed=np.zeros(0);dt=.1
    for k in range(N):
        if k<1845:
            raw=src.stdout.read(838*512*3)
            if len(raw)!=838*512*3:raise RuntimeError(k)
            rgb=Image.frombytes('RGB',(838,512),raw)
        luma=np.asarray(rgb.convert('L').resize((SW,SH),Image.Resampling.BILINEAR),np.float32)/255
        cut=previous_frame is not None and np.abs(luma-previous_frame).mean()>.12
        previous_frame=luma
        if cut:prevs=[]
        if k<1710 and len(prevs)==3:
            # Three-frame displacement (0.1 s). Recompute every output frame.
            features=flow(luma,prevs[0],anchors(k/30))
        else:features=[]
        prevs.append(luma);prevs=prevs[-3:]
        if features:
            p0=np.array([p for p,q,c in features]);p1=np.array([q for p,q,c in features])
            velocity=(p1-p0)*SCALE/dt
            vel=velocity;speed=np.linalg.norm(vel,axis=1)
        else:
            p0=p1=np.zeros((0,2));vel=np.zeros((0,2));speed=np.zeros(0)
        history.append(float(speed.mean()) if len(speed) else 0)
        segment=audio_pad[k*400:(k+1)*400]
        if k%5==0:
            commands=[
              ('len(features)',lambda v:str(v)),
              ('((p1-p0)*SCALE/dt)[0]' if len(vel) else 'len(vel)',lambda v:np.array2string(np.asarray(v),precision=2)),
              ('np.linalg.norm(vel,axis=1).mean()' if len(vel) else 'len(vel)',lambda v:f'{v:.2f}'),
              ('np.degrees(np.arctan2(-vel[0,1],vel[0,0]))' if len(vel) else 'len(vel)',lambda v:f'{v:.2f}'),
              ('np.sqrt(np.mean(segment**2))',lambda v:f'{v:.5f}'),
              ('vel.mean(axis=0)' if len(vel) else 'len(vel)',lambda v:np.array2string(np.asarray(v),precision=2)),
            ]
            cmd,fmt=commands[(k//5)%len(commands)]
            result=eval(cmd,globals(),locals())
            if k%20==0:log.append(('frame',f'# frame {k+1:04d}  t={k/30:05.2f}s'))
            # Use an actual separately evaluated direction formula with shorter expression.
            if cmd.startswith('np.degrees') and len(vel):
                vx,vy=vel[0];cmd='np.degrees(np.arctan2(-vy,vx))';result=eval(cmd,globals(),locals())
            log.append(('cmd','>>> '+cmd));log.append(('out',fmt(result)))
            print(f'{k+1:04d} >>> {cmd}\n{fmt(result)}',file=trace,flush=True)
        im=render(rgb,k,features,vel,speed,history,log,audio,float(rms[k]),dt)
        if k in (180,600,1020,1500,1920):im.save(OUT/f'flow_final_preview{k}.png')
        target.stdin.write(im.tobytes())
        if k%240==0:print(f'{k}/{N}',flush=True)
    src.stdout.close();target.stdin.close()
    if src.wait() or target.wait():raise RuntimeError('encoding failure')
if __name__=='__main__':
    with open(OUT/'optical_flow_execution_trace_final.txt','w') as trace:run(Path(sys.argv[1]))
