import sys,pickle,struct
from capstone import *
U,I=pickle.load(open('work/un.pkl','rb'))
BASE={'0.BIN':0x06010000,'GAME.BIN':0x06066000}
md=Cs(CS_ARCH_SH,CS_MODE_SH2|CS_MODE_BIG_ENDIAN)
def dis(n,a,k,base=None):
    b=U[n]; B=base or BASE[n]
    for i in range(0,k,2):
        o=a-B+i; w=b[o:o+2]
        r=list(md.disasm(w,a+i)); t='%s %s'%(r[0].mnemonic,r[0].op_str) if r else '.word %04x'%struct.unpack('>H',w)
        v=struct.unpack('>H',w)[0]; x=''
        if v>>12==0xd: p=((a+i+4)&~3)+(v&255)*4; x='; [%x]=%08x'%(p,struct.unpack_from('>I',b,p-B)[0]) if p-B+4<=len(b) else ''
        if v>>12==9: p=a+i+4+(v&255)*2; x='; [%x]=%04x'%(p,struct.unpack_from('>H',b,p-B)[0]) if p-B+2<=len(b) else ''
        if v>>12 in(10,11): d=v&0xfff; d-=0x1000 if d&0x800 else 0; t={10:'bra',11:'bsr'}[v>>12]+' %x'%(a+i+4+d*2)
        if v>>8 in(0x89,0x8b,0x8d,0x8f): d=v&255; d-=256 if d&128 else 0; t={0x89:'bt',0x8b:'bf',0x8d:'bt/s',0x8f:'bf/s'}[v>>8]+' %x'%(a+i+4+d*2)
        print('%08x %04x  %s %s'%(a+i,v,t,x))
if __name__=='__main__': dis(sys.argv[1],int(sys.argv[2],16),int(sys.argv[3],16),int(sys.argv[4],16) if len(sys.argv)>4 else None)
