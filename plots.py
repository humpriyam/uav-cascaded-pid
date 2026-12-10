import os
import numpy as np
import matplotlib.pyplot as plt
import params as P
import scenarios as S
from sim import run

os.makedirs('plots',exist_ok=True)
deg=180/np.pi

def plotCase(name):
    refFn,gustFn,tEnd=S.cases[name]
    d=run(refFn,gustFn,tEnd)
    t=d['t']
    gust=np.array([gustFn(ti) for ti in t])#col0=force col1=moment

    if 'alt' in name:
        y,yRef,yMeas=d['z'],d['zRef'],d['zMeas']
        yLbl='z (m)'
        raw,cmd,act=d['Traw'],d['Tcmd'],d['Tact']
        lo,hi,uLbl=P.Tmin,P.Tmax,'thrust (N)'
        inRef,inAct,inLbl=d['vzRef'],d['zd'],'vz (m/s)'
        g,gLbl=gust[:,0],'gust force (N)'
    else:
        y,yRef,yMeas=d['phi']*deg,d['phiRef']*deg,d['phiMeas']*deg
        yLbl='phi (deg)'
        raw,cmd,act=d['tauRaw'],d['tauCmd'],d['tauAct']
        lo,hi,uLbl=-P.tauMax,P.tauMax,'torque (Nm)'
        inRef,inAct,inLbl=d['pRef'],d['p'],'p (rad/s)'
        g,gLbl=gust[:,1],'gust moment (Nm)'

    sat=(raw>hi)|(raw<lo)#where controller asked for more than allowed

    fig,ax=plt.subplots(4,1,sharex=True,figsize=(9,10))

    ax[0].plot(t,yMeas,lw=0.5,alpha=0.4,label='measured')
    ax[0].plot(t,y,label='true')
    ax[0].plot(t,yRef,'k--',label='ref')
    ax[0].set_ylabel(yLbl)

    ax[1].plot(t,raw,lw=0.6,label='requested')
    ax[1].plot(t,cmd,lw=0.8,label='after limit')
    ax[1].plot(t,act,lw=1.5,label='actuator output')
    ax[1].axhline(hi,color='r',ls=':',label='limit')
    ax[1].axhline(lo,color='r',ls=':')
    ax[1].fill_between(t,0,1,where=sat,color='r',alpha=0.15,
                       transform=ax[1].get_xaxis_transform(),label='saturated')
    ax[1].set_ylabel(uLbl)

    ax[2].plot(t,inRef,label='inner ref')
    ax[2].plot(t,inAct,label='true')
    ax[2].set_ylabel(inLbl)

    ax[3].plot(t,g,color='purple')
    ax[3].set_ylabel(gLbl)
    ax[3].set_xlabel('t (s)')

    for a in ax[:3]:
        a.legend(loc='best',fontsize=8)
    for a in ax:
        a.grid(alpha=0.3)
    ax[0].set_title(name)
    plt.tight_layout()
    plt.savefig(f'plots/{name}.png',dpi=150)
    plt.close()
    print('saved plots/'+name+'.png')

for name in S.cases:
    plotCase(name)