import argparse, math, os, subprocess, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W,H,FPS,DURATION=1080,1920,24,16
BG=(10,16,28); INK=(242,231,210); CYAN=(148,215,228); ROSE=(248,121,151); GOLD=(244,196,122); MUTED=(154,178,197); GRID=(25,40,57)
FONT_DIR=Path(os.environ.get('LDS_FONT_DIR','/usr/share/fonts/truetype/dejavu'))
def font(name,size): return ImageFont.truetype(str(FONT_DIR/name),size)
serif=font('DejaVuSerif.ttf',76); sans=font('DejaVuSans.ttf',42); bold=font('DejaVuSans-Bold.ttf',34); mono=font('DejaVuSansMono.ttf',30); small=font('DejaVuSans.ttf',28)
def heart(t): return 16*np.sin(t)**3+1j*(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))
# Eight nonzero Fourier components, calculated from equally spaced samples.
t=np.arange(1024)*2*np.pi/1024; z=heart(t); coeff=np.fft.fft(z)/len(z); freqs=np.fft.fftfreq(len(z),1/len(z)).astype(int)
order=np.where(abs(coeff)>1e-10)[0]; order=order[np.argsort(-abs(coeff[order]))]
def reconstruct(t): return np.sum(coeff[order]*np.exp(1j*freqs[order]*t[...,None]),axis=-1)
assert len(order)==8 and np.max(abs(reconstruct(t)-z))<1e-10

