import params as P
from plant import Plant

#test1: hold trim thrust, should stay at 0
uav=Plant()
for i in range(1000):#1000 steps x 1ms = 1s
    uav.step(P.Ttrim,0.0)
print('trim  z=',round(uav.z,4),'zd=',round(uav.zd,4))

#test2: 60N extra thrust for 1s
uav=Plant()
for i in range(1000):
    uav.step(P.Ttrim+60,0.0)
print('+60N  zd=',round(uav.zd,3))

#test3: 1.5Nm torque for 1s
uav=Plant()
for i in range(1000):
    uav.step(P.Ttrim,1.5)
print('1.5Nm p=',round(uav.p,3))