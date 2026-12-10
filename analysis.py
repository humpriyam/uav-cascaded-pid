import numpy as np
import matplotlib.pyplot as plt
import control as ct
import params as P

s=ct.tf('s')

#half sample delay from ZOH, pade approx
num,den=ct.pade(P.dtCtrl/2,2)
delay=ct.tf(num,den)

#---roll---
Cq=45.0+90.0/s#rate PI
Aq=1/(P.tauQ*s+1)#torque lag
Gq=1/(P.Ixx*s+P.cphi)#torque -> p
Lrate=Cq*Aq*Gq*delay#inner open loop
Trate=ct.feedback(Lrate,1)#inner closed
Lang=4.5*Trate/s#outer: P * closed inner * integrator (p->phi)

#---altitude---
Cv=240.0+240.0/s#vel PI
Av=1/(P.tauT*s+1)#thrust lag
Gv=1/(P.mass*s+P.cz)#thrust -> zd
Lvel=Cv*Av*Gv*delay
Tvel=ct.feedback(Lvel,1)
Lalt=1.0*Tvel/s#zd->z integrator

loops={'roll rate':Lrate,'roll angle':Lang,'vert speed':Lvel,'altitude':Lalt}

#---margins table---
print(f"{'loop':<12}{'wc rad/s':>10}{'PM deg':>9}{'GM dB':>9}")
print('-'*40)
for name,L in loops.items():
    gm,pm,wpc,wgc=ct.margin(L)
    gmDb=20*np.log10(gm) if np.isfinite(gm) else np.inf
    print(f"{name:<12}{wgc:>10.2f}{pm:>9.1f}{gmDb:>9.1f}")

#---bode plot---
w=np.logspace(-2,3,1000)
fig,ax=plt.subplots(2,1,sharex=True,figsize=(9,7))
for name,L in loops.items():
    resp=L(1j*w)
    ax[0].semilogx(w,20*np.log10(np.abs(resp)),label=name)
    ax[1].semilogx(w,np.unwrap(np.angle(resp))*180/np.pi,label=name)
ax[0].axhline(0,color='k',ls=':')
ax[1].axhline(-180,color='r',ls=':')
ax[0].set_ylabel('mag (dB)');ax[0].legend();ax[0].grid(True,which='both',alpha=0.3)
ax[1].set_ylabel('phase (deg)');ax[1].set_xlabel('w (rad/s)');ax[1].grid(True,which='both',alpha=0.3)
ax[0].set_title('open loop bode, all 4 loops')
plt.tight_layout()
plt.savefig('bode.png',dpi=150)
plt.show()