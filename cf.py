class CF:
    #complementary filter: gyro for fast changes, angle sensor for slow correction
    def __init__(self,tc=0.5):
        self.tc=tc#time constant (s), below 1/tc trust angle sensor, above trust gyro
        self.reset()

    def reset(self):
        self.est=None

    def update(self,angMeas,rate,dt):
        if self.est is None:
            self.est=angMeas#first call, start from sensor
        a=self.tc/(self.tc+dt)
        #predict with gyro, then nudge toward noisy angle
        self.est=a*(self.est+rate*dt)+(1-a)*angMeas
        return self.est