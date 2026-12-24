"""노부나가의 야망 for WonderSwan 한글패치 빌더"""
import re,sys,os,json
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
sys.path.insert(0,'tools');os.makedirs('work',exist_ok=True)
from PIL import Image,ImageFont,ImageDraw
import keystone as K
src=open('Nobunaga no Yabou for WonderSwan (Japan).ws','rb').read(); rom=bytearray(src)
CODE,JT8,JT16,STR,F8,F16=0x4000,0x4100,0x4200,0x4300,0x5000,0x6000
# ---------- 폰트 ----------
class BDF:
    def __init__(s,fn):
        s.g={};cur=None
        for l in open(fn,encoding='utf8'):
            t=l.split()
            if not t: continue
            if t[0]=='ENCODING':cur=int(t[1])
            elif t[0]=='DWIDTH':dw=int(t[1])
            elif t[0]=='BBX':bb=tuple(map(int,t[1:5]))
            elif t[0]=='BITMAP':rows=[]
            elif t[0]=='ENDCHAR':s.g[cur]=(dw,bb,rows);rows=None
            elif 'rows' in locals() and rows is not None and cur is not None and re.fullmatch('[0-9A-Fa-f]+',t[0]) and len(t)==1: rows.append(int(t[0],16)<<(32-len(t[0])*4))
    def draw(s,im,ch,x,base):
        dw,(w,h,ox,oy),rows=s.g[ord(ch)]
        for r,v in enumerate(rows):
            for c in range(w):
                if v>>(31-c)&1:
                    X,Y=x+ox+c,base-oy-h+r
                    if 0<=X<im.width and 0<=Y<im.height: im.putpixel((X,Y),1)
                    else: print('잘림',ch,X,Y)
        return dw
    def ink(s,ch):
        dw,(w,h,ox,oy),rows=s.g[ord(ch)]
        o=0
        for v in rows:o|=v
        xs=[c for c in range(w) if o>>(31-c)&1]
        return ox+xs[0],ox+xs[-1]
g7=BDF('tools/font/Galmuri7.bdf');g11=BDF('tools/font/Galmuri11.bdf');gc=BDF('tools/font/Galmuri11-Condensed.bdf')
f14=ImageFont.truetype('tools/font/Galmuri14.ttf',15)
def glyph16(ch):
    im=Image.new('1',(16,16)); t=Image.new('1',(32,32)); dr=ImageDraw.Draw(t); dr.fontmode='1'; dr.text((8,8),ch,1,font=f14)
    b=t.getbbox(); 
    w,h=b[2]-b[0],b[3]-b[1]
    assert w<=16 and h<=16,(ch,w,h)
    # 기준선 유지: 글꼴 원점 기준으로 배치
    ox=8; oy=G14Y
    im.paste(t.crop((ox-(1 if b[0]<ox else 0),oy,ox+16,oy+16)),(0,0))
    return im
