import numpy as np
import matplotlib.pyplot as plt
from sim import run
from scenarios import cases

fig,ax=plt.subplots(2,2,figsize=(10,6))
ax=ax.flatten()
for i,(name,(refFn,gustFn,tEnd)) in enumerate(cases.items()):
    d=run(refFn,gustFn,tEnd)
    if 'alt' in name:
        ax[i].plot(d['t'],d['z'],label='z')
        ax[i].plot(d['t'],d['zRef'],'k--',label='ref')
        ax[i].set_ylabel('z (m)')
    else:
        ax[i].plot(d['t'],np.rad2deg(d['phi']),label='phi')
        ax[i].plot(d['t'],np.rad2deg(d['phiRef']),'k--',label='ref')
        ax[i].set_ylabel('phi (deg)')
    ax[i].set_title(name)
    ax[i].legend()
plt.tight_layout()
plt.show()