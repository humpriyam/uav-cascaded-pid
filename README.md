# UAV Cascaded PID Controller (Altitude + Roll)

Cascaded PID flight controller for a fixed wing UAV that holds altitude and roll attitude, tested in a nonlinear simulation with actuator saturation, actuator lag, sensor noise and gusts.

**Result: 13/13 specs pass.** Full report in [`report/report.pdf`](report/report.pdf).

![Altitude step](plots/altStep.png)

---

## Aim

To build a cascaded PID controller for a fixed wing UAV that tracks altitude and roll references on its own, and to show that it meets step and gust specs under actuator limits and sensor noise.

## Objective

1. Altitude cascade: altitude error → climb rate command → thrust command
2. Roll cascade: roll angle error → roll rate command → torque command
3. Handle actuator saturation without integrator windup
4. Filter the derivative and take it from the measurement, not the error
5. Check every metric against a spec and explain why the tuning works

## Theory

Each channel has an outer loop that decides how fast to move and an inner loop that makes it move at that speed. The inner loop is tuned several times faster than the outer loop, so the outer loop sees it as an almost ideal actuator.

```
altitude: z err -> P (1.0) -> vzRef (+-3 m/s) -> PI (240, 240) + Ttrim/cos(phi) -> thrust
roll:     phi err -> P (4.5) -> pRef (+-1 rad/s) -> PI (45, 90)                -> torque
```

**Feedforward:** trim thrust divided by cos(φ) is added to the thrust command. The PID only corrects around hover, and the aircraft doesn't sink when it banks.

**Derivative (Task 4):** taken from the measurement, not the error, so a reference step causes no derivative kick. Rate sensors are used directly: ż for altitude and the gyro p for roll. kd = 0 in every loop because the cascade already supplies the D action. A P outer loop on φ around a rate loop on p is equivalent to PD on φ, with the derivative coming straight from the gyro. The filtered derivative in `pid.py` is implemented and tested, but the final design doesn't need it.

**Saturation (Task 3):** every output is clipped, and clamping anti-windup freezes the integrator while the output is stuck at a limit.

**Roll estimation:** the roll sensor has 3.5° noise. A complementary filter (time constant 1 s) blends it with the gyro: the gyro is trusted for fast changes and the angle sensor for slow correction. This cut the torque command noise from about ±15–20 N·m to about ±2 N·m, with almost no added lag.

### Files

| File | Use |
|---|---|
| `controller.py` | the controller, `update(meas, ref, dt) -> (thrust_cmd, torque_cmd)` |
| `pid.py` | PID block: derivative on measurement, filtered D, clamping anti-windup |
| `cf.py` | complementary filter for roll angle |
| `plant.py` | UAV model with actuator lag, saturation and sensor noise |
| `sim.py` | plant at 1 kHz, controller at 200 Hz with zero order hold |
| `scenarios.py` | step and gust test cases |
| `evaluate.py` | every metric against its spec |
| `analysis.py` | linear loop models, stability margins, Bode plot |
| `plots.py` | report figures |
| `params.py` | all constants |
| `assumptions.md` | everything not given in the problem statement and what I assumed |

### Interface

```python
from controller import Controller
ctrl=Controller()
meas={'z':0.0,'zd':0.0,'phi':0.0,'p':0.0}#m, m/s, rad, rad/s
ref={'z':10.0,'phi':0.35}#m, rad
thrust,torque=ctrl.update(meas,ref,0.005)#N, Nm
```

## Procedure

**Step 1:** set up the environment

```
python -m venv venv
venv\Scripts\activate          (Windows)
source venv/bin/activate       (Linux/Mac)
pip install -r requirements.txt
```

**Step 2:** run all 4 scenarios and print every metric against its spec

```
python evaluate.py
```

**Step 3:** save the step and gust figures to `plots/`

```
python plots.py
```

**Step 4:** print the stability margins table and save the Bode plot

```
python analysis.py
```

**Optional:** `testPlant.py`, `testPid.py` and `testController.py` test each block on its own.

## Result

| Case | Metric | Value | Spec |
|---|---|---|---|
| Altitude step 10 m | overshoot | 0.0 % | < 5 % |
| | settling (2 %) | 5.31 s | < 6 s |
| | steady state error | 0.021 m | < 0.1 m |
| Roll step 20° | rise time (10–90 %) | 0.33 s | < 0.8 s |
| | overshoot | 1.98 % | < 10 % |
| | settling (5 %) | 0.50 s | < 1.5 s |
| | steady state error | 0.075° | < 0.5° |
| Altitude gust −200 N | peak deviation | 0.237 m | < 0.5 m |
| | recovery | 0.36 s | < 3 s |
| Roll gust 20 N·m | peak deviation | 3.84° | < 5° |
| | recovery | 0.46 s | < 1.5 s |

The full table, including command noise and saturation time, is in `results_v2.txt`. Before tuning, 11/13 passed (`results_v1.txt`).

**Stability margins**

| Loop | Crossover (rad/s) | Phase margin | Gain margin |
|---|---|---|---|
| Roll rate | 12.2 | 60.8° | 29.5 dB |
| Roll angle | 5.0 | 68.6° | 14.9 dB |
| Vertical speed | 4.0 | 67.6° | 39.7 dB |
| Altitude | 1.1 | 78.7° | 23.4 dB |

| | |
|---|---|
| ![Roll step](plots/rollStep.png) | ![Roll gust](plots/rollGust.png) |
| ![Altitude gust](plots/altGust.png) | ![Bode](plots/bode.png) |

## Conclusion

The controller meets all 13 assumed specs for altitude and roll in both step and gust tests, with saturation, actuator lag and sensor noise included. The tuning works because every loop has more than 60° phase margin and more than 14 dB gain margin, and each inner loop is 2.4–3.6× faster than its outer loop. The complementary filter was the key step for the roll channel, and anti-windup keeps the response clean after saturation at the start of large steps.

## Assumptions

The problem statement doesn't give the plant equations, performance specs, step sizes, gust profile, minimum thrust or input format. Everything I assumed is listed in [`assumptions.md`](assumptions.md).

---

Priyam Kumar · Python 3.12.10 · numpy, scipy, matplotlib, python-control
