import struct,sys,os
class Disc:
    """MODE1/2352 Track1 읽기/쓰기"""
    def __init__(s,p): s.f=open(p,'rb')
    def sec(s,l,n=1):
        s.f.seek(l*2352); b=s.f.read(2352*n)
        return b''.join(b[i*2352+16:i*2352+2064] for i in range(n))
    def files(s):
        pvd=s.sec(16); r=pvd[156:190]; out=[]
        def walk(l,sz,pre):
            d=s.sec(l,(sz+2047)//2048); p=0
            while p<sz:
                n=d[p]
                if n==0: p=(p//2048+1)*2048; continue
                e=struct.unpack('>I',d[p+6:p+10])[0]; z=struct.unpack('>I',d[p+14:p+18])[0]
                fl=d[p+25]; nm=d[p+33:p+33+d[p+32]]
                if nm not in(b'\0',b'\1'):
                    nm=nm.decode('ascii','replace').split(';')[0]
                    if fl&2: walk(e,z,pre+nm+'/')
                    else: out.append((pre+nm,e,z))
                p+=n
        walk(struct.unpack('>I',r[6:10])[0],struct.unpack('>I',r[14:18])[0],'')
        return out
if __name__=='__main__':
    import glob
    p=glob.glob(os.path.join(os.path.dirname(__file__),'..','rom','*Track 1*.bin'))[0]
    d=Disc(p); fs=d.files(); out=os.path.join(os.path.dirname(__file__),'fs')
    h=d.sec(0); print(h[:0x100])
    for n,l,z in fs:
        q=os.path.join(out,n); os.makedirs(os.path.dirname(q),exist_ok=True)
        with open(q,'wb') as g:
            r=z;c=l
            while r>0:
                k=min(512,(r+2047)//2048); g.write(d.sec(c,k)[:r]); r-=k*2048;c+=k
    for n,l,z in sorted(fs,key=lambda x:x[1]): print(l,z,n)
