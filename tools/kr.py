import numpy as np
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
SZ={'Galmuri7':8,'Galmuri9':10,'Galmuri11':12,'Galmuri11-Bold':12,'Galmuri14':15}
@lru_cache(None)
def font(n): return ImageFont.truetype('work/font/%s.ttf'%n,SZ[n])
def width(s,n): return int(round(font(n).getlength(s)))
def line(s,n='Galmuri11',h=None):
    """원래 크기 그대로 0/1 비트맵"""
    f=font(n); w=max(1,width(s,n)); h=h or SZ[n]+4
    im=Image.new('1',(w+2,h),0); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((0,0),s,font=f,fill=1)
    return np.array(im).astype(np.uint8)
def outline(a):
    b=np.zeros((a.shape[0]+2,a.shape[1]+2),np.uint8)
    for dy in range(3):
        for dx in range(3): b[dy:dy+a.shape[0],dx:dx+a.shape[1]]|=a
    r=b.copy(); r[1:-1,1:-1]+=a; return r   # 1 외곽 2 본체
def trim(a):
    y=np.flatnonzero(a.any(1)); x=np.flatnonzero(a.any(0)); return a[y[0]:y[-1]+1,x[0]:x[-1]+1]
