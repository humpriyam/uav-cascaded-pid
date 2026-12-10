import numpy as np
import params as P

class Plant:
    def __init__(self,z0=0.0,phi0=0.0):
        #true states
        self.z=z0
        self.zd=0.0
        self.phi=phi0
        self.p=0.0
        #actuator outputs, start at trim so it doesnt fall at t=0
        self.T=P.Ttrim
        self.tau=0.0
        self.rng=np.random.default_rng(P.seed)

    def step(self,Tcmd,tauCmd,Fgust=0.0,Mgust=0.0,dt=P.dtSim):
        #physical limits of actuators
        Tcmd=np.clip(Tcmd,P.Tmin,P.Tmax)
        tauCmd=np.clip(tauCmd,-P.tauMax,P.tauMax)

        #first order lag: x+=(cmd-x)/tau*dt
        self.T+=(Tcmd-self.T)/P.tauT*dt
        self.tau+=(tauCmd-self.tau)/P.tauQ*dt

        #altitude eqn
        zdd=(self.T*np.cos(self.phi)-P.mass*P.g-P.cz*self.zd+Fgust)/P.mass
        #roll eqn
        pd=(self.tau-P.cphi*self.p+Mgust)/P.Ixx

        #euler integration
        self.zd+=zdd*dt
        self.z+=self.zd*dt
        self.p+=pd*dt
        self.phi+=self.p*dt

    def measure(self):
        #what sensors give = truth + gaussian noise
        r=self.rng
        return {
            'z':self.z+r.normal(0,P.sigZ),
            'zd':self.zd+r.normal(0,P.sigZd),
            'phi':self.phi+r.normal(0,P.sigPhi),
            'p':self.p+r.normal(0,P.sigP)
        }