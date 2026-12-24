"""가상 통신 케이블 점검: 에뮬레이터 두 대를 이어 2인 통신 화면을 확인한다.
사용: python tools/linktest.py 롬.ws 출력폴더
통신 포트로 보내고 받는 루틴을 SRAM 0x17800 우편함으로 바꾼 시험용 롬을 메모리에 만들고,
프레임마다 두 대 사이에서 바이트를 옮긴다. 보물고에 가보를 넣은 상태로 [가보교환]을 끝까지 진행한다.
"""
import os,re,sys
import keystone as K,capstone
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ws import WS,KEY,Image
ks=K.Ks(K.KS_ARCH_X86,K.KS_MODE_16)
asm='''
irq: mov ax,0x1780
 mov ds,ax
irql: mov al,[2]
 cmp al,[3]
 je iq
 in al,0xb2
 test al,8
 je iq
 pushf
 .byte 0x9a,0xdc,0x07,0x00,0x80
 jmp irql
iq: popf
 pop es
 pop ds
 popaw
 iret
send: push ds
 push bx
 push cx
 mov cl,al
 mov bx,0x1780
 mov ds,bx
sw: mov bl,[0]
 mov bh,bl
 inc bh
 cmp bh,[1]
 je sw
 xor bh,bh
 mov [bx+0x100],cl
 inc bl
 mov [0],bl
 mov al,cl
 pop cx
 pop bx
 pop ds
 .byte 0xcb
recv: push ds
 push bx
 push cx
 mov bx,0x1780
 mov ds,bx
 mov cx,0x2000
rl: mov bl,[3]
 cmp bl,[2]
 jne rg
 loop rl
 mov ax,0xffff
 jmp rx
rg: xor bh,bh
 mov al,[bx+0x200]
 inc bl
 mov [3],bl
 xor ah,ah
rx: pop cx
 pop bx
 pop ds
 .byte 0xcb
flush: push ds
 push ax
 mov ax,0x1780
 mov ds,ax
 mov al,[2]
 mov [3],al
 pop ax
 pop ds
 .byte 0xcb
'''
def A(t): return bytes(ks.asm(t,0)[0])
def off(l): return A(re.sub(r'^%s:'%l,'%s: .byte 0xf4,0xf4,0xf4,0xf4\n'%l,asm,flags=re.M)).index(b'\xf4'*4)
code=A(asm)
for x in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_16).disasm(code,0): assert x.bytes[0] not in(0x66,0x67,0x0f),(hex(x.address),x.mnemonic)
def make(src):
    """통신 입출력을 SRAM 우편함으로 바꾼 시험용 롬(메모리에만 둠)"""
    r=bytearray(open(src,'rb').read());B=0x4f000
    assert set(r[B:B+0x200])<={0,255}
    r[B:B+len(code)]=code
    f=lambda l,op:bytes((op,off(l)&255,off(l)>>8,0,0x4f))
    r[0x80149:0x8014e]=f('irq',0xea)
    for a,l in((0x80719,'send'),(0x80725,'recv'),(0x80818,'flush')): r[a:a+5]=f(l,0xea)
    return bytes(r)
class Link:
    def __init__(s,rom,vault=3):
        s.w=[WS(rom),WS(rom)];s.S=[w.ram('SRAM') for w in s.w];s.q=[[],[]];s.bytes=0
        for w,S in zip(s.w,s.S):
            w.adv(720);w.p('S',4,60);w.p('S',4,60)
            for i in range(0x7800,0x7808): S[i]=0
            for i,v in enumerate(b'KOEI\x04\0\x01\x10'): S[0x2451+i]=v
            for j in range(32): S[0x2459+2*j]=vault;S[0x245a+2*j]=0
    def step(s,ka=0,kb=0):
        for i,k in enumerate((ka,kb)):
            s.w[i].adv(1,k);S=s.S[i];O=s.S[1-i];t=S[0x7801]
            while t!=S[0x7800]: s.q[1-i].append(S[0x7900+t]);t=(t+1)&255;s.bytes+=1
            S[0x7801]=t;h=O[0x7802]
            while s.q[1-i] and (h+1)&255!=O[0x7803]: O[0x7a00+h]=s.q[1-i].pop(0);h=(h+1)&255
            O[0x7802]=h
    def do(s,cmds):
        """a:키 b:키 *:키(양쪽) wN(기다림)"""
        for c in cmds.split():
            if c[0]=='w':
                for _ in range(int(c[1:])): s.step()
                continue
            v=KEY[c[2:]]
            for n in range(34): s.step(v if n<4 and c[0]!='b' else 0,v if n<4 and c[0]!='a' else 0)
    def shot(s,fn):
        o=Image.new('RGB',(452,144),(255,0,255));o.paste(s.w[0].img(),(0,0));o.paste(s.w[1].img(),(228,0));o.save(fn)
if __name__=='__main__':
    rom,out=sys.argv[1:3];os.makedirs(out,exist_ok=True);L=Link(make(rom))
    for n,c in enumerate(('*:R *:R w60 *:A w80 a:A w80 b:A w100','a:A w200','b:A w200','a:U a:A w100','b:U b:A w80')):
        L.do(c);L.shot(os.path.join(out,f'link{n+1}.png'))
    print('주고받은 바이트',L.bytes,'정상' if L.bytes>40 else '통신 실패')
