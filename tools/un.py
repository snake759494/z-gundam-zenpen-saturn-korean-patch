import sys,pickle; sys.path.insert(0,'work')
from cut import *
from lz import dec
from concurrent.futures import ProcessPoolExecutor
S=[n for n in F if not n.endswith(('.CPK','.TLK','.DA','.SND','V.BIN'))]
def f(n):
    b=get(n)
    if len(b)>8 and b[0]&0x80 and int.from_bytes(b[:4],'big')&0x7fffffff<0x200000:
        try:
            o,_,_,p=dec(b); return n,o,(p,len(b))
        except Exception as e: return n,b,None
    return n,b,0
if __name__=='__main__':
    U={};I={}
    with ProcessPoolExecutor(4) as ex:
        for n,o,i in ex.map(f,S,chunksize=16): U[n]=o; I[n]=i
    pickle.dump((U,I),open('work/un.pkl','wb'))
    print('압축',sum(1 for i in I.values() if i),'실패',[n for n,i in I.items() if i is None],'비압축 BIN',[n for n in S if n.endswith('.BIN') and I[n]==0])
    print('꼬리',[(n,i) for n,i in I.items() if i and i[1]-i[0]>3][:20])
