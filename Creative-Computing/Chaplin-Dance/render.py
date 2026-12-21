"""LoveDataScience: The Algorithm of a Dance. Authentic archival frames to ASCII.
Run: python render.py [--preview]; needs numpy, Pillow, FFmpeg and DejaVu fonts."""
from pathlib import Path
import subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P=Path(__file__).parent
W,H,FPS=1080,1920,24
F=str(Path(os.environ.get('LDS_FONT_DIR','/usr/share/fonts/truetype/dejavu'))) + '/'
def font(n,s):return ImageFont.truetype(F+n+'.ttf',s)
serif=font('DejaVuSerif',64); sub=font('DejaVuSans',27); mono=font('DejaVuSansMono',20)
tiny=font('DejaVuSansMono',17); bold=font('DejaVuSans-Bold',23)
cream=(242,231,211); cyan=(143,215,231); gold=(246,198,127); muted=(154,173,191); bg=(8,14,24)
C,R,CW,CH=102,63,9,13
ramp=' .:-=+*#%@'
af=font('DejaVuSansMono',13)
atlas=[]
for ch in ramp:
 a=Image.new('L',(CW,CH)); ImageDraw.Draw(a).text((CW/2,CH/2),ch,anchor='mm',font=af,fill=255);atlas.append(np.asarray(a))
atlas=np.stack(atlas)
raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(P/'excerpt.mp4'),'-vf',f'fps={FPS},scale=480:360','-an','-f','rawvideo','-pix_fmt','gray','-'])
expected_frames=26*FPS
frame_bytes=360*480
if len(raw)!=expected_frames*frame_bytes:
 raise ValueError(f"Expected {expected_frames} complete 480x360 grayscale frames; received {len(raw)} bytes")
frames=np.frombuffer(raw,dtype=np.uint8).reshape(expected_frames,360,480)
# Entire performing area, including both rolls and the broad head sways.
x1,y1,x2,y2=80,27,458,355
crop=frames[:,y1:y2,x1:x2]
ref=np.percentile(crop[::5],45,axis=0).astype(np.float32)
yy,xx=np.mgrid[0:y2-y1,0:x2-x1]
# Stationary background remains subdued, hands and facial details preserved.
focus=np.exp(-((xx-193)/216)**6-((yy-167)/205)**6)
def art(i):
 lum=crop[i].astype('float32')
 blur=np.asarray(Image.fromarray(crop[i]).filter(ImageFilter.GaussianBlur(5))).astype('float32')
 local=np.clip((lum-blur)/65,-.3,.85)
 motion=np.clip(abs(lum-ref)/38,0,1)
 signal=np.clip((np.maximum(lum-8,0)/235)**.62 + .28*local,0,1)
 # Give the dark rolls a localized contrast lift; reduce the static table.
 feet=np.exp(-((xx-192)/110)**4-((yy-265)/65)**4)
 lift=feet*(.34*np.clip((lum-ref)/25,0,1)+.24*np.clip(local*2,0,1))
 table=np.clip((yy-287)/30,0,1)
 val=np.clip((signal*(.37+.63*motion)+lift)*focus*(1-.45*table*(1-motion)),0,1)
 # Keep the face and the bread rolls even during the pauses. Local contrast
 # recovers dark fork/roll contours without generating new movements.
 v=np.asarray(Image.fromarray(np.uint8(val*255)).resize((C,R),Image.Resampling.BOX))/255
 idx=np.clip(np.rint(np.maximum(0,v-.035)**.70*(len(ramp)-1)),0,len(ramp)-1).astype('int32')
 a=atlas[idx]
 warmth=np.clip(v*1.35,0,1)[...,None]
 tint=np.array(cyan)*(1-warmth)+np.array(gold)*warmth
 color=(tint*(.65+.35*v[...,None])).astype('uint16')
 rgb=(a[...,None].astype('uint16')*color[:,:,None,None,:]//255).astype('uint8')
 im=Image.fromarray(rgb.transpose(0,2,1,3,4).reshape(R*CH,C*CW,3))
 glow=im.filter(ImageFilter.GaussianBlur(2.5))
 return Image.fromarray(np.minimum(np.array(im,dtype=np.uint16)+np.array(glow,dtype=np.uint16)//3,255).astype('uint8'))
def rounded(d,b,r=18,fill=(14,25,39),outline=(49,78,97)):
 d.rounded_rectangle(b,r,fill=fill,outline=outline,width=2)
base=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(base)
d.text((65,140),'♥  L O V E D A T A S C I E N C E',font=bold,fill=cyan)
d.text((68,187),'CINEMA THROUGH CODE',font=mono,fill=muted)
d.line((65,225,1015,225),fill=(50,76,94),width=2)
d.text((63,250),'The Algorithm',font=serif,fill=cream)
d.text((63,321),'of a Dance',font=serif,fill=cream)
d.text((66,410),'Charlie Chaplin  ·  The Gold Rush',font=sub,fill=muted)
rounded(d,(55,465,1025,1350),fill=(3,8,16))
d.text((76,487),'COMPUTATIONAL VIEW',font=tiny,fill=cyan)
d.line((76,521,1001,521),fill=(40,65,82),width=1)
rounded(d,(55,1370,1025,1694),fill=(13,23,36))
# vintage TV inset, actual film
rounded(d,(76,1390,452,1674),r=22,fill=(35,45,55),outline=(101,119,130))
d.rounded_rectangle((87,1399,441,1635),12,fill=(3,6,9))
d.text((96,1646),'● ORIGINAL FILM',font=tiny,fill=cyan)
d.ellipse((415,1650,424,1659),fill=(107,216,167))
d.text((484,1422),'The dance of the rolls',font=font('DejaVuSerif',32),fill=cream)
d.text((485,1495),'Bread, forks and rhythm.',font=sub,fill=gold)
d.text((485,1545),'The very same motion,',font=sub,fill=muted)
d.text((485,1585),'drawn with characters.',font=sub,fill=muted)
d.text((76,1727),'Original silent film  /  United Artists',font=tiny,fill=muted)
d.text((76,1762),'@lovedatascience',font=mono,fill=cyan)
def make(i):
 frame=base.copy()
 frame.paste(art(i),(81,525))
 src=Image.fromarray(frames[i]).convert('RGB').resize((312,234),Image.Resampling.LANCZOS)
 frame.paste(src,(108,1400))
 return frame
if __name__=='__main__':
 for t in [0,3,10,18,24]:
  make(t*FPS).save(P/f'preview_{t}.png')
 if '--preview' in sys.argv: sys.exit()
 out=P/'silent_render.mp4'
 encoder=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
 for i in range(len(frames)):
  encoder.stdin.write(make(i).tobytes())
  if i%120==0: print(i,flush=True)
 encoder.stdin.close();assert encoder.wait()==0
