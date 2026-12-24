"""bot.py 시드 시작상태 초 : 무작위 플레이, 새 문자열 화면 수집, 리셋/깨짐 감지"""
import sys,os,json,random,time,re,faulthandler;sys.path.insert(0,'tools');T=float(sys.argv[3]);faulthandler.dump_traceback_later(T+25,exit=True)
from ws import *
seed=int(sys.argv[1]);random.seed(seed);KO='work/dbg.ws'
w=WS(KO);C=json.load(open('work/codes.json'));S=w.ram('SRAM');R=w.ram();rom=w.rom
W=sys.argv[4] if len(sys.argv)>4 else 'AAAAAAAUDLRUDLRB'
seen={};pend=[];bad=[];cur=[0]
def gm(p): return R[p] if p<0x10000 else S[p-0x10000] if p<0x18000 else rom[p]
def rs(p):
    b=bytearray()
    while len(b)<200:
        c=gm(p)
        if not c:break
        b.append(c);p+=1
    return bytes(b)
def dec(b):
    o='';i=0
    while i<len(b):
        c=b[i]
        if c==0x1d: return dec(rs(0x14000+(b[i+1]-1)*128))
        if c==0x1e: return dec(rs(0x43000+b[i+1]))
        if c==0x1f: return dec(rs(0x43000+(b[i+1]|b[i+2]<<8)))
        if c>=0x80 and not 0xa1<=c<=0xa5:
            h=b[i:i+2].hex();g=C['c8' if 0xa6<=c<=0xdf else 'c16'].get(h,'?'+h);o+=g;i+=2;continue
        o+=chr(c) if c>=32 else '/' if c==10 else '';i+=1
    return o
lc=[None];lag=[None];rec=[];wars=[0]
def poll():
    n=lag[0]; lag[0]=S[0x6200]|S[0x6201]<<8
    if n is None: return
    if lc[0] is None: lc[0]=n
    k=(n-lc[0])&0xffff
    for j in range(max(0,k-32),k):
        i=(lc[0]+j)&31
        s=dec(rs(0x16210+i*128)); rec.append(s); q=re.sub(r'[\d]+','#',s)
        if q not in seen: seen[q]=s;pend.append((w.frame+22,q,s))
        if re.search(r'\?[0-9a-f]{4}',s): bad.append((s,w.frame))
    lc[0]=n
if sys.argv[2]=='new':
    w.adv(420)
else: w.load(open('work/st/'+sys.argv[2],'rb').read())
t0=time.time();shots=[];hist=[];resets=0
os.makedirs('work/bot',exist_ok=True)
skip=set(open('work/seen.txt',encoding='utf8').read().split('\n')) if os.path.exists('work/seen.txt') else set()
lastsave=time.time()
CH=os.environ.get('CHEAT')
def cheat():
    me=int(os.environ.get('ME','3'))
    for i in range(16):
        r=0x8f5+i*0x4d
        if S[r+3]==0xff or S[r+14]>100: continue
        if i==me:
            for o in(5,7,16): S[r+o]=95;S[r+o+1]=0
            S[r+18]=S[r+19]=100;S[r+14]=90
        elif CH=='win':
            S[r+16]=min(S[r+16],2);S[r+17]=0;S[r+7]=min(S[r+7],3);S[r+15]=1;S[r+18]=S[r+19]=1
        elif CH=='zero': S[r+16]=S[r+17]=S[r+7]=S[r+8]=S[r+15]=0
        if i==me and CH=='lose':
            S[r+16]=3;S[r+7]=3;S[r+14]=10;S[r+15]=1
SM=os.environ.get('SMART');FOC=os.environ.get('FOC');queue=[];nm=[''];mp=[0];MENU=[int(x) for x in os.environ.get('MENU','0,1,1,1,2,3,4,4,5,5,6').split(',')]
cn=0
while time.time()-t0<T:
    cn+=1
    if os.environ.get('STOP') and any(re.search(os.environ['STOP'],q) for q in seen): w.adv(60);w.img().save('work/st/'+os.environ['SAVE']+'.png');open('work/st/'+os.environ['SAVE'],'wb').write(w.save());print('저장',w.frame);break
    if CH and cn%10==0: cheat()
    if SM:
        if not queue:
            t='|'.join(rec);rec.clear()
            if os.environ.get('TR'): print(w.frame,''.join(hist[-8:]),'>>',t[:150])
            rr=random.random()
            if re.search('어디|제의합니까',t): mp[0]=1
            elif t and not re.fullmatch(r'<[^|]*><[^|]*>|[가-힣]{1,5}',t): mp[0]=0
            for q in re.findall(r'<([^|0-9]*)0><|^(오다|호조)$',t): nm[0]=q[0] or q[1]
            TG=os.environ.get('TARGET')
            if mp[0] and TG and nm[0]!=TG: queue=[random.choice('UDLLLR')+str(random.randint(4,24))]
            elif mp[0] and TG: queue=['A'];nm[0]=''
            elif mp[0]: queue=[random.choice('UDLR')+str(random.randint(8,45)),random.choice('UDLR')+str(random.randint(4,30)),'A' if rr<.93 else 'B']
            elif FOC and re.search(r'(^|\|)국\|무장|타국\|무장\|동맹',t): queue=['B']
            elif '아니오' in t: queue=['U','A'] if rr<.8 else ['A']
            elif '기능 명령' in t: queue=['R']*random.choice(MENU)+['A']
            elif re.search(r'\(\d+-\d+\)',t): queue=[random.choice('UL')]+['U']*random.randint(1,12)+['A']
            elif '사기' in t: queue=[random.choice('UDLRAAAAAAB') for _ in range(3)]
            elif '습니까?' in t or '니까?' in t: queue=['D']*random.randint(0,6)+['A']
            elif rr<.35: queue=[random.choice('RD')]*random.randint(1,4)+['A']
            else: queue=['A'] if rr<.97 else ['B']
        k=queue.pop(0)
    else: k=random.choice(W)
    hist.append(k); [(w.adv(1,KEY[k[0]]),poll()) for _ in range(int(k[1:] or 3))]
    for _ in range(9 if SM else random.choice((8,12,20,30))):
        w.adv(1);poll()
        while pend and pend[0][0]<=w.frame:
            f,kk,s=pend.pop(0)
            if kk not in skip and not re.fullmatch(r'[ \-#.*/A-Z%]*|<.*',kk) : shots.append((kk,s,w.img()))
    if '1 PLAY' in seen and sys.argv[2]!='new': print('리셋 발생',seed,w.frame,''.join(hist[-30:]));resets=1;break
open(f'work/bot/{seed}.txt','w').write('\n'.join(seen))
import pickle;pickle.dump([(k,s,i) for k,s,i in shots],open(f'work/bot/{seed}.pkl','wb'))
if not resets: open(f'work/st/b{seed}','wb').write(w.save())
y=[x for x in seen.values() if re.fullmatch(r'\d{4}년',x)] ;al=[i for i in range(1,17) if S[0x8f5+i*0x4d+3]!=255];print(seed,'세력',len(al),al,y[-1:],'프레임',w.frame,'문자열',len(seen),'깨짐',bad[:5])
