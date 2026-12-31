# Four choices to make before ordering the 24 V to 5 V board: coil, capacitors, loop size, heat. Usage: python3 choices.py
# Real values: 24 V in, 5 V and 3 A out, 570 kHz, 10 uH 68 mohm, switch 80 mohm. Assumed values are marked.
import json,os,sys
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../03-hot-plug-simulation'); import buck
VIN,VO,IO,FS,RON,DCR,VF=24,5,3,570e3,.08,.068,.5
# ---- 1 coil: one switching cycle in steady state
def ind(L0,isat,i): return L0*(.15+.85/(1+.5455*(i/isat)**6))    # assumed shape: 30% less inductance at the rated saturation current
def cycle(L0,isat,n=2000,vin=VIN,keep=False):
    T=1/FS; dt=T/n
    def run(i0,on):
        i=i0; s=0; w=[]
        for k in range(n):
            v=vin-i*(RON+DCR)-VO if k*dt<on else -VF-i*DCR-VO
            i+=v/ind(L0,isat,max(i,0))*dt; s+=i; w.append(i)
        return i,s/n,w
    def on_for(i0):                                          # on time that brings the current back to where it started
        a,b=0,.6*T
        for _ in range(40):
            m=(a+b)/2; a,b=(m,b) if run(i0,m)[0]<i0 else (a,m)
        return m
    lo,hi=0,IO
    for _ in range(24):                                      # start current that gives 3 A on average
        m=(lo+hi)/2; lo,hi=(m,hi) if run(m,on_for(m))[1]<IO else (lo,m)
    on=on_for(m); w=run(m,on)[2]; r={'ripple_A':round(max(w)-min(w),2),'peak_A':round(max(w),2),'low_A':round(min(w),2),'on_us':round(on*1e6,3)}
    if keep: r['wave']=[round(x,3) for x in w[::20]]
    return r
def coil(a): return cycle(*a,keep=True)
# ---- 2 output capacitors: load jumps from 0.5 A to 3 A
def step(co):
    buck.CO=co; r=buck.sim((24,[(0,.5),(2e-4,3.)],6e-4,1)); w=[x for x in r if x[0]>=1.8e-4]; return {'lowest_V':round(min(x[1] for x in w),3),'loop':buck.loop(24,3,co),'wave':[round(x[1],3) for x in w[::20]]}
# ---- 3 loop size: input capacitor, switch, diode and back. When the switch lets go of 3 A, the loop adds V = L x dI / dt on top of the input
PADS=[(140.6,95.675),(143.025,96.365),(147.975,95.095),(148.9,88.3),(142.1,88.3),(140.6,94.125)]     # C4, U1 in, U1 out, D2, D2 ground, C4 ground, in mm, from the board file
NH_PER_MM,EDGE=.6,20e-9                                      # assumed: rule of thumb for a track, and how fast the current stops
def loop(mm):
    if mm is None: mm=sum(((a[0]-b[0])**2+(a[1]-b[1])**2)**.5 for a,b in zip(PADS,PADS[1:]))
    l=mm*NH_PER_MM; return {'around_mm':round(mm,1),'nH':round(l,1),'kick_V':round(l*1e-9*IO/EDGE,1),'chip_sees_V':round(VIN+l*1e-9*IO/EDGE,1)}
# ---- 4 heat at 3 A
def heat(vin,sync=0):                                        # assumed: 20 ns edges, 20 mohm second switch, 40 ns gap per edge pair where the body diode conducts
    d=(VO+VF+IO*DCR)/(vin+VF-IO*RON) if not sync else (VO+IO*(DCR+sync))/(vin-IO*RON+IO*sync)
    low=IO*VF*(1-d) if not sync else IO*IO*sync*(1-d)+.8*IO*40e-9*FS
    r={'low_side_W':low,'chip_W':IO*IO*RON*d+.5*vin*IO*20e-9*FS+vin*.00011,'coil_W':IO*IO*DCR,'on_share':d}; r['total_W']=low+r['chip_W']+r['coil_W']; r['efficiency']=15/(15+r['total_W']); return {k:round(v,2 if k!='efficiency' else 3) for k,v in r.items()}
if __name__=='__main__':
    C=[(2.2e-6,99),(4.7e-6,99),(10e-6,99),(22e-6,99),(10e-6,5.5),(10e-6,3.0)]; O=[66e-6,45e-6,30e-6,15e-6]; N=[None,50,80,120]
    with Pool(6) as p: a=p.map_async(coil,C); b=p.map_async(step,O); c=p.map(loop,N); a,b=a.get(),b.get()
    R={'coil':{f'{l*1e6:g}uH_{"ideal" if s==99 else f"{s}A"}':x for (l,s),x in zip(C,a)},'caps':{f'{o*1e6:.0f}uF':x for o,x in zip(O,b)},'loop':{('our board' if n is None else f'{n} mm'):x for n,x in zip(N,c)},'heat':{'diode_24V':heat(24),'diode_12V':heat(12),'switch_24V':heat(24,.02),'switch_12V':heat(12,.02)}}
    json.dump(R,open(H+'/results/choices.json','w'))
    for k,v in R.items():
        print(k)
        for n,x in v.items(): print('  ',n,{i:j for i,j in x.items() if i!='wave'})