# Galmuri14 세로 기준: 대표 글자들의 위끝
_t=Image.new('1',(32,40));_d=ImageDraw.Draw(_t);_d.fontmode='1'
for c in '가힣뷁봉를홉':_d.text((8,8),c,1,font=f14)
G14Y=_t.getbbox()[1]
def composite(s,cells):
    W=cells*16;n=len(s);im=Image.new('1',(W,16))
    if n==cells: 
        for i,c in enumerate(s): im.paste(glyph16(c),(i*16,0))
        return im
    pitch=W/n
    if pitch>=10.5: f=g11 if sum(g11.ink(c)[1]-g11.ink(c)[0]+1 for c in s)<=W else gc
    elif pitch>=8: f=gc
    else:
        k=(n+1)//2   # 두 줄
        for r,part in enumerate((s[:k],s[k:])):
            for i,c in enumerate(part): g7.draw(im,c,i*8+(W-k*8)//2,7+r*8)
        return im
    inks=[f.ink(c) for c in s];tot=sum(b-a+1 for a,b in inks)
    room=W-tot; gaps=[0]*(n-1)
    lim=1 if n>2 else 2
    for g in range(lim):
        for i in range(n-1):
            if room>0: gaps[i]+=1;room-=1
    if room<0: print('넘침',s,cells,room)
    x=max(0,room//2)
    for i,(c,(a,b)) in enumerate(zip(s,inks)):
        f.draw(im,c,x-a,12); x+=b-a+1+(gaps[i] if i<n-1 else 0)
    return im
def tile(im,x,y):
    o=bytearray()
    for r in range(8):
        v=0
        for c in range(8): v=v<<1|(1 if im.getpixel((x+c,y+r)) else 0)
        o+=bytes((255,v))
    return bytes(o)
def jong(c):
    k=(ord(c)-0xac00)%28 if '가'<=c<='힣' else 0
    return 0 if k==0 else 2 if k==8 else 1
c8={};b8=bytearray();j8=bytearray()
c16={};b16=bytearray();j16=bytearray()
def code8(c):
    if c not in c8:
        n=len(c8);im=Image.new('1',(8,8));g7.draw(im,c,0,7)
        c8[c]=bytes((0xa6+(n>>7),0x40+(n&127)));b8.extend(tile(im,0,0));j8.append(jong(c))
    return c8[c]
def add16(key,im,j):
    if key not in c16:
        n=len(c16);c16[key]=bytes((0x81+(n>>7),0x40+(n&127)))
        for k in range(4): b16.extend(tile(im,k%2*8,k//2*8))
        j16.append(j)
    return c16[key]
def big(s): return b''.join(add16(c,glyph16(c),jong(c)) for c in s)
def comp(s,cells):
    if len(s)==cells: return big(s)
    im=composite(s,cells)
    return b''.join(add16((s,cells,i),im.crop((i*16,0,i*16+16,16)),jong(s[-1])) for i in range(cells))
JOSA={'은':0,'이':1,'을':2,'과':3,'으':4,'이라':5}
PUN={'｢':0xa2,'｣':0xa3,'､':0xa4}
def enc(s):
    o=bytearray();cells=0;i=0
    for m in re.finditer(r'\[\[(.+?)\|(\d)\]\]|\[([가-힣]+)\]|\{(.+?)\}|<([0-9A-F]{2})>|(\\n)|(.)',s):
        if m[1]: o+=comp(m[1],int(m[2]))
        elif m[3]: o+=big(m[3])
        elif m[4]:
            o+=bytes((0xdf,0x40+JOSA[m[4]]))
            if m[4]=='이라': o+=code8('라')
        elif m[5]: o.append(int(m[5],16))
        elif m[6]: o.append(10)
        else:
            c=m[7]
            if '가'<=c<='힣': o+=code8(c)
            elif c in PUN:o.append(PUN[c])
            else: assert 32<=ord(c)<127,(c,s); o.append(ord(c))
    return bytes(o)
# ---------- 문자열 배치 ----------
sb=bytearray(b'\0'*0x101); pool={}
def alloc(b):
    if b in pool: return pool[b]
    while not(len(sb)&255 and len(sb)>>8) : sb.append(0)
    o=len(sb);sb.extend(b+b'\0');pool[b]=o
    assert len(sb)<0xf000; return o
sp=1
def put(addr,cap,b):
    """cap = 원래 쓸 수 있는 바이트(널 제외)"""
    if len(b)<=cap: rom[addr:addr+cap+1]=b+b'\0'*(cap+1-len(b)); return
    if cap<3:
        assert cap==2; global sp
        o=sp;sb[o:o+len(b)+1]=b+b'\0';sp+=len(b)+1;assert sp<0x100
        rom[addr:addr+3]=bytes((0x1e,o,0));return
    o=alloc(b); rom[addr:addr+cap+1]=bytes((0x1f,o&255,o>>8)).ljust(cap+1,b'\0')
from dec import dec
import unicodedata
def cellsof(t):
    t=t.replace('<11>','').replace('<12>','')
    out=[]
    for ln in t.split('\\n'):
        n=0
        for m in re.finditer(r'\[\[(.+?)\|(\d)\]\]|\[([가-힣]+)\]|\{(.+?)\}|%\d?l?[a-z]|(.)',ln):
            n+= int(m[2])*2 if m[1] else len(m[3])*2 if m[3] else (2 if m[4]=='이라' else 0 if m[4]=='으' else 1) if m[4] else 0 if m[0][0]=='%' and len(m[0])>1 else 1
        out.append(n)
    return out
def jcells(b):
    return [sum(2 if ord(c)>0x3000 and ord(c)<0xff00 or '\ue000'<=c<='\uf8ff' else 1 for c in re.sub(r'\[F0..\]','国',re.sub(r'%\d?l?[a-z]','',ln)) if c not in 'ﾞﾟ') for ln in re.sub('<..>','',dec(b)).split('\\n')]
over=[]
for l in open('tools/ko/ui.txt',encoding='utf8'):
    l=l.rstrip('\n')
    if not l: continue
    a,t=l.split('|',1);a=int(a,16);e=src.index(0,a);o=src[a:e]
    b=enc(t); put(a,len(o),b)
    k,j=cellsof(t),jcells(o)
    if max(k)>max(j) or sum(k)>sum(j)+2: over.append((l,k,j))
for l in open('tools/ko/names.txt',encoding='utf8'):
    i,sn,s8,gv=l.rstrip('\n').split('|');r=0xb0e61+int(i)*47
    put(r,6,comp(sn,2) if len(sn)>1 else big(sn)); put(r+7,10,enc(s8)); put(r+18,10,enc(gv))
for l in open('tools/ko/items.txt',encoding='utf8'):
    i,n16,n8=l.rstrip('\n').split('|');r=0xb20bc+int(i)*33
    put(r,12,big(n16)); put(r+13,15,enc(n8))
# ---------- 엔진 ----------
# 제의 장면 「오다 당주」: 이 장면만 앞을 띄운 문자열을 따로 씀
assert rom[0x86791:0x86797]==bytes.fromhex('bb9f0db82dae')
_o=alloc(enc(' 당주')); rom[0x86791:0x86797]=bytes((0xbb,_o&255,_o>>8,0xb8,STR&255,STR>>8))
# 원본 버그: 5바이트 버퍼(bp-5)에 크기 0x40을 넘김 → 실제 크기로 고침(혼인·동맹 제의 장면)
for p in (0x8679d,0x867b7): assert rom[p:p+3]==b'\xb8\x40\x00'; rom[p+1]=5
jt=b''.join(code8(a)if a else b'\0\0' for a in ('는','은','은','가','이','이','를','을','을','와','과','과','','으','','','이','이'))
def far(op,seg,off): return '.byte 0x%x,0x%x,0x%x,0x%x,0x%x'%(op,off&255,off>>8,seg&255,seg>>8)
CALL=lambda s,o:far(0x9a,s,o)
JMP=lambda s,o:far(0xea,s,o)
asm=f'''
g16: sub ax,0x8140
 shl al,1
 shr ax,1
 push cx
 mov cl,6
 shl ax,cl
 pop cx
 mov bx,{F16}
 retf
g8: cmp dl,0xa6
 jb g8a
 les bx,[bp-5]
 mov al,es:[bx]
 mov ah,dl
 inc word ptr [bp-5]
 sub ax,0xa640
 shl al,1
 shr ax,1
 push cx
 mov cl,4
 shl ax,cl
 pop cx
 mov bx,{F8}
 retf
g8a: mov al,dl
 xor cl,cl
 mov bx,[bp-9]
 {CALL(0x825b,0x31)}
 retf
res: push si
 push es
 mov es,bx
 mov si,ax
 cmp byte ptr es:[si],0x1f
 jne res2
 mov ax,es:[si+1]
 jmp res3
res2: cmp byte ptr es:[si],0x1d
 jne res4
 mov ah,es:[si+1]
 dec ah
 xor al,al
 shr ax,1
 mov bx,0x1400
 jmp res1
res4: cmp byte ptr es:[si],0x1e
 jne res1
 mov al,es:[si+1]
 xor ah,ah
res3: mov bx,{STR}
res1: pop es
 pop si
 retf
draw: push ax
 push bx
 mov ax,cx
 mov bx,dx
 call res
 mov cx,ax
 mov dx,bx
LOGHOOK pop bx
 pop ax
 push bp
 mov bp,sp
 sub sp,0x18
 {JMP(0x825b,0x22a)}
pls: call res
 mov [bp-0x25],ax
 mov [bp-0x23],bx
 {CALL(0x82a8,0x327)}
 retf
pix: call res
 push bp
 mov bp,sp
 sub sp,0xc
 {JMP(0x82a8,0x34c)}
pixc: test cx,cx
 jne pixr
 cmp al,0xa6
 jb pixr
 cmp al,0xdf
 ja pixr
 inc word ptr [bp-8]
pixr: retf
vis: push si
 push dx
 push es
 call res
 mov es,bx
 mov si,ax
 xor dx,dx
vis1: mov al,es:[si]
 inc si
 test al,al
 je vis9
 cmp al,0x80
 jb vis3
 cmp al,0xa0
 jb vis2
 cmp al,0xa6
 jb vis4
 cmp al,0xe0
 jae vis2
 inc si
 jmp vis4
vis2: inc si
 inc dx
 jmp vis4
vis3: test cx,cx
 je vis4
 cmp al,0x0e
 je vis1
 cmp al,0x0f
 je vis1
 cmp al,0x11
 je vis1
 cmp al,0x12
 je vis1
vis4: inc dx
 jmp vis1
vis9: mov ax,dx
 pop es
 pop dx
 pop si
 retf
fmt: push si
 push di
 push bx
 push cx
 push es
 mov bx,ax
 mov byte ptr [bx],0
 mov si,dx
 mov di,dx
 xor cl,cl
 jmp j1
j9: mov byte ptr [di],0
 mov ax,di
 pop es
 pop cx
 pop bx
 pop di
 pop si
 retf
j1: mov al,[si]
 inc si
 test al,al
 je j9
 cmp al,0x80
 jb jasc
 cmp al,0xa0
 jb jwide
 cmp al,0xa6
 jb jst
 cmp al,0xdf
 je jjosa
 ja jst
 mov ah,al
 mov al,[si]
 inc si
 mov [di],ah
 mov [di+1],al
 add di,2
 sub ax,0xa640
 mov bx,{JT8}
 jmp jlook
jwide: mov ah,al
 mov al,[si]
 inc si
 mov [di],ah
 mov [di+1],al
 add di,2
 sub ax,0x8140
 mov bx,{JT16}
jlook: shl al,1
 shr ax,1
 mov es,bx
 mov bx,ax
 mov cl,es:[bx]
 jmp j1
jasc: cmp al,0x30
 jb jst
 cmp al,0x39
 ja jst
 xor bh,bh
 mov bl,al
 mov cl,cs:[bx+DIGT-0x30]
jst: mov [di],al
 inc di
jbk: jmp j1
jjosa: mov al,[si]
 inc si
 and al,0x3f
 mov bl,6
 mul bl
 xor ch,ch
 add ax,cx
 add ax,cx
 mov bx,ax
 mov ax,cs:[bx+JOST]
 test ax,ax
 je jbk
 mov [di],ax
 add di,2
 jmp jbk
'''
LOG=''' push si
 push di
 push ds
 push es
 push cx
 mov ds,dx
 mov si,cx
 mov ax,0x1620
 mov es,ax
 mov ax,es:[0]
 inc ax
 mov es:[0],ax
 dec ax
 and ax,0x1f
 mov ah,al
 xor al,al
 shr ax,1
 add ax,0x10
 mov di,ax
 mov cx,126
 cld
 rep movsb
 pop cx
 pop es
 pop ds
 pop di
 pop si
'''
DBG='debug' in sys.argv
asm=asm.replace('LOGHOOK',LOG if DBG else '')
asm+=f'''spf: push bp
 mov bp,sp
 sub sp,0xc0
 push bx
 push cx
 push dx
 push si
 push di
 push es
 mov ax,[bp+0xa]
 mov bx,[bp+0xc]
 call res
 lea cx,[bp+0xe]
 lea dx,[bp-0xc0]
 {CALL(0x82a8,0x5d9)}
 lea dx,[bp-0xc0]
 call fmt
 lea si,[bp-0xc0]
 mov cx,ax
 sub cx,si
 push cx
 inc cx
 cld
 mov di,[bp+8]
 cmp cx,[bp+6]
 jbe spc
 mov ax,0x1600
 mov es,ax
 mov bx,es:[0]
 inc bx
 and bx,0x3f
 mov es:[0],bx
 inc bx
 mov byte ptr [di],0x1d
 mov [di+1],bl
 mov byte ptr [di+2],0
 dec bx
 mov ah,bl
 xor al,al
 shr ax,1
 mov di,ax
 mov ax,0x1400
 jmp spd
spc: mov ax,ds
spd: mov es,ax
 rep movsb
 pop ax
 pop es
 pop di
 pop si
 pop dx
 pop cx
 pop bx
 mov sp,bp
 pop bp
 retf
'''
asm=asm.replace('DIGT',str(0x300)).replace('JOST',str(0x310))
def norm(t,res=0,fm=0):
    t=re.sub(r'call fmt$',lambda m:CALL(CODE,fm),t,flags=re.M)
    t=re.sub(r'^(\w+:)? *retf$',r'\1 .byte 0xcb',t,flags=re.M)
    return re.sub(r'call res$',lambda m:CALL(CODE,res),t,flags=re.M)
ks=K.Ks(K.KS_ARCH_X86,K.KS_MODE_16)
labels=re.findall(r'^(\w+):',asm,re.M)
# 심볼 주소: 라벨까지의 길이를 재어 얻음
def assemble(t,res=0,fm=0): return bytes(ks.asm(norm(t,res,fm),0)[0])
def addr(l):
    # 라벨 위치에 고유 바이트열을 넣어 찾음
    t=re.sub(r'^%s:'%l,'%s: .byte 0xf4,0xf4,0xf4,0xf4\n'%l,asm,flags=re.M); return assemble(t).index(b'\xf4'*4)
A={l:addr(l) for l in ('g16','g8','draw','pls','pix','pixc','vis','fmt','spf')}
code=assemble(asm,addr('res'),A['fmt'])
import capstone
for x in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_16).disasm(code,0): assert x.bytes[0] not in (0x66,0x67,0x0f),(hex(x.address),x.mnemonic,x.op_str)
assert len(code)<0x300
rom[0x40000:0x40000+len(code)]=code
rom[0x40300:0x4030a]=bytes((1,2,0,1,0,0,1,2,2,0))
rom[0x40310:0x40310+len(jt)]=jt
def patch(seg,off,b,old=None):
    p=seg*16+off
    if old: assert src[p:p+len(old)]==old,(hex(p),src[p:p+len(old)].hex())
    rom[p:p+len(b)]=b
fj=lambda l,o=0xea:bytes((o,A[l]&255,A[l]>>8,CODE&255,CODE>>8))
patch(0x825b,0x16d,fj('g16'),bytes.fromhex('55'))
patch(0x825b,0x367,fj('g8',0x9a)+bytes((0xeb,0x391-0x36e)),bytes.fromhex('32c9'))
patch(0x825b,0x224,fj('draw')+b'\x90',bytes.fromhex('55'))
patch(0x82a8,0x346,fj('pix')+b'\x90',bytes.fromhex('55'))
patch(0x82a8,0x3eb,fj('pixc',0x9a)+bytes((0xeb,0x3f9-0x3f2)))
patch(0x82a8,0x261,fj('vis'),bytes.fromhex('55'))
patch(0x82a8,0x834,fj('pls',0x9a),bytes.fromhex('9a2703a882'))
patch(0x82a8,0x900,fj('spf'),bytes.fromhex('558bec'))
def place(seg,b,lim):
    assert len(b)<=lim,(hex(seg),len(b)); rom[seg*16:seg*16+len(b)]=b
place(JT8,j8,0x1000);place(JT16,j16,0x1000);place(STR,sb,0xd000);place(F8,b8,0x10000);place(F16,b16,0x10000)
if os.path.exists('tools/gfx.py'):
    import gfx; gfx.apply(rom,src,dict(g7=g7,g11=g11,gc=gc,glyph16=glyph16,f14=f14))
s=sum(rom[:-2])&0xffff; rom[-2:]=s.to_bytes(2,'little')
open('work/dbg.ws' if DBG else 'Nobunaga no Yabou for WonderSwan (Korean).ws','wb').write(rom)
if '-v' in sys.argv:
    for o in over: print(*o)
print('8x8 %d자, 16x16 %d개, 문자열 %d바이트, 코드 %d바이트'%(len(c8),len(c16),len(sb),len(code)))
json.dump(dict(c8={v.hex():k for k,v in c8.items()},c16={v.hex():(k if isinstance(k,str) else f'<{k[0]}{k[2]}>') for k,v in c16.items()}),open('work/codes.json','w'))
