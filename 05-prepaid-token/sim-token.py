# Teaching model of a 20-digit prepaid token: same field layout as the public STS description, but a DIFFERENT cipher (XTEA) and made-up keys.
# Tokens from this file do not work in any real meter. Usage: sim-token.py  -> data/token.json
import json,os
from datetime import datetime,timedelta
H=os.path.dirname(os.path.abspath(__file__)); M=0xffffffff; BASE=datetime(2014,1,1)
FIELDS=[('class',2),('type',4),('random',4),('minute',24),('units',16),('check',16)]
def crc(v,n):
    c=0xffff
    for i in range(n-1,-1,-1): b=(v>>i&1)^(c>>15); c=(c<<1&0xffff)^(0x1021 if b else 0)
    return c
def enc(b,k):
    x,y=b>>32,b&M; s=0
    for _ in range(32): x=(x+(((y<<4^y>>5)+y)^(s+k[s&3])))&M; s=(s+0x9E3779B9)&M; y=(y+(((x<<4^x>>5)+x)^(s+k[s>>11&3])))&M
    return x<<32|y
def dec(b,k):
    x,y=b>>32,b&M; s=0x9E3779B9*32&M
    for _ in range(32): y=(y-(((x<<4^x>>5)+x)^(s+k[s>>11&3])))&M; s=(s-0x9E3779B9)&M; x=(x-(((y<<4^y>>5)+y)^(s+k[s&3])))&M
    return x<<32|y
def pack(units,when,rnd=5):
    v=(0<<4|0)<<4|rnd; v=v<<24|int((when-BASE).total_seconds()//60); v=v<<16|round(units*10); return v<<16|crc(v,50)
def split(v):
    o={}; n=66
    for f,w in FIELDS: n-=w; o[f]=v>>n&((1<<w)-1)
    return o
make=lambda p,k:f'{(p>>64)<<64|enc(p&(1<<64)-1,k):020d}'
class Meter:
    def __init__(s,key): s.k=key; s.used=set(); s.kwh=0.
    def enter(s,t):
        v=int(t)
        if v>>66: return 'REJECTED',None
        p=(v>>64)<<64|dec(v&(1<<64)-1,s.k); f=split(p)
        if f['class'] or f['type'] or crc(p>>16,50)!=f['check']: return 'REJECTED',p
        if f['minute'] in s.used: return 'USED',p
        s.used.add(f['minute']); s.kwh+=f['units']/10; return 'ACCEPTED',p
A=(0x11111111,0x22222222,0x33333333,0x44444444); B=(0x11111111,0x22222222,0x33333333,0x44444445)   # demo keys, one bit apart
if __name__=='__main__':
    when=datetime(2026,12,30,20,0); p=pack(50,when); t=make(p,A); m=Meter(A); n=Meter(B)
    r1=m.enter(t); r2=m.enter(t); r3=n.enter(t); assert r1[0]=='ACCEPTED' and r1[1]==p and m.kwh==50 and r2[0]=='USED' and r3[0]=='REJECTED'
    bad=[t[:i]+d+t[i+1:] for i in range(20) for d in '0123456789' if d!=t[i]]; res=[Meter(A).enter(x) for x in bad]; typo=t[:9]+str((int(t[9])+1)%10)+t[10:]; q=Meter(A).enter(typo)
    flips=[bin((x[1]^p)&(1<<64)-1).count('1') for x in res if x[1] is not None]
    roll=lambda y:str(datetime(y,1,1)+timedelta(minutes=1<<24))
    out=dict(token=t,typo=typo,fields=split(p),bits=f'{p:066b}',scrambled=f'{int(t):066b}',typo_bits=f'{q[1]:066b}',typo_result=q[0],typo_fields=split(q[1]),neighbor_bits=f'{r3[1]:066b}',neighbor_fields=split(r3[1]),
      typos_tried=len(bad),typos_accepted=sum(r[0]=='ACCEPTED' for r in res),avg_bits_flipped=round(sum(flips)/len(flips),1),rollover_1993=roll(1993),rollover_2014=roll(2014),when=str(when))
    json.dump(out,open(H+'/data/token.json','w'),indent=1); print(json.dumps(out,indent=1))
    # layout check against the worked example on the STS Association page
    assert split(int('00'+'0000'+'0101'+'110000000010101001010101'+'0010011100010000'+'0001100101110000',2))=={'class':0,'type':0,'random':5,'minute':12593749,'units':10000,'check':0x1970} and str(datetime(1993,1,1)+timedelta(minutes=12593749))=='2016-12-11 15:49:00'; print('layout matches the published example')
