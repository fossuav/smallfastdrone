# SFD flight card: 4.7.3-beta6 (refresh5 topup6), 2026-12-08

The flights still to fly, in order. Results go in `FLIGHT_VALIDATION.md`;
earlier cards are in git history.

## Firmware

`SmallFastDrone V4.7.3-beta6 (362ecfb6)`, built 2026-12-08 from `362ecfb687`
(refresh5 topup6). Later commits add only notes. Files are in topup6's
worktree, `../sfd-473-r5-t6/build/<board>/bin/arducopter.apj`. The next board
build there overwrites them, so check the md5 before loading, and rebuild
from `362ecfb687` or later if it differs.

| Airframe | Board | `.apj` md5 | Flash free |
|---|---|---|---|
| SFD-O4 | SmallFastDronev1 | `4057f060` | 34,612 |
| T25, T25 RED, TD25 | MicoAir743v2 | `37faa3cd` | 228,016 |
| Throw quad | TBS_LUCID_H7 | `ea664fb6` | 34,852 |

topup6 adds #35570 alone (below), at its 12-08 head; topup5 carried an
earlier head and never flew. With `EK3_OPTIONS` bit 7 clear it flies as
topup4 did: the estimator is topup5's, whose replayed estimate was
bit-identical on every cached log.

**SFD-O4 has flown topup4 once** (log114, 2026-12-05, build `69aede65`,
which is `d3425c87` plus notes): a GPS acro without its setup below. It
flew topup6 once the same way (log115, 2026-12-08, build `f5dcbedb`), with
bit 7 clear; a Replay of it with bit 7 set is in `FLIGHT_VALIDATION.md`.
It flew topup6 again on 2026-12-11 (logs 119 and 120, build `7cf9f97f`,
the same code): two GPS Loiters with bit 7 clear, then a Loiter with bit 7
set from boot and the flow lane primary for 148 s through the IMU switch;
then log124, a low flow-lane Loiter with `EK3_RNG_USE_SPD` 4 and
`EK3_RNG_USE_HGT` 15.
Before that it flew beta3 (logs 110-113, build `b9b81e77`). The throw
quad flew topup6 once (log21, 2026-12-08): a GPS Loiter with bit 7 on and
the `RCx_OPTION` 188 switch, no throw. No other airframe has flown 4.7.3:
TD25 last flew `b81f2132`, T25 RED refresh17 topup1.

New since beta3, to every airframe:

- #35570 (topup6): `EK3_OPTIONS` bit 7 makes the attitude the vehicle flies
  on integrate the notch filtered gyro, keeping motor noise out of it. Off
  unless set (SFD-O4, below). With `LOG_REPLAY` 1 the log grows by about
  4.8 KB/s per IMU.
- #35312: the landed hold compares the range finder's reading at the sensor
  with `RNGFND1_GNDCLR`, so it now runs where the range finder sits more than
  0.1 m below the IMU. F3 and F4 apply to every airframe.
- #35471: flow aiding starts only on a usable flow sample. A flow sensor that
  reports quality 0 on the ground gives no relative position, so a position
  mode will not arm.
- #32768: re-arming after a disarm in the air keeps home, and with it the
  fence floor.
- #35366: the `RCx_OPTION` 188 switch picks the IMU of the EKF primary core
  (SFD-O4, below).
- #34456: with `EK3_SRC_OPTIONS` bit 3 a source set switch is refused rather
  than moving the lane.
- #35147: a flow loss straight after relative aiding starts in flight times
  out 5 s after the start, not later by however long a toss kept the flow
  tilted out.
- #35347, in place of #32768's and #35146's own fixes: when aiding stops on a
  set with no horizontal source, the height is reset to the baro again.
- #35472: the fast rate loop is timed by the gyro it takes samples from, which
  matters only after a lane switch between gyros of different rates.
- #35307 defers a flow recovery once per reason, #35308 averages the Z body
  rate with the flow, and #33507 and #34457 learn no AGL KF bias on the
  ground.
- 4.7: GPS PPP fix handling, serial passthrough locking, and a Lua
  divide-by-zero guard.

Also new to every airframe but SFD-O4, which flew them on beta3:

