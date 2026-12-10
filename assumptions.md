#Assumptions

##Model
1.Plant equations not given. Used:
  m*zdd=T*cos(phi)-m*g-cz*zd+Fgust
  I*phidd=tau-cphi*p+Mgust
2.Problem says fixed wing but gives a thrust vs gravity model, so "thrust" taken as net vertical force (lift+thrust lumped). No airspeed, pitch or yaw modelled
3.Sign convention: z positive up, phi positive right wing down
4.588.6N "trim limit" taken as hover trim (=m*g)
5.Mass/thrust/gravity etc listed under "Noise sigma" column, treated as parameters not noise
6.Min thrust not given, taken as 0N (no reverse thrust)
7.Saturation applied before actuator lag (actuator cant be commanded past its limit)
8.Gusts modelled as external force/moment added to the equations

##Sensors
9.Noise is zero mean white gaussian, no gyro bias/drift, no sensor delay
10.All sensors sampled at the same instant as the 200Hz control step
11.Noise seed=42

##Simulation
12.Plant simulated at 1kHz (euler), controller at 200Hz with ZOH
13.Starts trimmed: z=0, phi=0, at rest, thrust=588.6N

##Tests
14.Step sizes not given: altitude 0->10m, roll 0->20deg, applied at t=1s
15.Gusts not given: 1-cosine shape, 1s long, at t=2s
  altitude: -200N downdraft, roll: 20Nm
16.Performance specs not given, assumed:
  alt step 10m: overshoot<5%, settling(2%)<6s, ss err<0.1m
  roll step 20deg: rise(10-90%)<0.8s, overshoot<10%, settling(2%)<1.5s, ss err<0.5deg
  alt gust: peak dev<0.5m, back within 0.1m <3s after gust ends
  roll gust: peak dev<5deg, back within 1deg <1.5s after gust ends
  actuator chatter: thrust cmd std<30N, torque cmd std<2Nm (steady state)
17.Metrics computed on true states (sim truth), not noisy measurements
18.Margins from linear model: ZOH as Ts/2 delay (pade 2nd order), saturation and CF ignored, cos(phi) coupling ignored (linearised at phi=0)
19.Interface format not given. update(meas,ref,dt) expects dicts:
  meas={'z':m,'zd':m/s,'phi':rad,'p':rad/s}, ref={'z':m,'phi':rad}
  returns (thrust_cmd N, torque_cmd Nm), dt in seconds