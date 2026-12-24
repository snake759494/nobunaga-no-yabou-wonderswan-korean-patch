"""원더스완 헤드리스 하네스 (BizHawk bizswan.dll 직접 호출, 창 없음)"""
import ctypes as C, os, numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__))
L=C.CDLL(os.path.join(HERE,'bizhawk','dll','bizswan.dll'))
class SS(C.Structure):
    _fields_=[('t',C.c_uint64),('by',C.c_uint32),('bm',C.c_uint32),('bd',C.c_uint32),('color',C.c_uint32),('rt',C.c_uint32),('lang',C.c_uint32),('sex',C.c_uint32),('blood',C.c_uint32),('name',C.c_uint8*17)]
class ST(C.Structure):
    _fields_=[('mask',C.c_uint32),('bw',C.c_uint32*16),('col',C.c_uint32*4096)]
CB=C.CFUNCTYPE(None,C.c_uint32)
L.bizswan_new.restype=C.c_void_p
for n in ('advance','load','saveramload','saveramsave','getmemoryarea','binstatesave','binstateload'): getattr(L,'bizswan_'+n).restype=C.c_bool
L.bizswan_getnecreg.restype=C.c_uint32
KEY=dict(U=1,R=2,D=4,L=8,YU=16,YR=32,YD=64,YL=128,S=256,A=512,B=1024)
REG=dict(PC=1,AX=2,CX=3,DX=4,BX=5,SP=6,BP=7,SI=8,DI=9,FL=10,ES=11,CS=12,SS=13,DS=14)
class WS:
    def __init__(s,rom,sram=None):
        d=open(rom,'rb').read() if isinstance(rom,str) else bytes(rom)
        s.c=C.c_void_p(L.bizswan_new()); s.rom=d
        ss=SS(1000000000,1990,1,1,0,0,0,1,1); s.rot=C.c_bool()
        assert L.bizswan_load(s.c,d,len(d),C.byref(ss),C.byref(s.rot))
        st=ST(); st.mask=7
        for i in range(16): st.bw[i]=0xff000000|0x111111*i
        for i in range(4096):
            r,g,b=i>>8&15,i>>4&15,i&15; st.col[i]=0xff000000|(r*17)<<16|(g*17)<<8|b*17
        L.bizswan_putsettings(s.c,C.byref(st))
        s.fb=(C.c_int32*(224*144))(); s.snd=(C.c_int16*8192)()
        s.areas={}
        for i in range(12):
            nm,sz,dt=C.c_char_p(),C.c_int(),C.c_void_p()
            if L.bizswan_getmemoryarea(s.c,i,C.byref(nm),C.byref(sz),C.byref(dt)) and dt.value: s.areas[nm.value.decode()]=(sz.value,dt.value)
        s.frame=0; s._cb=None
        if sram: L.bizswan_saveramload(s.c,sram,len(sram))
    def ram(s,name='RAM'):
        n,p=s.areas[name]; return (C.c_uint8*n).from_address(p)
    def rom_area(s): return s.ram('ROM')
    def reg(s,r): return L.bizswan_getnecreg(s.c,REG[r])
    def adv(s,n=1,keys=0):
        for _ in range(n):
            z=C.c_int(4096)
            L.bizswan_advance(s.c,C.c_uint32(keys),False,s.fb,s.snd,C.byref(z),C.byref(s.rot)); s.frame+=1
    def p(s,k,hold=4,wait=12):
        v=0
        for x in k.split('+'): v|=KEY[x]
        s.adv(hold,v); s.adv(wait)
    def img(s):
        a=np.frombuffer(s.fb,dtype=np.uint32)
        w,h=(144,224) if s.rot.value else (224,144)
        a=a.reshape(h,w); return Image.fromarray(np.stack([a>>16&255,a>>8&255,a&255],-1).astype('uint8'))
    def save(s):
        n=L.bizswan_binstatesize(s.c); b=(C.c_uint8*n)(); L.bizswan_binstatesave(s.c,b,n); return bytes(b)
    def load(s,b): assert L.bizswan_binstateload(s.c,b,len(b))
    def cb(s,r=None,x=None,w=None):
        s._cb=[CB(f) if f else CB(0) for f in (r,x,w)]
        L.bizswan_setmemorycallbacks(s.c,*s._cb)
def sheet(ims,fn,cols=4,scale=1):
    W=max(i.width for i in ims)+4;H=max(i.height for i in ims)+4
    o=Image.new('RGB',(W*cols,H*((len(ims)+cols-1)//cols)),(255,0,255))
    for k,i in enumerate(ims): o.paste(i,(k%cols*W,k//cols*H))
    if scale!=1:o=o.resize((o.width*scale,o.height*scale),0)
    o.save(fn)