- #35105: a landed Copter counts as on the ground while armed.
- #35312: while landed and armed, the flow lane's velocity variance is held
  up, so a touchdown error cannot lock the flow out and walk the velocity
  away.
- #35077: `FLOW_ALT_MIN` replaces `FLOW_HGT_MIN` (below).
- #33484: a lockout takes its full 500 ms again after a flow dropout, tilt,
  dip or fast flow, and a reset needs a new range reading.
- #35308: flow samples are averaged between EKF updates, which matters on
  a sensor faster than 20 Hz.
- #34292 re-scoped, #32768's any-core datum reset, #34942's rest check.

## Before the first flight, every airframe

1. The GCS shows `SmallFastDrone V4.7.3-beta6 (d3425c87)`.
2. `LOG_REPLAY` 1, `LOG_DISARMED` 2, STABILIZE on a switch.
3. **`FLOW_ALT_MIN`.** It keeps the old `FLOW_HGT_MIN` value but means
   something stronger: below it the flow is **not fused at all** once the
   vehicle has moved, where the old one only floored the height. It must
   be the sensor's focus limit and well under the lowest height you fly.
   T25 RED's 0.08 is fine. Anything near hover height will cost flow aiding.
4. **`LOIT_OPTIONS`.** 4.7.3 changed the default from 1 to 0. A board that
   never set it has lost coordinated turns; set 1 to keep them.
