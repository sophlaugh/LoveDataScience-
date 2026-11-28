"""Original silent-film ragtime cue synchronized to the bread-roll dance.
Python generates the score and uses FluidSynth's General MIDI piano samples.
"""
import ctypes as C, numpy as np, wave, subprocess, pathlib, math, os
from ctypes.util import find_library
from scipy.signal import find_peaks,savgol_filter
P=pathlib.Path(__file__).resolve().parent
src=P/'excerpt.mp4'
fps=24; sr=44100; duration=26.
raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(src),'-vf','fps=24,scale=240:180','-f','rawvideo','-pix_fmt','gray','-'])
f=np.frombuffer(raw,dtype=np.uint8).reshape(-1,180,240).astype(float)[:,105:157,75:200]
motion=savgol_filter(np.mean(abs(np.diff(f,axis=0)),axis=(1,2)),7,2)
peaks=(find_peaks(motion,distance=6,prominence=1.3)[0]+1)/fps
# Harmonic plan: original AABA-like comic cue, C major, secondary dominants.
# (bass, voicing, melody as (onset within bar, midi note, duration in beats)).
bars=[
(48,[60,64,67],[(0,76,.65),(.75,79,.35),(1.5,81,.45),(2,79,.65),(3,74,.8)]),
(55,[59,62,65],[(0,71,.45),(.5,74,.4),(1,77,.65),(2,76,.4),(2.5,74,.4),(3.25,71,.5)]),
(48,[60,64,67],[(0,72,.7),(1,76,.4),(1.5,79,.4),(2.5,84,.65),(3.5,79,.4)]),
(52,[60,64,67],[(0,76,.6),(1,74,.4),(1.5,72,.4),(2.5,67,.5),(3.5,69,.4)]),
(53,[57,60,65],[(0,72,.4),(.5,74,.4),(1,77,.7),(2,81,.5),(2.75,79,.45),(3.5,77,.45)]),
(54,[57,60,63],[(0,75,.4),(.5,78,.4),(1.25,81,.7),(2.5,78,.5),(3.5,75,.4)]),
(55,[59,62,65],[(0,74,.6),(1,77,.45),(1.5,79,.45),(2.5,83,.5),(3.5,77,.4)]),
(48,[60,64,67],[(0,76,.6),(1,72,.6),(2,79,.5),(3.0,72,.7)]),
(57,[60,64,69],[(0,84,.75),(1,81,.4),(1.5,76,.4),(2,72,.65),(3,76,.65)]),
(52,[56,59,62],[(0,80,.5),(.5,83,.4),(1.25,86,.55),(2,83,.55),(3.0,80,.7)]),
(57,[60,64,69],[(0,81,.7),(1,79,.5),(1.75,76,.5),(2.5,72,.45),(3.25,69,.55)]),
(50,[57,60,66],[(0,74,.5),(.5,78,.4),(1,81,.6),(2,84,.5),(2.75,81,.4),(3.5,78,.4)]),
(55,[59,62,65],[(0,79,.6),(1,77,.5),(1.75,74,.45),(2.5,71,.4),(3.25,74,.6)]),
(55,[59,62,65],[(0,77,.45),(.5,79,.45),(1,83,.6),(2,86,.5),(2.75,83,.55),(3.5,79,.4)]),
(48,[60,64,67],[(0,76,.65),(.75,79,.4),(1.5,81,.45),(2,79,.6),(3,74,.75)]),
(53,[57,60,65],[(0,72,.5),(.5,74,.4),(1,77,.6),(2,81,.45),(2.75,79,.45),(3.5,77,.4)]),
(50,[57,60,66],[(0,78,.55),(1,81,.5),(1.5,86,.4),(2.5,84,.6),(3.5,81,.4)]),
(55,[59,62,65],[(0,79,.5),(.75,77,.4),(1.5,74,.4),(2,71,.55),(3,74,.6)]),
(48,[60,64,67],[(0,76,.5),(.5,79,.45),(1,84,.75),(2,79,.5),(2.75,76,.4),(3.25,72,.8)]),
]
# Phase and beat derived from the observed motion pulse. Dynamic emphasis
# in note velocity accents reflects nearby detected movement peaks.
beat=1/3
phase=.23
events=[]
def add(t,n,dur,vel,ch=0):
 if t>=duration-.18:return
 t=max(0,t)
 events.append((round(t*sr),1,ch,n,int(vel)));events.append((min(round((t+dur)*sr),int((duration-.08)*sr)),0,ch,n,0))
