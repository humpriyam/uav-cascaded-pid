import numpy as np
import params as P
from plant import Plant
from controller import Controller

def run(refFn,gustFn,tEnd=10.0):
    #refFn(t) -> {'z':..,'phi':..}
    #gustFn(t) -> (force N, moment Nm)
    uav=Plant()
    ctrl=Controller()
    n=int(round(tEnd/P.dtSim))
    k=int(round(P.dtCtrl/P.dtSim))#plant steps per ctrl step =5

    T,tau=P.Ttrim,0.0
    meas=uav.measure()
    keys=['t','z','zd','phi','p','zRef','phiRef','zMeas','phiMeas',
          'Tcmd','tauCmd','Traw','tauRaw','Tact','tauAct','vzRef','pRef','phiEst']
    log={key:[] for key in keys}

    for i in range(n):
        t=i*P.dtSim
        ref=refFn(t)

        #controller only every 5ms, else hold old cmd (ZOH)
        if i%k==0:
            meas=uav.measure()
            T,tau=ctrl.update(meas,ref,P.dtCtrl)

        F,M=gustFn(t)
        uav.step(T,tau,F,M)

        #record
        log['t'].append(t)
        log['z'].append(uav.z)
        log['zd'].append(uav.zd)
        log['phi'].append(uav.phi)
        log['p'].append(uav.p)
        log['zRef'].append(ref['z'])
        log['phiRef'].append(ref['phi'])
        log['zMeas'].append(meas['z'])
        log['phiMeas'].append(meas['phi'])
        log['Tcmd'].append(T)
        log['tauCmd'].append(tau)
        log['Traw'].append(ctrl.log['Traw'])
        log['tauRaw'].append(ctrl.log['tauRaw'])
        log['Tact'].append(uav.T)
        log['tauAct'].append(uav.tau)
        log['vzRef'].append(ctrl.log['vzRef'])
        log['pRef'].append(ctrl.log['pRef'])
        log['phiEst'].append(ctrl.log['phiEst'])

    return {key:np.array(v) for key,v in log.items()}