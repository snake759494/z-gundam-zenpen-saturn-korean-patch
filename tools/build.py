import json,sys,os,pickle,struct,glob,time; sys.path.insert(0,'work')
import numpy as np
import cdimg,lzc,lz,kgame,subeng,subs
SRC=glob.glob('rom/*(Japan) (Track 1).bin')[0]
def kimg_cached(U):
    import hashlib; os.makedirs('work/cache',exist_ok=True)
    h=hashlib.md5(b''.join(open(f,'rb').read() for f in('work/kimg.py','work/kr.py','work/tr/staff.json'))).hexdigest(); p='work/cache/img_'+h
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    import kimg; N=kimg.build(U); pickle.dump(N,open(p,'wb')); return N
class Img(cdimg.Image):
    '''원본에서 바뀐 섹터만 기록하는 이미지'''
    def __init__(s,path): s.f=open(path,'rb'); s.f.seek(0,2); s.nsec=s.f.tell()//2352; s.d={}
    def read(s,lba,n=1):
        r=b''
        for l in range(lba,lba+n):
            if l in s.d: r+=bytes(s.d[l][16:2064])
            else: s.f.seek(l*2352+16); r+=s.f.read(2048)
        return r
    def write_data(s,lba,data):
        for i in range(0,len(data),2048):
            c=data[i:i+2048]; L=lba+i//2048; assert L<s.nsec; s.d[L]=cdimg.make_sector(L,c+bytes(2048-len(c)))
    def save(s,out):
        import shutil
        assert 'trk' not in out and 'orig' not in out and '(Japan)' not in out and (not os.path.exists(out) or (os.stat(out).st_nlink==1 and os.path.getsize(out)==s.nsec*2352)),'원본 덮어쓰기 방지: '+out
        j=out+'.lst'; old=json.load(open(j)) if os.path.exists(j) and os.path.exists(out) and os.path.getsize(out)==s.nsec*2352 else None
        if old is None: shutil.copyfile(s.f.name,out); old=[]
        json.dump(sorted(set(old)|set(s.d)),open(j,'w'))
        with open(out,'r+b') as g:
            for l in sorted(set(old)|set(s.d)):
                if l in s.d: b=bytes(s.d[l])
                else: s.f.seek(l*2352); b=s.f.read(2352)
                g.seek(l*2352); g.write(b)
        json.dump(sorted(s.d),open(j,'w'))
def pack(b):
    import hashlib; os.makedirs('work/cache',exist_ok=True); p='work/cache/'+hashlib.md5(b).hexdigest()
    if os.path.exists(p): return open(p,'rb').read()
    c=lzc.enc(b); assert lz.dec(c)[0]==b; open(p,'wb').write(c); return c
def main(out,test=None):
    U,I=pickle.load(open('work/un.pkl','rb')); N={}
    N['GAME.BIN'],N['BG_FONT.BG4']=kgame.build(U['GAME.BIN'],U['BG_FONT.BG4'])
    eng,s2=subeng.build(subs.load(),*subs.extra())
    N['0.BIN']=subeng.patch0(U['0.BIN'],eng,s2)
    subs.patch(N,U,s2)
    if os.path.exists('work/kimg.py'):
        N.update(kimg_cached(U))
    if test: test(N,U)
    im=Img(SRC); ents={e['name']:e for e in im.dir_entries()}; free=141986; lim=142136
    for n,b in N.items():
        if b==U[n]: continue
        if I[n]:
            b=pack(b)
        e=ents[n]; have=(e['size']+2047)//2048; need=(len(b)+2047)//2048; lba=e['lba']
        if need>have: lba=free; free+=need; assert free<=lim,('공간 부족',n)
        im.write_data(lba,b)
        if lba!=e['lba'] or len(b)!=e['size']: im.set_entry(e,lba,len(b))
        print(n,e['size'],'->',len(b),'이동' if lba!=e['lba'] else '')
    im.save(out); print('저장',out,'여유',lim-free)
if __name__=='__main__':
    os.makedirs('work/t',exist_ok=True); main(sys.argv[1] if len(sys.argv)>1 else 'work/t/t.bin')