for i,(bass,voicing,line) in enumerate(bars):
 t=phase+i*4*beat
 # Boom-chick stride: low bass alternates with light clipped chords.
 for j in range(4):
  when=t+j*beat
  if j%2==0:
   b=bass if j==0 else bass-5
   add(when,b,.25,67 if j==0 else 59)
   if j==0:add(when,b-12,.17,41)
  else:
   for k,n in enumerate(voicing):
    add(when+.006*k,n,.15,47+(k==2)*6)
 for j,(on,n,l) in enumerate(line):
  when=t+on*beat
  dist=np.min(abs(peaks-when))
  vel=75+(8 if dist<.075 else 0)+(5 if j==0 else 0)
  add(when,n,l*beat,vel)
  # Light ragtime octave accents on the ends of selected phrases
  if i in (3,7,13,17) and j==0:add(when,n-12,l*beat,46)
# quiet pickup and final punctuation
add(.025,67,.15,65);add(.10,69,.13,56)
for n in (48,60,64,67,72,84):add(25.52,n,.32,75 if n in (48,84) else 54)
# FluidSynth offline rendering via libfluidsynth
lib=C.CDLL(os.environ.get('FLUIDSYNTH_LIB') or find_library('fluidsynth') or 'libfluidsynth.so.3')
def sig(name,rest,*args):
 fn=getattr(lib,name);fn.restype=rest;fn.argtypes=list(args);return fn
ptr=C.c_void_p; I=C.c_int
newsettings=sig('new_fluid_settings',ptr)
settingnum=sig('fluid_settings_setnum',I,ptr,C.c_char_p,C.c_double)
settingsint=sig('fluid_settings_setint',I,ptr,C.c_char_p,I)
newsynth=sig('new_fluid_synth',ptr,ptr)
sfload=sig('fluid_synth_sfload',I,ptr,C.c_char_p,I)
program=sig('fluid_synth_program_change',I,ptr,I,I)
on=sig('fluid_synth_noteon',I,ptr,I,I,I)
off=sig('fluid_synth_noteoff',I,ptr,I,I)
write=sig('fluid_synth_write_float',I,ptr,I,ptr,I,I,ptr,I,I)
settings=newsettings()
settingnum(settings,b'synth.sample-rate',sr);settingnum(settings,b'synth.gain',0.85)
settingsint(settings,b'synth.reverb.active',1);settingsint(settings,b'synth.chorus.active',0)
synth=newsynth(settings)
soundfont=pathlib.Path(os.environ.get('LDS_SOUNDFONT','/usr/share/sounds/sf2/TimGM6mb.sf2'))
if not soundfont.is_file(): raise FileNotFoundError(f'SoundFont missing: {soundfont}; set LDS_SOUNDFONT')
assert sfload(synth,os.fsencode(soundfont),1)>=0
program(synth,0,1) # Bright Acoustic Piano
total=int(duration*sr); mix=np.zeros((total,2),dtype=np.float32)
events.sort(key=lambda q:(q[0],q[1]))
at=0
def render(start,end):
 n=end-start
 if n<=0:return
 a=np.zeros((n,2),dtype=np.float32)
 write(synth,n,a.ctypes.data,0,2,a.ctypes.data,1,2)
 mix[start:end]=a
for sample,typ,ch,n,v in events:
 render(at,sample);at=sample
 if typ:on(synth,ch,n,v)
 else:off(synth,ch,n)
render(at,total)
# Normalize with soft headroom, very brief fade out.
peak=np.max(abs(mix)); assert peak>.001
mix=mix*(.83/peak)
fade=int(sr*.16);mix[-fade:]*=np.linspace(1,0,fade)[:,None]
with wave.open(str(P/'LoveDataScience_Original_Ragtime.wav'),'wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(np.int16(np.clip(mix,-1,1)*32767).tobytes())
print('notes:',len(events)//2,'peak:',float(np.max(abs(mix))), 'duration:',len(mix)/sr)
