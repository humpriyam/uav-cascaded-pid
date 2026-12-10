AIM :
To build a cascaded PID flight controller for a fixed wing UAV that holds altitude and roll attitude on its own, and to test it in a simulation that includes actuator limits, actuator lag, sensor noise and gusts.

OBJECTIVE :
1. Make the altitude loop as a cascade: altitude error gives a climb rate command, and the climb rate loop gives the thrust command.
2. Make the roll loop as a cascade: roll angle error gives a roll rate command, and the roll rate loop gives the torque command.
3. Handle actuator saturation so the controller does not wind up when thrust or torque hits its limit.
4. Filter the derivative term and take it from the measured rate instead of differentiating the noisy error.
5. Check the step and gust response of both channels against performance specs and show why the tuning works.

THEORY :
The controller is split into an outer loop and an inner loop for each channel. The outer loop decides how fast the aircraft should move, and the inner loop makes it move at that speed. The inner loop is tuned to be several times faster than the outer loop, so the outer loop sees it as an almost ideal actuator.

Altitude : altitude error goes to a P controller which gives a climb rate command limited to +-3 m/s. The climb rate loop is a PI controller. Trim thrust divided by cos(phi) is added as feedforward, so the PID only corrects around hover and the aircraft does not sink when it banks.

Roll : roll angle error goes to a P controller which gives a roll rate command limited to +-1 rad/s. The roll rate loop is a PI controller that gives the torque command.

The roll sensor has 3.5 deg noise, which is too much to feed straight into the controller. A complementary filter combines it with the gyro: the gyro is trusted for fast changes and the roll sensor only for slow correction.

Saturation is handled with clamping anti windup: the integrator stops growing while the output is stuck at a limit. The derivative is taken from the measured rate (vertical speed and gyro), not from the error, so there is no derivative kick when the reference steps, and it is low pass filtered.

Files and their use :
controller.py : the controller itself, update(meas,ref,dt) returns (thrust_cmd,torque_cmd)
pid.py : the PID block, with derivative on measurement, filtered derivative and anti windup
cf.py : complementary filter for roll angle
plant.py : UAV model with actuator lag, saturation and sensor noise
sim.py : runs the plant at 1 kHz and the controller at 200 Hz with zero order hold
scenarios.py : the step and gust test cases
evaluate.py : computes every metric and compares it with the spec
analysis.py : linear model of each loop, stability margins and bode plot
plots.py : makes the report figures
params.py : all constants in one place
assumptions.md : everything the problem statement did not give, and what I assumed for it

PROCEDURE :
Step 1: Run the following in the terminal
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

Step 2 :With the venv active, run the following. It runs all 4 scenarios and prints every metric against its spec
python evaluate.py

Step 3:Save the step and gust figures to the plots folder
python plots.py

Step 4:For the stability margins table and bode plot run
python analysis.py

Optional: testPlant.py, testPid.py and testController.py test each block on its own

RESULT :
All 13 specs pass (results_v2.txt). Before tuning, 11 of 13 passed (results_v1.txt).

Altitude step of 10 m : 0% overshoot, settles in 5.3 s, steady state error 0.02 m
Roll step of 20 deg : rise time 0.33 s, 2% overshoot, settles in 0.5 s (5% band), steady state error 0.08 deg
Altitude gust of 200 N downdraft : peak dip 0.24 m, back within 0.1 m in 0.36 s after the gust ends
Roll gust of 20 Nm : peak 3.8 deg, back within 1 deg in 0.46 s after the gust ends

Stability margins :
Roll rate loop : crossover 12.2 rad/s, phase margin 60.8 deg, gain margin 29.5 dB
Roll angle loop : crossover 5.0 rad/s, phase margin 68.6 deg, gain margin 14.9 dB
Vertical speed loop : crossover 4.0 rad/s, phase margin 67.6 deg, gain margin 39.7 dB
Altitude loop : crossover 1.1 rad/s, phase margin 78.7 deg, gain margin 23.4 dB

CONCLUSION :
The cascaded PID controller tracks altitude and roll steps and rejects gusts within all the assumed specs, even with actuator lag, saturation and sensor noise. Every loop has more than 60 deg of phase margin and more than 14 dB of gain margin, and each inner loop is 2.4 to 3.6 times faster than its outer loop, which is why the response is fast without oscillating. The complementary filter was the key step for the roll channel: it cut the torque command noise by about 6 times with almost no added lag. Saturation happens only briefly at the start of large steps, and anti windup prevents overshoot afterwards.

Tested on Python 3.12.10, Windows.