"""그림 한글화: 스테이지 제목, 세이브 경고, 스태프롤"""
import struct,json,numpy as np,kr
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def F(n,s): return ImageFont.truetype(n+'.ttf',s)
def text(s,font,size,track=0):
    f=F(font,size); w=sum(f.getlength(c)+track for c in s)-track; im=Image.new('L',(int(w)+8,size*2),0); d=ImageDraw.Draw(im); x=2
    for c in s: d.text((x,size//4),c,font=f,fill=255); x+=f.getlength(c)+track
    a=np.asarray(im); xs=np.flatnonzero(a.any(0)); return a[:,xs[0]:xs[-1]+1]
def fit(font,h,s='가힣름'):
    """글자 높이가 h가 되는 글꼴 크기"""
    z=8
    while True:
        a=text(s,font,z+1); y=np.flatnonzero((a>100).any(1))
        if y[-1]-y[0]+1>h: return z
        z+=1
def crop(a,font,size):
    b=text('가힣름',font,size); y=np.flatnonzero((b>60).any(1)); return a[max(0,y[0]-1):y[-1]+3]
def tiles16(s,maxn):
    """16x16 분할 → (문자, 맵) 0번은 빈칸"""
    H,W=s.shape; D={bytes(256):0}; L=[np.zeros((16,16),np.uint8)]; m=np.zeros((H//16,W//16),int)
    for y in range(H//16):
        for x in range(W//16):
            t=s[y*16:y*16+16,x*16:x*16+16]; k=t.tobytes()
            if k not in D: D[k]=len(L); L.append(t)
            m[y,x]=D[k]
    assert len(L)<=maxn,(len(L),maxn); return L,m
def pack4(L):
    o=b''
    for t in L:
        for q in (t[:8,:8],t[:8,8:],t[8:,:8],t[8:,8:]): r=q.reshape(-1,2); o+=((r[:,0]<<4)|r[:,1]).astype(np.uint8).tobytes()
    return o
TITLE=['검은 건담','캡슐 속','사이드 1 탈출','대기권 돌입','자브로의 바람','셔틀 발진','카츠의 출격','하얀 어둠을 헤치고','홍콩 시티','제타의 고동']
def stl(U,N):
    fn='NanumSquareNeo-dEb'; sz=fit(fn,28)
    for c,t in zip('123456789A',TITLE):
        n='STAGE%s.STL'%c; b=U[n]; h=list(struct.unpack('>10I',b[:40])); o=[40]
        for v in h: o.append(o[-1]+v)
        P=[b[o[i]:o[i+1]] for i in range(10)]; rest=b[o[10]:]
        # 원본 위치 측정
        px=np.frombuffer(P[6],np.uint8); px=np.stack([px>>4,px&15],1).reshape(-1,4,8,8); g=np.block([[px[:,0],px[:,1]],[px[:,2],px[:,3]]]) if 0 else np.concatenate([np.concatenate([px[:,0],px[:,1]],2),np.concatenate([px[:,2],px[:,3]],2)],1)
        m=np.frombuffer(P[7],'>u2').astype(int).reshape(32,32); s=np.zeros((224,320),np.uint8)
        for y in range(14):
            for x in range(20): s[y*16:y*16+16,x*16:x*16+16]=g[m[y,x]&0x3ff]
        ys=np.flatnonzero(s.any(1)); xs=np.flatnonzero(s.any(0)); cy=(ys[0]+ys[-1]+1)/2; cx=(xs[0]+xs[-1]+1)/2
        W0=xs[-1]-xs[0]+1; tr=max(k for k in range(0,10) if k==0 or text(t,fn,sz,k).shape[1]<=min(W0,264)); a=text(t,fn,sz,tr); yy=np.flatnonzero(a.any(1)); a=a[yy[0]:yy[-1]+1]; H,W=a.shape
        v=np.zeros((224,320),np.uint8); y0=int(round(cy-H/2)); x0=int(round(cx-W/2)); assert x0>=8 and x0+W<=312
        v[y0:y0+H,x0:x0+W]=(a.astype(int)*15+127)//255
        L,mm=tiles16(v,200); M=np.zeros((32,32),int); M[:14,:20]=mm
        P[6]=pack4(L); P[7]=M.astype('>u2').tobytes()
        P[8]=b''.join(struct.pack('>H',0 if i==0 else 0x8000|(q:=min(31,6+i*25//15))|q<<5|q<<10) for i in range(16))
        if len(P[6])<h[6]: P[6]+=bytes(h[6]-len(P[6]))
        h[6]=len(P[6]); N[n]=struct.pack('>10I',*h)+b''.join(P)+rest
        print(n,'제목 문자',len(L),'원본',len(px),(ys[0],ys[-1],xs[0],xs[-1]),'→',(y0,y0+H-1,x0,x0+W-1))
WARN={'DST':(72,['기록을 제대로 불러오지','못했습니다.']),'INI':(64,['          백업 준비가','되어 있지 않습니다.','본체의 저장 데이터 관리','화면에서 준비해 주십시오.','(초기화해 주십시오.)']),'EMP':(56,['저장하려면 본체의 남은','용량이      필요합니다.','본체의 저장 데이터 관리','화면에서 빈 용량을','확보해 주십시오.'])}
EDGE=9
def warn(U,N):
    b=U['WARN_SCT.CHR']; n=len(b)//32; M={k:np.frombuffer(U['WARN_%s.SCR'%k],'>u2').astype(int).reshape(64,64).copy() for k in WARN}
    ref=set(); 
    for k,m in M.items(): ref|=set(m[:28,:40].ravel().tolist())
    keep={1}; res=set(range(0x140,0x170))|set(range(0x180,0x1b0)); free=sorted(ref-keep-{0}-res); D={}; o=bytearray(b); bg=b[32:64]; assert bg==b'\x88'*32
    for k,(y0,L) in WARN.items():
        s=np.full((224,320),8,np.uint8)
        for i,l in enumerate(L):
            a=kr.line(l,'Galmuri14',16); y=y0+i*16
            if k=='EMP' and i==1:
                p=kr.line('용량이','Galmuri14',16); q=kr.line('필요합니다.','Galmuri14',16)
                s[y:y+16,56:56+p.shape[1]][p>0]=1; s[y:y+16,160:160+q.shape[1]][q>0]=1; continue
            if k=='INI' and i==0:   # 앞 80픽셀은 게임이 기기 이름 문자(0x140+기기*10)로 채움
                a=kr.line('백업 준비가','Galmuri14',16); s[y:y+16,136:136+a.shape[1]][a>0]=1; continue
            s[y:y+16,56:56+a.shape[1]][a>0]=1
        for y in range(28):
            for x in range(40):
                t=s[y*8:y*8+8,x*8:x*8+8]; r=t.reshape(-1,2); q=((r[:,0]<<4)|r[:,1]).astype(np.uint8).tobytes()
                if q==bg: M[k][y,x]=1; continue
                if q not in D: D[q]=free.pop(0) if free else len(o)//32; o[D[q]*32:D[q]*32+32]=q
                M[k][y,x]=D[q]
        N['WARN_%s.SCR'%k]=M[k].astype('>u2').tobytes()
    for d,t in enumerate(['본체RAM의','카트리지의']):
        a=kr.line(t,'Galmuri14',16); assert a.shape[1]<=80,a.shape; g=np.full((16,80),8,np.uint8); f=np.zeros((18,82),bool); f[1:17,1:1+a.shape[1]]=a>0
        e=np.zeros((16,80),bool)
        for dy in(0,1,2):
            for dx in(0,1,2): e|=f[dy:dy+16,dx:dx+80]
        g[e]=EDGE; g[f[1:17,1:81]]=1; print(t,a.shape)
        for y in range(2):
            for x in range(10):
                r=g[y*8:y*8+8,x*8:x*8+8].reshape(-1,2); j=(0x140+y*64+d*10+x)*32; o[j:j+32]=((r[:,0]<<4)|r[:,1]).astype(np.uint8).tobytes()
        if d==0: M['INI'][8:10,7:17]=np.arange(0x140,0x14a)+np.array([[0],[64]])
    N['WARN_INI.SCR']=M['INI'].astype('>u2').tobytes()
    N['WARN_SCT.CHR']=bytes(o); print('경고 문자 사용',len(D),'남음',len(free))
STAFF=json.load(open('work/tr/staff.json',encoding='utf-8'))
RAMP=[0,10,9,8,11,7,13,6,15,5,4,3,2,1]
def staff(U,N):
    ln=json.load(open('work/staffln.json')); assert len(ln)==len(STAFF),(len(ln),len(STAFF))
    S=np.zeros((13*1024,512),np.uint8); O=np.load('work/staff.npy').reshape(-1,512); fn='NanumSquareNeo-cBd'
    LUT=np.array([RAMP[int(round(v/255*13))] for v in range(256)],np.uint8)
    for (y0,y1),t in zip(ln,STAFF):
        big=y0//1024==12; T=t.split('|'); xs=np.flatnonzero(O[y0:y1].any(0)); cx=(xs[0]+xs[-1]+1)//2
        z=fit(fn,42 if big else 28)
        rows=[(y0,y1)] if len(T)==1 else [(y0,y0+30),(y0+32,y0+62)]
        for (a0,a1),s in zip(rows,T):
            P=48 if big else 32; w=sum(P if c!=' ' else P//2 for c in s); x=(256-w//2+8)//16*16; cy=(a0+a1+1)//2; y=((cy-P//2)+4)//16*16; oy=max(0,min(P-1,cy-y))
            ref=crop(text('가힣름',fn,z),fn,z).shape[0]
            for c in s:
                if c==' ': x+=P//2; continue
                g=crop(text(c,fn,z),fn,z); H,W=g.shape; H=min(H,P); g=LUT[g[:H]]; yy=y+min(max(0,oy-ref//2),P-H); xx=x+(P-W)//2
                S[yy:yy+H,xx:xx+W]=g; x+=P
    b=U['STAFFCHR.BIN']; sz=struct.unpack('>13I',b[:52]); C=[];MM=b''
    for i in range(13):
        L,m=tiles16(S[i*1024:i*1024+1024],420); m=np.where(m>0,m+(512 if i&1 else 0),0); C.append(pack4(L)); MM+=m.astype('>u2').tobytes()

    N['STAFFCHR.BIN']=struct.pack('>13I',*map(len,C))+b''.join(C); N['STAFFSCR.BIN']=MM
    print('스태프롤',len(b),'→',len(N['STAFFCHR.BIN'])); np.save('work/staffk.npy',S)
def title():
    fn='NanumSquareNeo-cBd'; a=text('기동전사 Z건담 전편 : 제타의 고동',fn,17); y=np.flatnonzero(a.any(1)); a=a[y[0]:y[-1]+1]
    assert a.shape[0]<=24 and a.shape[1]<=248,a.shape; v=np.zeros((24,248),np.uint8); v[(24-a.shape[0])//2:][:a.shape[0],4:4+a.shape[1]]=(a.astype(int)*11+127)//255
    r=v.reshape(-1,2); return ((r[:,0]<<4)|r[:,1]).astype(np.uint8).tobytes(),bytes([0,28,25,22,18,14,9,7,5,3,2,1,1,1,1,1])
def build(U):
    N={}; stl(U,N); warn(U,N); staff(U,N); return N
