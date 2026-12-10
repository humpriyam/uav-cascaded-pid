import numpy as np
import matplotlib.pyplot as plt
import params as P
import controller
from pid import PID
from cf import CF
from sim import run

#old roll setup (before tuning), only for this comparison
origInit=controller.Controller.__init__

def makeInit(tc):
    def newInit(self):
        origInit(self)
        self.rollAng=PID(kp=3.0,ki=0.0,kd=0.0,outMin=-1.0,outMax=1.0)
        self.rollRate=PID(kp=35.0,ki=70.0,kd=0.0,outMin=-P.tauMax,outMax=P.tauMax)
        self.phiFilt=CF(tc=tc)
    return newInit

def stepRef(t):
    if t<1.0:
        return {'z':0.0,'phi':0.0}
    return {'z':10.0,'phi':np.deg2rad(20)}

def noGust(t):
    return 0.0,0.0

#tc tiny -> filter does nothing (raw phi), tc=0.5 -> filter on
for tc,fname in [(0.0001,'plots/cfBefore.png'),(0.5,'plots/cfAfter.png')]:
    controller.Controller.__init__=makeInit(tc)
    d=run(stepRef,noGust,tEnd=10.0)

    fig,ax=plt.subplots(2,1,sharex=True,figsize=(8,6))
    ax[0].plot(d['t'],np.rad2deg(d['phiMeas']),lw=0.5,alpha=0.5,label='measured')
    ax[0].plot(d['t'],np.rad2deg(d['phi']),label='true')
    ax[0].plot(d['t'],np.rad2deg(d['phiRef']),'k--',label='ref')
    ax[0].set_ylabel('phi (deg)');ax[0].legend()
    ax[1].plot(d['t'],d['tauRaw'],lw=0.5,label='requested')
    ax[1].plot(d['t'],d['tauAct'],label='actual')
    ax[1].axhline(45,color='r',ls=':');ax[1].axhline(-45,color='r',ls=':')
    ax[1].set_ylabel('tau (Nm)');ax[1].set_xlabel('t (s)');ax[1].legend()
    ax[0].set_title('without CF' if tc<0.01 else 'with CF')
    plt.tight_layout()
    plt.savefig(fname,dpi=150)
    plt.close()
    print('saved',fname)

controller.Controller.__init__=origInit#put back