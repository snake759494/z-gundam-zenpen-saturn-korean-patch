"""인게임 대사(GAME.BIN)와 글꼴(BG_FONT.BG4)"""
import re,struct,re,numpy as np
from cmap import C
import kr
KEEP='！？①②ζ0123456789□'
def load():
    B={};cur=None
    for ln in open('work/tr/game.txt',encoding='utf-8').read().split('\n'):
        if ln.startswith('@'): cur=int(ln[1:],16); B[cur]=[['']]; B[cur]=[[]]; continue
        if cur is None: continue
        if ln in('-','='): B[cur].append([]); continue
        B[cur][-1].append(ln)
    return {k:[[x for x in m if x!=''] for m in v] for k,v in B.items()}
def norm(s): return re.sub(r'([,.!?…]) +',r'\1',s).replace('!','！').replace('?','？').replace(' ','□')
def build(gb,fb):
    B=load(); g=bytearray(gb); cm={c:i for i,c in enumerate(C) if c in KEEP}
    cm['□']=C.index('□')
    used=sorted({ch for v in B.values() for m in v for l in m for ch in norm(l)}-set(cm))
    free=[i for i,c in enumerate(C) if c not in KEEP]
    print('글자',len(used),'빈칸',len(free)); assert len(used)<=len(free)
    for c,i in zip(used,free): cm[c]=i
    def rd(o):
        w=[]
        while True:
            v=struct.unpack_from('>H',gb,o)[0]; w.append(v); o+=2
            if v==0xffff: return w
    for o,ms in B.items():
        if o==0x3a9fa: continue
        w=rd(o); ctr=[v for v in w if 0xfffb<=v<=0xfffd]
        # 끝의 빈 메시지 처리
        tail=[]
        i=len(w)-1
        while w[i]>=0xfffe: tail.insert(0,w[i]); i-=1
        if ms and ms[-1]==[]: ms=ms[:-1]
        assert len(ms)==len(ctr),(hex(o),len(ms),len(ctr))
        out=[]
        for k,(m,c) in enumerate(zip(ms,ctr)):
            assert 1<=len(m)<=3,(hex(o),m)
            for l in m:
                l=norm(l); assert len(l)<=15,(l,len(l)); out+=[cm[ch] for ch in l]+[0xfffe]
            out+=[c]+([0xfffe] if k<len(ms)-1 else tail)
        if len(out)>len(w): print('넘침',hex(o),len(out),len(w)); continue
        g[o:o+len(out)*2]=struct.pack('>%dH'%len(out),*out)
        g[o+len(out)*2:o+len(w)*2]=b'\xff\xff'*(len(w)-len(out))
    # 지원 대사: 다시 채우고 포인터 갱신
    o=0x3a9fa; ms=B[o]; e0=0x3acbe; mp={}; p=o; q=o
    olds=[]
    while p<0x3ad10 and len(olds)<len(ms):
        if struct.unpack_from('>H',gb,p)[0]>=0xfffb: p+=2; continue
        w=rd(p); olds.append((p,w)); p+=len(w)*2
    assert len(olds)==len(ms),(len(olds),len(ms))
    for (p,w),m in zip(olds,ms):
        if p>=0x3acc0 and q<=0x3acc2: q=0x3acc2; assert p==0x3acc2
        mp[p]=q; out=[]
        for l in m:
            l=norm(l); assert len(l)<=15,l; out+=[cm[ch] for ch in l]+[0xfffe]
        out+=[0xfffd,0xffff]; g[q:q+len(out)*2]=struct.pack('>%dH'%len(out),*out); q+=len(out)*2
        if p<0x3acbe: assert q<=0x3acbe
    assert q<=0x3ad10,hex(q); n=0
    for a in list(range(0x3af54,0x3b404,4))+list(range(0x3b6b8,0x3ba00,4)):
        v=struct.unpack_from('>I',gb,a)[0]-0x06066000
        if v in mp: struct.pack_into('>I',g,a,mp[v]+0x06066000); n+=1
    print('지원대사 포인터',n)
    f=bytearray(fb)
    for c in used:
        a=np.ones((16,16),np.uint8)
        if c=='…':
            for x in(2,7,12): a[11:13,x:x+2]=15
        else:
            b=kr.trim(kr.line(c,'Galmuri14',20)); full=kr.line(c,'Galmuri14',20)
            y0=np.flatnonzero(full.any(1))[0]; x0=np.flatnonzero(full.any(0))[0]
            h,w=b.shape
            if '가'<=c<='힣': yy=y0-YO; xx=x0+1
            else: yy=y0-YO; xx=1
            yy=max(0,min(16-h,yy)); a[yy:yy+h,xx:xx+w][b>0]=15
        i=cm[c]; q=[a[:8,:8],a[:8,8:],a[8:,:8],a[8:,8:]]
        f[i*128:i*128+128]=b''.join(((t.reshape(-1,2)[:,0]<<4)|t.reshape(-1,2)[:,1]).tobytes() for t in q)
    return bytes(g),bytes(f)
_f=[np.flatnonzero(kr.line(c,'Galmuri14',20).any(1)) for c in '가힣뷁꽃홍룡']
YO=min(v[0] for v in _f)-0
if __name__=='__main__':
    import pickle,sys
    print(YO,[ (v[0],v[-1]) for v in _f],kr.width('가','Galmuri14'))
    U,I=pickle.load(open('work/un.pkl','rb')); g,f=build(U['GAME.BIN'],U['BG_FONT.BG4'])
    from PIL import Image
    b=np.frombuffer(f,np.uint8); px=np.stack([b>>4,b&15],1).reshape(-1,8,8); n=len(px)//4
    s=np.zeros((n//24*17+17,24*17),np.uint8)
    for i in range(n):
        s[i//24*17:i//24*17+16,i%24*17:i%24*17+16]=np.block([[px[i*4],px[i*4+1]],[px[i*4+2],px[i*4+3]]])*17
    Image.fromarray(s).resize((s.shape[1]*2,s.shape[0]*2),0).save('work/png/kfont.png')