5. **A position mode that will not arm on flow.** With the flow lane primary,
   a sensor that reports quality 0 on the ground now starts no flow aiding
   (#35471), so LOITER refuses to arm for want of a position. Check the flow
   quality on the OSD or in `OF.Qual`; over texture it should arm as before.
6. **Flow resets are silent.** `EK3_OPTIONS` 92 and 94 include bit 6, so no
   "flow vel reset" message appears. See them as a flashing flow arrow on
   the OSD and as steps in `XKF7.FVC`. Deferrals still print.
7. **`EK3_FLOW_MAX` 4.0 or less.** Many airframes carry 7.4, which lets Loiter
   fly the flow past the EKF's fixed 4.2 rad/s input limit: that raised two EKF
   failsafes on SFD-O4's log111. Its documented range stops at 4.

## Flights, every airframe

Open ground, thumb on the STABILIZE switch.

- **F1, hover check.** Take off in a mode that needs no position (STABILIZE,
  ALT_HOLD or VALT), 1-2 m, 30 s. Pass: no EKF failsafe, no internal error,
  height steady.
- **F2, position hold.** Switch to LOITER at 1.5-3 m, sticks centred 30 s,
  then a small box with a stop on each side. Pass: holds without walking
  off, and stops without rolling back.
- **F3, land and sit armed.** Land in LOITER on flat ground, throttle down,
  hands off, and let it auto-disarm (`DISARM_DELAY`, 10 s by default). Pass:
  it sits still, the OSD speed stays near zero, and no flow arrow flashes.
  In the log: `XKF1` VN/VE under 0.5 m/s while landed, `XKF5.NI` under 100.
- **F4, lift off from armed.** Land again, and before it disarms lift off in
  LOITER to about 1.5 m. Pass: goes straight up with no sideways lean. This
  is the case #35312 protects, so be ready for STABILIZE.

**Switch to STABILIZE and land** if it leans or accelerates away with the
sticks centred, the height runs, or an EKF failsafe fires that you did not
expect.

**Stop flying that airframe and keep the log** if the velocity walks away on
the ground, it does the same thing twice, or an internal error appears.

### Note the time of any of these

- "EKF3 IMUn flow recovery deferred, range stale", "restarted" or "step".
- "EKF3 IMUn vertical velocity reset at rest" or an arm refused on "EKF3[n]
  height error". After a hard landing, leave it still for 1 s before
  re-arming. SFD-O4's log119 re-armed without a reboot 26 s after a fall
  from 4.9 m and flew normally (`FLIGHT_VALIDATION.md`, 2026-12-11).
- "PreArm: Internal errors" after a take-off (#34678), especially in ACRO or
  STABILIZE.
- "ground mag anomaly, yaw re-aligned", and the height it came at. On log96
  it turned the yaw 13 deg the wrong way at 1.7-2.4 m. On SFD-O4 a stale
  `COMPASS_MOT` causes those at high current; the ones under 40 A have
  another cause (`FLIGHT_VALIDATION.md`, 2026-11-23).

## SFD-O4

Settings as flown on logs 89-90: `LOIT_DRAG_COEF` 0.3, `LOIT_OPTIONS` 1,
`EK3_OPTIONS` 94, `EK3_SRC_OPTIONS` 8, `EK3_FLOW_QMIN` 40, `ACC_ZBIAS_LEARN`
10 (log89's saved 0.025 / 0.020, no further learning). `EK3_FLOW_MAX` is
4.0 since log112: at 7.4 Loiter flew the flow past the EKF's fixed 4.2
rad/s input limit and raised two EKF failsafes on log111.

F1 to F4 and a re-arm without a reboot are flown on the flow lane (log112),
and F3 and F4 again on log120, through the IMU switch. `DISARM_DELAY` is 0,
so F3 ends with the switch, not an auto-disarm.

**Height near the ground on the flow lane.** On log120 Loiter on the flow
lane flew SFD-O4 down to 3 cm and then 19 cm in two hard low passes. Above
2 m/s (`EK3_RNG_USE_SPD`) or 0.9 m (`EK3_RNG_USE_HGT` 6 of 15 m) the flow
lane's height is the baro's, which read 1-2 m wrong there; the GPS lane
has GPS vertical velocity. In Replay `EK3_RNG_USE_SPD` 4 with
`EK3_RNG_USE_HGT` 15 sees both descents, and SFD-O4 flies them from
log124 (`FLIGHT_VALIDATION.md`, 2026-12-11). They cover a low pass up to
4 m/s and 2.25 m; they cannot cover a hard nose-down pass, where the
range finder is past its tilt limit and the baro read 1.9 m high again on
log124 (down to 0.72 m). Keep those above 2 m on the flow lane.

Next: recalibrate the compass, then set `COMPASS_MOT_X/Y/Z` to -0.69, 0.04,
0.23 (`COMPASS_MOTCT` stays 2), the values fitted from 18 flights, and
`EK3_HGT_I_GATE` back to its default of 500 from 1000 (`FLIGHT_VALIDATION.md`,
2026-11-23). Fly it on source set 1 first, with some high-current passes, and
the fit on that log should read near zero. The bench checks below are still to
do. log114 flew the GPS acro with none of this set, and its fit says the same
again: as flown the compass is about 100 mG out at 25-40 A, against 13-29 mG
with the compensation taken out (`FLIGHT_VALIDATION.md`, 2026-12-05). log115
(12-08) flew it again with none of this set: 90 mG at 25-40 A as flown,
10-19 mG without the compensation, and the flow lane's yaw walked 21 deg in
the acro for a reason not yet found (`FLIGHT_VALIDATION.md`, 2026-12-08).
Logs 119 and 120 (12-11) flew with none of it set either: as flown the
heading is 9.6 deg off at 5-10 A and 12.9 at 10-15 A, 4.9 and 5.8 without
the compensation, and each take-off's in-flight yaw alignment moved the
yaw 5-8 deg.

From beta4 (refresh3) a source set switch no longer moves the lane: with
`EK3_SRC_OPTIONS` 8 each core runs its own set, and #34456 now refuses a
selection there (the switch reports it failed). Pick the lane with #35366's
switch instead: RC7, which used to select the source set, is `RCx_OPTION`
188 since the end of log119, and log120 flew its low and middle positions
in the air. Since topup4 its positions name IMUs: low, middle and high
make primary the core on IMU0, IMU1 and IMU2. With `EK3_IMU_MASK` at its
default of 3 that is core 0, core 1, and refused, as on beta4 to topup3;
only the messages changed, to "EKF primary IMU0", "EKF primary IMU1" and
"EKF3 has no core on IMU2". In flight it needs `EK3_OPTIONS` bit 1, which
94 has.

### Bench, props off

1. #35122, the LED with a non-GPS position, shown only while the primary
   lane uses no GPS, so here only with core 1, the flow lane, primary. Pass:
   - disarmed with core 0 primary: slow blue flash before the GPS is in use,
     slow green once it is;
   - core 1 made primary with the `RCx_OPTION` 188 switch in the middle
     ("EKF primary IMU1") while disarmed, once the flow lane has relative
     aiding: green, blue, dark, repeating;
   - armed with core 1 primary: solid green. Solid blue means the position
     was not seen.
2. #32401, a pending arm on the switch. Flip the arm switch while a pre-arm
   check still fails, such as before the EKF or GPS is ready. Pass:
   - the failure message and a beep come once every 3 s, and the pre-arm
     failure prints once;
   - "Arm pending: EKF bootstrap reset" appears only if the failing check
     is the AHRS one;
   - it arms by itself once the checks pass.

   Repeat, and disarm from the GCS while the arm is pending. Pass: it does
   not arm by itself afterwards. Keep the props off for this one.
3. #31274, motor test each motor in turn at 5-10 % for 3 s. Pass: no "Motor
   Test: motor N errors" for a motor that did not spin, and ESC.Err at or
   below 1 on the motor under test.
4. #34630, the OSD flow quality floor, disarmed. `EK3_FLOW_QMIN` 60, then
   cover the flow sensor. Pass: the lane strength reads below 50 and
   flashes. Restore `EK3_FLOW_QMIN` 40. Since #35307 the floor also shows
   with `EK3_OPTIONS` bit 3 clear, so the old 86 check no longer applies.
5. #35366, the switch disarmed. Pass: low, middle and high print "EKF
   primary IMU0", "EKF primary IMU1" and "EKF3 has no core on IMU2"; the
   primary core (`XKF4.PI` in the log) follows the first two and stays
   where it was on the third. End with the switch where you mean to take
   off.

### Flight, #35570

**F5, notch filtered attitude.** The throw quad flew bit 7 for a whole
Loiter with lane switches (log21, `FLIGHT_VALIDATION.md` 2026-12-08); this
is SFD-O4's turn, switching it on in the air. SFD-O4 has carried 222
since the end of log119 and flew log120 with it from boot, so set 94
before take-off. No logging change is needed:
with `LOG_REPLAY` 1 every log carries the raw and notched delta angles
(`RISI`), whose integrals give the attitude noise above 30 Hz with and
without the option, and on log21 `ANG` above 30 Hz was not set by that
noise. If `ANG` at the loop rate is wanted anyway, use `LOG_BITMASK`
438271 (bit 0 on, bit 12 PID off): with `FSTRATE_ENABLE` 2, bit 0 with PID
also logs RATE and four to six PID messages at 1 kHz, about 300 KB/s
against log115's 95 KB/s, which cost another quad 13-14 % of its Replay
frames on 11-25. Only the primary IMU is notched, so bit 7 changes core 0
alone. Hover in ALT_HOLD at 2-3 m for 30 s with `EK3_OPTIONS` 94. Then set
it to 222 (94 + 128) from the GCS, still hovering, and hover another 30 s.
Note both times. Pass: no attitude step or EKF message at the change, and
it flies no worse. Expect only a small change in the noise: logs 115 and
21 integrate to 0.004-0.008 deg rms above 30 Hz raw and 10-20 % less
notched, not SITL's 0.04 to 0.001 deg. If it wobbles or handles worse, set
94 and land.

## T25 and T25 RED

T25, flow only, no compass, second MicoAir743v2 (board `00360049`):

- `EK3_RNG_USE_HGT` 6, so the range finder gives the height below about
  0.48 m (`RNGFND1_MAX` 8).
- Calibrate `BARO1_THST_SCALE` for this board: clamp the quad or hold it
  nose-down and ramp the throttle in ACRO. Until then use -205.
- Keep `ACC_ZBIAS_LEARN` 10; flight 05's saved 0.023 is this board's.
- #35122, props off: slow blue flash until the flow lane has relative
  aiding, then green, blue, dark, repeating while disarmed, and solid green
  once armed.

T25 RED (`0021001F`), flow only, one lane, VALT, `EK3_FLOW_QMIN` 60,
`FLOW_ALT_MIN` 0.08, `EK3_RNG_USE_HGT` -1. Its last flight skimmed the floor
twice at 0.02-0.07 m, and under 0.10 m the flow measured nothing, so keep it
above 0.3 m. Note what surface it takes off from: that log fits a take-off
from 0.3-0.6 m above the floor flown over, still to confirm.

## TBS_LUCID_H7 throw quad

Settings as logs 15-16: log13's with `EK3_SRC3_YAW` 1, `EK3_RNG_USE_HGT` 24
and `EK3_RNG_USE_SPD` 4. log21 (12-08, a GPS Loiter with the `RCx_OPTION`
188 switch and bit 7, no throw) flew with `EK3_HGT_I_GATE` 1000,
`FS_DR_ENABLE` 2, `EK3_FLOW_MAX` 7.4 and `LOIT_OPTIONS` 0; set the card's
values before the throws. Also:

- `ARMING_SKIPCHK` 780, so it arms held nose-down or sideways.
- `ARMING_OPTIONS` 8, so a failing pre-arm prints its reason every 30 s.
- `EK3_HGT_I_GATE` 500, from 1000. Replay of its 12 logs and 26 throws at
  gates from 300 to 1200 shows almost no difference (`FLIGHT_VALIDATION.md`,
  2026-11-23). Replay cannot show how it would have flown, so watch the first
  throws.
- `FS_DR_ENABLE` 0, so a flow dropout gets the EKF failsafe's VALT
  (`FS_EKF_ACTION` 4) rather than an RTL. On log19 the default gave a 20 m
  RTL above the range finder after 0.33 s without flow.
- Height is the larger risk: 3-6 m off GPS around the throws on the baro.
  `EK3_SRC2_POSZ` 2 followed the range finder in Replay of logs 13 and 15
  and is worth trying next. A step in the ground then becomes a step in
  height, and above 15 m it falls back to the baro.

Before arming:

- With the mode switch on LOITER, arming waits about 32 s after boot for a
  GPS position. THROW does not need one.
- The ARK range finder can stick at No Data on the ground. Lift or tilt the
  quad and try again.

First throw into VALT, high and over grass: switch to THROW straight from a
GPS flight, arm, and throw within about 10 s. Pass: "EKF3 IMU0 stopped
aiding" at the switch; "Throw height achieved" or "lost position", never
"good position", before "EKF3 IMU0 fusing optical flow"; and an `XKF7.FVC`
step on the flow lane once the flow starts. New since its last flight: when
aiding stops at the switch the height is reset to the baro again (#35347),
so note any height step there.

Then into Loiter (`THROW_NEXTMODE` 5). Pass:

- "Throw height achieved, flow settling" or "lost position", then "position
  regained" or "Throw: LOITER waiting for position", and the hand-over
  within about 2.5 s of detection (log16: 1.63-2.39 s);
- `XKF7.FVC` steps by one on the flow lane at the switch;
- Loiter stops within about 3.5 m by GPS and holds within about 0.7 m with
  the sticks centred (log16).

Known, not changed: the height target was 0.65-1.0 m above the vehicle at
each Loiter hand-over, and Loiter then climbed 1.3-2.1 m. The range finder
switched to its long-range mode about 0.7 s before every throw and read No
Data for up to 1.5 s, so check the ARK Flow MR's range mode settings.

## Not exercised by this card

- #31005, a fence floor breach at zero throttle flying the RTL. Do not
  provoke it.
- #35039, a take-off from inverted. Do not provoke it.
- #32768's home kept over a re-arm in the air: it needs a disarm in flight.
  Do not provoke it.
- #33585's terrain-database anchor: SFD-O4's `EK3_OPTIONS` 94 has bit 2,
  which bypasses it.
- #35307's recovery without the AGL KF: it does not run with `EK3_OPTIONS`
  bit 3 set, as the SFD default of 92 and SFD-O4's 94 have it.
- #32471's refusal of a first flight after bit 2 held the bias: it needs
  `ACC_ZBIAS_LEARN` bit 0, which the SFD default of 8 and the 10 on SFD-O4
  and T25 leave clear.
- A restart after more than 5 s without a range reading ("range restarted")
  needs a range finder that drops out in flight.
