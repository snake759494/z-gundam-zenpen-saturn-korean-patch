"""작은 SH-2 조립기: 리터럴은 =식, 라벨은 이름:, 데이터 .long/.word"""
import re,struct
R=lambda s:15 if s=='sp' else int(s[1:])
def asm(src,base,sym=None):
    sym=dict(sym or {}); L=[]
    for ln in src.splitlines():
        ln=ln.split(';')[0].strip()
        while True:
            m=re.match(r'(\w+):\s*',ln)
            if not m: break
            L.append(('lab',m.group(1))); ln=ln[m.end():]
        if ln: L.append(('ins',ln))
    # 배치: .pool 자리에 리터럴을 모음
    pc=base; pend=[]; items=[]
    for k,v in L+[('ins','.pool')]:
        if k=='lab': sym[v]=pc; continue
        if v=='.pool':
            if pend:
                if pc&2: items.append((pc,'nop',None)); pc+=2
                pos={}
                for i,(j,e) in enumerate(pend):
                    if e not in pos: pos[e]=pc; items.append((pc,'.long',e)); pc+=4
                    items[j]=(items[j][0],items[j][1],pos[e])
                pend=[]
            continue
        if v=='.align':
            if pc&2: items.append((pc,'nop',None)); pc+=2
            continue
        m=re.match(r'mov\.l\s+=(.+?),\s*(r\d+)$',v)
        if m: pend.append((len(items),m.group(1).strip())); items.append((pc,'ldpool '+m.group(2),0)); pc+=2; continue
        if v.startswith('.long'): items.append((pc,'.long',v[5:].strip())); pc+=4; continue
        items.append((pc,v,None)); pc+=2
    ev=lambda e:int(eval(e,{},sym)); out=bytearray()
    for pc,v,x in items:
        assert pc-base==len(out)
        if v=='.long': assert pc%4==0; out+=struct.pack('>I',ev(x)&0xffffffff); continue
        out+=struct.pack('>H',enc(v,x,pc,ev))
    return bytes(out),sym
def enc(v,x,pc,ev):
    m=v.split(None,1); op=m[0]; a=[]
    if len(m)>1: a=[t.strip() for t in re.split(r',(?![^(]*\))',m[1])]
    if op=='ldpool':
        d=(x-((pc+4)&~3))//4; assert 0<=d<256,(hex(pc),d); return 0xd000|R(a[0])<<8|d
    N={'nop':9,'rts':0xb,'sett':0x18,'clrt':8}
    if op in N: return N[op]
    if op=='.word': return ev(a[0])&0xffff
    B={'bra':0xa000,'bsr':0xb000}
    if op in B: d=(ev(a[0])-pc-4)//2; assert -2048<=d<2048; return B[op]|d&0xfff
    B={'bt':0x8900,'bf':0x8b00,'bt/s':0x8d00,'bf/s':0x8f00}
    if op in B: d=(ev(a[0])-pc-4)//2; assert -128<=d<128,v; return B[op]|d&0xff
    S={'jsr':0x400b,'jmp':0x402b,'shll':0x4000,'shlr':0x4001,'shll2':0x4008,'shlr2':0x4009,'shll8':0x4018,'shlr8':0x4019,'shll16':0x4028,'shlr16':0x4029,'dt':0x4010,'cmp/pz':0x4011,'cmp/pl':0x4015,'movt':0x29,'rotl':0x4004,'shal':0x4020,'shar':0x4021}
    if op in S: return S[op]|R(a[0].strip('@'))<<8
    s=op[-1] if '.' in op else ''; z={'b':0,'w':1,'l':2}.get(s)
    if op=='sts.l': return 0x4022|R(a[1][2:])<<8
    if op=='lds.l': return 0x4026|R(a[0][1:-1])<<8
    if op=='sts': return 0x1a|R(a[1])<<8   # macl
    if op.startswith('mov.'):
        p,q=a
        if p[0]=='r':
            if q.startswith('@-'): return 0x2004+z|R(q[2:])<<8|R(p)<<4
            if q.startswith('@('):
                d,b=q[2:-1].split(','); 
                if d=='r0': return 0x4+z|R(b)<<8|R(p)<<4
                d=int(d,0); assert z==2 and d%4==0 and d<64 or p=='r0',v
                if z==2: return 0x1000|R(b)<<8|R(p)<<4|d//4
                return (0x8000 if z==0 else 0x8100)|R(b)<<4|d>>z
            return 0x2000+z|R(q[1:])<<8|R(p)<<4
        if p.endswith('+'): return 0x6004+z|R(q)<<8|R(p[1:-1])<<4
        if p.startswith('@('):
            d,b=p[2:-1].split(',')
            if d=='r0': return 0xc+z|R(q)<<8|R(b)<<4
            d=int(d,0); assert z==2 and d%4==0 and d<64 or q=='r0',v
            if z==2: return 0x5000|R(q)<<8|R(b)<<4|d//4
            return (0x8400 if z==0 else 0x8500)|R(b)<<4|d>>z
        return 0x6000+z|R(q)<<8|R(p[1:])<<4
    if a and a[0][0]=='#':
        i=ev(a[0][1:]); assert -128<=i<256
        if op in('mov','add'): assert i<128; return {'mov':0xe000,'add':0x7000}[op]|R(a[1])<<8|i&255
        assert a[1]=='r0'; return {'cmp/eq':0x8800,'and':0xc900,'or':0xcb00,'tst':0xc800}[op]|i&255
    T={'mov':0x6003,'add':0x300c,'sub':0x3008,'and':0x2009,'or':0x200b,'xor':0x200a,'tst':0x2008,'cmp/eq':0x3000,'cmp/hs':0x3002,'cmp/ge':0x3003,'cmp/hi':0x3006,'cmp/gt':0x3007,'extu.w':0x600d,'extu.b':0x600c,'exts.w':0x600f,'exts.b':0x600e,'neg':0x600b,'not':0x6007,'muls.w':0x200f,'mul.l':0x7}
    return T[op]|R(a[1])<<8|R(a[0])<<4
