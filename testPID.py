from pid import PID

dt=0.005

#test1: anti windup
#limits +-1, huge error for 2s, output stuck at 1
c=PID(kp=1,ki=1,kd=0,outMin=-1,outMax=1)
for i in range(400):#400x5ms=2s
    out=c.update(ref=5,meas=0,dt=dt)
print('antiwindup out=',out,'integ=',round(c.integ,3))

#test2: D kick
#ref jumps 0->10 but meas stays 0 -> D should NOT spike
c=PID(kp=0,ki=0,kd=1,outMin=-100,outMax=100)
c.update(ref=0,meas=0,dt=dt)
out=c.update(ref=10,meas=0,dt=dt)
print('dkick out=',out)

#test3: normal P+I, not saturated
c=PID(kp=2,ki=1,kd=0,outMin=-100,outMax=100)
for i in range(200):#1s
    out=c.update(ref=1,meas=0,dt=dt)
print('PI out=',round(out,3))