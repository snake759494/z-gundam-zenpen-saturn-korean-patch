"""상주 자막 엔진: 0x06004000, VDP1 스프라이트로 자막 한 장을 덧그림"""
import struct,numpy as np,kr
from sh2 import asm
BASE=0x06004000; END=0x06010000; TEX=0x7E000; LUT=0x7F400; NMOV=24; H=32
YPOS=180
SRC='''
movhook:
 mov.l r8,@-r15
 mov.l r14,@-r15
 sts.l pr,@-r15
 mov.l =0x0601f930,r1
 jsr @r1
 nop
 mov.l =0x0605a6a4,r1
 mov.w @r1,r0
 shll r0
 mov.l =0x0605a710,r1
 mov.w @(r0,r1),r8
 mov.l =0x0605a6b0,r1
 mov.l @r1,r4
 mov.l =0x06028cac,r1
 jsr @r1
 nop
 shlr2 r0
 shlr r0
 mov r0,r5
 mov r8,r4
 bsr show
 nop
 lds.l @r15+,pr
 mov.l @r15+,r14
 rts
 mov.l @r15+,r8
.pool
; r4=표 번호 r5=시각(1/75초)
show:
 mov.l r8,@-r15
 sts.l pr,@-r15
 mov #NT,r1
 cmp/hs r1,r4
 bt none
 mov.l =TAB,r1
 shll2 r4
 add r4,r1
 mov.l @r1,r1
 tst r1,r1
 bt none
look:
 mov.w @r1+,r2
 extu.w r2,r2
 mov.w @r1+,r3
 extu.w r3,r3
 mov.w @r1+,r6
 mov.l =0xffff,r0
 cmp/eq r0,r2
 bt none
 cmp/hs r2,r5
 bf look
 cmp/hs r3,r5
 bt look
 extu.w r6,r6
 shll r6
 mov.l =TEXT,r8
 add r6,r8
 mov.l =CUR,r1
 mov.l @r1,r2
 cmp/eq r2,r8
 bt draw
 mov.l r8,@r1
 bsr render
 nop
draw:
 mov.l =CMD,r5
 mov.l =0x0601f930,r1
 jsr @r1
 mov #127,r4
 bra out
 nop
none:
 mov.l =CUR,r1
 mov #0,r0
 mov.l r0,@r1
out:
 lds.l @r15+,pr
 rts
 mov.l @r15+,r8
.pool
; r8=글 (y,x,글자…,FFFE|FFFF)
render:
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r10,@-r15
 mov.l r11,@-r15
 mov.l r12,@-r15
 mov.l r13,@-r15
 mov.l r14,@-r15
 mov.l =BUF,r1
 mov.l =2560,r2
 mov #0,r0
clr:
 mov.l r0,@r1
 dt r2
 bf/s clr
 add #4,r1
 mov.l =320,r14
newl:
 mov.w @r8+,r1
 mov.w @r8+,r2
 mul.l r14,r1
 sts macl,r1
 mov.l =BUF,r10
 add r1,r10
 add r2,r10
gl:
 mov.w @r8+,r0
 cmp/eq #-1,r0
 bt pack
 cmp/eq #-2,r0
 bt newl
 mov #28,r1
 mul.l r0,r1
 sts macl,r9
 mov.l =FONT,r1
 add r1,r9
 mov.w @r9,r0
 and #15,r0
 mov r0,r13
 mov #14,r12
 mov r10,r11
row:
 mov.w @r9+,r2
 shlr2 r2
 shlr2 r2
 shll2 r2
 shll2 r2
 shll16 r2
 mov r11,r3
px:
 tst r2,r2
 bt rowe
 shll r2
 bf pxn
 mov r3,r4
 sub r14,r4
 add #-1,r4
 mov #3,r7
nb:
 mov #3,r6
nb2:
 mov.b @r4,r0
 tst r0,r0
 bf nb3
 mov #1,r0
 mov.b r0,@r4
nb3:
 dt r6
 bf/s nb2
 add #1,r4
 add r14,r4
 dt r7
 bf/s nb
 add #-3,r4
 mov #2,r0
 mov.b r0,@r3
pxn:
 bra px
 add #1,r3
rowe:
 dt r12
 bf/s row
 add r14,r11
 bra gl
 add r13,r10
pack:
 mov.l =BUF,r1
 mov.l =0x25c00000+TEX,r2
 mov.l =2560,r3
pk:
 mov #4,r4
 mov #0,r5
pk2:
 mov.b @r1+,r0
 shll2 r5
 shll2 r5
 dt r4
 bf/s pk2
 or r0,r5
 mov.w r5,@r2
 dt r3
 bf/s pk
 add #2,r2
 mov.l =0x25c00000+LUT,r2
 mov.l =0x00008421,r0
 mov.l r0,@r2
 mov.l =0xffff8421,r0
 mov.l r0,@(4,r2)
 mov.l @r15+,r14
 mov.l @r15+,r13
 mov.l @r15+,r12
 mov.l @r15+,r11
 mov.l @r15+,r10
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
.pool
'''
INIT='''
 mov.l =SRCA,r1
 mov.l =DST,r2
 mov.l =CNT,r3
c1:
 mov.l @r1+,r0
 mov.l r0,@r2
 dt r3
 bf/s c1
 add #4,r2
 mov.l =0x060ffc00,r15
 mov.l =0x06010030,r0
 jmp @r0
 nop
.pool
'''
def glyph(c):
    a=kr.line(c,'Galmuri11',16); r=a[:14]; assert not a[14:].any(),c
    w=kr.width(c,'Galmuri11'); assert not r[:,12:].any() and w<=15,(c,w)
    rows=[int(''.join(map(str,(list(q)+[0]*12)[:12])),2)<<4 for q in r]; rows[0]|=w
    return struct.pack('>14H',*rows)
