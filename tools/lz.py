import struct
def dec(b,a=3):
    n=struct.unpack_from('>I',b)[0]; assert n>>31; n=(n&0x7fffffff)+1
    w=struct.unpack('>%dH'%((len(b)-4)//2),b[4:4+(len(b)-4)//2*2]); o=[];p=0
    while len(o)<n:
        f=w[p];p+=1
        for k in range(16):
            if len(o)>=n: break
            x=w[p];p+=1
            if f>>(15-k)&1: o.append(x)
            else:
                d=x>>4; l=(x&15)+a
                if d==0 or d>len(o): raise ValueError((len(o),d,l))
                for _ in range(l): o.append(o[-d])
    return struct.pack('>%dH'%len(o),*o),n,len(o),p*2+4