def center(d,y,msg,f,col=INK): d.text((W//2,y),msg,font=f,fill=col,anchor='mt')
def base(series,title_lines):
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    d.text((80,100),'♥  LOVEDATASCIENCE',font=bold,fill=CYAN)
    d.line((80,166,1000,166),fill=GRID,width=3)
    d.text((80,214),series,font=bold,fill=GOLD)
    for i,line in enumerate(title_lines): d.text((80,278+i*94),line,font=serif,fill=INK)
    d.rounded_rectangle((75,530,1005,1370),radius=38,fill=(12,22,37),outline=(51,77,95),width=3)
    d.text((80,1692),'LEARN  •  EXPERIMENT  •  CREATE',font=small,fill=MUTED)
    d.text((80,1745),'@lovedatascience',font=bold,fill=CYAN)
    return im

def hframe(s,cover=False):
    im=base('MATHEMATICS IN MOTION',['A heart made','of circles']);d=ImageDraw.Draw(im)
    for x in range(110,980,55):d.line((x,565,x,1335),fill=GRID)
    for y in range(565,1350,55):d.line((110,y,970,y),fill=GRID)
    scale=19; origin=540+960j
    def point(v): return (origin.real+scale*v.real,origin.imag-scale*v.imag)
    theta=2*np.pi*np.clip((s-2.2)/9.3,0,1)
    if cover:theta=2*np.pi*0.78
    pts=heart(np.linspace(0,2*np.pi,700)); d.line([point(v) for v in pts],fill=(61,45,68),width=4)
    trace=heart(np.linspace(0,theta,max(2,int(theta*110))))
    if cover or s<2.2 or s>12.0: trace=pts
    d.line([point(v) for v in trace],fill=(88,42,72),width=19,joint='curve');d.line([point(v) for v in trace],fill=ROSE,width=7,joint='curve')
    p=0j
    for idx in order:
        r=abs(coeff[idx])*scale; x,y=point(p); q=p+coeff[idx]*np.exp(1j*freqs[idx]*theta); xx,yy=point(q)
        d.ellipse((x-r,y-r,x+r,y+r),outline=(65,112,131),width=2);d.line((x,y,xx,yy),fill=CYAN,width=3);p=q
    x,y=point(p);d.ellipse((x-9,y-9,x+9,y+9),fill=INK)
    if s<2.2 or cover: lines=['Can eight rotating circles','draw a heart?']
    elif s<7: lines=['Each arrow rotates.','Their tips add together.']
    elif s<12: lines=['The final tip traces the curve.','This is a Fourier series.']
    else: lines=['Eight rotating vectors. One heart.','Free Python lesson: HEART']
    for i,line in enumerate(lines):center(d,1423+65*i,line,sans)
    center(d,1575,'z(t) = Σ cₖ exp(ikt)',mono,CYAN)
    return im

# NIST web reproduction (not the original digital matrix). Preserve its aspect ratio.
PHOTO=Path(__file__).resolve().parent/'History'/'First-Digital-Image'/'kirsch-nist.jpg'
def make_test_image():
    photo=Image.open(PHOTO).convert('L');photo.thumbnail((512,512),Image.Resampling.LANCZOS)
    im=Image.new('L',(512,512),12);im.paste(photo,((512-photo.width)//2,(512-photo.height)//2));return im
SYN=make_test_image()
def pixels(n,levels):
    a=np.asarray(SYN.resize((n,n),Image.Resampling.BOX)).astype(float)
    return Image.fromarray(np.rint(np.rint(a*(levels-1)/255)*255/(levels-1)).astype(np.uint8))
def pframe(s,cover=False):
    im=base('BEFORE THE ALGORITHM',['When pictures','became numbers']);d=ImageDraw.Draw(im)
    if cover or s<3: n,levels=176,256
    elif s<6: n,levels=12,2
    elif s<9: n,levels=24,4
    elif s<12: n,levels=64,16
    else:n,levels=176,256
    tile=(SYN.resize((680,680),Image.Resampling.NEAREST) if cover or s<3 else pixels(n,levels).resize((680,680),Image.Resampling.NEAREST)).convert('RGB')
    im.paste(tile,(200,590));d=ImageDraw.Draw(im)
    if 3<=s<9 and not cover:
        for j in range(n+1):
            a=round(j*680/n);d.line((200+a,590,200+a,1270),fill=(74,91,103),width=1);d.line((200,590+a,880,590+a),fill=(74,91,103),width=1)
    center(d,1295,'R. KIRSCH / NIST  •  WEB REPRODUCTION',small,MUTED)
    if cover or s<3: lines=['1957: a baby photo became','a grid of numbers.']
    elif s<6:lines=['Sample a picture into cells.','Each cell stores a value.']
    elif s<9:lines=['More shades preserve detail.','This is quantization.']
    elif s<12:lines=['More samples reveal shape.','This is spatial resolution.']
    else:lines=['176 × 176 = 30,976 pixels','Learn image processing: PIXELS']
    for i,line in enumerate(lines):center(d,1415+i*65,line,sans)
    center(d,1575,'ARCHIVE IMAGE  |  1957' if cover or s<3 else f'DEMO: {n} × {n}  |  {levels} gray levels',mono,CYAN)
    center(d,1620,'1957 scan: Russell Kirsch / NBS (now NIST)',small,MUTED)
    return im

def score(path,kind):
    sr=44100; a=np.zeros(int(sr*DURATION)); notes=[261.63,329.63,392.00,440,392,329.63,293.66,349.23] if kind=='heart' else [220,261.63,329.63,293.66,246.94,293.66,349.23,329.63]
    for i,f in enumerate(notes*2):
        start=int(i*0.94*sr); tt=np.arange(min(int(1.6*sr),len(a)-start))/sr
        env=(1-np.exp(-tt*40))*np.exp(-tt*3.7); a[start:start+len(tt)]+=0.35*env*(np.sin(2*np.pi*f*tt)+.19*np.sin(2*np.pi*2*f*tt))
    a*=np.minimum(1,np.arange(len(a))/(.12*sr))*np.minimum(1,np.arange(len(a))[::-1]/(.4*sr))
    with wave.open(str(path),'wb') as w:w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
def render(kind,out):
    out.mkdir(parents=True,exist_ok=True); func=hframe if kind=='heart' else pframe; name='A_Heart_Made_of_Circles' if kind=='heart' else 'When_Pictures_Became_Numbers'
    cover=out/f'{name}_Cover.jpg';func(0,True).save(cover,quality=95); audio=out/f'{name}.wav';score(audio,kind)
    video=out/f'{name}.mp4';cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(audio),'-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',str(video)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(FPS*DURATION):p.stdin.write(func(i/FPS).tobytes())
    p.stdin.close();assert p.wait()==0;audio.unlink();print(video,flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('kind',choices=['heart','pixels']);ap.add_argument('--out',type=Path,default=Path('exports'));args=ap.parse_args();render(args.kind,args.out)