def build(subs,extra_src='',extra_sym=None):
    """subs: {표번호:[(시작초,끝초,[줄..])..]}"""
    nt=max(list(subs)+[NMOV-1])+1
    ch=sorted({c for v in subs.values() for s in v for l in s[2] for c in l}); gi={c:i for i,c in enumerate(ch)}
    font=b''.join(glyph(c) for c in ch); text=[]; recs={}; tx={}
    for k,v in subs.items():
        r=[];pe=0
        for a,b,ls in sorted(v):
            assert 1<=len(ls)<=2 and a<b and a>=pe-1e-6,(k,a,b,ls); pe=b
            key=tuple(ls)
            if key not in tx:
                tx[key]=len(text)
                for i,l in enumerate(ls):
                    w=sum(kr.width(c,'Galmuri11') for c in l); assert w<=300,(l,w)
                    text+=[(1 if i==0 and len(ls)==2 else 16),(320-w)//2]+[gi[c] for c in l]+[0xfffe if i<len(ls)-1 else 0xffff]
            r+=[int(a*75),int(b*75),tx[key]]
        recs[k]=struct.pack('>%dH'%(len(r)+3),*r,0xffff,0xffff,0)
    assert len(text)<65536
    sym=dict(NT=nt,TEX=TEX,LUT=LUT,TAB=BASE,TEXT=BASE,FONT=BASE,BUF=BASE,CUR=BASE,CMD=BASE,ESTATE=BASE); sym.update(extra_sym or {})
    code,_=asm(SRC+extra_src,BASE,sym)
    p=BASE+len(code)+3&~3; lay={}
    cmd=struct.pack('>HHHHHH',0x1000,0,0x0088,LUT//8,TEX//8,(320//8)<<8|H)+struct.pack('>hh',0,YPOS)+b'\0'*16
    lay['CMD']=p; p+=32; lay['TAB']=p; p+=nt*4; rp={}
    for k,b in recs.items(): rp[k]=p; p+=len(b)
    lay['TEXT']=p=p+3&~3; p+=len(text)*2; lay['FONT']=p=p+3&~3; p+=len(font); p=p+3&~3; fileend=p
    lay['CUR']=p; p+=4; lay['ESTATE']=p; p+=32; lay['BUF']=p; p+=320*H
    print('자막 엔진: 글자',len(ch),'글',len(text)*2,'저장',fileend-BASE,'사용',hex(p)); assert p<=END
    sym.update(lay); code,s2=asm(SRC+extra_src,BASE,sym)
    o=bytearray(fileend-BASE); o[:len(code)]=code; o[lay['CMD']-BASE:][:0]=b''
    def put(a,b): o[a-BASE:a-BASE+len(b)]=b
    put(lay['CMD'],cmd)
    for k in range(nt): put(lay['TAB']+k*4,struct.pack('>I',rp.get(k,0)))
    for k,b in recs.items(): put(rp[k],b)
    put(lay['TEXT'],struct.pack('>%dH'%len(text),*text)); put(lay['FONT'],font)
    # 시작할 때 CUR·상태를 0으로
    o+=b'\0'*36
    return bytes(o),s2
def patch0(b0,eng,s2):
    d=bytearray(b0); assert struct.unpack_from('>I',d,0x537c)[0]==0x0601f930
    struct.pack_into('>I',d,0x537c,s2['movhook'])
    while len(d)&3: d+=b'\0'
    ia=0x06010000+len(d); n=len(eng)//4
    c,_=asm(INIT,ia,dict(SRCA=0,DST=BASE,CNT=n)); c,_=asm(INIT,ia,dict(SRCA=ia+len(c),DST=BASE,CNT=n))
    st,_=asm(' mov.l =X,r0\n jmp @r0\n nop\n.pool',0x06010000,dict(X=ia)); assert len(st)<=16
    d[:len(st)]=st; d+=c+eng; assert 0x06010000+len(d)<=0x06066000,hex(len(d)); return bytes(d)
