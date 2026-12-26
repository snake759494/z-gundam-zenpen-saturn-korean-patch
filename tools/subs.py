import re
NAMES='BANDAI M_1116 M_1216 M_1308 M_0016 M_0116 M_0216 M_0316 M_0516 M_0616 M_0716 M_0916 M_0A16 M_0E16 M_1016 M_0408 M_0808 M_0B08 M_0C08 M_0D16 M_0F08 M_1416 M_1516 M_1616'.split()
def load():
    S={};k=None
    for ln in open('work/tr/subs.txt',encoding='utf-8'):
        ln=ln.strip()
        if not ln or ln[0]=='#': continue
        if ln[0]=='@':
            n=ln[1:]; k=NAMES.index(n) if n in NAMES else 24+int(n[3:]); S[k]=[]; continue
        a,b,t=ln.split(None,2); S[k].append((float(a),float(b),t.split('|')))
    return S
def extra():
    from subs_extra import src
    return src(),None
def patch(N,U,s):
    import struct
    d=bytearray(N['0.BIN']); o=0x69c; assert struct.unpack_from('>I',d,o)[0]==0x060155b0
    struct.pack_into('>I',d,o,s['voicehook']); assert struct.unpack_from('>I',d,0x1438)[0]==0x060140b8; struct.pack_into('>I',d,0x1438,s['vbhook']); N['0.BIN']=bytes(d)
