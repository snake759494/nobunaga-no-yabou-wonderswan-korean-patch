d=open('Nobunaga no Yabou for WonderSwan (Japan).ws','rb').read()
def dec(b):
    o='';i=0
    while i<len(b):
        c=b[i]
        if 0x80<=c<=0x9f or 0xe0<=c:
            t=b[i:i+2]
            if c==0xf0: o+='[F0%02X]'%t[1] if len(t)>1 else '[F0]'
            else:
                try:o+=t.decode('cp932')
                except: o+='[%s]'%t.hex()
            i+=2;continue
        if 0xa1<=c<=0xdf:o+=chr(0xff61+c-0xa1)
        elif 32<=c<127:o+=chr(c)
        elif c==10:o+='\\n'
        else:o+='<%02X>'%c
        i+=1
    return o
def strs(a,b):
    p=a
    while p<b:
        q=d.index(0,p)
        if q>p: yield p,d[p:q]
        p=q+1
