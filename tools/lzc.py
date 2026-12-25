"""GAME 압축기: 플래그(1=원본 워드) + 참조(거리12|길이-3)"""
import numpy as np,struct
from numba import njit
@njit(cache=True)
def _parse(w):
    n=len(w); H=65536; head=np.full(H,-1,np.int64); prev=np.full(n,-1,np.int64)
    ML=np.zeros(n,np.int64); MD=np.zeros(n,np.int64)
    for i in range(n):
        if i+2<n:
            h=(w[i]*31+w[i+1]*1009+w[i+2]*7)&65535; j=head[h]; c=0
            while j>=0 and i-j<=4095 and c<4096:
                l=0
                while l<18 and i+l<n and w[j+l]==w[i+l]: l+=1
                if l>ML[i]: ML[i]=l; MD[i]=i-j
                if l==18: break
                j=prev[j]; c+=1
            prev[i]=head[h]; head[h]=i
    cost=np.zeros(n+1,np.int64); ch=np.zeros(n,np.int64)
    for i in range(n-1,-1,-1):
        cost[i]=cost[i+1]+17; ch[i]=1
        for l in range(3,ML[i]+1):
            if cost[i+l]+17<cost[i]: cost[i]=cost[i+l]+17; ch[i]=l
    return ch,MD
def enc(b):
    if len(b)&1: b=b+b'\0'
    w=np.frombuffer(b,'>u2').astype(np.int64); ch,MD=_parse(w); n=len(w)
    o=[];i=0
    while i<n:
        f=0; g=[]
        for k in range(16):
            if i>=n: break
            if ch[i]==1: f|=1<<(15-k); g.append(int(w[i])); i+=1
            else: g.append(int(MD[i])<<4|int(ch[i])-3); i+=int(ch[i])
        o.append(f); o+=g
    return struct.pack('>I',0x80000000|(n-1))+struct.pack('>%dH'%len(o),*o)
if __name__=='__main__':
    import sys,pickle,time; sys.path.insert(0,'work'); from lz import dec
    from cut import get
    U,I=pickle.load(open('work/un.pkl','rb'))
    for n in ['GAME.BIN','KIRI.BIN','BG_FONT.BG4','STAFFCHR.BIN','CLEAR.BIN']:
        t=time.time(); e=enc(U[n]); assert dec(e)[0]==U[n] or not I[n]; print(n,I[n],len(get(n)),len(e),round(time.time()-t,1))
