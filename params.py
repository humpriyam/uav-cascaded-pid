import numpy as np

#given
mass=60.0#kg
g=9.81
Tmax=1200.0#N
Ixx=3.5#kg m^2
cz=15.0#N.s/m
cphi=1.5#N.m.s/rad
tauMax=45.0#N.m
Ttrim=588.6#N =mass*g
tauT=0.05#thrust lag s
tauQ=0.03#torque lag s
dtCtrl=1/200#200Hz

#noise sigma
sigZ=0.05#m
sigZd=0.05#m/s
sigPhi=np.deg2rad(3.5)#deg->rad
sigP=0.02#rad/s

#assumed
Tmin=0.0#no reverse thrust
dtSim=1/1000#plant at 1kHz
seed=42#fixed noise