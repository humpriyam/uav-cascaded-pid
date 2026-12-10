import numpy as np
import params as P
from pid import PID
from cf import CF

class Controller:
    def __init__(self):
        #altitude cascade
        self.altPos=PID(kp=1.0,ki=0.0,kd=0.0,outMin=-3.0,outMax=3.0)#z err -> vz ref (m/s)
        self.altVel=PID(kp=240.0,ki=240.0,kd=0.0,outMin=P.Tmin,outMax=P.Tmax)#vz err -> thrust (N)
        #roll cascade
        self.rollAng=PID(kp=4.5,ki=0.0,kd=0.0,outMin=-1.0,outMax=1.0)#phi err -> p ref (rad/s)
        self.rollRate=PID(kp=45.0,ki=90.0,kd=0.0,outMin=-P.tauMax,outMax=P.tauMax)#p err -> torque (Nm)
        #roll estimator
        self.phiFilt=CF(tc=1.0)
        self.log={}

    def reset(self):
        for c in [self.altPos,self.altVel,self.rollAng,self.rollRate,self.phiFilt]:
            c.reset()

    def update(self,meas,ref,dt):
        #---roll estimate---
        #raw phi too noisy (3.5deg), blend with gyro
        phiEst=self.phiFilt.update(meas['phi'],meas['p'],dt)

        #---altitude---
        #outer: D taken from zd sensor, not by differentiating noisy z
        vzRef=self.altPos.update(ref['z'],meas['z'],dt,measRate=meas['zd'])
        #feedforward: trim thrust, more when banked since lift tilts
        c=max(np.cos(phiEst),0.5)#cap so it doesnt blow up at big bank
        ff=P.Ttrim/c
        thrust=self.altVel.update(vzRef,meas['zd'],dt,ff=ff)

        #---roll---
        #outer: D taken from gyro p, not by differentiating noisy phi
        pRef=self.rollAng.update(ref['phi'],phiEst,dt,measRate=meas['p'])
        torque=self.rollRate.update(pRef,meas['p'],dt)

        #save internals for plots
        self.log={'vzRef':vzRef,'pRef':pRef,'phiEst':phiEst,
                  'Traw':self.altVel.u,'tauRaw':self.rollRate.u}
        return thrust,torque