import numpy as np
import matplotlib.pyplot as plt
from sim import run

#steps at t=1s so we see steady hover first
def stepRef(t):
    if t<1.0:
        return {'z':0.0,'phi':0.0}
    return {'z':10.0,'phi':np.deg2rad(20)}

def noGust(t):
    return 0.0,0.0

d=run(stepRef,noGust,tEnd=10.0)

fig,ax=plt.subplots(4,1,sharex=True,figsize=(9,9))
ax[0].plot(d['t'],d['zMeas'],lw=0.5,alpha=0.5,label='measured')
ax[0].plot(d['t'],d['z'],label='true')
ax[0].plot(d['t'],d['zRef'],'k--',label='ref')
ax[0].set_ylabel('z (m)');ax[0].legend()

ax[1].plot(d['t'],d['Traw'],lw=0.5,label='desired')
ax[1].plot(d['t'],d['Tact'],label='actual')
ax[1].axhline(1200,color='r',ls=':');ax[1].set_ylabel('T (N)');ax[1].legend()

ax[2].plot(d['t'],np.rad2deg(d['phiMeas']),lw=0.5,alpha=0.5,label='measured')
ax[2].plot(d['t'],np.rad2deg(d['phiEst']),lw=0.8,label='estimate')
ax[2].plot(d['t'],np.rad2deg(d['phi']),label='true')
ax[2].plot(d['t'],np.rad2deg(d['phiRef']),'k--',label='ref')
ax[2].set_ylabel('phi (deg)');ax[2].legend()

ax[3].plot(d['t'],d['tauRaw'],lw=0.5,label='desired')
ax[3].plot(d['t'],d['tauAct'],label='actual')
ax[3].axhline(45,color='r',ls=':');ax[3].axhline(-45,color='r',ls=':')
ax[3].set_ylabel('tau (Nm)');ax[3].set_xlabel('t (s)');ax[3].legend()

plt.tight_layout()
plt.show()