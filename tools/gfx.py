"""그림 글자: 오프닝 문구, 타이틀 한글 자막"""
import struct
from PIL import Image,ImageDraw
def tile2(im,x,y):
    o=bytearray()
    for r in range(8):
        a=b=0
        for c in range(8):
            v=im.getpixel((x+c,y+r)); a=a<<1|v&1; b=b<<1|v>>1
        o+=bytes((a,b))
    return bytes(o)
def ink14(ch,f14):
    t=Image.new('1',(40,40));d=ImageDraw.Draw(t);d.fontmode='1';d.text((8,8),ch,1,font=f14);return t
def apply(rom,src,F):
    f14=F['f14']
    # 1) 오프닝 「歴史シミュレーションゲーム」 0xDCE5E, 18x2타일, 잉크 x1~143 y0~15
    g=[None if c==' ' else ink14(c,f14) for c in '역사 시뮬레이션 게임']
    tops=min(t.getbbox()[1] for t in g if t); bots=max(t.getbbox()[3] for t in g if t)
    ws=[0 if t is None else t.getbbox()[2]-t.getbbox()[0]+1 for t in g]   # +1: 굵게
    n=len(g);room=143-sum(ws);sp=2;gaps=n-1-sp*2
    sw=(room-gaps)//sp
    gap=1
    sw=min(7,(room-gap*gaps)//sp)
    im=Image.new('P',(144,16));x=1+(143-sum(ws)-gap*gaps-sw*sp)//2
    oy=(16-(bots-tops))//2
    for i,t in enumerate(g):
        if t is None: x+=sw-gap; continue
        b=t.getbbox()
        for yy in range(b[1],b[3]):
            for xx in range(b[0],b[2]):
                if t.getpixel((xx,yy)):
                    for e in (0,1): im.putpixel((x+xx-b[0]+e,yy-tops+oy),1)
        x+=ws[i]+gap
    for i in range(36): rom[0xdce5e+i*16:0xdce5e+i*16+16]=tile2(im,i%18*8,i//18*8)
    # 2) 타이틀 자막
    im=Image.new('P',(176,16)); s='노부나가의 야망'; fb=F['g11']
    m=Image.new('1',(200,20));x=2
    for c in s: x+=fb.draw(m,c,x,12)+1 if c!=' ' else 5
    b=m.getbbox();ox=(176-(b[2]-b[0]+1))//2
    for yy in range(b[1],b[3]):
        for xx in range(b[0],b[2]):
            if m.getpixel((xx,yy)):
                for e in (0,1): im.putpixel((ox+xx-b[0]+e,2+yy-b[1]),3)
    n0,=struct.unpack_from('<H',src,0xd0af0); assert n0==0x99
    tiles=bytearray(src[0xd0000:0xd0000+n0*16]); omap=struct.unpack_from('<176H',src,0xd0990); nm=[]
    for i in range(44):
        t=tile2(im,i%22*8,i//22*8)
        if not any(t): nm.append(0x600); continue
        nm.append(0x600+len(tiles)//16); tiles+=t
    nm+=omap
    A=0x70000; st=struct.pack('<HHHHH',len(tiles)//16,0x20,A>>4,0,0x7100)+src[0xd0afa:0xd0afe]+struct.pack('<HH',176,80)
    assert src[0xd0afe:0xd0b02]==struct.pack('<HH',176,64)
    rom[A:A+len(st)]=st; rom[A+0x20:A+0x20+len(tiles)]=tiles; assert len(tiles)<0xfe0
    rom[0x71000:0x71000+len(nm)*2]=struct.pack('<%dH'%len(nm),*nm)
    for p in (0x8e748,0xa001e):
        assert src[p-10:p-7]==b'\xb8\x28\x00' or 1
        k=src.rindex(b'\xb8\x28\x00\x50',p-16,p); rom[k+1]=0x18
        assert src[p:p+3]==b'\xba\xaf\xd0'; rom[p+1:p+3]=bytes((A>>4&255,A>>12))
    end_glyph(rom,src)
def end_glyph(rom,src):
    """엔딩 「終」 → 「끝」 : 0xDB95E 구조체(28x18타일), 원본 잉크 x156~203 y83~123, 그림자 +3,+3"""
    from PIL import ImageFont
    f=ImageFont.truetype('batang.ttc',160,index=2)            # 궁서(붓글씨)
    big=Image.new('L',(260,260));ImageDraw.Draw(big).text((30,30),'끝',255,font=f)
    W,H=44,40; g=big.crop(big.getbbox()).resize((W,H),Image.LANCZOS)
    im=Image.new('P',(224,144),3); X,Y=157,83
    ink=lambda x,y: g.getpixel((x-X,y-Y)) if X<=x<X+W and Y<=y<Y+H else 0
    for y in range(Y-1,Y+H+5):
        for x in range(X-1,X+W+5):
            v=ink(x,y)
            if v>=120: im.putpixel((x,y),1 if (x+y)&1 and ink(x-1,y)>=120 and ink(x+1,y)>=120 and ink(x,y-1)>=120 and ink(x,y+1)>=120 else 0)
            elif v>=64: im.putpixel((x,y),2)
            elif (ink(x-3,y-3)>=120 or ink(x-4,y-3)>=120) and (x+y)&1: im.putpixel((x,y),2)
    assert src[0xdb95e:0xdb968]==bytes.fromhex('23000e0033db0e0056db')
    blank=tile2(im,0,0); tiles=bytearray(blank); nm=[]
    for i in range(28*18):
        t=tile2(im,i%28*8,i//28*8)
        if t==blank: nm.append(0x600); continue
        nm.append(0x600+len(tiles)//16); tiles+=t
    assert len(tiles)<=0x800
    rom[0x72000:0x72000+len(tiles)]=tiles; rom[0x72800:0x72800+1008]=struct.pack('<504H',*nm)
    rom[0xdb95e:0xdb968]=struct.pack('<5H',len(tiles)//16,0,0x7200,0,0x7280)
