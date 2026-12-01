from PIL import Image, ImageDraw, ImageFont
import numpy as np
import os
from pathlib import Path
W,H,FPS,N=1920,1080,30,1965
M=1845
BG='#10131B'; PANEL='#1B202C'; GRID='#344052'; INK='#F9F6EF'; MUTED='#A9B4C6'; CYAN='#79E4E3'; GOLD='#FFD06C'; PINK='#FF6386'; DARK='#0C1119'
F={}
def txt(d,xy,s,size=22,c=INK,k='normal',a='la'):
    key=(size,k)
    if key not in F:
        font='DejaVuSans'+{'normal':'.ttf','bold':'-Bold.ttf','mono':'Mono.ttf'}[k]
        font_dir=Path(os.environ.get('DEJAVU_FONT_DIR','/usr/share/fonts/truetype/dejavu'))
        try: F[key]=ImageFont.truetype(str(font_dir/font),size)
        except OSError: F[key]=ImageFont.truetype(font,size)
    d.text(xy,s,font=F[key],fill=c,anchor=a)
def line(d,p,c=INK,w=2):d.line([tuple(map(float,q)) for q in p],fill=c,width=w,joint='curve')
def dot(d,x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def panel(d,b,c=PANEL):d.rounded_rectangle(b,17,fill=c,outline='#273240',width=1)
