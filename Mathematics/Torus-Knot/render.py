"""A Curve Without an End — original LoveDataScience procedural animation.
A (2,3) torus knot with an animated camera, Frenet-like local frame,
depth-ordered filaments and particles traveling on the same closed curve.
Python + NumPy + Pillow + FFmpeg. No external media.
"""
from pathlib import Path
import math,os,sys,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P=Path(__file__).parent
W,H=1080,1920
S=1000
FPS=30
DURATION=18
TAU=2*np.pi
fontpath=Path(os.environ.get('LDS_FONT_DIR','/usr/share/fonts/truetype/dejavu')).expanduser()
def font(name,n):
    path=fontpath/(name+'.ttf')
    if not path.is_file():
        raise FileNotFoundError(f'DejaVu font missing: {path}; set LDS_FONT_DIR to the directory containing the TTF files.')
    return ImageFont.truetype(str(path),n)
def unit(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def knot(t):
    R,r=1.62,.66
    return np.stack(((R+r*np.cos(3*t))*np.cos(2*t),
                     (R+r*np.cos(3*t))*np.sin(2*t),
                     r*np.sin(3*t)),axis=-1)
def frame_at(t):
    c=knot(t)
    tangent=unit(knot(t+.0001)-knot(t-.0001))
    n=unit(np.cross(tangent,np.broadcast_to([0,0,1],tangent.shape)))
    b=unit(np.cross(tangent,n))
    return c,n,b
def rot_x(a): return np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
def rot_z(a): return np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
# Closed strands winding around the knot's centerline.
t=np.linspace(0,TAU,900,endpoint=False)
c,n,b=frame_at(t)
angles=np.linspace(0,TAU,48,endpoint=False)[:,None]+4*t[None,:]
normal=np.cos(angles)[...,None]*n+np.sin(angles)[...,None]*b
radius=.19+.035*np.cos(9*t)
surface=c+normal*radius[None,:,None]
flat=surface.reshape(-1,3)
normflat=normal.reshape(-1,3)
ts=np.broadcast_to(t,angles.shape).ravel()
strand=np.broadcast_to(np.arange(48)[:,None],angles.shape).ravel()
# Additional thin helical paths surrounding the body.
halo_t=np.linspace(0,TAU,1120,endpoint=False)
cc,nn,bb=frame_at(halo_t)
ha=np.linspace(0,TAU,7,endpoint=False)[:,None]-7*halo_t
halo=cc+(.35+.08*np.cos(6*halo_t))[None,:,None]*(
    np.cos(ha)[...,None]*nn+np.sin(ha)[...,None]*bb)
rng=np.random.default_rng(730)
particle_phase=rng.uniform(0,TAU,1300)
particle_a=rng.uniform(0,TAU,1300)
particle_r=rng.uniform(.20,.56,1300)
particle_speed=rng.integers(1,4,1300)
particle_bright=rng.uniform(.4,1,1300)
# Fixed cinematic star field and dark vignette.
Y,X=np.mgrid[0:H,0:W]
r2=((X-540)/650)**2+((Y-880)/820)**2
v=np.exp(-r2*3.5)
bg=np.zeros((H,W,3),dtype=np.uint8)
for i,(base,fade) in enumerate([(3,6),(6,13),(15,25)]):
    bg[...,i]=np.clip(base+fade*v,0,255).astype(np.uint8)
base=Image.fromarray(bg)
d=ImageDraw.Draw(base)
for _ in range(440):
    x=int(rng.integers(30,1050));y=int(rng.integers(200,1590))
    k=float(rng.uniform(.05,1)**3)
    color=tuple(int(q*k) for q in (125,166,200))
    d.point((x,y),fill=color)
for _ in range(35):
    x=int(rng.integers(70,1010)); y=int(rng.integers(350,1350))
    r=float(rng.choice([1.1,1.7,2.1]))
    d.ellipse((x-r,y-r,x+r,y+r),fill=(47,66,88))
# Typography remains clear of social platform interface.
def center(draw,y,txt,f,col): draw.text((540,y),txt,font=f,fill=col,anchor='mt')
center(d,218,'L O V E D A T A S C I E N C E',font('DejaVuSansMono',21),(143,170,190))
center(d,274,'A Curve Without an End',font('DejaVuSerif',56),(246,231,204))
center(d,350,'T H E   ( 2 , 3 )   T O R U S   K N O T',font('DejaVuSansMono',20),(144,175,197))
center(d,1408,'One continuous curve, forever returning to itself.',
       font('DejaVuSerif',30),(227,216,196))
center(d,1463,'x = (R + r cos 3t) cos 2t',font('DejaVuSansMono',25),(127,180,203))
center(d,1501,'y = (R + r cos 3t) sin 2t',font('DejaVuSansMono',25),(127,180,203))
center(d,1539,'z = r sin 3t',font('DejaVuSansMono',25),(127,180,203))
center(d,1614,'@lovedatascience',font('DejaVuSansMono',22),(203,149,151))
def project(a):
    z=a[...,2]
    scale=165*6.8/(6.8-z)
    return np.stack((S/2+a[...,0]*scale,S/2-a[...,1]*scale),axis=-1),z
def points(canvas,xy,z,col):
    # Far-to-near draw produces correct visible ordering of opaque points.
    q=np.rint(xy).astype(int); q=np.clip(q,1,S-2)
    order=np.argsort(z)
    q=q[order]; col=np.clip(col[order],0,255).astype(np.uint8)
    canvas[q[:,1],q[:,0]]=col
    # Adjacent subpixels create a luminous filament, retaining depth order.
    for dx,dy in [(1,0),(0,1)]:
        a=canvas[q[:,1]+dy,q[:,0]+dx]
        canvas[q[:,1]+dy,q[:,0]+dx]=np.maximum(a,(col*.52).astype(np.uint8))
def render(time):
    phase=TAU*time/DURATION
    # A complete camera orbit, ending at its starting orientation.
    A=rot_z(.20*np.sin(phase))@rot_x(.80+.38*np.sin(phase))@rot_z(phase+.27)
    v=flat@A.T; norm=normflat@A.T
    pos,z=project(v)
    illum=np.clip(norm@unit(np.array([-.65,.6,1.])),0,1)
    fill=np.clip(norm@unit(np.array([.8,-.4,.45])),0,1)
    # Warm and cool light sweep along the actual surface.
    mix=.5+.5*np.sin(3*ts+2*phase)
    warm=np.array([255,202,126]); cool=np.array([98,206,255])
    color=mix[:,None]*warm+(1-mix[:,None])*cool
    pulse=.45+.55*(.5+.5*np.cos(7*ts-3*phase))**5
    gain=(.25+.75*illum+.27*fill)*(.71+.29*pulse)*(.72+.28*np.clip((z+2.6)/5.2,0,1))
    cols=color*gain[:,None]+(illum**12)[:,None]*40
    canvas=np.zeros((S,S,3),dtype=np.uint8)
    # Draw the outer helixes first (translucent impression).
    hp,hz=project(halo@A.T)
    hcol=np.broadcast_to(np.array([43,87,119]),(hp.size//2,3)).copy()
    points(canvas,hp.reshape(-1,2),hz.ravel(),hcol)
    points(canvas,pos,z,cols)
    # Each moving spark follows the analytic curve, not a random screen path.
    pt=particle_phase+particle_speed*phase
    pc,pn,pb=frame_at(pt)
    angle=particle_a+3*pt-2*phase
    p=(pc+particle_r[:,None]*(np.cos(angle)[:,None]*pn+np.sin(angle)[:,None]*pb))@A.T
    pp,pz=project(p)
    bright=particle_bright*(.45+.55*(.5+.5*np.sin(5*pt+particle_a))**4)
    pcol=bright[:,None]*np.array([255,220,169])
    points(canvas,pp,pz,pcol)
    core=Image.fromarray(canvas)
    # Multiscale optical bloom; no generated imagery.
    bloom=(core.resize((500,500),Image.Resampling.BILINEAR)
           .filter(ImageFilter.GaussianBlur(5))
           .resize((S,S),Image.Resampling.BILINEAR))
    narrow=core.filter(ImageFilter.GaussianBlur(2))
    arr=np.clip(np.asarray(core).astype(np.float32)+np.asarray(narrow)*.67
                +np.asarray(bloom)*1.9,0,255).astype(np.uint8)
    im=base.copy()
    # Additive composite preserves the surrounding star field.
    region=np.array(im.crop((40,390,1040,1390)),dtype=np.uint16)
    im.paste(Image.fromarray(np.minimum(region+arr,255).astype(np.uint8)),(40,390))
    return im
if __name__=='__main__':
    if '--preview' in sys.argv:
        render(1.4).save(P/'preview.png');render(6).save(P/'preview2.png');sys.exit()
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo',
         '-pixel_format','rgb24','-video_size',f'{W}x{H}',
         '-framerate',str(FPS),'-i','-','-an','-c:v','libx264',
         '-preset','fast','-crf','17','-pix_fmt','yuv420p',
         '-movflags','+faststart',str(P/'A_Curve_Without_an_End.mp4')]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(FPS*DURATION):
        proc.stdin.write(render(i/FPS).tobytes())
        if i%90==0: print(i,flush=True)
    proc.stdin.close()
    if proc.wait()!=0: raise RuntimeError('Encoding failed')
