import numpy as np

#step settings
tStep=1.0
zStep=10.0#m
phiStep=np.deg2rad(20)

#gust settings
tGust=2.0#s
gustLen=1.0#s
Fgust=-200.0#N, downdraft ~1/3 of weight
Mgust=20.0#Nm, ~half of torque limit

def oneMinusCos(t,amp,t0,L):
    #smooth bump 0 -> amp -> 0 over L seconds
    if t<t0 or t>t0+L:
        return 0.0
    return amp*0.5*(1-np.cos(2*np.pi*(t-t0)/L))

#references
def holdRef(t):
    return {'z':0.0,'phi':0.0}

def altStepRef(t):
    if t<tStep:
        return {'z':0.0,'phi':0.0}
    return {'z':zStep,'phi':0.0}

def rollStepRef(t):
    if t<tStep:
        return {'z':0.0,'phi':0.0}
    return {'z':0.0,'phi':phiStep}

#gusts -> (force,moment)
def noGust(t):
    return 0.0,0.0

def altGust(t):
    return oneMinusCos(t,Fgust,tGust,gustLen),0.0

def rollGust(t):
    return 0.0,oneMinusCos(t,Mgust,tGust,gustLen)

#name:(ref,gust,tEnd)
cases={
    'altStep':(altStepRef,noGust,10.0),
    'rollStep':(rollStepRef,noGust,5.0),
    'altGust':(holdRef,altGust,8.0),
    'rollGust':(holdRef,rollGust,5.0),
}