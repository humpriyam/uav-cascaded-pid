import numpy as np

class PID:
    def __init__(self,kp,ki,kd,outMin,outMax,fc=20.0):
        self.kp=kp
        self.ki=ki
        self.kd=kd
        self.outMin=outMin
        self.outMax=outMax
        self.fc=fc#D filter cutoff in Hz
        self.reset()

    def reset(self):
        self.integ=0.0
        self.prevMeas=None
        self.dFilt=0.0
        self.u=0.0#unclipped output, for logging
        self.uSat=0.0#clipped output

    def update(self,ref,meas,dt,ff=0.0,measRate=None):
        e=ref-meas

        #P
        pTerm=self.kp*e

        #D on measurement, not error -> no spike when ref jumps
        if measRate is None:
            if self.prevMeas is None:
                self.prevMeas=meas
            measRate=(meas-self.prevMeas)/dt
            self.prevMeas=meas
        #1st order low pass on derivative (kills noise)
        alpha=dt/(dt+1/(2*np.pi*self.fc))
        self.dFilt+=alpha*(measRate-self.dFilt)
        dTerm=-self.kd*self.dFilt

        #I with clamping anti windup
        newInteg=self.integ+e*dt
        uTry=ff+pTerm+self.ki*newInteg+dTerm
        if uTry>self.outMax and e>0:
            pass#stuck at top and error wants more -> freeze I
        elif uTry<self.outMin and e<0:
            pass#stuck at bottom -> freeze I
        else:
            self.integ=newInteg

        self.u=ff+pTerm+self.ki*self.integ+dTerm
        self.uSat=np.clip(self.u,self.outMin,self.outMax)
        return self.uSat