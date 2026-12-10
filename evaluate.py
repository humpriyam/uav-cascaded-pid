import numpy as np
import params as P
import scenarios as S
from sim import run

rows=[]#(case,metric,value,limit,unit)
deg=180/np.pi
gEnd=S.tGust+S.gustLen#gust end time

def check(case,name,val,lim,unit):
    rows.append((case,name,val,lim,unit))

def firstTime(t,cond):
    #first time cond is true, nan if never
    idx=np.where(cond)[0]
    return t[idx[0]] if len(idx)>0 else np.nan

def stepMetrics(t,y,r,t0,band=0.02):
    m=t>=t0
    t=t[m]-t0
    y=y[m]
    y0=y[0]
    frac=(y-y0)/(r-y0)#0 at start, 1 at target
    rise=firstTime(t,frac>=0.9)-firstTime(t,frac>=0.1)
    over=max(0.0,(frac.max()-1)*100)
    out=np.where(np.abs(frac-1)>band)[0]
    settle=t[out[-1]] if len(out)>0 else 0.0
    ss=np.mean(np.abs(y[t>=t[-1]-1.0]-r))#avg err in last 1s
    return rise,over,settle,ss

def gustMetrics(t,y,band):
    peak=np.max(np.abs(y))
    out=np.where((np.abs(y)>band)&(t>gEnd))[0]
    rec=t[out[-1]]-gEnd if len(out)>0 else 0.0
    return peak,rec

def lastSec(d,key):
    return d[key][d['t']>=d['t'][-1]-1.0]

def satPct(raw,lo,hi):
    return np.mean((raw>hi)|(raw<lo))*100

#---altitude step---
d=run(*S.cases['altStep'])
rise,over,settle,ss=stepMetrics(d['t'],d['z'],S.zStep,S.tStep)
check('altStep','rise 10-90%',rise,None,'s')
check('altStep','overshoot',over,5.0,'%')
check('altStep','settling 2%',settle,6.0,'s')
check('altStep','ss error',ss,0.1,'m')
check('altStep','thrust noise std',np.std(lastSec(d,'Tcmd')),30.0,'N')
check('altStep','thrust sat time',satPct(d['Traw'],P.Tmin,P.Tmax),None,'%')

#---roll step---
#5% band for roll, 2% (0.4deg) is below what filtered sensor noise allows
d=run(*S.cases['rollStep'])
rise,over,settle,ss=stepMetrics(d['t'],d['phi'],S.phiStep,S.tStep,band=0.05)
check('rollStep','rise 10-90%',rise,0.8,'s')
check('rollStep','overshoot',over,10.0,'%')
check('rollStep','settling 5%',settle,1.5,'s')
check('rollStep','ss error',ss*deg,0.5,'deg')
check('rollStep','torque noise std',np.std(lastSec(d,'tauCmd')),2.0,'Nm')
check('rollStep','torque sat time',satPct(d['tauRaw'],-P.tauMax,P.tauMax),None,'%')

#---altitude gust---
d=run(*S.cases['altGust'])
peak,rec=gustMetrics(d['t'],d['z'],0.1)
check('altGust','peak dev',peak,0.5,'m')
check('altGust','recovery',rec,3.0,'s')
check('altGust','thrust sat time',satPct(d['Traw'],P.Tmin,P.Tmax),None,'%')

#---roll gust---
d=run(*S.cases['rollGust'])
peak,rec=gustMetrics(d['t'],d['phi']*deg,1.0)
check('rollGust','peak dev',peak,5.0,'deg')
check('rollGust','recovery',rec,1.5,'s')
check('rollGust','torque sat time',satPct(d['tauRaw'],-P.tauMax,P.tauMax),None,'%')

#---print table---
print(f"{'case':<10}{'metric':<18}{'value':>10}  {'unit':<4}{'spec':>8}  result")
print('-'*62)
nPass=0
nSpec=0
for case,name,val,lim,unit in rows:
    if lim is None:
        specTxt='-'
        res='info'
    else:
        nSpec+=1
        ok=val<=lim
        nPass+=ok
        specTxt='<'+str(lim)
        res='PASS' if ok else 'FAIL'
    print(f"{case:<10}{name:<18}{val:>10.3f}  {unit:<4}{specTxt:>8}  {res}")
print('-'*62)
print(f'{nPass}/{nSpec} specs passed')