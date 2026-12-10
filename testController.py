from controller import Controller

ctrl=Controller()
dt=0.005

#test1: hovering at ref, should give trim thrust, ~0 torque
meas={'z':0.0,'zd':0.0,'phi':0.0,'p':0.0}
ref={'z':0.0,'phi':0.0}
T,tau=ctrl.update(meas,ref,dt)
print('hover   T=',round(T,1),'tau=',round(tau,2))

#test2: big altitude step, should hit thrust limit
ctrl.reset()
ref={'z':10.0,'phi':0.0}
T,tau=ctrl.update(meas,ref,dt)
print('z step  T=',round(T,1),'raw=',round(ctrl.log['Traw'],1),'vzRef=',ctrl.log['vzRef'])

#test3: roll step 20deg
ctrl.reset()
ref={'z':0.0,'phi':0.35}
T,tau=ctrl.update(meas,ref,dt)
print('phi step tau=',round(tau,2),'pRef=',round(ctrl.log['pRef'],3))