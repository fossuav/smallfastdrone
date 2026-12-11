# SFD flight validation record

What each flight showed for the PRs in the build, newest first. The flights
still to fly are in `FIELD_PLAN.md`; this file is the history behind them.
Per-PR detail lives in `../ardupilot-pr-analysis/<PR>/README.md`. Read
`ANALYSIS_REPOS.md` before analysing a flight: what to check first, and
what may and may not be written here about the private flight record.

Every log is flown with `LOG_REPLAY 1` and `LOG_DISARMED 2` and replayed;
the A/B baselines are Replays of the same log with the PR's change removed.


## 2026-12-11: squash audit of SFD-O4 logs 119, 120 and 124

Which commits on top of Andy's PRs these three topup6 flights ran, and so
may fold into the commit they fix (rule as on 11-13, 12-05 and 12-08).
They flew the code log115 and log21 flew, so the candidates are the 12-08
audit's unflown commits, and #32768's commits on top, as log119 is the
first flight to disarm in the air. Evidence is Replay of the as-flown
build (`7cf9f97f`), which reproduces the flown cores to 3e-8 m/s, with
one commit reverted at the tip, or by hand where the revert conflicts;
"acted" means a re-run core's XKF1, XKF2, XKF3, XKF4, XKF5 or XKFA, or an
EKF3 message, differs. #35621's Replay on the same logs moves the yaw up
to 11 deg, so the comparison sees a change. Vehicle code is judged from
the logs' `RFRN` and `EV`. Hashes are the flown beta's, the PR branches'
where they differ in brackets, as the PRs were rebased on 12-10.

| PR | Acted on these logs | Fold |
|---|---|---|
| #32768 | reporting landed only once a mid-air disarm is over (`8dc30d2125`, PR `a385b18c05`): after log119's disarm at 4.9 m (187.0 s) `LAND_COMPLETE` is logged at once, but `RFRN`'s landed flag stays clear until the latch clears at rest at 197.35 s, and again for 1 s after the final switch disarm at 257.1 s, which came before the land detector's complete. Its other half, ending the latch when a vehicle re-armed in the air lifts off, did not run: the re-arm came on the ground after the latch had cleared | none: half flown, so it stays on top as `fffcc4ed7e` did on 11-13; folding it into `761df9cabd` with its test into `945921b56b` is Andy's call, and #32768 is under maintainer review |
| #35312 | the landed hold (`fef7593d00`, PR `5de4575f24`), the PR's own change, by hand (`false` in its condition), at each arming: core 1 only, up to 0.29 m/s, 1.6 m, 1.6 deg and 0.30 m of AGL KF height. Against GPS, log120's first 5 s after arming p95 0.22 m/s with it against 0.33, log124's 15-40 s 0.1 m/s worse, log119 within 0.02. None of the three lift-offs was the case it protects | none: already flown (beta3), and its fix on top (`c96faac392`, PR `8f525db2ab`, the range at the sensor) made no difference |

Ran with no difference, so not flown by these flights: #33585's range
finder height holds (`8eabbdac5e`, `29e46da802`); #34380's flat ground as
range finder height ends (`34c611edf3`); #34292's airborne range hold
(`a8bfc00086`); #34942's rest re-check (`7104ca7673`), 2 m clip
(`2f1c3f6e07`), static yaw commits (`279654e292`, `bb48056255`), Z gyro
bias across the EKF's own reset (`121f02ca9b`) and armed height check
(`644ad9388d`), though log119's fall raised "vertical velocity reset at
rest"; #35312's range at the sensor (`c96faac392`); #32768's datum reset
reported by any core (`7081aa2643`); #35471 (`24e9c78bf4`); #35147's
tilt-withheld time (`c55516064a`); #33484's steady range copy
(`491b31c119`) and, by hand, its new range reading (`fe9edfec10`), though
log120 deferred a recovery on a range step; #35307's deferral reasons,
height switch deferral and range height restart (`246fdf19cf`,
`4b70ef4e80`, `9a428f6ade`).

Not run: #33585's flat ground under range finder height (`893f15a029`;
`EK3_SRCn_POSZ` is 1 on all three); #35307's recovery without the AGL KF
(`566e3c358c`, `1b98925695`; `EK3_OPTIONS` bit 3 set); #35147's set waits
(`604f20787b`, `9afb410a8b`; the set starts only when relative aiding
starts off the ground, and it started at boot and once after log119's
fall, disarmed); #32768's end of the latch after a re-arm, home kept over
a re-arm and datum reset refused while moving vertically (`10de363b85`,
`fb8ed22eca`, `85e08ca972`; no re-arm in the air) and its watchdog boot
(`9e3f05cf0f`). #34380's flow height limit under range finder height
(`01f20e73d1`) leaves the Replay binary unchanged, and #34380 no longer
carries it since the 12-10 rework removed the limit.

Nothing folds from these flights. What would move the rest: a re-arm in
the air (#32768), relative aiding started in the air (#35147), and a
lockout reset carried out rather than deferred (#33484, #35307).


## 2026-12-11: SFD-O4 log124, low flow-lane Loiter with `EK3_RNG_USE_SPD` 4 and `EK3_RNG_USE_HGT` 15

Build `7cf9f97f`, boot 782, `EK3_OPTIONS` 222, RC7 on 188, and the range
finder height settings log120's Replay pointed to: `EK3_RNG_USE_SPD` 4
(also the AGL KF velD limit, `EK3_AGL_VD_SPD` -1) and `EK3_RNG_USE_HGT`
15, 2.25 m of the 15 m range. One LOITER flight: armed at 88.6 s, off at
93.6 s, landed at 158.5 s and disarmed by switch at 159.0 s. Range finder
median 1.55 m (0.65-4.16 m on the flow lane), up to 6.7 m/s. The file is
exactly 16 MiB but runs 7 s past the disarm. Replays exactly through
topup6's Replay. No internal error, no failsafe, no clip, VibeZ p95 4.0
on both IMUs, ESC.Err at most 0.08 %, current at most 21.0 A, CPU load at
most 38 %, no log drops. A radio failsafe at 26.1 s, disarmed.

- RC7 middle at 101.1 s made the flow lane primary ("EKF primary IMU1",
  `XKF4.PI` 1, "rate set to 2020Hz"), and it flew the rest of the flight:
  57 s, the landing included. No yaw step at the switch. No drop of its
  position bits this time and no `XKF7.FVC` step. Its velocity against
  GPS, the EKF 0.1 s earlier: median 0.28 m/s, p95 1.73 (the GPS lane
  0.19 and 1.66). Loiter's position error median 0.20 m, p95 0.58. Landed
  at most 0.04 m/s before the disarm.
- The closest to the ground: at 133.1-135.5 s, 38-44 deg of roll and
  28-41 deg of pitch at 4.0-4.6 m/s, the baro rose 1.9 m (0.80 to 2.71)
  with GPS altitude level, core 1's height rose 0.38 m against a held
  target, and Loiter descended until the range finder read 0.72 m
  (tilt-corrected) at 136.1 s, when the throttle climbed it away. Above 4
  m/s and at about 50 deg of tilt neither range height nor the AGL KF can
  act.
- Replay with the old settings (`EK3_RNG_USE_SPD` 2, `EK3_RNG_USE_HGT` 6)
  on the same path, how much of each range finder descent of 0.25 m or
  more in 3 s core 1 misses: 97.7-100.7 s, 0.1-3.5 m/s, 0.26 m as flown
  against 0.62; 132.4-135.4 s, 4.2-4.4 m/s and 51 deg, 0.94 against 0.73;
  the other five within 0.2 m of each other. Core 1's VD against GPS rms
  0.176 against 0.178 m/s. The cost: 3 height steps on core 1 (at most
  0.35 m) and 4 on core 0 (at most 0.49 m) as range height switches in
  and out, at 107.3-138.7 s, against none with the old settings; Loiter's
  target follows a reset. The in-flight yaw alignment moves with the
  height the 1.5 m climb is measured on: core 1's at 111.2 s against
  110.3 s, core 0's at 140.0 s against 110.3 s, and the yaws agree within
  1.4 deg after each.
- #35570, on from boot: Replay with `EK3_OPTIONS` 94 moves the primary
  core alone, rms up to 0.10 deg, max 0.79 deg, velocity at most 0.012
  m/s, the EKF3 messages the same.
- Compass setup still not done. Core 0's in-flight yaw alignment at 140.0
  s moved it +10.8 deg.
- Not exercised: a re-arm, a throw. Squash audit: the 2026-12-11 entry
  above; nothing folds.


## 2026-12-11: SFD-O4 log120, Loiter on the flow lane through the IMU switch, bit 7 from boot

Build `7cf9f97f` (topup6's code, `362ecfb6`, plus notes), the first SFD-O4
flight with RC7 on `RCx_OPTION` 188 and `EK3_OPTIONS` 222, both set at the
end of log119. Armed in LOITER at 150.6 s and flown in LOITER throughout:
off at 153.4 s, landed 317.9-321.1 s, a touch at 345.6 s, landed at 364.2
s and disarmed by switch at 372.8 s. CTUN altitude median 4.9 m, range
finder median 6.1 m and at most 14.0, up to 9.9 m/s. Replays exactly
through topup6's Replay. No internal error, no failsafe, no clip, VibeZ
p95 5.1 and 5.2, ESC.Err at most 0.24 %, current at most 19.9 A, CPU load
at most 39 %, no log drops.

- #35366 in flight: RC7 middle at 176.7 s printed "EKF primary IMU1" and
  moved `XKF4.PI` to 1; low at 324.8 s, 3.7 s after a lift-off, moved it
  back. The switch to the flow lane stepped the flown yaw by 5.9 deg and
  the position by 3.5 m, and the yaw target and Loiter's position target
  moved with them: the yaw rate stayed within 2.2 deg/s and GPS moved 0.48
  m in the next 8 s.
- #35472: "rate set to 2019Hz" at the switch to IMU1, "1974Hz" back.
- The flow lane flew the vehicle for 148 s, 141 s of it in the air. Its
  velocity against GPS, the EKF taken 0.1 s earlier: median 0.39 m/s, p95
  1.69; the GPS lane's over the same time 0.22 and 1.50. Its yaw sat
  0.9-6.3 deg below the GPS lane's, median 3.1; there was no acro, and
  log115's walk to 21 deg did not recur. No `XKF7.FVC` step. Loiter's one
  hold of 4 s or more with the sticks centred (177.3-184.9 s) wandered
  0.30 m at most by GPS, 0.07 m/s; the GPS lane's holds on logs 119 and
  120 wandered 0.12-0.34 m.
- F3 and F4 on the flow lane: landed 3.2 s with core 1 primary, at most
  0.11 m/s on core 1 and 0.08 on core 0, `XKF5.NI` at most 26, 0.10 m of
  drift; the lift-off went straight up, under 0.45 m/s by GPS and within
  2.4 deg of level to 1 m. The last landing, on the GPS lane, sat 8.7 s at
  most 0.10 m/s, `NI` 9. `DISARM_DELAY` is 0 on SFD-O4, so neither ended in
  an auto-disarm.
- Two low passes on the flow lane took the vehicle to the ground. At
  297.4-299.5 s, rolling about 20 deg at 2.5 m/s at 0.8 m with the throttle
  at mid, core 1 left range finder height as its speed passed
  `EK3_RNG_USE_SPD` 2 m/s (a -0.56 m reset, which Loiter's target took) and
  was then on the baro alone. The baro rose 1.2 m while the vehicle
  descended 0.7 m, by the range finder and GPS altitude both (flat ground);
  core 1's height rose 0.03 m and Loiter held it, until the range finder
  read 0.03 m, out of range low, at 299.4 s. No clip; the throttle climbed
  it away. At 305.6-308.4 s, up to 40 deg of roll and 56 deg of pitch at
  3.5-4 m/s and 1.4-1.9 m, core 1 was on the baro throughout, above the
  0.9 m band, and missed 0.67 m of a 0.89 m descent; the range finder
  reached 0.19 m before the throttle came up. The GPS lane, with GPS
  vertical velocity, missed 0.24 and 0.29 m. In each pass flow was
  withheld about 1 s (over `EK3_FLOW_MAX` then under `FLOW_ALT_MIN`; tilt
  past 45 deg) and core 1 dropped its relative position bits for 0.1-0.2 s
  (299.5, 307.3 s). "EKF3 IMU1 flow recovery deferred, range step" at 309.0
  s and the terrain offset resets at 308.2 and 312.3 s are core 1's height
  error seen against the range, not steps in the ground.
- How much of each descent core 1 misses in Replay (first pass from 297.5
  s, after the reset, to the lowest range; second 306.8-308.4 s):

  | Replay | First (range -0.72 m) | Second (range -0.89 m) |
  |---|---|---|
  | as flown | 0.75 m | 0.67 m |
  | `EK3_HGT_I_GATE` 500 | the same; the gate never bound | the same |
  | `EK3_ALT_M_NSE` 2 | 0.45 m | 0.82 m |
  | `EK3_RNG_USE_SPD` 4 (6 the same) | 0.04 m | 0.74 m |
  | range height alone at 4 m/s (`EK3_AGL_VD_SPD` 2) | 0.05 m | 0.77 m |
  | AGL KF velD alone at 4 m/s (`EK3_AGL_VD_SPD` 4) | 0.24 m | 0.63 m |
  | `EK3_RNG_USE_SPD` 4, `EK3_RNG_USE_HGT` 15 (2.25 m) | 0.06 m | 0.15 m |

  With `EK3_OPTIONS` bit 4 and `EK3_AGL_VD_SPD` -1, `EK3_RNG_USE_SPD` sets
  both the range height speed limit and the AGL KF velD one. The pair 4
  and 15 changes nothing else measured: core 1's VD against GPS over
  log120 rms 0.259 against 0.261 m/s, log119 0.118 against 0.123, log115's
  acro 0.623 against 0.621, height steps no more frequent. Replay gives
  the estimate on the path flown; with it the vehicle would have flown
  another. What it costs is not in these logs: below 2.25 m and up to 4
  m/s a step in the ground becomes a step in height, and on a slope the
  AGL KF's terrain-relative velD is off by speed times slope.
  `SURFTRAK_MODE` is 0 on SFD-O4.
- #35570, on from boot: Replay with `EK3_OPTIONS` 94 moves only the primary
  core, core 1 while it flew (rms 0.10, 0.09 and 0.03 deg roll, pitch and
  yaw, max 1.26 deg, velocity at most 0.019 m/s) and core 0 otherwise (rms
  up to 0.10 deg, max 0.88), as on log21 and log115. No EKF message
  differs. F5's switch in the air was not flown.
- The compass setup is still not done (`COMPASS_MOT` -2.90, -1.37, 2.07,
  `EK3_HGT_I_GATE` 1000). Against core 0 under 30 deg of tilt the
  tilt-compensated heading reads median +9.6 deg at 5-10 A and +12.9 at
  10-15 A as flown, +4.9 and +5.8 without the compensation. Each
  take-off's in-flight yaw alignment (`EK3_MAG_CAL` 7) moved yaw 4.6-7.9
  deg net of rotation where the vehicle was not turning; at 337.7 s core 0
  moved +7.1 deg with the compass +11.3 deg off as flown, +4.6 without the
  compensation.
- Card settings in place: `FLOW_ALT_MIN` 0.15 (`RNGFND1_GNDCLR` 0),
  `EK3_FLOW_MAX` 4.0, `LOIT_OPTIONS` 1.
- Not exercised: a re-arm in the air (#32768), a throw. Squash audit of
  logs 119 and 120: the 2026-12-11 entry above; nothing folds.


## 2026-12-11: SFD-O4 log119, a disarm at 4.9 m and a re-arm without a reboot

Build `7cf9f97f`, `EK3_OPTIONS` 94 and RC7 still `RCx_OPTION` 90 (set to
188 and 222 after these flights, at 351.8 and 367.0 s). Two flights, core
0 (GPS) primary throughout. Replays exactly through topup6's Replay. A
radio failsafe at 17.0 s, disarmed on the bench, cleared at 22.0 s.

- First flight: armed in STABILIZE at 121.8 s, e-stop on and off at
  123.8-124.5 s, off at 125.7 s, LOITER from 132.4 s at up to 5.2 m and
  4.1 m/s. At 187.0 s, 0.8 s after RC7 moved, the RC10 arm switch
  (`RCx_OPTION` 154) disarmed it in a steady hover at 4.9 m. It fell and
  hit at about 188.1 s (clip counters 0 to 112 and 116), and the e-stop
  came at 188.3 s. Until then no internal error, no failsafe, no clip,
  VibeZ p95 3.7 and 3.9, ESC.Err at most 0.8 %, current at most 16.8 A,
  CPU load at most 39 %.
- After it: "EKF3 IMU1 vertical velocity reset at rest" once at 189.8 s
  (#34942), and core 1 restarted relative aiding at 193.6 s, disarmed.
- #32768's latch (`disarmed_in_air`, beta `5b26b02b56`): set by the disarm
  in the air, cleared by the land detector at rest at 197.35 s (`LDET`
  accel stationary and descent rate low for its full count), 10.3 s after
  the disarm; until 196.3 s the accel filter read moving. The re-arm then
  took the ground path: `EKF_ALT_RESET`, and home to the re-arm point, 22
  m from the first take-off.
- The re-arm after a hard landing without a reboot that the card owed:
  armed at 214.2 s, 26 s after the impact, with no refusal, and flew 38 s
  of LOITER at 0.8-1.5 m on the range finder, the GPS lane against GPS at
  median 0.13 m/s. Landed and disarmed by switch at 257.1 s.
- Loiter holds with the sticks centred wandered 0.12-0.34 m by GPS. Core 1
  against core 0: median 0.11 m/s, yaw within 6.4 deg.
- The in-flight yaw alignment at 151.5 s moved core 0 +8.0 deg, with the
  compass +9.4 deg off as flown and +4.2 without the compensation.
- #35570 by Replay with `EK3_OPTIONS` 222: core 0 alone moves, rms 0.05
  deg, max 0.45, velocity at most 0.008 m/s.
- Not exercised: #32768's re-arm in the air, as it was re-armed on the
  ground after the latch cleared.


## 2026-12-08: squash audit of SFD-O4 log115 and the throw quad's log21

Which commits on top of Andy's PRs these two topup6 flights ran, and so
may fold into the commit they fix (rule as on 11-13 and 12-05).
Candidates: the beta's EKF commits authored since 11-13, the window of
log114's audit, and #34942's later commits, since log115's crash came to
rest after a clipped impact, its own case. Evidence is Replay of the
as-flown build (`02e1234be4`, the code of `362ecfb687`) with the one
commit reverted at the tip; the base reproduces both flights to float
rounding, and "acted" means a re-run core or an EKF3 message differs.
Each revert reported below as replaying with no difference builds a
Replay binary that differs from the base's, so it was tested.
Vehicle code is judged from the logs' messages. Hashes are the PR
branches', beta hashes in brackets.

| PR | Acted on these logs | Fold |
|---|---|---|
| #33507 | the on-ground bias gate (`2b3d2c0145`, beta `7f5b248989`): on log21, after the disarm with the range finder reading again, the AGL KF height moves 0.12 m and 0.09 m/s without it, the main height 1 mm | `2b3d2c0145` into the bias estimate `38df56c770`, tests `79e11816d0` and `b32ef70b3c` into `221ccecf23`; it moves back past four build option commits; nothing is stacked on #33507 |
| #33585 | the arming warning under an 11 m range finder (`018681381c`, beta `ade89bd648`): without it both logs warn "rangefinder max 15m, flow above may drift" 5 s into boot; with it the check at arming stays quiet at 15 m. The warning at arming never went out | `018681381c` into `309bda65b2`, which added the warning, test `63f42ce809` into `569b9487e6`; a message only. Moves #34380, which carries #33585 |
| #32553 | dropping the terrain offset reopen message (`987982e519`, beta `51400ebde3`): without it both logs print "terrain offset reopened after takeoff" for each core at take-off | `987982e519` into `a773bfa93f`, test `f74c0e33d6` into `a3ec1e8016`; a message only |

Flown for the first time, nothing to fold: #35366 (three code commits and
a test, the PR's whole rework) and #35472 with #34642, on log21's eight
lane switches (entry below). Both PRs already hold their fixes in their
commits; the beta's copies from topups 3 and 4 go at the next refresh.
#35472's PID notch refresh (`29ebec007c` on the beta) runs every second,
but no refresh that landed on a switch shows.

Ran with no difference, so not flown by these flights: #33585's range
finder height hold and `EK3_RNG_USE_HGT` hold (`4971a50829`,
`f30e5ba492`), though log21 switched range finder height in twice;
#34380's flat ground as range finder height ends (`e112f31ab8`); #34292's
airborne range hold (`d553bea4b5`); #34942's rest re-check
(`641c394960`), 2 m clip (`3b18c31536`), static yaw commits
(`94c61b4ee7`, `f0e13ec46c`) and Z gyro bias across the EKF's own reset
(`a670655d44`), through log115's crash; #35312's range at the sensor
(`609d42682f`); #32768's datum reset on any core (`a34447d14a`); #35471
(`ecae1cc785`), the flow usable each time aiding started; #35147's
tilt-withheld time (`615fed08c3`); #33484's steady range copy
(`00b9da7fd4`); #35307's deferrals and range restart (`dcd527d0d8`,
`67a26a3c75`, `8104662ba4`).

Not run: #33585's flat ground under range finder height (`0f3232f01e`;
needs `EK3_SRCn_POSZ` 2, and both fly 1); #34380's flow height limit
under range finder height (`21da65de1d`; no flow lane flew the vehicle,
and Replay cannot see it: its revert leaves the Replay binary unchanged);
#35312's landed hold (`3d05b4207a`; no flow fused while landed and
armed); #35147's set waits (`e4c5d60325`, `2ab827615d`; aiding started
only on the ground); #33484's new range reading (`967338cec2`; no lockout
reset); #35307's recovery (`24000bc23a`, `18f2e3a0df`; `EK3_OPTIONS` bit
3 set on both); #34942's armed height check (`1090e8f050`; a pre-arm
check, nothing refused); #32768's in-air re-arm; any throw, VALT or
pending arm.

Found on these flights: #34942's reset at rest (`74d959814d`, the PR's
own case) fired twice on log115, at 260.6 and 264.6 s, once the crash's
impact (clip counters 0 to 226 and 234) had come to rest. The beta's
local adaptations to #33507's AGL KF hold (`03e8a388d4` and its
neighbours) change both logs from 5 s when reverted, as code the rest
sits on would; they are no PR's.


## 2026-12-08: the TBS_LUCID_H7 throw quad, log21, Loiter with lane switches and #35570 on

Build `f5dcbedb` (topup6), boot 109, the throw quad's first flight since
refresh16 topup1 (logs 17-19). No throw: 253 s of Loiter on GPS (source
set 1 on both cores, `EK3_SRC_OPTIONS` 0) at a median 3.9 m and at most
10.9 m, up to 10.6 m/s, landed at 366.6 s and disarmed 10.8 s later.
`EK3_OPTIONS` 222, so #35570 ran the whole flight, and `LOG_BITMASK`
436223 logs fast attitude without PID. Replays to float rounding through
topup6's Replay (3e-6 deg, 5e-7 m/s). No internal error, no failsafe, no
clip, VibeZ p95 19.6 and 18.5, ESC.Err at most 0.4 %, current at most 15
A, CPU load at most 53 %, and no log drops with fast attitude on
(`DSF.Dp` 0, 75 % of the buffer free at worst). The scheduler logged 1-10
loops per 10 s over the 5 ms budget (6.2-6.8 ms) between 190 and 240 s
and once at 310 s.

- #35366, the IMU switch on RC7 (`RCx_OPTION` 188): two selections
  disarmed and six in flight. Every low and middle position printed "EKF
  primary IMU0" or "IMU1" and moved `XKF4.PI` 0.2 s after the stick, and
  both highs printed "EKF3 has no core on IMU2" and left the lane where it
  was. With `EK3_OPTIONS` bit 1 nothing else moved it.
- Each switch stepped the flown attitude by the two cores' difference, up
  to 1.7 deg of pitch and 1.2 deg of yaw. Rate errors in the 0.5 s after
  stayed within those of flight without a switch (4-19 deg/s against a
  p95 of 13-24), and Loiter's position error never grew after one. The
  cores were 0.01-0.15 m/s and 0.01-0.09 m apart at the switches; over the
  flight median 0.04 m/s, p95 0.15.
- #35472: the rate loop retimed at each switch, 495.5 us on IMU0 and
  499.6 us on IMU1 ("rate set to 2018Hz" and "2001Hz"), so the two gyros
  here do run at different rates.
- #35570 in flight: no attitude step and no EKF message the option could
  explain. Replay with bit 7 off (`EK3_OPTIONS` 94) moves each core only
  while it is primary, as the notches run on the primary IMU alone: rms
  0.07-0.12 deg, p95 up to 0.31, max 0.65, velocity at most 0.014 m/s,
  the EKF3 messages the same. Within 1 s of each lane switch, as the
  notches start on the new primary's gyro, the two differ by at most
  0.07 deg.
- What bit 7 removes is small here. Integrating the primary IMU's logged
  delta angles (`RISI`), the attitude above 30 Hz carries 0.005-0.006 deg
  rms raw and 0.004-0.005 deg notched, about 20 % less; SFD-O4's log115
  reads the same (below). SITL's 0.04 to 0.001 deg does not carry over.
  `ANG` at 200 Hz reads 0.003-0.006 deg above 30 Hz with IMU0 primary and
  0.009-0.016 deg with IMU1, more than the integrated gyro carries, so
  with IMU1 primary most of `ANG`'s high band is not gyro noise through
  the output predictor. Not looked into.
- The IMU that is not primary carries 2-3 times the primary's raw delta
  angle noise above 30 Hz (0.009-0.020 deg against 0.005-0.006), and the
  difference moves with the switch from one IMU to the other; SFD-O4's
  log115 shows the same with no switch. It is in the raw delta angles, so
  it is not #35570's. Not looked into.
- Loiter with the sticks centred (half the flight): position error median
  0.15 m, p95 1.07, max 1.78. Both cores against GPS: median 0.2 m/s, p95
  1.0.
- Landed and armed for 10.8 s: at most 0.08 m/s on either core and 0.28 m
  of drift (F3's limit is 0.5 m/s). The range finder read No Data all that
  time and gave "PreArm: Rangefinder 1: No Data" after the disarm, the
  ARK's known stick on the ground.
- "EKF3 IMUn terrain offset reset from range" on both cores at 308.1 and
  358.1 s, each as the quad descended through about 2.8 m with the range
  finder good (#34380's switch-in, `144eb27ae9`). The height above ground
  moved about 0.4 m onto the range; the EKF height and `CTUN.Alt` ran
  through with no step.
- The origin took the GPS altitude at 17.4 s, 2.81 m above the GPS at
  arming, so the arm reset started the flight at -2.80 m (SFD-O4: -0.68
  and -1.11 m).
- Card settings not applied here: `LOIT_OPTIONS` 0 (1 keeps coordinated
  turns), `EK3_FLOW_MAX` 7.4 (4.0 or less), `EK3_HGT_I_GATE` 1000 (500)
  and `FS_DR_ENABLE` 2 (0). Only the first acts on a GPS Loiter.
- Not exercised: a throw, flow (set 1 is GPS on both cores), #35312's
  landed hold (no flow lane, no range on the ground), and #32768's re-arm
  in the air. #35366 and #35472 ran here for the first time; the squash
  audit above found nothing on top of either to fold.


## 2026-12-08: SFD-O4 log115, GPS acro on topup6, and a Replay of #35570

Build `f5dcbedb` (topup6's code, `362ecfb6`, plus notes), boot 768, the
first flight of topup6. Core 0 (GPS) primary throughout. ACRO take-off at
116.2 s, 93 s of acro to 29.4 m above take-off and 23.7 m/s (median 13.6),
41 % of it past 45 deg of tilt, then 19 s of Loiter on GPS at 16-19 m.
Back to ACRO at 228.4 s, a flip, then a spin that held one gyro axis at its
2000 deg/s limit from 229.4 s, and the pilot's e-stop at 230.2 s: pilot
error, not analysed. Replays to float rounding through topup6's Replay
(1.5e-5 m/s, 0.12 mm). Up to the crash: no internal error, no failsafe, no
clip, VibeZ p95 10.4 and 10.5, ESC.Err at most 0.06 %, current p95 24 A
and peak 59 A, CPU load at most 37 %, no log drops.

The card's SFD-O4 setup was again not done: the compass calibration and
`COMPASS_MOT` (-2.90, -1.37, 2.07) are log114's, `EK3_HGT_I_GATE` is 1000,
RC7 is `RCx_OPTION` 90, and `EK3_OPTIONS` 94, so #35570 did not run in
flight.

- Flow lane against the GPS lane in acro: median 2.91 m/s, p95 6.72, max
  8.03; yaw median 4.5 deg, p95 18.5, max 21.5. The same measurement on
  log114 reads 1.17, 4.30 and 7.11 m/s and a yaw p95 of 6.8 deg; log113 was
  worse than both. The yaw walked from 0 to -21 deg between 120 and 135 s,
  at 7-23 m and 10-18 m/s, and was back within 2 deg by 190 s. In the Loiter
  at most 4.1 m/s; 10.7 m apart at its end. Through the walk the flow
  lane's compass test ratio stayed under 0.3 and its flow innovations ran
  100-250 mrad/s. Not explained: the height, speed and range finder profile
  match log114 (75 % of the acro above 15 m, the range finder good 52 %),
  the compass error as flown is the same size (below), and on log114 the
  flow lane's yaw held within about 1 deg of the GPS lane in every current
  band. Core 1 stayed in relative aiding with no `XKF7.FVC` step, lockout
  or aiding stop.
- GPS lane against GPS in acro: median 0.40 m/s, p95 1.19, max 2.59; 0.24,
  0.64 and 1.49 with the EKF taken 0.1 s earlier.
- The compass repeats log114. Against core 0's earth field and attitude,
  its error as flown is a median 21, 48 and 90 mG at 0-10, 10-25 and 25-40
  A; without the compensation 10-14 mG. Below 60 deg of tilt the heading
  without compensation stays within 3 deg of core 0 in every 5 s bin; as
  flown it is 5 deg out at 10-25 A and 24 deg at 25-40 A. The uncompensated
  field's slope with current at body rates under 15-60 deg/s is X +0.26 to
  +0.55, Y -0.18 to -0.37, Z +0.34 to +0.06 mG/A. This fit reads log114 at
  X +0.24 to +0.44, Y +0.03 to -0.13, Z +0.14 to -0.06, smaller on X and Z
  than the 12-05 fit of the same log, so the per-axis values depend on the
  method. Both agree that the field without the compensation is within
  10-19 mG at every current, and that the compensation as set adds the
  error.
- #35570 by Replay. The log carries the notch filtered delta angles (`RISI`
  `NDAX`-`NDAZ`), so it was replayed with `EK3_OPTIONS` 222. Only core 0
  changes: the notches run on the primary IMU alone (`INS_HNTCH_OPTS` 22,
  `INS_HNTC3_OPTS` 20, no bit 3), and core 1 replays identically. Core 0's
  attitude moves by rms 0.11 deg in the acro (max 1.26) and 0.15 deg in the
  Loiter (max 0.60), its velocity by at most 0.03 m/s and its position by
  6 mm, and the EKF3 messages are the same. The difference grows with body
  rate (correlation 0.6): under 0.1 deg p95 below 150 deg/s, up to 0.8 deg
  at 150-800 deg/s, about 1-2 ms of rate, as a delay through the notches
  would give rather than noise taken out. The noise itself shows in the
  logged delta angles (`RISI`): integrated, IMU0's carry 0.004-0.008 deg
  rms above 30 Hz raw and 10-20 % less notched (Loiter 0.0056 and 0.0040
  deg roll and pitch raw, 0.0047 and 0.0033 notched). With a gyro axis at
  its limit from 229.4 s the two differ by up to 103 deg before the e-stop,
  where neither attitude is valid.
- The origin took the GPS altitude at 43.5 s, 0.68 m below the GPS at
  arming, so the arm reset started the flight at -0.68 m, as on log114
  (-1.11 m).
- Z bias: core 0 -0.110 through the acro, core 1 -0.100 to -0.090 (log114:
  -0.090, and -0.087 to -0.080).
- After the crash, not analysed: the EKF failsafe at 232.8-238.0 s, "EKF3
  IMU1 stopped aiding" at the disarm, and "EKF3 IMU1 vertical velocity
  reset at rest" at 260.6 and 264.6 s, disarmed on the ground.
- Not exercised: #35570 in flight (bit 7 clear), option 188 (#35366; RC7
  still 90, and "EKF Source Set 1 refused" at boot), a lane switch
  (#35472), the landed hold and lift-off (#35312; F3 and F4 not flown), a
  re-arm in the air (#32768), and a flow start in flight (#35147).
- Nothing to squash from this flight: topup6 differs from log114's build
  only by #35570, which did not run.


## 2026-12-05: squash audit of SFD-O4 log114

Which commits on top of Andy's PRs log114 ran, and so may fold into the
commit they fix (rule as on 10-31, 11-07 and 11-13). The first audit since
11-13, so it covers the commits authored since then whose paths a GPS acro
on this airframe can reach. Evidence is Replay of the as-flown build
(`69aede6522`) with the one commit reverted at the tip, by `git revert` or,
where that conflicts, by hand; "acted" means a re-run core or an EKF3
message differs.

| PR | Acted on log114 | Fold |
|---|---|---|
| #35308 | the averaging (`e9ceac93ec`): core 1 differs from take-off, up to 2.0 m/s, 21 m and 8 m of AGL KF height; the Z rate over the same samples (`1361a2f678`): core 1 within 3 mm/s and 2 cm | `1361a2f678` into `e9ceac93ec`, both now flown, and `ed842aef96` into `c25c9811aa` (test); 4 to 2, nothing stacked on it |
| #33484 | the restart after a spell no axis could pass (`14b992c7ca`, which replaced the dip-only `3eca060946`): without it three more lockouts are detected after tilt spells, each "flow recovery deferred, range stale" above the range finder; no state changes, as each would have been deferred | `3eca060946` and `14b992c7ca` into the recovery commit `3838e6a196`, their tests into `59cdee1b11`, at the next restack: it moves #34630, #35147, #35307 and #35312 |

Ran with no difference, so not flown by this flight: #33484's new range
reading (`3e9dde14e1`) and steady-range copy (`8bc7c75b9e`); #33507's
on-ground bias gate (`2b3d2c0145`; the ground readings sit at the floor
here, which already closes it); #35312's range at the sensor
(`b45ce44760`; no mount offset); #34942's rest re-check (`641c394960`);
#33585 and #34380's range finder height commits (`0f3232f01e`,
`4971a50829`, `f30e5ba492`, `e112f31ab8`); #34292's airborne range hold
(`d553bea4b5`); #35307's per-reason deferral timers (`a7a3a33b5b`, one
deferral only). Not replayable here: #34380's flow height limit under
range finder height (`21da65de1d`, a control limit, and the flow lane was
never primary) and #34942's armed height check (`1090e8f050`, a pre-arm
check; no height refusal in the log). Not run: #35147's aiding start set,
#32768's in-air re-arm, #35366's switch.

#35308's averaging, measured as the flow lane against the GPS lane over
the acro: median 1.17 m/s with it and without, p95 4.30 against 4.12, max
7.11 against 6.73, yaw p95 6.75 against 5.49 deg. One flight of an acro
whose cores diverge once they differ, so no verdict on the averaging,
which the PR's fleet Replay found better on 270 lanes and worse on 79; it
does not bear on the fold.


## 2026-12-05: SFD-O4 log114, GPS acro on topup4 with the old compass compensation

Build `69aede65` (topup4's code, `d3425c87`, plus notes), boot 764, the
first flight of beta4 or later on any airframe. Core 0 (GPS) primary
throughout. ACRO take-off at 97.1 s, 248 s of acro to 31.9 m above take-off
and 22.2 m/s (median 15.1), 38 % of it past 45 deg of tilt, then 22 s of
Loiter on GPS to land at 367.6 s and a switch disarm 0.2 s later. Replays
to float rounding through topup4's Replay (9.5e-7 m/s, 7.6 um). No internal
error, no failsafe, no clip, VibeZ p95 10.4 and 10.8, ESC.Err at most
0.24 %, current p95 29 A and peak 64 A, CPU load at most 37 %.

The card's SFD-O4 setup was not done: the compass is not recalibrated,
`COMPASS_MOT` is still -2.90, -1.37, 2.07, `EK3_HGT_I_GATE` still 1000, and
RC7 still `RCx_OPTION` 90.

- Flow lane against the GPS lane in acro: median 1.17 m/s, p95 4.30, max
  7.11; yaw p95 6.8 deg, max 16.9; in the Loiter at most 1.60 m/s; 42.6 m
  apart at landing. As logs 94-96, and unlike log113 (median 3.5, p95 11.1,
  max 21.8, yaw 22-38 deg off): there was no "ground mag anomaly" this time.
  Its worst seconds were at 15-20 m and 45-60 deg of tilt. Core 1 was in
  relative aiding from 2.1 s on the ground to the end: XKF7.FVC never
  stepped, no lockout reset, no aiding stop, and one "flow recovery
  deferred, range stale" at 223.9 s, 24 m up. The range finder read 50 % of
  the acro; its gaps were all above its 15 m limit.
- GPS lane against GPS in acro: median 0.38 m/s, p95 1.34, max 3.53, the
  timing between the two included.
- #34456 in flight: RC7 went to set 2 at 310.6 s and back, "EKF Source Set 2
  refused" and "EKF Source Set 1 refused", and the primary stayed core 0
  (`XKF4.PI` 0 throughout). The refusal works; choosing the lane needs
  option 188, as the card says.
- The compass repeats the 11-23 fit. At body rates under 15-60 deg/s the
  field with the compensation taken out follows current at +0.35 to +0.75,
  0 to -0.35 and -0.23 to -0.54 mG/A (11-23's median over 18 flights: +0.69,
  -0.04, -0.23). As flown its error is a median 30, 55 and 100 mG at 0-10,
  10-25 and 25-40 A; without the compensation 10-17, 11-16 and 13-29 mG.
  The heading against core 0 as flown runs -0.69 deg/A, a mean -13 deg at
  25-40 A; without the compensation +0.08 deg/A. A fit over every sample
  gives X +2.46 mG/A with a 52 mG residual: the compass is timed against
  fast rotation there, so the fit takes slow rates only.
- The origin took the GPS altitude at 36.9 s, 1.11 m below the GPS at
  arming, so the arm reset started the flight at -1.11 m, as on logs 84, 90,
  95 and 96.
- Z bias: core 0 held -0.090 through the acro (`ACC_ZBIAS_LEARN` 10), core
  1 -0.087 to -0.080.
- Not exercised: a lane switch (#35472), option 188 (#35366, not set up),
  a re-arm in the air (#32768), the landed hold (#35312; disarmed 0.2 s
  after land complete), and a flow start in flight (#35147).

Next on SFD-O4 is still the card's: recalibrate, `COMPASS_MOT` -0.69, 0.04,
0.23, `EK3_HGT_I_GATE` 500, RC7 to 188, and a GPS acro with high-current
passes whose fit should then read near zero.


## 2026-11-25: a customer's flow quad on `b81f2132`, a throw and a 10 Hz buzz in VALT

A customer's TBS_LUCID_H7 flow quad, one IMU, on the 11-12 beta
(`b81f2132`), indoors, boots 282-287. Reported: oscillation in VALT
after a throw. The buzz was in the RC input, not the firmware. The
throw left the EKF height 1.5-2 m high for the rest of the flight,
locked in by upstream EKF3's terrain estimator (last bullet).

- The throw (#32475, `THROW_TYPE` 1, set 2 while carried, set 1 after):
  detected, height achieved 1.7 s later, yaw aligned, handed over to
  VALT (reason THROW_COMPLETE) 3.5 s after detection. The vehicle
  tumbled in the throw (roll through +-180 deg) and was level 1.5 s
  later. Two in-flight switches back to THROW were refused ("init
  failed"), as intended.
- The buzz: about 10 Hz on roll and pitch, rate error 10-24 deg/s RMS in
  bursts, about 0.2-0.5 deg of attitude, on a ground take-off as well as
  after the throw; on the same airframe's 11-15 flights, same firmware
  and tune, it was absent. The attitude target carries it (leading the
  attitude by 74-91 deg) and it scales with stick deflection outside the
  deadzone, so it is an input, not a loop instability. The vehicle's RC
  arrives as MAVLink RC_CHANNELS_OVERRIDE, and two senders were
  interleaving: one holding all 16 channels at 1500 from 50 s, the
  pilot's joining later (the receive rate stepped from 23 to 34 a
  second). `ATC_INPUT_TC` 0.05 passes about a third of a 10 Hz input.
- The centred sender also changed the mode while the vehicle sat
  disarmed: 1500 on the mode channel selected VALT. A MAVLink override
  source can move every channel, the mode and arming ones included.
- Ruled out: the fast rate thread (2 kHz throughout), the harmonic notch
  (tracking the motors at 245-250 Hz), ESC errors, throttle and the tune.
- Logging: `LOG_BITMASK` with ATTITUDE_FAST and `FSTRATE_ENABLE` 2 drop
  about 240,000 messages in a 166 s flight (131 IMU gaps over 10 ms, the
  longest 0.42 s); the arming record was among the losses.
- Later boots (284-287) switched the source sets to GPS with no fix and
  no compass fitted: the EKF had no aiding, and "EKF variance: position
  lost" came 0.6 s after lift-off, as configured. VALT flew it. Its EKF
  height matched the range finder all flight (median -0.14 m).
- Replay cannot check these flights as a whole: 13-14% of the Replay
  frames are lost to the logger (226 gaps, 37 s of a 260 s log), and
  with no compass yaw runs on the gyro alone, so a replay of the flight's
  own build drifts from the flown EKF from about 38 s (yaw by up to 139
  deg). A stretch with no gaps replays within 0.15 m in height.
- The height after the throw (log57, `EK3_RNG_USE_HGT` 10 of a 10 m
  range finder, baro on set 1). An earlier version of this bullet put
  the error at 0.8-1.1 m and had the baro agreeing with the range finder:
  both compared the height above the arming point with the range above
  the floor, which was 0.8-1.2 m below it. Carried, range height until
  1.0 m above the floor, then baro with no step. The throw (6 g, the
  vehicle about 4 m up and tumbling, the range finder blind for 1.3 s)
  left the EKF 0.66 m high at the first good range reading, 0.16 of it
  from the baro, and a 0.4 m/s vertical velocity error took it to 2 m in
  5 s on the baro, which read 1-2 m high itself. Meanwhile the terrain
  estimator took the EKF height as right and moved the floor up 1.7 m,
  and when the height above that floor fell below 0.7 m the switch to
  range height kept it: the EKF then sat 1.5-2 m above the vehicle for
  85 s (1.65 m mean), with test ratios under 0.05, and touched down
  reading 0.8 m. Replay with the terrain estimate held from the throw to
  the switch leaves -0.07 m, so the lock-in is the terrain estimator and
  the range height switch, which are upstream: upstream 4.7 replays this
  log at 2.8 m. Not involved: #32972's ground effect handling (no takeoff
  or touchdown flag was set), the AGL KF's step hold (fusing its
  velocity sooner is worse, as it came out of the throw 0.5 m high too),
  the baro dead zone. The AGL KF reduces it (2.3 m without). The 11-25
  beta is 0.1 m better (1.57), unattributed. On the beta,
  `EK3_RNG_USE_HGT` -1 gives 0.22 m on this log, range finder height
  0.80, `EK3_TERR_GRAD` 0.02 0.86; none is a fix.

## 2026-11-23: #35312's landed hold needs #32232 on real logs

Replay of the 385 distinct logs, the landed flag rebuilt from each log's events,
hold on against hold off. 93 lanes sat armed and landed for over 3 s.

- On the beta, which carries #32232: 8 lanes moved over 0.5 m/s on the ground
  (worst 15.3 m/s), and with the hold 1 does, at 0.75 m/s. GPS p95 lower on 4
  cores, higher on 2, summed -13.8 m/s, -13.1 of it log65.
- On #35312's own stack, without #32232: the hold changes none of those lanes. In
  six of the seven logs the range finder reports out of range low for the whole
  landed spell, so there is no current range and nothing is held. SITL's range
  finder reads the floor, which is why the autotest shows the hold working there.

## 2026-11-23: `EK3_HGT_I_GATE` goes back to its default of 500

No note records why 93 of the 385 distinct logs fly 1000 (SFD-O4, the throw quad
and one other airframe); it may be early advice for flying indoors. No hwdef or
SFD default sets it, now or in the fork's history: all 93 logs record 1000
against a firmware default of 500, so it is a stored value on each vehicle, and
the same value is in saved tuned parameter files for several airframes. Changing
a default would not move it. Replay through beta3's EKF, SFD-O4's 78 logs, 67
flow lanes with GPS:

| Compass, gate | flow lane over 3 m/s off GPS | worst flow lane speed error | GPS lane over 3 m/s |
|---|---|---|---|
| as flown, 1000 | 2083 s | 49.6 m/s | 145 s |
| as flown, 500 | 2025 s | 43.4 m/s | 142 s |
| fitted, 1000 | 1917 s | 48.6 m/s | 146 s |
| fitted, 900 | 1931 s | 52.4 m/s | 145 s |
| fitted, 500 | 1877 s | 42.5 m/s | 142 s |

- With the fitted compass, 500 against 1000: p95 lower on 21 cores, higher on 10,
  summed -11.8 m/s, and height against GPS lower on 11 cores, higher on 5. It
  takes log87's knife-edge from 34.1 to 21.5 m/s.
- It is not free. log61's flow lane goes from p95 8.05 to 14.76 m/s (max 14.9 to
  20.1). That step lies between gates of 800 and 900 and each side is steady, so
  it is not a knife-edge: this flight's flow lane needs the wider gate. log69
  (10.98 to 13.31), log113 (8.23 to 10.08) and log32 (6.95 to 7.78) also go up.
- 900 keeps log61 but loses more elsewhere, and a value picked between these
  flights would only fit them, so the default it is.
- The 75 logs flown tighter than 500 are no worse at 500 (p95 lower on 4 cores,
  higher on 2), but those airframes are not being changed.
- The throw quad barely notices the gate (12 logs, 26 throws, replayed at gates
  from 300 to 1200). Flown against 500: time over 3 m/s 33.0 -> 33.6 s on lane 0
  and 31.8 s at both on lane 1, and the worst speed and height errors in the 15 s
  after a throw are the same. Nothing changes from 900 up. The largest change is
  log16's lane 0 height p95, 1.95 to 2.27 m. So it can go to 500 too.

## 2026-11-23: the 4.2 rad/s flow gate stays, and the AGL KF coast needs no change

Replay of the cache and logs 110-113 through beta3's EKF. The list is 427 files
but 385 distinct logs, as 40 flights are cached under two or three names, so the
counts below are of distinct logs.

- `writeOptFlowMeas()`'s fixed 4.2 rad/s flow gate raised to 7.4: 197 logs
  change, GPS velocity error p95 higher on 11 cores and lower on 8, summed
  +7.7 m/s. 5.0 of that is refresh10 log35's flow lane (p95 0.94 to 5.95 m/s), so
  raising the gate does not help rather than clearly hurting. 12 rad/s is the
  same (higher on 10, lower on 10, +8.3 m/s). So the gate stays, and log111's
  failsafes are answered by `EK3_FLOW_MAX` inside its documented 1-4 range, which
  log112 flew at 4.0.
- `EK3_FLOW_MAX` 7.4 is on most of SFD-O4's logs up to log111, on the throw
  quad and on several other airframes in the cache. No hwdef sets it. Each can
  fly Loiter past the flow gate as log111 did.
- The AGL KF coast to its floor (logs 110 and 113): a prototype that gives the
  height up when it reaches the floor with no reading since a range well above
  it moves 21 logs, p95 higher on 4 cores and lower on 3, summed 0.0, log110 p95
  3.43 -> 3.42 and log113 unchanged. It is not what drives the flow lane's error
  on these flights, so no change. The prototype is not in any branch.

## 2026-11-23: SFD-O4's `COMPASS_MOT` is stale, and log87 was a height gate knife-edge

`COMPASS_MOT` is -2.90, -1.37, 2.07 on all 78 of this airframe's logs, back to
at least 2026-09-09. The offsets were recalibrated on 2026-10-21 (14, 4, -44 to
-41, -31, -47) and the motor compensation was not.

- Fitted per flight against core 0's attitude, field less the logged
  compensation = rotated earth field + offset + K x current. On the 18 flights
  with p95 current of 25 A or more and p95 tilt of 25 deg or more, K is a median
  +0.69, -0.04, -0.23 mG/A (IQR 0.20, 0.23, 0.17), the same before and after the
  offset change. So `COMPASS_MOT` should be about **-0.69, 0.04, 0.23**: the
  stored X is four times too large, Y should be about zero, and Z is nine times
  too large.
- Replay of all 78 logs, the RMGI field rewritten for each coefficient (writing
  the flown values back is byte-identical):

  | `COMPASS_MOT` | flow lane over 3 m/s off GPS | yaw p95 against GPS lane, median | "ground mag anomaly", 40 A or more / under |
  |---|---|---|---|
  | as flown | 2083 s | 3.2 deg | 12 / 15 |
  | none | 1915 s | 2.8 deg | 2 / 16 |
  | fitted | 1917 s | 2.8 deg | 5 / 16 |

  Fitted against flown: time over 3 m/s lower on 17 logs, higher on 5 (worst
  +13.4 s, refresh10 log32), the GPS lane unchanged. log113's flow lane goes from
  yaw p95 20.6 to 5.4 deg and max 23.0 to 14.7 m/s, and log65's max from 36.3 to
  11.4 m/s. The anomalies under 40 A do not follow the compensation, so a
  recalibration will not clear them all.
- log87's regression (max 20 to 34 m/s) is not the compass. Nudging the
  coefficients by 0.03 mG/A changes nothing, but on a line from flown to fitted
  the peak steps from 21 to 34 m/s between 30 % and 40 %. At 132.6 s, at 70 deg of
  roll with flow withheld, the baro is 9-12 m from the flow lane's height and its
  test ratio is at 1.0 of this airframe's `EK3_HGT_I_GATE` 1000. Just under the
  gate the EKF fuses that innovation and the horizontal velocity takes it (11 to
  26 m/s in 2 s). Just over it the height times out at 134.2 s and is reset, with
  no velocity change. Moving only the gate confirms it: the fitted compass gives
  21.5 m/s at gates of 500-950 and 1050-1200 and 34.1 at 1000, and the flown
  compass hits the same trap at 1020 (29.6 m/s).
- `EK3_HGT_I_GATE` 1000 goes back to the default of 500, see the entry above. A
  large height innovation passing a wide gate can move horizontal velocity that
  far, but 500 is not simply better: log113 as flown is 26.2 m/s there against
  23.0.

## 2026-11-23: SFD-O4 log113, GPS acro, and `COMPASS_MOT` adding the compass error

Build `b9b81e77`, boot 760, `EK3_FLOW_MAX` 4.0, core 0 (GPS) primary. ACRO
67.5-234.2 s to 28.7 m/s, landed at 257.7 s. Replay is exact (2.7e-6 m/s).
The GPS lane was right throughout (median 0.20, max 3.12 m/s off GPS). No
clip, no internal error.

- The flow lane was not. It ran a median 3.5 m/s off GPS, p95 11.1, max
  21.8, with its yaw 22-38 deg wrong against GPS acceleration from 80 to
  100 s. "ground mag anomaly, yaw re-aligned" fired on both lanes at 78.4
  s, 1.7 m up, as the current rose to 30 A and the compass moved 42 deg
  from the gyro. The GPS lane recovered within 2 s and the flow lane, with
  nothing else to observe yaw, did not.
- `COMPASS_MOT` -2.90, -1.37, 2.07 mG/A is adding the error. Against the
  GPS lane's attitude, on 23 of this airframe's 26 flights at 40 A or
  more, the compensated field follows current at a median -2.07, -1.40,
  +1.79 mG/A, and the field with the compensation taken out at +0.76,
  -0.08, -0.22. Of the other three, log240 has the same pattern at about
  half the size, and refresh28's logs 50-51 have a 170-215 mG residual
  that was not looked into. On log113 the error is 104 mG at 30-50 A, up
  to 29 deg of heading.
- Replay with the logged compensation removed, 22 flights with a flow lane
  (4682 s, 40 A or more except logs 111-112): "ground mag anomaly" 8 -> 0,
  flow lane yaw p95 against the GPS lane better on 14, worse on 5 (by at
  most 2.0 deg), time over 3 m/s off GPS 1063 -> 960 s, GPS lane unchanged.
  log113's yaw p95 22.5 -> 7.4 deg and max velocity error 21.8 -> 13.2 m/s.
  Not a clean win: refresh13 log87's flow lane gets worse for 30 s (max
  14.6 -> 33.7 m/s), not yet explained, and log110's time over 3 m/s rises
  11.8 -> 18.2 s. Replay changes the estimator only.
- `EK3_MAG_CAL` is not the fix. 3 leaves log113 as flown, 2 cuts the max to
  13.7 m/s but doubles log110's median, and no compass on the flow lane is
  far worse on both.
- The AGL KF coasted to its floor while valid on five more range outages
  (111.3-136.5 s and 213.9-215.3 s). Withholding flow on the stale height
  changes nothing here (median 3.51 -> 3.54 m/s), as yaw dominates.

## 2026-11-23: SFD-O4 log112, the flow lane card with `EK3_FLOW_MAX` 4.0

Build `b9b81e77`, boot 759, core 1 (flow) primary from 2.1 s. Four arms and
seven lift-offs, 30.4-253.8 s. Replay is exact (8.4e-6 m/s). No failsafe,
no internal error, no clip, VibeZ p95 4.8, ESC.Err at most 0.80 %.

- F1: ALT_HOLD 35-61 s at 1.72 m on the range finder (std 0.09 m), GPS
  speed median 0.11, max 0.37 m/s.
- `EK3_FLOW_MAX` 4.0 did its job: 13 full-stick Loiter passes at 1.5-3.2 m
  to 9.0 m/s with no loss of the position flag, against six on log111, and
  no gap in usable flow over 0.5 s. Peak speed ran up to 27 % over the cap
  of 3 x height. None was flown at log111's 0.67 m, but the cap scales
  with height, so the flow rate margin is the same (from the source).
- Flow lane against GPS: median 0.09, p95 0.80, max 1.18 m/s.
- F4: three lift-offs from armed after 1.7-6.9 s on the ground, sticks
  centred: at most 2.7 deg of tilt and 0.09-0.30 m of drift by GPS.
- Three re-arms 2.4-2.6 s after a disarm, no reboot, none refused, each
  flew. The sticks were moving on those lift-offs, so their 0.3-1.0 m of
  drift is the pilot's. A re-arm after a hard landing is still owed.
- #35312: the hold ran on 356 of 372 flow fusions on the ground and was
  not needed: removing it in Replay changes the landed speed by at most
  0.011 m/s. With it the flow lane's error in the 3 s after lift-off is
  0.02-0.10 m/s higher on six of the seven.

## 2026-11-23: SFD-O4 log111, 4.7.3-beta3 on the flow lane

Build `b9b81e77`, boot 756, log110's settings with `EK3_FLOW_MAX` 7.4.
Source set 2 from 127.4 s, so core 1 (flow) was primary from before arming.
LOITER take-off at 138.2 s, full-stick passes at 0.5-2 m, landed at 303.7 s
and disarmed by hand at 314.7 s. Replay through `b9b81e7703` is exact (core
1 within 4.8e-7 m/s over 3161 rows). No internal error, no clip, VibeZ p95
4.6, ESC.Err at most 0.24 %. F1 and F4 were not flown.

- The flow lane navigated well: velocity against GPS a median 0.16, p95
  0.67 and max 1.82 m/s, and 6.7 m from the GPS lane after 165 s. Loiter
  with the sticks centred held a median 0.12-0.16 m from target, at most
  0.75 m.
- Two EKF failsafes, "position lost", to ALT_HOLD at 236.4 and 241.5 s.
  `writeOptFlowMeas()` drops flow over a fixed 4.2 rad/s, while Loiter's
  limit is (`EK3_FLOW_MAX` - 1) x height. At 0.67 m that allowed 4.3 m/s,
  and the flow passes 4.2 rad/s at 2.8 m/s. In all six losses of the
  position flag it fell 1.02-1.13 s after the last usable sample, and the
  two that lasted 1 s or more raised the failsafe. The velocity stayed
  within about 0.5 m/s of GPS through both.
- The dropped samples were good. Compensated flow times range against GPS
  reads slope 0.91-0.94, correlation 0.87-0.95, in every band from 1 to 10
  rad/s. Replay with the gate at 7.4 loses the flag once for 0.7 s, under
  the failsafe's 1 s, against six times for 3.6 s, with the same velocity
  error (0.16 / 0.68 / 1.82). Replay cannot show the flight that would
  have followed, and the gate has not been run over the fleet: it is also
  the EKF's check for corrupt samples.
- In ALT_HOLD after the first failsafe a full-stick pass ended with the
  range finder at 0.04 m at 5.2 m/s (242.0 s). No impact shows (peak 1.33
  g), and the vehicle climbed back to 1.2 m by 243.6 s.
- #34696: the failsafe restored Loiter at 251.0 s, 8.2 s after clearing
  and about 3 s after the sticks centred. It braked from about 2.3 m/s and
  was still within about 1.5 s.
- #35312: the hold ran on 188 of 191 flow fusions after landing and was
  again not needed: at most 0.030 m/s with it, 0.031 without, `NI` at most
  1 and 2.
- The in-flight yaw alignment at 149.7 s moved the flow lane's yaw +6.6
  deg.

## 2026-11-23: SFD-O4 log110, 4.7.3-beta3's first flight

Build `b9b81e77` (the card's `bf6cae79` plus notes only), boot 754,
`FLOW_ALT_MIN` 0.15, `DISARM_DELAY` 0. LOITER take-off at 89.9 s, ACRO
128-268 s to 38 m and 22 m/s, LOITER to land at 291 s, disarmed by hand at
305.0 s. Replay through `b9b81e7703` is exact: 3097 XKF1 rows per core,
velocity within 1.9e-6 m/s. No failsafe or internal error, no clip, VibeZ
p95 10.6, ESC.Err at most 0.29 %.

- Against the card: F2's hold passed on the GPS lane, 33 s with the sticks
  centred at a median 0.07 m and at most 0.17 m from the target, but no
  box was flown. F3 passed: 12.7 s armed and landed, flow lane at most
  0.07 m/s and `XKF5.NI` at most 5. F1 and F4 were not flown. Core 0 (GPS)
  was primary throughout, so nothing here shows the vehicle flying on flow.
- #35312: the hold ran on 235 of the 238 flow fusions while armed and
  landed, the other three on a stale range. This landing did not need it:
  with the hold removed in Replay the lane stays at most 0.076 m/s (0.069
  with it) and `NI` at most 7 (5 with it). Its protection is still unflown.
- #35077: `FLOW_ALT_MIN` withheld 48 flow samples, at lift-off
  (89.93-90.20 s), at touchdown (290.64-292.34 s) and in the air
  (206.94-207.49 s, below). Removing the gate in Replay changes the flow
  lane's velocity error by at most 0.15 m/s.
- The AGL KF coasted to its floor in a dive. With the range finder out for
  about 3.7 s at 40-50 deg of tilt, it fell from 10.8 m to 0.05 m and
  stayed valid, where the range read 9.5 m tilt-corrected when it returned
  at 207.0 s. The flow scaled by it took the flow lane from 1.1 to 4.0 m/s
  off GPS, over 2 m/s for 5.5 s. Replay withholding flow after 0.5 s
  without a range fusion gives a median 1.55 m/s against 3.26 over
  205.8-212.8 s, but the whole acro is no better (median 1.34 against
  1.16, max 4.57 against 4.20), so that is the mechanism and not a fix. No
  effect on this flight, as the flow lane was not primary.
- The in-flight yaw alignment at 93.2 s, 2.3-2.9 m up, stepped the primary
  lane's yaw +12.8 deg with the gyro showing under 0.5 deg of rotation. The
  compass read about 13 deg from the gyro-held yaw there, and the GSF
  stayed within 3 deg of the yaw before the step. The lane was still about
  6 deg high at 6.5 m in the hover; through the acro, GPS acceleration puts
  both lanes' yaw within about 1.5 deg. The same size and height as log96's
  step, here without the "ground mag anomaly" message.

## 2026-11-17: T25 RED on refresh17 topup1 (`3bd05aae`), two floor skims

A new MicoAir743v2 (`0021001F`, boot 48), filed with TD25 and carrying
TD25's parameters: flow only, one lane, VALT, `EK3_FLOW_QMIN` 60,
`FLOW_HGT_MIN` 0.08, `EK3_RNG_USE_HGT` -1. One indoor flight, 126 s
armed, VALT except 1.8 s of LOITER, ended by the arm switch at 1.3-1.4 m
(it fell, 12.7 g). Replay through `6a8352ace0` is exact on all 1616 XKF1
and XKF5 rows.

- topup1 flew its case. Twice, 74.1-81.9 s and 89.2-96.4 s, the quad
  skimmed the floor with the range finder at 0.02-0.07 m: throttle
  0.30-0.37 against a 0.375 hover, attitude following the sticks to
  13.6 deg. The land detector never completed (the motors never reached
  their lower limit), so the vehicle said flying, topup1 withheld #34292's
  resting zero and the samples under the floor were discarded. Under
  0.10 m the flow measured nothing (corr 0.25 against the IMU). Replayed
  without topup1, the zero is fused while the quad moves, aiding starts on
  it 1.8 s and 5.0 s earlier and the position stays valid on the floor
  through 91.3-94.7 s, at up to 3.19 m/s against 2.09 m/s with topup1;
  neither can be checked. topup1 has flown and can be squashed into
  #34292 at the next audit.
- Open (#34292): with topup1, aiding restarted at 77.99 s on a sample at
  the floor's edge and then ran 4.9 s with the flow discarded under the
  floor, on the IMU alone, the position valid until the quality latch at
  82.80 s. Floor-discarded samples are not counted as withheld flow
  (#34941), so only the ordinary flow timeout bounds that.
- #35147's set at aiding start ran three times and was clean: the 2.4 and
  3.3 m/s of unaided drift went to 0.06-0.08 m/s, then followed the lean
  commanded. No phantom like 2026-11-14's 3.92 m/s.
- Flow: quality median 10-23 at 0.7-1.6 m for the first 37 s, 72-104 at
  0.9-1.2 m after 106 s. Three QMIN latches (38.82, 82.80, 97.58 s), each
  followed by the EKF failsafe (VALT already, so no change) and released
  8.5-37.3 s later, twice while skimming the floor. Even at good quality
  the flow tracked the IMU weakly: corr 0.55 at quality 70-99 and 0.75 at
  100 and over, against 0.72-0.94 at 60 and over on TD25's own board.
- LOITER 155.7-157.5 s: clean, EKF speed under 0.17 m/s.
- The EKF height against the range fits a takeoff from a surface roughly
  0.3-0.6 m above the floor flown over (to confirm with the pilot). IMU0
  clipped four times at 95.7 s, during a 13.6 deg roll in the second skim.
- Of refresh17's other code changes from the beta (EKF only), #35147's
  set and #33585's arming warning ("rangefinder max 8m, flow above may
  drift" at arming) ran here; the range finder height holds and the
  flat-ground changes did not (`EK3_RNG_USE_HGT` -1, never near the
  range finder's 8 m).


## 2026-11-14: TD25's operational flights on `b81f2132`, JK-4C_GOM on `c6aa6253`

TD25 (boot 199), the 11-12 beta (`b81f2132`, refresh15 after topup2),
flow only, VALT. Three flights, each losing position 0.4-1.9 s after
takeoff to the `EK3_FLOW_QMIN` 60 latch ("flow quality N too low to
recover", N 57, 41, 29, 27), then "EKF variance: position lost" and the
EKF failsafe; VALT carried on, Loiter was refused. The latch released in
the air twice (after 96 s and 36 s). Flow against the IMU: correlation
0.83-0.84 at quality 70 and above, 0.43-0.52 at 50-69, about 0 below 50,
and the flights flew at a median of 47-55, so the latch was right; the
surface or light, not the EKF, is the limit. Two findings:

- #35147's set at aiding start (topup1's init on this build) took one
  noisy flow sample after the second release, 0.15 to 3.92 m/s at
  671.05 s while the vehicle hovered level, and the lockout recovery put
  it back 0.6 s later. VALT, so nothing reached the control; in Loiter it
  would have been 0.6 s against a phantom 3.9 m/s. The current beta does
  the same (Replay). Open for #35147.
- Flight 2 ended at 697.55 s with both right-hand props stopping at once
  (one for good) at 0.6 m while the pilot rolled right, ESC telemetry
  intact: a strike, then a roll-over. Not a flight code fault. TURTLE
  turned it back over. Motor 4's prop or motor to be checked.

Also: the range finder dropped out only above 3.8 m against an 8 m
`RNGFND1_MAX` (#34380's band configuration; VALT, so nothing acted), and
the baro drifted 15.8 m on the ground before the first arm, absorbed by
#32768's arm reset. Replay through `b81f2132` is exact; through refresh16
topup2 (`80348723d7`) it is identical to 514.55 s and within 0.07 m/s
and 0.05 m after, from #35147's rework.

JK-4C_GOM (SkySakuraH743, boot 123) on `c6aa6253`, a build not in these
records: VOXL external nav for position, velocity and yaw, one flight of
85 s armed. Loiter held on it with VIO quality 54-88 and EKF innovations
within 0.8 m and 0.2 m/s. The 6S pack rested at 3.34 V/cell before
takeoff; the low and critical battery failsafes fired at 93.8 s and
109.0 s (LAND, overridden by the pilot). On the bench a second log shows
the CPU at 100% and the rate loop throttled from 2000 to 192 Hz once
Mission Planner connected; the flight, with no GCS on that link, ran at
56-68%. The current beta replays the flight within 0.0005.

## 2026-11-13: squash audit of SFD-O4 logs 89-96 and the throw quad's logs 13-19

Which commits on top of Andy's PRs these flights ran, and so may fold
into the commit they fix (rule as on 10-31 and 11-07). Flights: SFD-O4
log89 (`cc0af6427f`), log90 (`3e1a71309a`), log94 (refresh15 topup1,
tree `24b7a1a5c0`) and logs 95-96 (`3af5f41e1b`); the throw quad's logs
13-14 (`66fe7b6211`), 15-16 (topup1, `24b7a1a5c0`) and 17-19
(`3af5f41e1b`). Evidence is a message, event or log field only the path
produces, or Replay of the as-flown build with the change removed; each
Replay base reproduced its flights to float rounding. Vehicle code is
judged from the logs' own MSG, MODE, EV, ERR and THRO records.

| PR | Folded | Stays on top, and why |
|---|---|---|
| #35147 | the set's sample not fused again (`1e5c054a64`) into the set at aiding start: it ran from the first set on logs 17-19, within 0.04 m/s on 10 of 12 set-cores | the restart wait (`fffcc4ed7e`), half flown: it held log19 throw 3's set 0.32-0.44 s, but its request drop never acted; the zero-flow check and its test: Replay identical without it |
| #34941 | the not-flying timeout into the tilt timeout, and its test into the tilt test: Replay without it loses all five timeouts on log89 (handled disarmed at 45-96 deg) and one per core on log16, and as flown is better (p95 0.73 against 0.84 m/s; 1.31/1.19 against 1.70/1.83) | |
| #31274 | the ESC.Err field doc into the DShot percentage doc | the stale latch: no serial ESC telemetry, no log near the 71.6 min wrap |
| #32475 | the hand-over guard into "hold a position that comes back" (log16 throw 1 handed over from "waiting for position" with no regain message; "position regained" on logs 16, 18 and 19), and its check into "cover the throw mode fixes"; the fresh-flow check (log18: "flow settling" before any flow had fused), the flow-lost level hold and the flow-lost position requirement (log19: "flow lost, holding level", then the dead-reckoning failsafe's RTL) into "throw waits for the flow to agree", its three AHRS and EKF accessor commits moved ahead unchanged and the tests into its test; the two test fixes for the switch once upright into one | the running-throw guard (`1b40ef8c98`), split back out of the requirement: no re-entry came with a stale hold and no position; the zero-descent hold into the hand-over where it stops, both flown, left optional (two context conflicts); 21 unflown commits, which a re-arm in throw, a spool-up abort, `THROW_ALT_DCSND` above 0, a set picked in a throw or `THROW_NEXTMODE` 9 would settle |

Pushed 2026-11-13 to `andyp1per`, each with its old head as the lease,
every tree unchanged, the commits under the first fold keeping their
hashes (backups `pre-squash/35147-1113f`, `pre-squash/32475-1113f`,
`pre-squash/34941-1113`, `pre-squash/31274-1113`): #35147 `1ad3f411a7`
to `fc67118e73` (7 to 6), #34941 `1f53fe0477` to `77c66ce184` (4 to 2),
#31274 `c922349b3c` to `ef790efa0b` (14 to 13), #32475 `5b5dd1a4fb` to
`fe3213222c` (62 to 55). Every new commit builds, and
ThrowTossIntoFlowLoiter and ThrowTossWithoutFlowHoldsNoPosition pass at
#32475's folded test commit.

Not squashed:
- #33484: a test comment (`913c4da2cf` into `8dabcc9dfc`) is left for
  the next restack, as it would move #34630 and #35147. The restart
  confirmation (`e424f24f58`) flew (below) and stays its own commit until
  the other-axis gate (`e43b52a0e3`) is settled: it acted on logs 13-14,
  neutral to slightly worse (peaks 3.6 against 2.2 m/s and 0.93 against
  0.30), six actions on two airframes now, none shown better.
  `daaca832c4` flew on logs 15-16, two cases better, two worse, one the
  same; folding it is Andy's call.
- #34942: the static yaw stored within 5 s of a yaw fusion
  (`c620168731`) flew on log13, the only log with no yaw source on set 3
  (held 0.28-0.39 deg off the DCM yaw without it, velocity to GPS
  unchanged), but its target conflicts; an optional merge into its
  neighbour (17 to 15) is Andy's call. The 2 m clip (`9b6a08bc8e`) did
  not run.
- #32401: the logs support three folds (log14 pending 7.5 s against a 5 s
  timeout with no EKF reset; one "Arm:" line and no "PreArm:" copy),
  left under peterbarker's review.
- #32514: `ba31a35a3f` into `54b73efdd2` is optional; neither has flown,
  as no EKF failsafe came.
- #32270: `ee9dc05040`'s blend scaling ran again in the throw quad's
  VALT, its snap did not; the split is Andy's call.
- #32972's `13fe97b7ea` did not run: every armed AID_NONE entry had
  takeoff and touchdown expected clear. #35146's `c47b3cf03e` flew at
  every switch into THROW; its kept-height change came after these
  flights. #32471's four first-flight fixes ran only the common path.
  #35014, first audited: the carry flew (below), its two fixes did not.
  The rest have nothing on top, or nothing that ran: no EKF failsafe,
  DCM fallback, odometry, PX4Flow, motor test, SmartRTL, fence or land
  failsafe in any log.

Found on these flights:
- #33484's AGL KF restart confirmation (`e424f24f58`) flew: "flow
  recovery deferred, range restarted" on logs 15, 16 and 17, and
  silently on 18 and 19, where it held #35147's set at aiding start. Over
  nine throws it held the first step 0.16-0.48 s, and the step was closer
  to GPS over the next 2 s on 9 core-throws, further on 3 and the same on
  4. On log18 it held the set 0.28 s with both cores 8-9 m/s out, and the
  set then taken was worse over the next 2 s (1.29 against 1.14 m/s on
  core 0, 0.58 against 0.31 on core 1): part of log18's slow core 0.
- #35014's terrain carry flew on all seven throw logs: Replay without it
  moves positions by up to 19.5 m (log16), and as flown is mostly better.
- #32401: log19 shows a pending arm completing by itself, a case its
  notes listed as not yet covered.
- #32768 (reported only, under review): the arm-time reset fired on all
  34 arms with no refusal, stepping SFD-O4 -1.79 to +2.32 m and the
  throw quad -4.07 to +3.42 m, its two cores differently by up to 5.3 m
  (log14, 295.6 s).


## 2026-11-13: the TBS_LUCID_H7 throw quad, logs 17-19, refresh16 topup1's throws

All three logs report `59643f9f`, refresh16 topup1 (boots 88, 90, 93),
though 17 and 18 were meant to be refresh15. Settings as logs 15-16;
`EK3_SRC2_POSZ` still 1 (baro). log17: two tosses into VALT; logs 18-19:
four into Loiter, one of them (log19's third) ending in RTL. refresh16's
Replay reproduces all three to float rounding (position under 1 um). Run
through refresh15 after topup2's EKF, the six throws reach GPS within
0.04 s of the same times on every core, except one that is 0.24 s faster
on refresh16. So refresh16 neither improved these throws nor broke them.

- Every switch into THROW printed "EKF3 IMU0 stopped aiding" within 4 ms,
  before arming (seven switches). log17's first throw came after the EKF
  had been on GPS: "Throw height achieved", never "good position"; the
  flow fused 0.07 s after the switch to set 2, XKF7.FVC stepped once on
  both lanes at +0.62 s, and both were within 1 m/s of GPS from then on.
- Per throw (hand-over from detection, |EKF - GPS| at hand-over, first
  within 1 m/s after the switch on cores 0 / 1):

| Log, throw | Next mode | Hand-over | Out at hand-over | Within 1 m/s | Lowest range |
|---|---|---|---|---|---|
| 17, 1 | VALT | 1.59 s | 0.3-0.4 m/s | 0.62 / 0.62 s | 1.87 m |
| 17, 2 | VALT | 1.61 s | 3.3-3.4 m/s | 1.92 / 1.64 s | 7.57 m |
| 18, 1 | Loiter | 3.38 s | 1.4-1.6 m/s | 4.31 / 0.55 s | 1.47 m |
| 19, 1 | Loiter | 1.63 s | 0.8-1.1 m/s | 0.27 / 0.15 s | 2.49 m |
| 19, 2 | Loiter | 3.34 s | 0.4-0.6 m/s | 2.10 / 2.02 s | 2.40 m |
| 19, 3 | RTL | none | | 1.83 / 0.67 s | 0.00 m |

- Against log16 (hand-overs 1.6-2.4 s, 0.4-0.8 m/s out, holding within
  0.7 m), two of four Loiter hand-overs took over 3.3 s, and log18's flew
  1.6 m/s out on core 0, the primary. With the sticks centred its Loiter
  drifted 2.7 m in 8 s. Core 0's in-flight yaw alignment came 0.03 s
  after detection, at 44-139 deg of tilt, and left it 9-17 deg from
  core 1, whose alignment came a second later with the quad level; core 1
  was within 1 m/s in 0.55 s. log19's Loiters had stick input.
- log19's third throw went to the ground and then to RTL. The toss carried
  the quad at 5-6 m/s, and while the throw held level with "flow
  settling" (165.8-167.3 s) nothing braked it. The range finder was out
  of the height fusion: it only switches back in below 2.5 m (0.7 of
  `EK3_RNG_USE_HGT` 24's 3.6 m) and under 4 m/s (`EK3_RNG_USE_SPD`). On
  the baro the EKF height rose 0.4 m while the range fell from 3.5 m to
  1.4 m. The range finder came back at 167.8 s at 0.5 m, too late, and
  the quad touched down at 168.4 s (range 0.00-0.04 m, 2.6-3.1 g).
- On the ground the flow stopped: "Throw flow lost, holding level". With
  drag fusion on (`EK3_DRAG_MCOEF` 0.22) the EKF reported dead reckoning
  at 169.3 s, and the dead-reckoning failsafe, which acts at once in any
  mode that requires a position, switched to RTL (`FS_DR_ENABLE` 2, the
  default). topup1's #32475 change makes a throw whose hold has held a
  position require one, so this failsafe now reaches THROW; the card
  expected only the EKF failsafe's VALT. The flow was back 0.33 s later.
  RTL climbed to 20 m (`RTL_ALT_M`), above the 15 m range finder (No
  Data, then out of range high, for 10 s), and drifted 6 m by GPS while
  the EKF saw it hovering (1.0-1.2 m/s out). The pilot took ALT_HOLD 22 s
  after the RTL began, during its landing.
- Replay of that hold with `EK3_SRC2_POSZ` 2: the EKF height follows the
  descent from 165.8 s, 2 s before the flight's EKF did; with
  `EK3_RNG_USE_SPD` 10 alone, 1 s before.
- log18 ends 7 s after its second arm, before a throw.
- What of refresh16 and topup1 ran:
  - topup1 #32475: ran on log19's third throw. The dead-reckoning
    failsafe acts only in a mode that requires a position, and before
    topup1 the "flow lost, holding level" release cleared that.
  - topup1 #35147: changed nothing. A Replay from just before it
    (`9deef77ada`) gives byte-identical cores on all three logs.
  - #35146: ran at every switch into THROW.
  - #35147's set at aiding start: ran on all six throws, one step per
    lane. Its refresh16 changes moved the set only on log19's third
    throw (0.32-0.44 s later than refresh15); core 1 reached GPS 0.24 s
    sooner there, core 0 the same.
  - #32475's upright wait, flow check and settle, and the `THROW_ALT_DCSND`
    0 settle: ran on every throw, with no older build to measure them
    against.
  - Not reached: the release height after an EKF height reset (none in a
    throw), and the entry-velocity yaw target (`THROW_YAW_TYPE` 1 takes
    the IMU direction).

## 2026-11-13: SFD-O4 log96, refresh16 topup1's second flight

Build `59643f9f` (code `3af5f41e1b`), boot 727, the card's settings. ACRO
take-off at 74.4 s, 160 s of acro to about 32 m above the take-off point
and 23 m/s (median 14.1 m/s), then Loiter on GPS from 234.5 s to land at
311.7 s.

- Nothing refresh16 or topup1 changed ran: the flow lane (core 1) was in
  relative aiding from 2.1 s on the ground to the end, and XKF7.FVC never
  stepped. topup1's Replay reproduces the flight to float rounding
  (position 15 um, velocity 2e-6 m/s); refresh15 after topup2's Replay
  gives byte-identical replayed cores and the same EKF messages.
- Flow lane against the GPS lane in acro: a median 1.84 m/s (p95 7.0, max
  8.6), ending the acro 176 m apart, against log95's 0.70. The cause is
  the flight, not the code. 42 % of this acro was past 45 deg of tilt
  (log95 22 %), where the lane fuses no flow. In 84-124 s it was 20-26 m
  up with the range finder 0-36 % good, and the lane reached 6.5 m/s off,
  coming back to 1.5 once the range returned. The Loiter began with that
  error at 24 m, was within 0.6 m/s 10 s later, and held 0.1-0.4 at 10 m.
- An interim "ground mag anomaly, yaw re-aligned" on both cores at 75.3 s,
  1.7-2.4 m up, turned the yaw 13 deg the wrong way. Across the reset the
  gyro shows 0.2 deg of rotation, and the GSF, converged from 75.6 s,
  agrees with the gyro; the compass had swung +15 deg at lift-off. Core 0
  was back within about 2 deg in 2 s on GPS velocity; the flow lane ran
  10-15 deg off for about 4 s, then within 1-5 deg of core 0 through the
  acro. log95's compass swung the same +15 deg at 2.6 m with no reset, and
  both recovered by 5-6 m. Not motor current: away from the ground the
  compensated compass error against the GSF does not follow current
  (+0.16 deg/A, correlation 0.03, over 1.5-54 A; +0.5-0.9 deg/A with the
  compensation removed). It is a disturbance near the take-off spot at its
  worst at 1.5-2.5 m, and EKF3's interim reset, which re-aligns on the
  first 0.5 m of climb, re-aligned into it.
  Superseded 2026-11-23 (log113 above): it is the motor current, through
  `COMPASS_MOT`. A body-frame error changes sign with heading, so a fit of
  heading error against current averages it away; fitted per body axis,
  this log's field follows current at -2.07, -1.30, +1.96 mG/A, and with
  the compensation removed its two anomaly messages do not fire in Replay.
- The range finder switched to long range at 5.0 m, back at 3.0 m and up
  again at 5.1 m in the first 4.5 s. The last switch held one reading for
  0.2 s, and none read No Data. "Flow recovery deferred" three times on
  range stale and once on a range step; no lockout reset.
- #34678: a fourth clean ACRO take-off (1973 Hz), no internal error.
  #34942 and #32471: no messages. #32473: Z bias -0.14 / -0.12 at arming,
  -0.13 / -0.10 in the acro, -0.10 / -0.08 at the end. #32768: the origin
  took the GPS altitude when its checks passed (17.5 s, 15 s before the
  GPS lane used it), and the GPS settled 1.35 m higher by arming, so the
  arm reset started the vehicle at +1.35 m.
- No clip, VibeZ p95 11, ESC.Err at most 0.05 % armed.

## 2026-11-13: the customer's flow quad on `b81f2132`, a pitch wobble in flow Loiter

The flow quad of 2026-11-10, now on the TBS_LUCID_H7 target and the
11-12 beta (`b81f2132`, refresh15 after topup2), boot 120. ALT_HOLD, then
69 s of Loiter at 1.2-2.4 m, probably indoors (a GPS fitted, no fix).
`LOG_REPLAY` 0, so no Replay. Reported: control oscillation in flow
Loiter.

- The oscillation is a pitch twitch at 2.5-9 Hz, in Loiter only: pitch
  rate 5.3 / 5.4 / 3.5 deg/s RMS in 2-4 / 4-7 / 7-12 Hz against 2.4 / 1.3
  / 0.7 in ALT_HOLD. It is already in the pitch demand, and the
  horizontal velocity PID's D term is the larger part of that demand in
  2-12 Hz.
- The D term reacts to 0.012-0.016 m/s RMS per band of forward velocity
  in the EKF, flat from 2 to 50 Hz and 3-5 times the lateral. The X
  accelerometer vibrates at 32 m/s^2 RMS at 200-212 Hz, the front
  motors' frequency (83 % of the X motor-line power). The EKF integrates
  the raw accel, so its velocity holds the IMU's real vibration velocity,
  and the 200 Hz main loop samples it: the front pair folds into 0-12 Hz.
  Integrating the flight's own batch samples and sampling them every
  5 ms predicts the measured forward and lateral noise above 4 Hz within
  about 20 %. The rest follows the accelerometer's clipping (800-1100 a
  minute).
- Not new and not the beta: log15 (11-10 entry, SmallFastDronev1 target)
  shows the same signature. The airframe's vibration roughly doubled
  between its stock flights and log15. Ruled out: the flow scale, and the
  flow's 13-15 ms lag behind its own gyro (real, but the forward noise is
  there in ALT_HOLD with the loop open).
- Not an angle P oscillation (`ATC_ANG_PIT_P` 15.2), though the inner
  loops amplify it. In Loiter the pitch rate demand is mostly the
  attitude target's own rate (4.6 against 1.1 deg/s RMS of angle P x
  error in 3-6 Hz). The attitude loop overshoots the same in both modes
  (pitch 1.70 at 8 Hz in ALT_HOLD, 1.76 in Loiter; rate damping 0.42).
  Roll is ringier (2.8-3.4 at 8 Hz, rate damping 0.28-0.37) and quiet,
  because nothing excites it.
- A 25-40 Hz band on roll and yaw (roll rate 0.35 deg/s RMS, the same in
  ALT_HOLD) is the same vibration folded into the attitude: the rear
  motors' 231-240 Hz roll vibration (67 deg/s RMS before the filters)
  sampled at 200 Hz lands at about 33 Hz, and the angle P turns it into
  rate demand. The batch gyro predicts the logged demand (roll 0.66
  against 0.62 deg/s, yaw 0.15 against 0.13). It is about 0.002 deg of
  motion, not the twitch. The flow carries no 33 Hz. The node's roll gyro
  reads 18 Hz content the FC's does not (coherence 0.15), consistent with
  the node folding the vibration at its frame rate. That leaves 0.15 m/s
  of fake lateral speed in the flow, but it does not reach the EKF
  velocity or the outputs.
- `SCHED_LOOP_RATE` 200 is the SmallFastDronev1 board default. Re-sampled
  at 400 Hz, the same accel data puts half as much into 4-12 Hz (0.0061
  against 0.0116-0.0153 m/s). On an airframe with the usual vibration
  (SFD-O4's VibeX about 6) the folded velocity is millimetres per second,
  so the default is only a problem with a rough airframe whose motors
  run near the loop rate.

Advice given: the vibration first (front props and motors, the FC
mounting), `SCHED_LOOP_RATE` 400, and `PSC_NE_VEL_D` lower only as a
stopgap; the accel filter and notches cannot help, as the EKF's delta
velocity bypasses both.

## 2026-11-13: SFD-O4 log95, refresh16 topup1's first flight

Build `59643f9f` (topup1's code, `3af5f41e1b`), boot 722. Outdoors on GPS
with the card's settings (`EK3_SRC_OPTIONS` 8, `EK3_OPTIONS` 94,
`EK3_FLOW_QMIN` 40, `LOIT_DRAG_COEF` 0.3, `ACC_ZBIAS_LEARN` 10 with
log89's 0.025 / 0.020 applied). Armed in Loiter at 63.4 s and disarmed by
the switch 0.6 s later, then armed in ACRO at 112.7 s: take-off at
116.6 s, 230 s of acro to about 32 m above the take-off point and 21 m/s
(median 13.3 m/s), then 72 s of Loiter on GPS to land at 418.0 s.

- Nothing refresh16 or topup1 changed ran. The flow lane (core 1)
  entered relative aiding on the ground at 2.1 s and stayed in it, so
  #35147's set at aiding start and topup1's record of the zeroed flow had
  nothing to act on; XKF7.FVC never stepped on either core. #35146 acts
  only on a set with no horizontal source, #32475 only in THROW. This
  flight is no evidence for any of them.
- Replay: topup1's Replay reproduces the flight to float rounding
  (position 7.6 um, velocity 1.9e-6 m/s, one 0.01 deg attitude step; Z
  bias, innovations, aiding mode, status and FVC identical), with the
  same 17 EKF messages. refresh15 after topup2's Replay (`b8e02d36bd`)
  gives byte-identical replayed cores, so refresh16 changes nothing in
  the estimator on this flight. The board's EKF, built with topup1's
  `-fno-math-errno` pragmas, matches SITL's to the same rounding as
  log94's did.
- Flow lane against the GPS lane: in acro a median 0.70 m/s (p95 2.3,
  max 3.4), 0.64 (1.5, 2.6) inside the range finder's range and 0.77
  (2.5, 3.4) above it; in the Loiter a median 0.24 and at most 0.75 m/s,
  at up to 10.8 m/s. As log90's acro (0.68 / 2.4 / 3.2) and better than
  log94's (1.40 / 3.8 / 6.4). Its position ended the acro 25.6 m from the
  GPS lane's and the flight 20.4 m; the two heights agreed within 0.1 m.
  One "flow recovery deferred, range stale" in the acro (271.6 s), as the
  range came back at 12 m after 2.4 s of No Data at 11.3 m; no lockout
  reset.
- The range finder switched to its long-range mode at 25 Hz 2.8 s after
  take-off, at 5 m, and back to short range 6 s before landing, with no
  gap in its readings at either switch (the throw quad's switch is to
  5 Hz and reads No Data for up to 1.5 s). In flight it read Good 58 % of
  the time, No Data 33 % and out of range high 9 %.
- #34678: a third clean ACRO take-off (rate thread at 1973 Hz); PM.InE
  and ErrL 0 throughout. #34942: no messages; the re-arm 49 s after the
  Loiter disarm was accepted. #32471: no message, as bit 0 is off.
- #32473: the Z accel bias read -0.12 on both cores at arming, -0.11 /
  -0.10 through the acro and -0.10 / -0.09 at the end of the Loiter. The
  IMU ran 9-10 C at power-up, 22 C at arming and 8-22 C in the acro.
- #32768: the origin took 117.34 m from the GPS when the EKF first used
  it (36.5 s), and the GPS then settled to 119.4-119.9 m, so the arm
  resets started the vehicle 2.27 m (first arm) and 2.15 m above the
  origin. As on log90 (-1.85 m), only the height above the origin is
  off.
- Both cores' yaw within a median 1.1-1.3 deg of DCM in flight (p95 under
  8 deg). No clip, VibeZ p95 9.4, ESC.Err at most 0.26 % armed (86-91 %
  in the first 7 s after power-up at 0 rpm, the ESCs starting).

Not exercised: the card's bench items (#35122's LED, #32401's pending
arm, #31274's motor test, #34630's floor) and the re-arm after a hard
landing.

## 2026-11-12: the TBS_LUCID_H7 throw quad, logs 15-16, topup1's throws, nine into VALT and Loiter

topup1's code (build `4da1f0c1`), boots 78 and 81. Settings as log14
(below) with `EK3_RNG_USE_SPD` 4. log15: six tosses into VALT
(`THROW_NEXTMODE` 29); log16: three into flow Loiter (5). Both replay to
float rounding through topup1's Replay.

What topup1 did:
- The flow velocity init ran on every throw whose EKF started flow
  aiding from none (XKF7.FVC +1 at each, the message hidden by
  `EK3_OPTIONS` bit 6): 3.6-7.1 m/s out at the switch, 0.6-2.0 m/s
  within 0.1-0.7 s. 1 s after the switch, 0.19-1.68 m/s against 1.71-6.82
  in refresh15's Replay on log15's throws 2-6, and 0.91 against 5.40 on
  log16's throw 1.
- The flow check held every Loiter hand-over until the flow agreed:
  "flow settling" then "Loiter waiting for position" (throw 1, +2.39 s
  from detection), "lost position" then "position regained" (throw 2,
  +1.66 s), "flow settling" then "position regained" (throw 3, +1.63 s),
  handed over 0.51, 0.43 and 0.83 m/s out. Loiter carried on 3.5, 2.8
  and 1.5 m by GPS, then held within 0.6-0.7 m for 8 s with the sticks
  centred (throw 1 for 1.5 s, until the pilot took pitch). Afterwards
  |EKF - GPS| had a median of 0.23-0.36 m/s, p95 0.67-1.08.
- The settle: no sink after the hand-over on log15's throws 3-6 or any
  of log16's, 0.73 m on log15's throw 2 (log13: 0.27-1.27 m). Hand-overs
  came 1.45-1.72 s after detection (log13: 0.85-1.30). The sink moved
  before the hand-over instead: the throw's height target was 0.65-1.0
  m above the vehicle at each Loiter hand-over, after it sank 0.5-0.8 m
  by the range finder in the throw's last second, and Loiter climbed
  1.3-2.1 m by the range finder, to 4.3 m on throw 1 with the EKF height
  up to 1.4 m behind it.
- No "yaw aligned to GPS velocity"; the in-flight compass alignments
  during uprighting moved the yaw target 4-14 deg, and no throw spun on
  one.

log15's throw 1 struck the ground. 16 s after the switch to set 3 at
the end of the GPS flight, the EKF was still in absolute aiding,
dead reckoning with its velocity timed out since 54.5 s, and reporting
a relative position. At the switch to set 2 the flow had not fused, so
the flow check had no innovations and passed: "Throw height achieved,
good position" 0.55 s after the switch, 1.08 s before the flow first
fused. The throw's position hold braked a 5.7 m/s toss at 22 deg of
roll with the velocity 2.3 m/s out, and 0.2 s later the IMU read 11-14
g and 1200 deg/s of yaw. The EKF put the vehicle at 1.5 m, climbing at
nearly zero; GPS put it 1.5 m below the release point falling at
1.5-2.8 m/s, the AGL KF at 0.4 m, and the range finder read No Data.
The recovery took the motors to 1926 and the vehicle to 7.7 m, and it
fell to 0.45 m before VALT caught it. When the flow did start, the EKF
fell back to relative aiding keeping its dead reckoned velocity, so
topup1's init did not run: it ran only from no aiding. log16's throw 1
took the same path but came 14.3 s after arming, and the EKF stopped
aiding 0.2 s before the throw was detected, so its init ran.

The height around the throws stayed wrong by 3-6 m against GPS on the
baro. On log15's throw 3 the init set the toss's true 5.8 m/s, the
range finder's speed gate (`EK3_RNG_USE_SPD` 4) then dropped it, and
the height was reset to a baro reading 3 m high (+2.9 m); in Replay
with the gate at 10 m/s, or with `EK3_SRC2_POSZ` 2, there is no jump.
Before every throw the range finder switched to its long-range mode at
5 Hz ("CAN[125] switched to long range rate: 5", about 0.7 s before
detection) and read No Data for up to 1.5 s, back to short range
0.5-2 s after, so the flow and the AGL KF lost the range just when the
throw needed it.

The flow scale read low on this flight, flow/ideal 0.84-0.87 fore-aft
(the calibration flight: 0.98), but the fits are weak (correlation 0.74
at the GPS lag that flight measured) on throws and carrying, so the
scalers stay as they are.

The dead reckoning itself was the fault. From arming in THROW on
THROW_SRC_INI's set, which has nothing to measure the horizontal
velocity, the EKF's velocity was over 1 m/s out 4-7 s after arming and
5-9 m/s out by 12-13 s on both first throws, held still in the hand
(GPS under 0.25 m/s). On log16's first throw the 15 s timeout fell at
the release: the velocity went from 11 m/s to zero and each core's
height stepped about 5 m up and back within 0.1 s.

Changed in topup2 for this (`REFRESH_NOTES.md`): a set with nothing to
measure the horizontal position or velocity stops aiding at once, so
every throw starts flow aiding from none; and the flow check fails
closed when the flow it rests on stops reporting. In Replay log15's
first throw has no position until the flow starts, then is under 1 m/s
after 2.17 s against 4.17; 352 of the 355 fleet logs are unchanged.

## 2026-11-12: SFD-O4 log94, topup1's first flight

Build `bcdd627e` (topup1's code, `bf7a3947f8`), boot 718. Outdoors on GPS
with `EK3_SRC_OPTIONS` 8 as on logs 89-90, now `ACC_ZBIAS_LEARN` 10, so
log89's saves are applied ("Hover Z-bias IMU0: 0.025", IMU1 0.020). ACRO
take-off at 44.2 s, 145 s of acro to 24 m and 22.4 m/s (median 14.2
m/s), then Loiter on GPS to land at 208.9 s.

- topup1's flow velocity at aiding start did not run. The flow lane
  (core 1) entered relative aiding on the ground at 2.2 s and stayed in
  it; XKF7.FVC stepped once, at 208.0 s, the #33484 lockout reset at
  touchdown as the range went out of range low, about 0.1 m/s as on
  log89. No throw. This flight is no evidence for topup1's changes.
- Replay: topup1's Replay reproduces the flight to float rounding
  (position 7.6 um, velocity 1e-6 m/s, AGL height 5e-7 m; attitude, Z
  bias, aiding mode, status and FVC identical). refresh15's Replay gives
  bit-identical EKF output, so topup1 changes nothing in the estimator
  on this flight.
- Flow lane against the GPS lane: in acro a median 1.40 m/s (p95 3.8, max
  6.4) inside the range finder's range and 1.43 (3.8, 4.9) above it; in
  the Loiter at most 0.89 m/s. Worse than log90's acro (0.68 / 2.4 / 3.2
  at up to 17.9 m/s) on a faster flight; the identical Replay rules out
  topup1. Four "flow recovery deferred, range stale" in the acro, three
  with the range reading 10-11 m and one at 15 m, no reset.
- #34678: a second clean ACRO take-off (rate thread at 1974 Hz), no
  internal error. #34942: no messages. #32471: no learning or message, as
  bit 0 is now off. The Z accel bias read -0.10/-0.09 at arming, held
  through the acro (#32473) and -0.08/-0.07 at the end of the Loiter.
- No clip, VibeZ p95 11.4, ESC.Err at most 0.14% armed.

## 2026-11-12: the TBS_LUCID_H7 throw quad, log14, the card's two settings on refresh15

refresh15's code (`66fe7b62`), not topup1, boot 74. Settings as log13
(below) with the two changes the card names: `EK3_SRC3_YAW` 1 and
`EK3_RNG_USE_HGT` 24 (switch in below 2.52 m, out above 3.6 m). Six
upward tosses into VALT, detected at 209.26, 256.05, 305.31, 369.73,
473.45 and 510.34 s and handed over 0.7-1.3 s later. Replays to float
rounding through refresh15's Replay (position 4 um, velocity 5e-7 m/s).

- `EK3_SRC3_YAW` 1: no "yaw aligned to GPS velocity". EKF yaw against
  DCM at the switch to set 2: -12, +11, -3, -6, -2 and +12 deg. On log13
  it was -178, +2, +77, -59 and -5, and after throws 1, 3 and 4 the
  vehicle turned 30, 74 and 53 deg at a commanded 207, 151 and 126 deg/s,
  not only on throw 1. On log14 no heading moved more than 12 deg in the
  3 s after the switch. Carried, EKF and DCM agreed within 6-16 deg
  (p95, level samples only).
- `EK3_RNG_USE_HGT` 24: VALT's height was under the switch-in height
  62-100% of the time on five throws (log13 at 6 met its 0.63 m only near
  the landings). The speed gate decided the rest: switching in needs the
  EKF's horizontal speed under 1 m/s (`EK3_RNG_USE_SPD` 2) and it
  switches out above 2. VALT does not hold position, and on throws 2-4
  it drifted at 2.7-2.9 m/s by GPS, the EKF agreeing, so the height
  stayed mostly on the baro. Where both gates held the EKF followed the
  range finder: throw 6 in 7 of 8 one-second windows, throws 1 and 5 in
  about half. `EK3_RNG_USE_SPD` 4 would cover that drift; not yet
  replayed.
- Neither setting touches the sink after the switch: 0 to 1.74 m by GPS
  in 3 s (log13: to 1.27 m). topup1's settle wait is for that.
- The ARK range finder stuck at No Data on the ground from 0.2 s after
  throw 3's landing (317.5 s) until the quad was lifted 33 s later,
  refusing an arm ("Rangefinder 1: No Data", 338.6 s). The same quad's
  setup flight did the same from boot to 46 s. Both recovered the moment
  the vehicle moved. `ARMING_OPTIONS` 9 hides the pre-arm text, so the
  operator saw only the yellow LED. Rebuilt for every disarmed spell,
  no other pre-arm check failed between throws: on-ground height error
  at most 0.75 m against 1.0, core yaw at most 10 deg against 20, no EKF
  fault, IMUs within 0.13 m/s/s. At every boot LOITER waits about 32 s
  for a GPS position.

## 2026-11-12: a TBS_LUCID_H7 throw quad, log13, five throws into VALT on refresh15

A TBS_LUCID_H7 quad (two IMUs, ARK Flow MR and its 15 m range finder on
DroneCAN, GPS, compass) on refresh15's code (`66fe7b62`), log13, boot 71.
`THROW_TYPE` 1, `THROW_ALT_DCSND` 0, `THROW_NEXTMODE` 29 (VALT),
`THROW_SRC_INI` 3 (no horizontal or yaw source while waiting),
`THROW_SRC_SET` 2 (flow), `THROW_YAW_TYPE` 1, `EK3_OPTIONS` 94,
`EK3_RNG_USE_HGT` 6. Five upward tosses by hand, the last a lob off a
raised platform that fell about 1.5 m below the hand before it was
caught. GPS is logged but not used by the flow set, so it is the
reference. Replays to float rounding through refresh15's Replay; no
internal error, no clipping.

The throw itself (#32475):
- Detected 0.245-0.250 s after release, at +1.6 to +3.6 m/s vertical;
  no false trigger in 10-18 s of carrying before each.
- Upright from 22-129 deg in 0.29-0.65 s, motors at most 1384.
- Yaw within 1-3 deg of its target on all five, the target within about
  5-35 deg of the GPS course after release.
- Source set 3 on entry ("stopped aiding"), set 2 at completion with
  relative aiding inside 5 ms; the two exits without a throw put the
  previous set back.
- `THROW_ALT_DCSND` 0 (topup4) took both branches: throws 1-4 were
  stopped where uprighting ended, above the release point, and the lob
  climbed back to its release point. None was flown down to the hand.
- topup1's hand-over to VALT without a position: all five went straight
  to VALT ("Throw height achieved"), 0.85-1.96 s after detection.

What went wrong:
- The flow set's height is the baro above 0.9 m, and this baro is poor.
  In level, slow VALT it wandered 0.55-0.92 m (std) against the range
  finder, on segments where GPS and the range finder agree to 0.16-0.27
  m, and just after the throws it moved metres. Throw 1: the baro fell
  4.5 m in under a second during the throw's final hold while GPS and
  the range finder stayed near 2.4 m; the EKF followed it to 0.02 m, and
  the vehicle was climbed to about 7 m (GPS +5 m) after the hand-over.
  Throw 2: the baro read 2-3 m high after the hand-over, the EKF rose
  from 1.19 to 1.85 m against VALT's 1.20 m target, and VALT took the
  vehicle down at about 1 m/s until the range finder read 0.00-0.01 m,
  under its 5 cm minimum, for about 0.4 s at 191.1-191.5 s: on or
  skimming the ground.
- Handed over at the top of the arc, the vehicle sank 0.6-1.3 m by GPS
  on throws 2-4. The throw's throttle there was 0.034-0.065 against a
  0.078 hover, from stopping the climb, and the EKF saw about 1 m/s less
  of the fall than GPS (throw 4: -0.9 against -1.9 m/s). The SITL test
  for topup4 held within 0.1 m in ALT_HOLD.
- Throw 1: set 3 has no yaw source and the vehicle is armed while
  carried, so the EKF reset its yaw to GPS velocity during the wind-up
  ("yaw aligned to GPS velocity", 145.25 s) and was 176 deg off (241
  against 65 deg DCM and 63 deg compass). The throw's yaw target had
  been taken before that and stayed right; the compass reset at the
  switch to set 2 then had the vehicle spin about 180 deg onto it, and
  the hand-over came 1.96 s after detection against 0.85-1.30 s on the
  others.
- The flow lane starts the switch at about zero horizontal velocity
  (constant position on set 3) while the toss carries 3-6 m/s. It
  stayed 3.5-6.2 m/s wrong until a #33484 lockout reset 0.5-2.8 s
  later; on throws 2-4 "flow recovery deferred, range step" held the
  reset back 1-2 s, the AGL KF still 1.1 m below the range finder after
  the tumble (throw 4). VALT has no horizontal control, so it changed
  nothing here; a throw into flow Loiter would have flown on it.

Replay with the flow set's height on the range finder (`EK3_SRC2_POSZ`
2): at throw 1's hand-over the EKF read 1.84 m against 2.8-3.1 m by the
range finder and GPS (flown: -0.01 m), and through throw 2's descent it
fell with the vehicle, 1.14 to -0.73 m, where the flown EKF rose. In
level VALT it wandered 0.17-0.39 m against the range finder on four
segments (flown 0.32-0.74 m) and 0.57 m on the first (0.53 m).
`EK3_RNG_USE_HGT` 50 helped less. Replay re-runs only the estimator, so
what VALT would then have flown is not shown.

Not exercised: #32473, #34941, the LED.

## 2026-11-12: SFD-O4 logs 89-90, topup6's last flights and refresh15's first

log89 reports `56d1905e`, which is not refresh15 but the beta before the
11-12 promote: topup6's code (`cc0af6427f`) with the three local non-GPS
position LED commits that refresh15 replaced with #35122. Its EKF differs
from refresh15's only in the order of its members. log90 reports
`c42bd1fb`, refresh15's head, whose code is `3e1a71309a`'s.

Outdoors with GPS (11-24 satellites), `EK3_SRC_OPTIONS` 8 (core 0 GPS,
core 1 flow), so the GPS lane is a reference beside the flow lane
throughout. `EK3_OPTIONS` 94, `LOIT_DRAG_COEF` 0.3, `LOIT_OPTIONS` 1,
`EK3_FLOW_QMIN` 40, `ACC_ZBIAS_LEARN` 9, `EK3_MAG_CAL` 7. log89 replays
through its own build and log90 through refresh15's, both to float
rounding (under 0.01 mm of position, nothing in attitude, Z accel bias or
AGL height), with the same EKF messages. Neither log has an internal
error or a clip; VibeZ p95 7.5, ESC.Err at most 0.33% armed. Both show
ESC.Err of 84-92% in the first 7 s after power-up at 0 rpm, which is the
ESCs starting.

log89, two flights:
- Flight 1 (armed 293-390 s): Loiter on GPS, source set 2 in the air at
  305 s, then 64 s of Loiter on the flow lane up to 6.4 m/s and 5.5 m,
  landed on flow. The flow lane's velocity stayed within 0.14 m/s of the
  GPS lane's (median; p95 0.39, max 0.83) and its position within about
  1.1 m. The switch moved yaw by under 0.5 deg.
- Flight 2 (armed 467-711 s): ACRO from the ground, 158 s up to 45 m and
  22.8 m/s, then Loiter on GPS at 20-30 m and down. Above the 15 m range
  finder the flow lane, not primary, read a median 1.6 m/s off the GPS
  lane in acro (p95 3.5, max 4.9) and up to 6.0 m/s off at 11-13 m/s in
  the Loiter, and its height went up to 2.75 m below the GPS lane's. That
  is flow above its range, as the boot message warns.

log90, one flight on refresh15: armed in ACRO at 293 s, 94 s of acro to
about 28 m and 17.9 m/s, then 19 s of Loiter on GPS to land. Mostly
inside the range finder's range, the flow lane stayed within a median
0.68 m/s of the GPS lane in acro (p95 2.4, max 3.2) and 0.21 m/s in the
Loiter (max 0.81).

- #34678, reworked (log90): an ACRO take-off with the rate thread at
  1973 Hz, the case it is for, raised no internal error. It is a race, so
  one take-off says little.
- #33484: two lockout resets, both on core 1 at a log89 touchdown as the
  range went out of range low (368.8 and 700.6 s), each moving the
  velocity about 0.1 m/s. None in the air on either log. "Flow recovery
  deferred, range stale" three times on log89 (two touchdowns, one in
  acro) and three times in log90's acro.
- #34941's timeout for a vehicle that is not flying (topup1, log89):
  handled disarmed at 45-96 deg from 158 to 217 s, the flow lane timed out
  and restarted five times. It stayed within 0.8 m/s of the GPS lane
  meanwhile, and at 0.05 m/s once set down. This is the carry the fix is
  for; not A/B'd.
- #32473: the Z accel bias held at -0.10/-0.09 through log89's 158 s of
  acro and -0.06/-0.05 through log90's 94 s. After acro, on GPS, it
  settled within 4-8 s with no runaway.
- #32471: log89's first flight (74 s) saved `INS_ACC_VRFB_Z` 0.0882 ->
  0.0255 and `INS_ACC2_VRFB_Z` 0.0750 -> 0.0214 with no message, against
  an EKF AZ of -0.07 at arming and -0.03 in the hover. Its second flight
  printed "not saved: not first flight", and log90, an ACRO take-off,
  "Hover Z-bias not learned: no steady hover". Bit 1 is off, so nothing
  was applied.
- The bias at arming follows the IMU temperature, which may be why the
  saved delta scatters (the 2026-10-30 hypothesis, from one airframe).
  With TCAL on both IMUs, log89's IMU ran from 6 C at power-up to 25 C on
  the ground before flight 1, 13-17 C in flight 1, 20 C before flight 2
  and 8 C in acro. The EKF's ground Z bias read -0.07 before flight 1 and
  -0.11 before flight 2. Saves on this airframe have ranged from -0.005
  to +0.055.
- #34942: no messages on either log. log89's re-arm after a soft landing
  (1.5 g, 0.5 m/s), without a reboot, was accepted; the re-arm after a
  hard landing is still owed.
- #32768: the arm reset sets the height to the GPS altitude less the
  origin's, so a vehicle on the ground starts where GPS puts it: -0.30
  and +0.44 m on log89, and -1.85 m on log90. There the origin took
  114.17 m from the GPS 17.6 s after power-up, while it was still
  settling; it read 112.3 m by arming. The altitude above sea level and
  above home are right; only the height above the origin (`CTUN.Alt`,
  `XKF1.PD`) starts away from zero.
- Smaller, not chased: after log89's second landing, within 4 m of the
  take-off spot with the baro level, core 0 read 1.2-1.6 m above the
  origin against 0.4 m at take-off; only core 1 reset its terrain from
  range (692.3 s), and it read 0.64 m. Core 0's "ground mag anomaly, yaw
  re-aligned" (log89 321.7 s, climbing through 1-2 m) took it from about
  4 deg below DCM to within about 2 deg.

Not exercised: #35122's LED (not visible in a log), #35039, #32401's
pending arm, #31274's motor test and #34630's floor.

## 2026-11-10: the T25 outdoors and the TD25 indoors with a broken range finder, `7b00f3b5`

Both flow only (MAVLink flow and range finder, no GPS or compass),
`EK3_OPTIONS` 92, baro height, `EK3_FLOW_QMIN` 60, `FS_EKF_ACTION` 4. All
three logs replay exactly.

The T25 on its second board (`00360049`), VALT and Loiter outdoors, 199 s:
clean. Range finder Good throughout, flow quality median 120. Loiter's
settled hold 0.05-0.11 m median from target; stops from 0.9-1.6 m/s in
0.8-1.0 s, 0.16 m past at most. Height 0.02-0.11 m rms from target. One
lockout reset in the air (#33484), right: Loiter entered at about 5 m/s, 1
m up, where `EK3_FLOW_MAX` 2.5 caps the measurable speed at 2.5 m/s; the
reset took 2.2 m/s and the flow agreed after it. The EKF height rose up to
1.95 m against the range while the baro warmed 39 -> 50 C, outdoors over
unknown ground, so baro creep is not separated from terrain.

The TD25 (`00480035`), two VALT flights indoors, 154 s and 170 s, with the
range finder compromised (operator report): it read 0 m (out of range low)
for 98% of flight 1 and was Good for only 41% of flight 2, with 0.019 m
Good readings while flying.
- Every time it was out about 5 s the EKF dropped its relative position
  and terrain height together, and the EKF failsafe followed ("EKF
  variance: position lost"): all of flight 1 from 42 s, and four times in
  flight 2. VALT needs no position, so the pilot saw no change; Loiter
  would have been refused.
- #33484: nine lockout resets in the air, none reaching the control
  (VALT). Seven scaled the flow by a near-zero AGL KF height (0.05-0.23 m
  from the 0 m and 0.019 m readings), taking the velocity to 0.1-0.6 m/s,
  4.99 -> 0.12 m/s at -12 deg pitch once. One at 507.74 s took 15.28 m/s
  from a single flow sample: the range had just come back (6.3 m after
  20 s at 0) and the AGL KF re-initialised to it in the same 0.1 s as the
  reset. After 5 s without a range the AGL KF restarts from the next
  sample and the reset's "range settled" check compares it with that same
  sample, so the first range after an outage passes every range gate; and
  the reset uses one flow sample however good the height. Fixed on the
  beta as refresh14 topup2 (`c3c24b9c7f`, `REFRESH_NOTES.md`): a reset
  now waits for three range samples in a row to confirm a restarted AGL
  KF, and replayed, this one is refused (#33484).
  The samples were the EKF's 50 ms polls, though, and this MAVLink range
  finder reports a reading as Good for 500 ms, so one isolated reading
  after an outage could still confirm its own restart in 320 ms (found
  by the review bot, 2026-11-11). Fixed on #33484 (`daaca832c4`) and on
  the beta as refresh14 topup6 (`35b31b96a7`): the DAL logs each range
  finder's reading time, and a sample from a reading already counted
  does not count again. BLK 03 replays unchanged.
  The resets on a near-zero height are not fixed: the readings were wrong
  but consistent.
- #33484's quality latch fired at 582.13 s (quality 57) and released in
  the air 2.4 s later.
- #34457's floor hold pinned the AGL KF to its floor in the air: at
  40.74 s in flight 1 its height snapped from 0.36 to 0.05 m while the
  sensor read 0 at 1-1.4 m, the known limit its comment states (a sensor
  returning zero on a lost return), and its coast stop held the AGL KF
  velocity at 0 meanwhile.
- A third log (boot 185, recorded before the two flights) was powered
  17.5 min and never armed; the EKF stayed sane.

## 2026-11-10: a customer's flow quad on `7b00f3b5`, five flights

A customer's SmallFastDronev1 quad: one IMU (so one EKF core), ARK Flow
with its range finder on DroneCAN, compass yaw, no GPS. Five flights on
the beta head `7b00f3b5`: logs 15 and 16 (ALT_HOLD, LOITER to 17.3 m,
FLOWHOLD), and three drops in THROW into VALT or LOITER (logs 18, 20,
22). The same airframe's stock 4.7.3-beta1 logs flew only STABILIZE and
ALT_HOLD, so there is no stock Loiter to compare with. Settings changed
between flights; `EK3_OPTIONS` 92, `EK3_RNG_USE_HGT` 10, `EK3_FLOW_GAIN_H`
12, `EK3_FLOW_QMIN` 0, `THROW_NEXTMODE` VALT.

Replay: log16 exact, log20 near-exact while armed (0.026 m/s). Logs 15,
18 and 22 diverge before arming and give no A/B: the logger dropped
80,000-166,000 messages while disarmed (ATTITUDE_FAST from log18, with SD
write stalls), and log15 has logging holes (`LOG_DISARMED` 0). The
flights themselves dropped nothing.

Worked as designed:
- #32475: drops detected 0.24-0.25 s after release; upright from up to
  137 deg in under 0.95 s; no motor saturation.
- #32270 VALT: climb rate 0.20 m/s rms against demand, height 0.08-0.12 m
  rms against target.
- #33359: range finder height below 1.5 m, handing back at 1.50-1.54 m
  and taking over at 0.97-1.03 m, steps 0.05-0.15 m; within 0.10 m rms of
  the range. Replay of log16 without it: takeoff height 0.92 m below the
  range.
- #33478: Replay with bit 4 off, climb-rate error against the range rate
  +0.30 -> -0.03 m/s (log20 VALT hover), +0.11 -> +0.02 (log16 descent);
  one window slightly worse (-0.01 -> -0.08).
- #34457 (floor held 0.10-0.13 m at all four touchdowns), #32232,
  #32768 (refused correctly at the hand-held throw arms), #32553, #34362,
  #34942 (reset at rest; a height-error pre-arm refusal while carried was
  right), #34057 (yaw within 0.5 deg of the compass on the ground).
- Above the range finder (log16, out of range high 251.8-265.0 s):
  #33585's flat-ground height tracked the range within 0.1-0.9 m and
  aiding held; #34380 flew 86.6 s above master's 9.5 m cap; #33569 scaled
  the gains exactly 12/h above 12 m.
- #33318: this airframe's drag fits 0.15-0.21 per m/s, so the 0.2 flown
  from log18 is right; the stops at 0.01 overran 0.15-0.40 m.
- Fast rates at 2 kHz with no drops, rate targets interpolated; #33366,
  #30841, #33990, #32238 as designed.

Problems in the code:
- #33484: on log22 the flow sensor stopped tracking in LOITER at 1.4 m
  (its speed fell from 2.2-2.6 to 0.2-0.5 m/s in one step at quality
  87-93, the lean unchanged) and five lockout resets in 2.4 s each set the
  correct ~2.7 m/s to the sensor's ~0. Each was followed by a 43-55 deg
  pitch, and the pilot disarmed in the air. The same on log20 (an
  all-zero frame) and log15 (an oscillation sample). `EK3_FLOW_QMIN`
  cannot catch a sensor that reports good quality.
- The throw's hand-off counted VALT as needing a position (the beta's own
  `Copter: let throw mode hand off to VALT`): with none after the drop on
  log20, it held level with no horizontal control for 1.7 s at 0.1-0.3 m,
  and would have stayed in THROW after 5 s.
- #34941, a hypothesis: carried at about 58 deg for 12 s on log20, flow
  was withheld without a timeout and the EKF dead-reckoned to 3.7 m/s;
  master would have timed out and restarted at zero.
- Smaller: a 5.39 m height drop onto a ground-effect baro in log20's
  crash landing (range lost with `touchdown_expected` clear; Replay
  reproduces it); log15's EKF following prop-wash baro to -8.4 m while on
  the ground with the props spinning, cleaned up by #34942; #33478's
  switch-on after a 1.4 s gap overshooting 0.47 m.

Not exercised: #32401, #31005, #34210, #34696, #32972, #32471, #34292,
#34120, #34251, #33879, #34456, #34543, #34363, #32514, #32397, #33568,
#34209, #34678.

Setup advice given: the flow sensor did not track in the later flights
(light or surface first); ARK Flow node dropouts of about 1.1 s;
`EK3_FLOW_MAX` 7.4 is above its range and the EKF caps flow at 4.2 rad/s
anyway; no compass motor compensation (a 23 deg yaw reset);
`INS_HNTC2_REF` 1 moved the second notch off its 172 Hz line;
ATTITUDE_FAST logging overruns the card.

Fixes, 2026-11-10, the first two on the beta as refresh14 topup1
(`8449cb6dcc`..`654ae03aa9`, `REFRESH_NOTES.md`):
- Throw into VALT: `nextmode_requires_position()` lists VALT with
  ALT_HOLD (local branch `fix1110/throw-valt`, `42353f7c05`, test
  `ThrowDropNoPositionNextModeVALT` `9dc9ebc818`). The test reproduces
  log20's "waiting for position" and "staying in throw" without it; all
  21 throw tests pass with it.
- #34941: the withheld time counts against the flow timeout only while
  `get_time_flying_ms()` says the vehicle flies (`fix1110/34941-beta`
  `9b76ccf4cb`, test `6feb2001ad`; on the PR as `fix1110/34941`
  `9609f96a0d`, test `2e71d2c61b`, both with `amend!` commits to
  autosquash). Replay of log20 confirms the carry: reverted, the lane
  times out at 102.3 s and keeps relative position, against 4.0 m/s and
  7 s without one as flown. It does not explain the "lost position":
  neither build had a position at 111.6 s. Logs 16, 61, 63, 65, 84, 87
  and 88 replay identically with the fix.
- #33484: no candidate survived the Replay set (logs A, B, C, SFD-O4 7,
  65 and 73, the T25's, logs 16 and 20 here). Deferring a reset while the
  gap grows faster than the accel bias allows removes the bad resets but
  lengthens the phantom logs' errors (log C: 1.5 to 8.0 s over 3 m/s).
  Not fixed; the narrow null-frame guard (log20's 124.1 s reset) and
  AC_PosControl absorbing velocity resets are the open options.
- Throw with THROW_ALT_DCSND 0 (found 2026-11-11): all three tosses were
  uprighted after the top of the climb at 3.2-3.8 m and flown 1.7-3.4 m
  back down to the release point before the hand-over, at up to 3.9 m/s,
  to 0.47 m above the ground on log18 and 0.13 m on log20. The release
  point is the EKF height when freefall began, which in the hand on log18
  was 1.8 m below the range finder's. Fixed on #32475 (`f4fcfb44ba`, test
  `3f8d1623ee`) and on the beta as refresh14 topup4 (`01f474c138`,
  `9d2cdae5a1`): with 0 the arrest starts from where uprighting ends and
  the height it stops at is held, never below the release point. SITL:
  handed over 1.5 m below a 5.9 m top against 2.9 m.

## 2026-11-08: the T25 on `7b00f3b5`, a flow quality latch indoors

The T25's first flight on refresh13 code: `7b00f3b5` is the beta head,
whose code is refresh13 topup1's (`896e11846d`). It flew on the T25's
first board (`002F003C`), not the second the card named, with
`EK3_RNG_USE_HGT` -1 and `BARO1_THST_SCALE` -207, indoors in dim light:
VALT 9.5-41.7 s, then VALT and a Loiter 56.2-332.6 s. Replay follows the
flown core to 0.000 throughout.

- Loiter held: target minus estimate with the sticks centred, median
  0.10 m, p95 0.36 m. VALT takeoffs 1.7-1.8 s. IMU0 VibeZ median 5.2
  against 20.7 on this board's 11-06 flight 06, no clips.
- `EK3_FLOW_QMIN` latch and EKF failsafe: flow quality 12-30 from 326 s,
  with the sensor reporting zero flow while the vehicle moved; at 331.63 s
  an axis lockout found quality 23, under `EK3_FLOW_QMIN` 60, aiding
  stopped, and the failsafe went to VALT at 332.58 s. Loiter was refused
  at 347.2 s and the vehicle landed at 353.7 s; the release, quality 66
  for 2 s, never came in the air. Replayed with `EK3_FLOW_QMIN` 0 the
  reset fires, the core keeps relative aiding, and its velocity is within
  0.03 m/s of the latched core's from 333.3 s on, so the latch cost 21 s
  of Loiter. Below quality 40 the flow did not follow the IMU (slope 0.19,
  correlation 0.13), so the setting stays.
- The flow measured poorly in this room at every quality: against the
  IMU, correlation 0.43 at quality 70-99, where the 11-06 flights read
  0.94-0.96. The light or the floor, not the code.
- Baro creep: the EKF height fell 1.2-1.5 m behind the range finder over
  the Loiter, at a steady 48 C and steady throttle, and the pilot lowered
  the target by about 1 m to hold height. The AGL KF stayed on the range
  (0.18 m rms).
- Relative aiding began at 20.0 s, 8.9 s after the first liftoff: the
  arm came 2.6 s after the EKF started, and of the flow start conditions
  only the gyro bias variance test was still open (from the source, by
  elimination). VALT needs no position.
- #34942: a re-arm 2.8 s after a soft landing, without a reboot, was
  accepted and flew. VD read -0.03 m/s at rest, so the reset at rest had
  nothing to do; the re-arm after a hard landing is still owed.
- #30841: ESC logged at 24.8 Hz armed, `ESC_TLM_LOG_RATE` 25. #31274:
  ESC.Err read 100 until the window filled, 1 s after the first arm, and
  at or below 1% after that.

## 2026-11-07: squash audit of SFD-O4 logs 73-88 and the T25 on topup9 and topup11

Which commits on top of Andy's PRs these flights ran, and so may fold into
the commit they fix (rule as on 10-31). Flights: SFD-O4 logs 73-83
(topup11 `52ec3c77`; 82-83 on topup12 code) and 84-88 (refresh13 topup1,
`896e11846d`); the T25 on topup9 (`a8487f0` 01-08) and topup11 (`52ec3c7`
01-06 and 08, the second board's `52ec3c77` 05-07). Evidence is a message,
event or log field only that path produces, or Replay of the as-flown
build with the change removed. Per-PR detail is in
`../ardupilot-pr-analysis/<PR>/README.md` under 2026-11-07.

| PR | Folded | Stays on top, and why |
|---|---|---|
| #34942 | the fusion-horizon wait into the reset at rest (log78; T25 topup11 02, the reset one sample later); the three gyro-bias-across-reset commits into one (T25 topup9 02 and 06, the forced resets); tests | the 2 m clip and the 5 s yaw-fusion store never ran; the yaw-reset retake flew but stays its own commit, as it calls the structure-only commit's function |
| #33478 | the settled-start rule and its doc into the step hold (logs 84-87: core 1's VFuse differs without it, velD against GPS 0.156 against 0.162 m/s rms on log84); tests | |
| #31274 | the 250-frame window into the percentage commit (exactly 0.400% armed on log80, log82 and T25 topup9 01) | the stale latch: no serial ESC telemetry, no 71.6 min log |
| #30841 | the doc into the logging commit (25 Hz on logs 84-88) | |
| #31005 | the fix into its base, the test fixup into the test: neither has flown (`FENCE_ENABLE` 0 everywhere) | |
| #34457, #33507 | test fixes; #33507 restacked | the fused floor flew and is verified, but folding it moves the structure commit: left for the merge squash |
| #34941, #32475, #32471, #32473 | test and doc folds; #32473 restacked | #32475's two fixes: no Throw; #32471's four first-flight fixes ran only the common path (Andy's call to fold them into the rule) |

Pushed 2026-11-07 in one atomic push to `andyp1per`, each with its old
head as the lease, every tree unchanged (backups `pre-squash/<PR>-1107`):
#34942 23 to 17, #33478 11 to 7, #31274 14 to 13, #30841 3 to 2, #31005 5
to 3, #34457 16 to 12, #33507 19 to 14, #34941 3 to 2, #32475 34 to 32,
#32471 68 to 65 and #32473 72 to 69. Commit messages on #34942, #32471,
#34457 and #31274 no longer name the airframes.

Not squashed: #32401 (under peterbarker's review; log86 ran `026ae77fc2`,
one "Arm:" line and no "PreArm:" copy), #32270 (`ee9dc05040` half flown;
the split is Andy's call), #33585 (`8bb9b58062` flown, its target not,
under rmackay9's review), #32972 (`13fe97b7ea` never ran: its one AID_NONE
entry was disarmed), #32514 and #34696 (their cases never occurred),
#34292 (no disarmed flow gap over 1 s), #34543 (no DCM fallback), #34630
(bench check 0d owed), #33359, #29000, #34210 and the rest.

#33484's other-axis gate (`6bbe92baae`), Replay of the T25's topup11
flights with it removed: on 03 it blocked a reset at touchdown (68.2 s),
and core 0 then ran from 0.54 to 2.42 m/s on the landed, then disarmed,
vehicle, 10.3 m by 75.5 s; without it 0.04-0.08 m/s. On 02 it delayed a
reset on the ground by 0.6 s (0.39 against 0.03 m/s). It has acted four
times on the T25, twice worse, both on the ground. It stays on top and
needs a fix or removal.

Replay does not reproduce the arm-pending bootstrap resets: T25 topup9
01, 02 and 05 diverge from them, so those windows are not evidence.

## 2026-11-07: SFD-O4 log88, an RTL on the flow lane flew away from home

Firmware as log84, boot 701, `LOIT_DRAG_COEF` still 0. Source set 2 by
switch at 135.7 s ("EKF3 lane switch 1") and never switched back, so core
1 on flow flew the Loiter at 162.7 s, the ACRO to 298.5 s and the RTL by
switch (RC8, mode reason 53) at 298.5 s. The battery failsafe at 300.5 s
read 19.76 V after 1101 mAh (warning only).

The RTL flew to core 1's home. At 298.5 s the vehicle was 63-67 m from
home, home bearing 101-107 deg (GPS, core 0); core 1 put it 108-110 m
away at 295-299 deg, its position 173 m off. RTL flew 290-294 deg at 30
m/s (`RTL_SPEED_MS` 0, so `WP_SPD` 40), core 1 read itself home at 303 s
with the vehicle 163 m from it, and it held there until the pilot took
over at 308.2 s. Heading and velocity followed core 1's position as
designed; the position was the error. Core 1's position error against
core 0: 26 m at 130 s (before the switch), 49 m at 160 s, 77 m at 220 s,
145 m at 265 s, 296 m at 280 s, 182 m at 295 s.

Mechanism, from logs 84, 87 and 88 and Replay of 87 and 88 (each
reproduces the flown cores exactly): EKF3 fuses no flow above 45 deg of
tilt (`DCM33FlowMin`, `AP_NavEKF3_OptFlowFusion.cpp:99`), so through
sustained ACRO the flow lane runs on the IMU alone, its innovations frozen
for up to 16 s. Its velocity error against core 0 grows while tilted and
shrinks while level:

| | over 45 deg | growth tilted | shrink level | mean error tilted / level |
|---|---|---|---|---|
| log84, 211-422 s | 107 of 211 s | +0.12 m/s per s | -0.09 m/s per s | 1.3 / 1.2 m/s |
| log87, 105-205 s | 68 of 100 s | +0.28 | -0.77 | 7.7 / 4.4 |
| log88, 136-299 s | 98 of 163 s | +0.12 | -0.11 | 4.1 / 2.4 |

The position integrates it. Ruled out by Replay, each moving core 1's
median velocity error by 3 % or less: the terrain-database flow height (`EK3_OPTIONS` 90
against 94), `EK3_FLOW_DELAY` 30, 50 and 70 against 10, and a throwaway
probe holding the flow gyro bias at zero or learning it only below 0.5
rad/s (the bias is learned against the delayed IMU rate, upstream too).
Ruled out by the log: yaw (rotating core 1's velocity by the yaw
difference leaves the error unchanged, correlation 0.11 and -0.29), and
dead reckoning (core 1 never set XKF4.SS bit 18, so `FS_DR_ENABLE` 2 did
not act; were it to on this lane, its RTL would go to the same wrong
home).

So an RTL, or any mode flying to home, on the flow lane after ACRO goes to
wherever the lane has drifted. Switch to source set 1 before it.


## 2026-11-07: SFD-O4 log87, ACRO with the flow lane primary

Firmware as log84, boot 699, `LOIT_DRAG_COEF` still 0 from log86. Armed by
switch at 92 s; ACRO, source set 2 by switch at 107.3 s ("EKF3 lane switch
1", core 1 on flow primary) and back to set 1 at 203.7 s, a Loiter on core
1 from 189.2 to 197.4 s, an RTL by switch (RC8, mode reason 53) from 253.2
to 273.9 s on core 0, landed in Loiter and disarmed by switch at 291.9 s.
Mostly 17-68 m up, above the 15 m range finder. The battery failsafe at
272.3 s (22.11 V, 1100 mAh) was the warning only.

- #34942: XKF1.VD -0.01/0.00 m/s at the arm, no refusal, no reset after
  the landing. No re-arm.
- #32471: no refusal messages; saved 0.090/0.076 (log86 saved 0.055/0.052,
  log85 0.004/0.002). `ACC_ZBIAS_LEARN` 9 learns without applying.
- #34457: XKFA.HAgl 0.05 m on both cores at the landing, disarmed at once.
- #34941: six stretches over 45 deg for 6.8-18.2 s, all with the range
  finder out of range. Core 1 stayed in relative aiding throughout, with no
  lockout reset (XKF7.FVC 0). Above 5 m/s its speed was a median 2.6 m/s
  from GPS (95th percentile 8.1, worst 10.7), mostly high, against 0.17 /
  0.74 / 2.15 for core 0; log84, flown lower, read 0.8 / 2.3 / 4.1.
- #34630: one "EKF3 IMU1 flow recovery deferred, range stale" at 290.9 s,
  at the touchdown, with no reset.
- Open: the Loiter on core 1 at 16-20 m did not hold. Entered from ACRO at
  15.5 m/s with core 1 135 m east of core 0, it slowed in 3 s, then with
  the sticks centred drifted west at about 1.5 m/s (GPS, core 0) for 5 s,
  7 m, until the pilot took over. Core 1 read 1.1-1.3 m/s north against
  0.2-0.4 from GPS, and its position moved south at 2 m/s against its own
  velocity, taking Loiter's target with it. Mechanism not established; it
  resembles log61's Loiter on the flow lane above the range finder
  (`../ardupilot-pr-analysis/33585/`). Replay of this log can show which
  fusion moved core 1's position.
  (Replay, the same day, at the flown code, which it reproduces exactly:
  the flow sensor measured the drift correctly, 0.5 s averages of raw
  flow within about 0.4 m/s of GPS in the body frame. Core 1 had no
  position fusion; its flow corrections moved its position, while its
  velocity kept an error built up before the Loiter, falling from 1.8 m/s
  at 191 s to 0.7 m/s at 197 s. That error came from the ACRO: see log88
  below for the mechanism, measured on both logs.)


## 2026-11-07: SFD-O4 logs 85-86, LOIT_DRAG_COEF 0.3 against 0 outdoors

Firmware as log84. Outdoors on GPS in Loiter, `LOIT_SPEED_MS` 15,
`LOIT_ANG_MAX` 45, `LOIT_BRK_DELAY` 0.3, one flight each: log85 at 0.3
(pack at 24.1-23.9 V), log86 at 0 (the same pack after it, 23.7-23.2 V).
Three hands-off releases from 10.7-12.6 m/s in each, nose first, two
eastbound and one westbound in each log, 5.8-8.8 s hands off. Along the
direction of motion, from PSCN/PSCE:

| | log85, 0.3 | log86, 0 | SITL, 0.3 / 0 |
|---|---|---|---|
| ahead of the target at the release | -0.22 to -0.39 m | +0.80 to +0.83 m | |
| most ahead of the target in the stop | 0.15-0.47 m | 1.25-1.65 m | |
| most backward speed after the stop, EKF / GPS | -0.01 to -0.06 / 0.00 m/s | -0.32 to -0.83 / -0.34 to -0.80 m/s | -0.00 / -0.36 m/s |
| back past the target | none | 0.56-0.79 m | |
| creep forward afterwards | none | 0.14-0.23 m/s for 3-5 s | |
| position at the end of the window | 0.08-0.15 m ahead | 0.23-0.41 m behind | |

At 0.3 the vehicle followed Loiter's desired speed down, under 0.3 m/s
2.4-3.3 s after the release, then settled onto the target over the next
2-3 s. At 0 it flew 0.4-0.6 m/s above the desired speed in the push, so
it was 0.8 m ahead of its target at the release; it stopped about 2 s
after the release while the desired speed was still 1 m/s, rolled back
past the target and crept forward again. That is the pattern SITL
predicts for 0. The eastbound roll-backs (0.76, 0.83 m/s) were larger
than the westbound (0.32); wind was not measured. Decision: keep 0.3.
log84's 1.6 m run past at 0.3 came on an entry into Loiter from ACRO,
not a release, and none of these releases repeats it.

- #32401, log86: the switch up at 28.6 s with no position gave "Arm: Need
  Position Estimate" once and "Arm pending"; the switch down at 29.7 s
  gave "Arm pending cancelled"; the switch up at 33.1 s, 0.45 s after the
  EKF started using GPS, armed at once. The 3 s repeat and the cancel by
  a GCS disarm were not exercised.
- #32471: saved 0.0038/0.0017 on log85 (armed 5.8 min after power-on)
  and 0.055/0.052 on log86 (armed 33 s after), with no refusal messages.
  `ACC_ZBIAS_LEARN` 9 learns without applying.
- #34942: one arm per boot, no refusals or resets. The re-arm after a
  landing is still owed.


## 2026-11-07: SFD-O4 log84, refresh13 topup1, an outdoor acro sortie

Firmware reporting `ea9c6ab5` (topup1's records commit, the same code as
`896e11846d`). One flight outdoors, core 0 on GPS and primary throughout,
core 1 on flow (`EK3_SRC_OPTIONS` 8): armed by switch in Loiter at 201 s,
211 s of ACRO up to 50 m and 27 m/s, Loiter from 422 s, landed at 451 s.
The card's settings were in: `LOIT_DRAG_COEF` 0.3, `LOIT_OPTIONS` 1,
`EK3_OPTIONS` 94, `ESC_TLM_LOG_RATE` 25; `EK3_FLOW_QMIN` was 40 and
`ACC_ZBIAS_LEARN` 9.

- #30841: ESC logged at 25.0 Hz per motor armed and 24.9 Hz over the
  whole log, disarmed included. Passed. ESC.Err in flight at most 0.24 %.
- #34942: XKF1.VD 0.00 m/s on both cores at the arm, no "height error"
  refusal and no reset at rest. One landing and no re-arm, so the re-arm
  case is still owed.
- #32471: "Hover Z-bias not learned: no steady hover", as expected for an
  acro flight.
- #34457: XKFA.HAgl held 0.05 m (core 0) and 0.1 m (core 1) on the ground
  after the landing. (Corrected the same day: 0.05 m on core 1 as well;
  the 0.1 was a once-a-second table's rounding.)
- Flow lane (#34941, #34630): core 1 stayed in relative aiding the whole
  flight, mostly above the 15 m range finder, with no lockout resets
  (XKF7.FVC 0) and no "stopped aiding". Two "flow recovery deferred, range
  stale" (303.6 s, 324.3 s) passed without a reset, and core 1 read within
  0-3 m/s of GPS at 10-27 m/s. (Corrected the same day: that was sampled
  once a second. At every GPS sample above 5 m/s core 1 was a median 0.8
  m/s from GPS, 95th percentile 2.3, worst 4.1, against 0.15 / 0.6 / 2.2
  for core 0 on GPS, which is the timing between the two.)
- The arm-time datum reset re-anchored to GPS: XKF1.PD went from 0.03 to
  -1.86 m, the GPS drift over 3 min on the ground (origin 119.64 m, GPS
  121.5 m at the arm), and the origin did not move. As designed (#32768).
- #33585's terrain anchor cannot run here: `EK3_OPTIONS` bit 2 makes
  `terrainAnchored()` false.
- #33318: no A/B. One hands-off stop at 0.3: entering Loiter from ACRO at
  7.7 m/s (422.1 s, sticks centred until 427.3 s), the vehicle ran 1.6 m
  past the Loiter target, stopped at 425 s, then slid back towards it at
  up to 0.37 m/s (EKF; GPS 0.2-0.26) until the pilot took over. SITL with
  the O4's drag predicts no roll-back at 0.3. One stop, entered from ACRO
  rather than released in Loiter, with no run at 0 to compare: it decides
  nothing. The 11 m/s stop at 432 s had stick inputs through it.


## 2026-11-06 (evening): T25 on a new flight controller, topup11 (52ec3c7)

TD moved the T25 to a second MicoAir743v2, freshly calibrated with
temperature calibration, and flew three logs on topup11 with the EKF on
IMU0 alone (`EK3_IMU_MASK` 1, `EK3_OPTIONS` 92): 05 a hover Z-bias learn
(ACC_ZBIAS_LEARN 3, STABILIZE then ALT_HOLD), 06 VALT for 74 s then Loiter
for 61 s, 07 five switches between Loiter and VALT. TD's report was very
positive.

- Vibration on IMU0 is a quarter of the old board's (VibeZ median 4-7
  against 21), and 05 learned and saved 0.023 m/s/s on its first flight
  against 0.056-0.066 on the old board: less vibration, less rectification.
  06 and 07 flew on it.
- No clipping in flight: 06's 10 clips and 07's 12 came at the touchdowns,
  each followed by one flow velocity reset on the ground. Flow quality
  never fell under 40 (medians 110-129). Loiter held within 0.30-0.32 m
  (95th percentile) with the sticks centred; the AGL KF height followed
  the range finder to 0.14-0.21 m rms.
- VALT's takeoff is faster than on the old board (stick up to 0.3 m:
  2.4 s on 06, 1.6 s on 07, against 4.1 s) but the cause is the same: in
  spool-up the thrust-compensated baro swings -3.4 m then +4.7 m with the
  quad on the floor, so on 06 (BARO1_THST_SCALE -175) the EKF climbed to
  2.2 m with the range at 0.29 m and VALT read a 1 m/s climb that was
  0.4 m/s. 07 (-205) lifted within a second. EK3_RNG_USE_HGT 6, which
  Replay showed fixing the old board's flight 06 takeoff, is not yet set.
- Replay with EK3_RNG_USE_HGT 6 (tier 1b; topup11 and refresh13 Replay
  agree, and both reproduce the flown core exactly without it). With
  RNGFND1_MAX 8 the range is the height source below 0.34-0.48 m, so only
  around takeoff and landing. EKF height minus range over the takeoff:
  1.52 -> 0.09 m rms on 06, 0.49 -> 0.02 on 05, 0.38 -> 0.21 on 07. The
  climb rate VALT reads at 06's liftoff drops from 0.6-0.9 m/s to
  0.24-0.31, against the range finder's 0.17-0.29. On 07 the switch back
  to baro at 0.48 m left the height 0.25 m low, from the baro offset
  learned during the spool-up swing; it then drifted with the baro.
  The landings showed no step. The hover stays on baro, so the creep and
  the thrust compensation offset remain (median height minus range in
  flight +0.63 -> +0.58 m on 06, +0.55 -> +0.21 on 07).
- Baro height creep in ALT_HOLD and Loiter, about 0.28 m in 20-24 s
  (range finder falling at constant EKF height); the baro calibration was
  learning (TCAL_ENABLED 2), and the new board's BARO1_THST_SCALE has not
  been calibrated.


## 2026-11-06: SFD-O4 logs 81-83, an ALT_HOLD creep and LOIT_DRAG_COEF indoors

### log81: the vehicle climbed 0.6 m while the flow core's height stood still

Firmware `52ec3c77` (topup11), a hover Z-bias learning flight
(ACC_ZBIAS_LEARN 11): about four minutes powered on the ground, then 55 s
of ALT_HOLD at 1-1.7 m. EK3_OPTIONS 94, EK3_ALT_M_NSE 1, EK3_RNG_USE_HGT 6
(baro height above 0.9 m), EK3_AGL_ABIAS_P 0.05. The pilot saw it creep up
by about 20 cm at a time.

From 272 to 309.5 s the throttle stick sat in the deadband and the flow
core (core 1, primary) held its height at 1.51-1.56 m against a 1.61 m
target, while the range finder rose from 1.14 to 1.76 m in steps, the baro
from 0.80 to 1.24 m and the GPS core from 0.70 to 1.43 m. The flow core read
a 0.05-0.09 m/s climb throughout (the vehicle's own, from the range finder,
about 0.015 m/s), with a standing -0.45 to -0.74 m baro innovation. Its
vertical velocity came from EK3_OPTIONS bit 4 (#33478, the AGL KF's velocity
fused as velD; innovation -0.01), and the AGL KF's velocity ran 0.04 m/s
(up to 0.09) above the rate of its own height.

Replay (topup11 Replay, core 1 identical to the flight), flow core height
minus range finder over 272-309 s, tier 1b:

| build | drift | flow core climb, mean | AGL KF velocity error, mean |
|---|---|---|---|
| as flown | -0.49 m | 0.065 m/s | +0.041 m/s |
| EK3_AGL_ABIAS_P 0.3 | -0.54 m | 0.047 m/s | +0.012 m/s |
| EK3_OPTIONS 78 (bit 4 off) | -0.04 m | 0.121 m/s | not fused |

With the velD fusion the flow core is far more sure of its height (std 0.084
m against 0.233 m without, vertical velocity 0.029 against 0.082 m/s), so the
baro at 1 m noise moves it about a seventh as much; the velocity it trusts
is a few cm/s off, so the height cannot follow the vehicle, and ALT_HOLD,
holding that height, lets it climb. The AGL KF's accel-bias state only starts
learning at liftoff (from 0, std 1.0), claims 0.017 within 12 s, and then
moves another 0.1 m/s/s. Faster bias tracking halves its velocity error but
not the drift: the overconfidence, not the AGL KF's error, is the cause. This
is #33478's open covariance issue in flight. Turning bit 4 off removes the
creep but leaves the vertical velocity 0.1 m/s off; not recommended without a
test. Why the climb came in steps is not explained.

The IMUs warmed about 6 degC on the ground (to 40-41 degC) and cooled 12 degC in the
hover (40 to 28 degC by 310 s), and both cores' accel Z bias moved by about
0.07 m/s/s with it, the same with bit 4 off (TCAL covers 4-70 degC). That
is the bias the AGL KF was chasing, and likely why the learner's saved value
swings between first flights (here IMU0 -0.002 -> 0.013, IMU1 0.013 ->
-0.002): it samples a bias still moving. Not proven.

### logs 82-83: LOIT_DRAG_COEF 0 against 0.3 indoors

Firmware reporting `9b6b564a` (topup12 code), LOIT_OPTIONS 1,
LOIT_BRK_DELAY 0.3, daylight, ACC_ZBIAS_LEARN 9. Flow against the drag
reference 0.75-0.81 (log82) and 0.79-0.88 (log83); range medians 0.99 and
1.29 m.

| | log82, 0 | log83, 0.3 |
|---|---|---|
| peak speed / desired, median | 0.99 (15 pulses) | 1.04 (14) |
| releases with 3 s or more hands off | 3, from 1.5-1.9 m/s: roll-back +0.03, +0.00, -0.07 m/s | 1, from 0.5 m/s: -0.09 m/s |
| target minus position after a release, median of means | +0.15 m | +0.06 m |
| releases running past the target | 4 of 13 | 3 of 12 |

No difference that these speeds can show, and nothing worse: with 0.3 the
vehicle stopped and stayed, no creep forward. log82's longest stop, from 1.5
m/s, ran 0.11 m past its target and settled 1.62 m from the release (about
1.1 m per m/s at LOIT_BRK_DELAY 0.3). Still too few long hands-off
releases. The outdoor test at 8-10 m/s decides it.


## 2026-11-06: SFD-O4 logs 79-80, the #33318 A/B in daylight

Firmware `52ec3c77` (topup11), indoors in daylight, the topup11 card's pack
1. log79 `LOIT_OPTIONS 1` (#33318 on), log80 `LOIT_OPTIONS 65` (#33318
off, the drag back in the feed-forward as 4.7 has it), one boot each,
LOIT_SPEED_MS 15, LOIT_ANG_MAX 45, LOIT_BRK_DELAY 1. Both flown the same
way: short pitch pulses (0.2-0.5 s, about a third of full stick) every 2-2.5
s, back and forth along one line, peak speeds 1-1.7 m/s, at 0.75-0.85 m
(log79) and 0.8-1.2 m (log80), not the card's 1.5 m and 3 s pushes.

The flow saw the floor: against the rotor-drag reference it read 0.72-0.85
of the speed on both (the two regressions bracket it, correlation 0.94),
against 0.44-0.58 on log73's flicks at dusk at about the same height
(0.48 against the IMU). Loiter held.

| | log79, 1 (#33318 on) | log80, 65 (#33318 off) | SITL, 1 / 65 |
|---|---|---|---|
| peak speed / desired, median of 19-20 pulses | 1.06 (0.92-1.17) | 1.11 (0.94-1.23) | 1.08 / 1.44 |
| roll-back after the longest hands-off release | -0.07 m/s (21 s hands off) | -0.14 m/s (with a +80 us counter nudge) | -0.08 / -0.40 m/s |
| target minus position along the motion, 2 s after a release, mean | +0.10 m (18 releases) | -0.00 m (10) | - |
| releases running past the target | 5 of 18 | 4 of 10 | - |

So with the drag back in the feed-forward the O4 runs about 0.1 m further
ahead of its target as it stops, the direction SITL predicts, but at these
speeds the difference is a tenth of SITL's and neither flight pulls back.
At these settings Loiter's drag model (g tan(LOIT_ANG_MAX) v / LOIT_SPEED_MS,
0.65 m/s/s per m/s) has about twice the O4's drag (0.28-0.37 from 2 to 10
m/s, log63's GPS lane, wind not separated), which shrinks the difference
#33318 makes. The pilot saw no pull-back on either flight and a long forward
drift after each release on both: the commanded stop (desired velocity
decaying on the modelled drag alone for LOIT_BRK_DELAY's 1 s, then the
brake), followed within 0.35 m, and about a third longer in reality than
the EKF's, as the EKF's speed reads 0.76-0.77 of it here. Decision: keep
#33318 (LOIT_OPTIONS 1); the A/B that matters is at speed (`FIELD_PLAN.md`).

The learner saved on both (each a new boot): log79 IMU0 0.029 -> 0.039,
IMU1 0.019 -> 0.040; log80 0.039 -> -0.002, 0.040 -> 0.013. Across the
three first flights of 11-05/06, IMU0 saved -0.002 to 0.039, a spread the
size of the correction; each flight held only about 7 s of steady hover
before the pulses.


## 2026-11-06: T25 on topup11 (52ec3c7), two ceiling strikes on IMU1

TD flew five logs on topup11 with the EKF moved to IMU1 for the first time
(01-02: INS_USE 0 with EK3_IMU_MASK 1, which runs core 0 on IMU1's accel
and gyro; 03-04: INS_USE 1, EK3_IMU_MASK 2; 05: mask 3, core 0 primary
throughout) and INS_FAST_SAMPLE changed from 1 to 2. Every earlier T25 log
ran the EKF on IMU0. 02 and 04 climbed into the garage ceiling; 03's
ALT_HOLD wandered; 05 flew normally.

Cause: IMU1 is a BMI270 (IMU0 a BMI088), and its accel reads the Z
specific force low by an amount set by motor RPM: about 0 below 24k, 0.3
to 1.0 m/s/s at 26k, 3 to 7 at 28k, 8 to 11 at 30-34k, paired sample by
sample against IMU0, which agrees with the range finder. On the ground
they agree within 0.03. The curve is the same in the 11-03 (722d77b) and
topup9 logs, where nothing flew on IMU1, so it is the sensor, not this
week's firmware; its logged VibeZ stays at 2-3 while IMU0 reads 20-28,
so the vibration figure does not show it. Hover sits at the knee (24-26k),
so any climb makes IMU1 read less lift, the EKF sees sinking and the
height controller adds throttle: positive feedback. 02 (VALT, 35.5 s):
throttle 0.64, IMU0 -16.3, IMU1 -8.9 m/s/s, into the ceiling. 04: an ACRO
punch at 62 s gave the IMU1 EKF a 5.5 m/s false descent, it rejected its
height measurements and believed itself 36 m below the floor for 8 s,
and ALT_HOLD at 71.4 s climbed on that. The learner's IMU1 values (0.010,
0.176, 0.120, 0.199) are this curve sampled at each flight's hover RPM;
IMU0's (0.066, against 0.062 and 0.056 on topup9) are consistent.

Firmware ruled out by Replay (topup9 `a8487f0` and topup11 builds):

- topup11 reproduces the flights exactly; topup9 on the same IMU1 data is
  as wrong (height against the range finder 4.69/1.69/8.98 m rms on
  02/03/04, against 4.58/1.69/8.90). On 02 the two IMU1 EKFs take
  opposite wrong paths from the failed first takeoff (baro thrust swing
  of +-4 m on the floor), so topup11 fuses the AGL velD at 28.5 s (test
  ratio 0.35) where topup9 rejects it (1.3-1.8). Not a new failure.
- On IMU0 (EK3_IMU_MASK 1 forced) the same flights hold: 03 0.22 m rms,
  04 1.27 m, identical on both builds.
- 01-02 logged no IMU0 Replay data (INS_USE 0), so their IMU0 feed was
  rebuilt from the 200 Hz IMU messages (filtered accel and gyro, a log
  rewriter), which on 03/04 follows the real
  IMU0 Replay to 0.07 m
  rms. On IMU0, 01 holds 0.21 m against 0.45 as flown, and 02 0.28 m
  against 1.28 from the second takeoff to the strike (24-37 s): IMU0 sees
  the climb into the ceiling (VD -4.6 m/s at 36.75 s) where IMU1 read a
  descent (+1.1). 02's failed first takeoff reads 1.8-2.4 m on the floor
  on IMU0 as well: that one is the baro, not the accel.
- TD's topup9 IMU0 flights 02-08 through topup11: same or better (05
  worst -5.1 to +0.9 m, 06 -3.3 to -1.1 m, the topup10 touchdown fix).

Open, not new: on 04's IMU0 Replay, after the drop at 62 s the AGL step
hold (#33478, since 10-08) kept velD out for 7 s with baro (2 m noise)
alone, and a 1 m/s velocity error grew a 3 m height error. Only reached
here because IMU1 had already thrown the vehicle about.
Measured 2026-11-06 (`../ardupilot-pr-analysis/33478/README.md`): IMU0
clipped in the ACRO punch and the hold started on the velocity error that
followed, not on a terrain step; by 64.25 s the error was past the AGL
velD gate, so ending the hold early would not have fused it. Without the
hold 04 reads 0.71 m rms against 1.27, but the SFD-O4 terrain-edge flights
lose what the hold bought (log40 0.32 -> 0.82 m, log44 0.43 -> 0.98 m).
Counting a step only from a settled innovation (under 0.25 m, or after a
range gap) keeps those and fixes 04, at half the hold's benefit on log37:
`505ecae715`, pushed to #33478 on 2026-11-06, and on the beta as topup13
(`c21c1d917c`).

Back to the T25's working setup: INS_USE 1, EK3_IMU_MASK 1,
INS_FAST_SAMPLE 1, INS_ACC2_VRFB_Z 0, INS_ACC_VRFB_Z 0.066 kept,
ACC_ZBIAS_LEARN 10. Plots, tables and the IMU0 rebuild are in the
private analysis repo.

Flight 06 (boot 168), back on IMU0 with those settings (INS_ACC2_VRFB_Z
left at 0.199, unused with EK3_IMU_MASK 1): VALT, Loiter, VALT, Loiter,
VALT, 175 s armed, flew well. Loiter held 0.1-0.2 m with the sticks
centred; no clipping (IMU0 VibeZ median 20).

- VALT sat on the floor for about 3 s after the stick went up. At
  spool-up the thrust-compensated baro swung to -5.9 m and then +3.6 to
  +4.1 m with the quad on the floor (BARO1_THST_SCALE -205, set in hover,
  over-corrects there). takeoff_expected only limits baro-low innovations,
  so the EKF climbed to 3.3-3.8 m with the range at 0.04-0.20 m and VALT
  held 0.40 throttle until the baro came back. Same as flight 02's first
  takeoff. Replay with EK3_RNG_USE_HGT 6, the range finder as the height
  source below about 0.5 m as SFD-O4 flies: takeoff 1.73 -> 0.06 m rms
  against the range, the whole flight 0.54 -> 0.37 m; it only acts below
  about 0.34 m, so the hover is unchanged.
- Dim light, second Loiter: OF.Qual fell below 60 at 163 s and to 12-18 at
  171-176 s. Flow against the IMU: quality 70 and up slope 1.0-1.14,
  correlation 0.86-0.97; 40-49 correlation 0.26; under 40 none.
  EK3_FLOW_QMIN only gates lockout recovery, so that flow was still fused.
  Loiter held with the sticks centred at quality 42-58 (error under
  0.15 m) and lost track under full pitch at quality 14-37 (position error
  1.2 m) before the pilot switched to VALT at 175.0 s. The sensor in the
  dark, as on SFD-O4 logs 73-77.
- The step hold, flown: two holds, at 98.8 s (range -0.31 m) and 114.3 s
  (+0.43 m), both from a settled innovation (0.02 m); EKF height within
  0.05 m through each. The settled-start rule keeps both.


## 2026-11-05: SFD-O4 log78, the topup11 card's landing hops

Firmware `52ec3c77` (topup11), indoors after dark, one boot: a 0.8 s arm
without take-off, then four hops in ALT_HOLD to about 1-2 m, each ended by
a full-rate descent to the floor (1.1-1.9 m/s at touchdown, 6.5-7.7 g peak
`IMU.AccZ`), disarm, and a re-arm 2.4-3.1 s later. Flow lane primary
(`EK3_SRC_OPTIONS` 8), `EK3_OPTIONS` 94, `ACC_ZBIAS_LEARN` 11,
`BRD_IDLE_STATS` 1. The card's pack 2, which also covers the refresh12
card's item 1 (two take-offs in one boot) and item 5 (re-arm after a
landing).

| PR | Status |
|---|---|
| #34457 / #33507 fused floor | Flown, passed. On the ground after every landing the range finder read 0-0.04 m (out of range low), so the floor path held the AGL KF: `XKFA.HAgl` 0.05-0.20 m on both cores until the next arm (card: within about 0.3 m; SITL without it 2.5 m) |
| #34942 reset at rest | Flown, ran twice. After hops 2 and 4 the main filters still carried 0.99-1.01 and 0.50-0.52 m/s of descent on the floor (PD sinking 0.7 m on core 0); "vertical velocity reset at rest" took `XKF1.VD` to 0.00 0.1 s after each disarm, on both cores after hop 2 and core 0 after hop 4. No "height error" refusal on any re-arm |
| #33366, #31274 | Four take-offs in one boot, none held ("Takeoff blocked" or "ESC RPM or errors out of range"); `ESC.Err` at most 0.02-0.03% on every motor |
| #32471 first-flight rule | Hop 1 saved (`INS_ACC_VRFB_Z` 0.0256 -> 0.0292, IMU1 0.0147 -> 0.0188) after an 11 s flight; hops 2-4 "Hover Z-bias not saved: not first flight" |
| #32553 | "terrain offset reopened after takeoff" at every take-off |
| #33484 | "flow recovery deferred, range stale" just before two touchdowns, as on the October flights |

The compass's in-flight "ground mag anomaly" re-alignment fired again during
hop 1, as on log73 (the compass reads 15-25 deg off near the take-off
spot). The other topup6-11 changes did not
run: no forced EKF reset, no EKF accel bias reset, no flow lane loss of
aiding at touchdown.


## 2026-11-05: SFD-O4 logs 73-77, indoor Loiter drift: the flow sensor cannot see the floor at night

Firmware `52ec3c77` (topup11). log73 is the topup11 indoor card's pack 1
flight 1 (`LOIT_OPTIONS` 1, `EK3_FLOW_QMIN` 40, flow lane primary), flown
at 15:57 GMT; log74 to log77 are props-off hand carries after dark, on
the same semi-glossy floor under the room's overhead lights.
The full record is in the private analysis repo.

log73: Loiter at 0.9 m held to about 0.1 m until a 0.2 s backward flick at
166.7 s; after it the vehicle kept going the way it was released and would
not hold, landed at 174.5 s. The cause is the measurement, not the code.
Against rotor drag (body-X specific force, slope calibrated on log63's GPS
lane) the flow read 0.44-0.58 of the fore-aft speed through the flicks, and
0.48 against the IMU.

The hand carries measure it directly, against a strapdown of IMU0's Replay
deltas between still points (pass lengths 3.5-6.1 m, the pilot's "about
5 m"). Looking straight down at the floor the flow read 0.08-0.37 at 0.8 m,
erratic and sometimes backwards, and 0.38-0.68 at 1.7 m. Rolled about 35 deg
(log75) it read 0.74-0.91; with the node's IR LED taped over (log76) it was
unchanged (0.08, 0.15). With two rugs on the line (log77, LED on, level,
0.8 m) it read 0.77-0.96 over the plain cream rug on both passes, in both
directions, and around zero over the red patterned rug and the floor. Flow
quality looked normal throughout (110-183). The same floor read 0.88 in
June daylight (log276, this building); outdoors this sensor reads 1.02
(log63). So it is the floor at night: a semi-gloss finish with little
texture of its own, whose reflections the sensor tracks once daylight no
longer lights the floor (inferred). Indoor flow at night needs a plain matte
mat under the flying area.

Ruled out on log73, by Replay unless stated: the in-flight "ground mag
anomaly" yaw reset (18.5 deg at 167.1 s; the compass is 15-25 deg off about
1.3 m from the take-off spot) and the compass altogether, `EK3_FLOW_QMIN` 0
(identical output), `EK3_FLOW_DELAY` 40-120, `EK3_OPTIONS` bits 3 and 4,
`EK3_FLOW_M_NSE` 0.15, either IMU; no clipping; loop, fast-rate, CAN and
flow message timing as in June and October; node gyro against the FC 0.97-0.99.

| PR | Status |
|---|---|
| #32471 first-flight rule | Saved at the disarm (`INS_ACC_VRFB_Z` 0.0301 -> 0.0256, IMU1 0.0244 -> 0.0147), no "not saved": the flight after a 0.9 s arm without take-off, 121 s after the EKF started |
| #34942 | Two arms, no "height error" refusal, no reset at rest |
| #33318 / `LOIT_OPTIONS` bit 6 A/B | Not readable: flicks, not the card's held stick, and the flow under-read. Re-fly in daylight |
| #34457 fused floor | Not exercised: disarmed at touchdown |


## 2026-10-31: squash audit of logs 66-71 and the T25 on 0cb49e7d

Which commits on top of Andy's PRs these flights ran, and so may fold into
the commit they fix. Evidence is a message, event or log field only that
path produces, or Replay with the change removed against the as-flown build
(refresh12 `f93bd10a6f`; for the T25, Replay rebuilt at `0cb49e7dfb`). Full
tables in `../ardupilot-pr-analysis/squash-audit-2026-10-31/`. Nothing
squashed yet.

| PR | May fold now | Stays on top, and why |
|---|---|---|
| #34942 | `2a52c965e2` into G `21a8e3a683` (neither ran) | static yaw fix `dc76e048a6`: commit 5 flew (core 1 yaw moves 0.14-0.29 deg at every boot without it), the fix needs a flight with no yaw source |
| #32471 | `a7fdc4d09b`, `7e0882eb10` into `f1b61c9cf8` (flown with apply, log63 and 67-71); two runs of tests | `01227784b6`, `19206748ae`, `3973add04c` never ran; v3 flew but cannot move below `01227784b6` |
| #32473 | nothing; bit 3 and `968ea7d7e5` flew (variance at its floor at every armed acro exit) | still stacked on #32471 from before v3: restack, one rerere'd conflict |
| #29000 | `fcc3339b2b` into `4cc85b68cf` (fix flown: one "rate set" at boot, two without; base needs tcal) | |
| #31274 | ESC_Telem fixes into `cb66e83fde`, motor test fixes into `a9ae4cdc82`, docs, tests | the four DShot commits until the bot's blocker is fixed; SIM_ESC_ERR_RATE and the AP_Motors helper stay separate |
| #34210 | all: nothing in it has flown (`LAND_FS_OPTIONS` 0 everywhere) | |
| #33484 | `fab41a7cf9` acted once (T25 ft3 130.22 s, a later sample), not shown better: Andy's call | `e0e4a38f57`: no PX4Flow airframe flies |
| #34380 | `4c3f1a7724` flew and held core 1's HAGL on the range at 17 m in log69 (0.05 m without); its lines are #33585's | target is #33585's `0b7027979e`, or it stays its own commit |
| #34543 | `78aa029352` into `cbda421ea8` (every OSD frame, no stall); test fixups | DCM fix `a2f1de5edd` never ran |
| #34630 | its 10-30 fixes fold freely (no display commit confirmed) | `17ead03a5e` if bench check 0d showed the floor only at 94 |
| #34292 | Rover pair `244d608769`+`b43ace7296`, Rover test fixup | rest-reading clear `19b9e2bd9a` never acted |
| #34696, #32514, #33359, #32475, #32270 | test fixups only (#32475's 25 test commits among themselves) | restore never fired (T25 pitch rests 25 us off trim, outside `RC2_DZ`); spool-down count never ran; odometry half unflown; no Throw since the 10-30 fixes; `ee9dc05040` half flown |

Squashed and pushed the same evening (`applied.lock` at `1626f01266`): #34942
10 to 9, #32471 50 to 44, #32473 restacked 50 to 48, #34543 14 to 12, #34630
37 to 33, #34292 27 to 25, #29000 3 to 2, #34210 6 to 3, #31274 30 to 13 and
#32475 54 to 28, every tree unchanged but #32473's restack. #32471's two apply
fixes folded into the flown commits that introduce what they call, not into
`f1b61c9cf8`, whose early successors would not build. The your-call items
(#33484's gate, #34380's target, splitting #32270's commit, #34630's
`17ead03a5e`) were left on top.

Nothing on top, or nothing flown to fold: #34941, #34456, #34457, #33507,
#33478, #33585, #33568, #34851, #34933 and the rest. Corrections: the
range-reads-too-low hold of #34457 never engaged in 12 logs, so log65's
landed floor was held by its other commits; `bf1ea90b4e`'s message needs
the boot yaw shift added.

## 2026-10-31: SFD-O4 logs 66-71, the refresh12 card

Firmware `ea8cef60` (the card commit, same code as `f93bd10a`), one flight
per boot (STAT_BOOTCNT 651-658; 652 and 657 have no log, LOG_DISARMED 2 on
USB, probably the bench). The beta's Replay follows logs 66 and 68-71 on
both cores to 1e-7. log67 diverges at 29.87 s, yaw 1.7 deg and VD 0.08 m/s:
see the bootstrap reset below.

Bench. 0a (#29000): "rate set to 2007Hz" once at boot in every log, RTDT
1973 Hz armed as in logs 63-65; passed. 0b (#31274): no motor test in these
logs. Armed, ESC.Err stayed at or below 0.9% on every motor except log70's
hard acro (1.85, 1.54 and 1.82% on motors 1, 3 and 4 at 340-370 s). At
boot all four read 75-99% from 4.9 to 5.6 s, alike on every motor and log;
log65 read 97-99% for 3 s. The takeoff gate reads it only armed.
(Corrected the same day: that contrast says nothing about #31274. log65's
build carries the same #31274 code, builds without its DShot fixes (log57,
log59) show the same 0.7 s, and log65's 3 s comes from its ESC telemetry
starting 2 s later.) 0c
(#32238, `ESC_CALIBRATION 9`): every log starts at 3.07 s against 5.10 s in
logs 63 and 65, 2.0 s sooner; passed. 0d (#34630): not in the logs;
`EK3_FLOW_QMIN` is still 60.

Item 1 (#33366), log66: the first two armings (36-256 s) were held, "Takeoff
blocked: CPU overload" every 2 s, until `TKOFF_CPU_AVG` was raised by hand
from 3 to 80, 90 and 95. Nobody set 3: the boot dump reads 3 against a
default of 95. `ParametersG2::var_info2` index 30 held `VALT_POS_EXPO`
(also a float) on the June builds, 4.7-beta, 4.7-beta6 and 4.7.0, until
the 4.7.1 rebase moved it to 29 with no "30 was" marker. This board still
held that value, and `40c9fdd94b` (2026-10-30) put `TKOFF_CPU_AVG` on 30 as
free. Upstream builds are not affected. At 95 the third arming took off;
armed load read 92.3-93.9% average, 1-3% under the limit, and 85-89%
disarmed. The warning also runs while disarmed, as upstream's does. Only
one takeoff per boot, so the two-takeoff check was not flown;
`BRD_IDLE_STATS` was 1, so no PM2. The "peak" is the highest of a smoothed
load and can read 0.1% under the window average (92.6/92.5%).

The same scan of shipped tables finds one older float-on-float reuse, live
since 4.7.1: var_info2 29 was `THROW_YAW_DEG` on those June builds and is
`VALT_POS_EXPO` now (this board reads 0). Indices 41-46 and 48-58 have
held nothing on any branch.

Item 2 (#32471 v3), log66 (`ACC_ZBIAS_LEARN 9`, 68 s hover): saved
-0.0053/-0.0076. XKF2.AZ read -0.030 at arming and -0.039/-0.034 over the
last 3 s of hover, so it saved end minus arming, as v3 intends (AZ logs at
0.01). Passed. The next three flights saved +0.020 to +0.030 instead.
log66 armed with the least negative ground AZ of the six (-0.03, against
-0.04 to -0.07), and the delta takes up the ground bias's spread from boot
to boot. That is a hypothesis from one airframe.

Item 3, log67 (11) applied pack 1's -0.005/-0.008, so its flight hardly
tests the apply. The height against the range finder is the rms over 2-20 s
after liftoff, cores 0/1. This measure reads log63 flight 1 as 0.15/0.83 m,
not the 0.14/1.10 recorded above, which took core 1 differently. log66 (no
apply) read 0.18/0.73, log67 0.11/0.43 and log68 (applying 0.025/0.022)
0.17/0.42. The AZ swing within 20 s read 0.02/0.03, 0.04/0.05 and
0.03/0.03, so pack 2 swung more than pack 1 and failed that check. Replay
with RISK.VRFBZ patched, same sensor data:

| Flight, correction | Core 0 | Core 1 | AZ swing |
|---|---|---|---|
| log68, as flown (0.025/0.022) | 0.17 m | 0.42 m | 0.03/0.03 |
| log68, none | 0.18 m | 0.59 m | 0.05/0.05 |
| log67, as flown (-0.005/-0.008) | 0.11 m | 0.43 m | 0.04/0.05 |
| log67, log68's value (0.025/0.022) | 0.08 m | 0.30 m | 0.01/0.03 |
| log71 (bit 2), as flown (0.030/0.024) | 0.18 m | 0.44 m | 0.08/0.12 |
| log71 (bit 2), none | 0.19 m | 0.47 m | 0.06/0.10 |

v3's learned value takes 0.13-0.17 m off core 1 and halves the swing. Core 0
barely moves. With bit 2 the swing comes from the release at arming, as the
log63 replay at 15 showed, and the correction makes little difference.

Item 4 (#34941), logs 69 and 70, flow on core 1 (log69 GPS-primary, log70
flow-primary): 18 stretches over 45 deg lasting more than 5 s, up to 31 s,
at 10-25 m/s. Neither log has a "stopped aiding" or "started relative
aiding" in flight (log65 had six pairs), and core 1's speed was never
zeroed. Where the range was good (log70 162-167 s and 217-222 s, 9.5-14 m)
it stayed within 1-3 m/s of GPS. Above the range finder it read up to 14
m/s high (log69 129-136 s, 13-35 m), which is flow scale error. Passed.
log70 also flew #34630's stale-range deferral: "flow recovery deferred,
range stale" at 228.24 s, with core 1 6-7 m/s high and no range. Once the
range returned at 230 s it converged within 2 s without a reset. Core 1
also took three lockout resets, unannounced as `EK3_OPTIONS` bit 6 quiets
them: XKF7.FVC at log68 77.57 s, log69 181.27 s and log70 287.57 s.

Item 5 (#34942): 8 arms, with no "height error" refusal and no reset at
rest after any of the six landings. VD at arm read 0.00-0.01 m/s. Every
flight ended in a power cycle, so no re-arm after a landing was flown.
Item 6: no Throw.

Item 7, log71, flown at 15 (learn and apply as well as bit 2, not the
card's 12) and on a boot log, not a restarted one, so the restart case was
not flown. REV3 16 at boot and 17 at arming, AZ 0.00 at arming, Replay
matches, and no height error. It saved -0.042/-0.039, the whole hover bias,
so a return to 11 needs log69's 0.030/0.024 put back.

Arm pending (#32401), log67: 5 s after the switch (`ARMING_PEND_TIM 5`), still with
no position, it reset both EKF cores at 29.87 s ("Arm pending: EKF bootstrap
reset"). The GPS checks were already passing (XKF4.GPS 0). The EKF first
uses GPS about 30 s after it initialises (34.4-35.9 s on the other boots),
and the reset restarted that wait: GPS at 59.56 s, 24 s late. The reset is
not a DAL event, so Replay cannot follow it. Upstream's
`InitialiseFilterBootstrap()` (41744c884d) has the same gap, but compiles it
out by default.

## 2026-10-30: SFD-O4 logs 64-65, takeoff blocked, lockouts and landed hold

Firmware `52b1d36f`, `ACC_ZBIAS_LEARN 11` still.

log64 could not take off: "Takeoff blocked: CPU overload" every 2 s through
two armings, at an average of 84-92%. The check (`342a8bdfd8`, upstream in
4.7 and unchanged on master) blocks on average over 95% or peak over 99.5%,
and the peak is the highest roughly 1 s load since boot: sysperf.c sets it
at initialisation only. One busy second anywhere in the session blocks
takeoff until reboot, and the message reports the average, not the peak
that blocked (ARCH-2). The peak is not logged, so what spiked is unknown;
this boot also had a radio failsafe and turtle mode before arming. Main
loop load (PM) matched logs 61-65. `BRD_IDLE_STATS 0` turns the check off
at once, as `use_idle_stats()` reads it live; a reboot clears the peak.

(Corrected the same day: the peak-since-boot account above is wrong. The
log does carry the figures, in the `@SYS/threads.txt` copies the logger
writes after each arming: LOAD 0.0% PEAK 0.0% at the first arming of every
boot, then 87.3% / 99.5% at log64's second. Measurement does not start at
boot, because `main_loop()` tests `BRD_IDLE_STATS` before the parameters
load; the logger's first read after arming starts it, and the first few
samples after that start tripped the 99.5% peak. Later reads leave it
frozen: the average stayed at exactly 87.4%. So the radio failsafe and
turtle mode played no part. Open PR #33366 fixes the measurement and the
check, and is in `prs.txt`; see
`../ardupilot-pr-analysis/pending-takeoff-load-peak/`.)

log65, card items 3 and 1 (acro to 56 m, range finder good 25% of it, 48%
over 45 deg of tilt; GPS lane primary, flow on core 1 throughout):

- #34630/#33484: the first lockouts provoked in flight. Core 1 reset three
  times (XKF7.FVC 0 to 3, FVU never set), range good at 9-14 m, tilt
  33-44 deg, quality 126-159. Each repaired a lane already wrong: 4.7 to
  18.9 m/s at 63.6 s (GPS 18.1), 0.1 to 20.7 at 83.2 s (GPS 18.5), 1.7 to
  16.1 at 132.5 s (GPS 18.9), and all within 1 m/s a second later. The
  deferral at 91.9 s ("range stale") held off with core 1 2.5 m/s high,
  converging in 2 s.
- The near-zero speeds those resets repaired came from log61's mechanism:
  six aiding drops, each after up to 5 s over 45 deg, zeroed core 1's
  velocity (18.9 to 0.3 m/s at 51.4 s, GPS 18.7). Without a lockout reset
  to re-anchor it, core 1 stayed wrong for 8 s or more (113.4 s: 4-8 m/s
  against 16-25). The lockout reset needs the range finder, which is why
  log65 recovered and log61, above range, did not.
- #34457, card item 1: 23 s armed on the ground after landing. Both cores'
  AGL KF held the 0.05 m floor throughout (core 0 0.53 at touchdown). The
  main filters read -0.2 m/s on the ground, under the 0.25 m/s coast
  stop log39 defeated. Passed. The main filters' terrain height read 0.4-1.8
  m below the ground there (range out of range low), not the AGL KF's.

## 2026-10-30: SFD-O4 logs 62-63, hover Z-bias packs and full-stick flow Loiter

Firmware `52b1d36f`, GPS lane (core 0) for both hovers, LOITER at 2-3 m.

#32471, card item 2. log62 (`ACC_ZBIAS_LEARN 9`, learn only, 58 s hover)
saved -0.029/-0.035 against XKF2.AZ at the end of the hover of
-0.020/-0.026: the code saves the total bias, not the card's "end minus
arming" (-0.050 at arming, so that would be +0.03). log63 flight 1 (11,
learn and apply, 65 s) failed all three of the card's checks: AZ swung
0.06/0.07 after takeoff against 0.04, and the EKF height against the range
finder over the first 20 s was 0.14/1.10 m rms against 0.04/0.64 m. Baro
stayed within 0.2 m of the range finder in both, so core 1 (no GPS VZ) was
following its own vertical estimate.

Why: the saved total includes the ground bias, and with bit 2 clear the
EKF has learned this boot's ground bias into its state while disarmed.
Nothing offsets the state when the correction switches on at arming, so the
ground bias is counted twice (ARCH-7). The residual then has to climb by
about the previous flight's ground bias (-0.05 in log62; it climbed
0.06/0.07). Replay of log63 flight 1 with RISK.VRFBZ patched, same sensor
data (reproduces C=0/1 exactly):

| Correction | Core 0 height err, 2-20 s rms | Core 1 | Core 1 AZ swing |
|---|---|---|---|
| saved total, as flown (-0.029/-0.035) | 0.14 m | 1.10 m | 0.07 |
| none | 0.12 m | 0.65 m | 0.04 |
| saved total with bit 2 (15; REV3 16/17 inserted) | 0.33 m | 0.75 m | 0.10 |
| vibration part only, from log62 (+0.021/+0.015) | 0.11 m | 0.54 m | 0.03 |

Applying the total with bit 2 clear is worse than applying nothing.
#32471's record predicts that: its "Store the motors-on delta" row puts the
double count on bit 2 and rejects storing the delta for fleet compatibility,
so pack 2 should have flown 15. Replayed as 15 the double count is gone (AZ
0.00 at arm), but the release at arm restores the bias variance and the bias
swings to +0.06/+0.09 after liftoff; core 0 is worse than with no
correction. The delta is best on this flight: the first real-flight evidence
against that row, which stands until decided. Fly 9 until a pack at 15 has
flown. The saved total also moved 0.025 between two consecutive flights
(log63: -0.018 then -0.044), as large as the vibration offset itself.
(Corrected the same day: this said "fly 9 until #32471 saves the vibration
part", written before the record's rejected row was read.)

#33568, card item 4 (log63 flight 2, flow lane, `LOIT_SPEED_MS 15`): five
full-stick pushes of 0.5-1.6 s at 3-6 m reached 9.9 m/s. The flow speed cap
there is 20-36 m/s ((`EK3_FLOW_MAX` - 1) x height), so it never bound; it
binds only below `LOIT_SPEED_MS` / 6.4, 2.3 m. Not tested. What it did show:
core 1 tracked GPS within 0.5-1 m/s throughout. Along each push direction
the velocity never went negative after release, but stick came back 1.1-3.0
s later with the vehicle still at 0.85 m/s or more, so no stop completed
hands-off. #33318 did not run (`LOIT_OPTIONS 1`, its bit 1 clear); this was
Loiter with #33639. (Corrected the same day: this credited #33318 with "no
lurch back".)
#34457: 6 s armed after landing, core 1's AGL KF held 0.12 m.

## 2026-10-30: SFD-O4 log61, Loiter on the flow lane did not stop

Firmware `52b1d36f`, GPS on core 0 and flow on core 1 (`EK3_SRC_OPTIONS 8`,
`EK3_OPTIONS 94`). Source set 2 was selected disarmed at 136.7 s, so core 1
was primary for the whole acro sortie: up to 40 m, above the 15 m range
finder for most of it, and over 45 deg of tilt for 32% of the flight.
Loiter at 255.8 s, at 26 m and 13 m/s, held a 32 deg lean and sped up to
14.5 m/s; the pilot went back to acro at 260.1 s and to source set 1 at
268.5 s. Loiter on GPS at 278.5 s stopped from 10.5 m/s in 1.8 s.

Why Loiter did not stop: core 1 read 0.3-0.9 m/s. Loiter seeds its velocity
I term from the current lean (6 m/s/s east), saw no motion, and kept the
lean as if holding against wind (PIDE.I 6.0 rising to 8.9).

Why core 1 read zero (Replay reproduces core 1 to 0.1 m/s):

- 215.7-220.6 s over 45 deg of tilt, so no flow was fused; the IMU carried
  the velocity (17.9 against GPS 18.3 m/s at 220 s).
- 220.5 s: the 5 s flow timeout took core 1 to AID_NONE and straight back
  to AID_RELATIVE, which zeroes horizontal velocity (upstream; #33568 keeps
  it only for absolute to relative). 18.8 to 0.8 m/s at 19 m/s true, with
  4.5 s more over 45 deg. Again at 235.3 and 240.3 s, with runaways to
  37-48 m/s between. Core 1 ended 200-340 m from GPS.
- AP_Terrain looks SRTM up at the primary's position, here core 1's, and
  200-340 m off it found ground 25-35 m higher (RTER 25-35 m, 0-8 m
  before). With bit 2 the flow fusion scaled by `-PD - RTER`, below zero
  and clamped to the floor, so fusion drove the velocity to zero. This is
  the collapse #33585's record leaves open; a relative lane's position is
  not a location (ARCH-16).

Replay A/B, core 1 at 254-260 s against GPS 13-14.5 m/s: as flown 0.3-3.9;
bit 2 off (#33585's anchor, following the database's shape at the drifted
position) 4.5-6.8; RTER stripped from the log (flat ground only) 20-30. All
three identical from 222 to 234 s: no terrain setting gives a usable
velocity once the lane has been reset.

| PR | Status |
|---|---|
| #34456 | Worked: set 2 moved the primary to core 1 (136.7 s), set 1 back to core 0 in flight (268.5 s). |
| #33585, bit 2 | Ran above range throughout. Bit 2 bypasses the anchor; see the A/B above. |
| #33569 | Active: nav gain scaler about 0.48 on core 1 at 25 m. No bearing on a zero velocity. |
| #33318, #33639 | Loiter on GPS stopped from 10.5 m/s in 1.8 s, no overshoot. #33318 itself did not run: `LOIT_OPTIONS 1` leaves its bit 1 clear (corrected the same day). |
| #33568 | Not exercised: GPS never lost on core 0. |
| #33484, #34630 | Not provoked: XKF7.FVC 0 on both cores. |
| #34543, #34630 OSD | Ran, but core 1 reported itself healthy throughout (XKF4.SS unchanged, SV and SP 0), so nothing could flag it. What was drawn needs the pilot. |
| #33478, #33507 | AGL KF valid 68% of samples, velD fused under 1%. Not exercised. |
| #34457 | Disarmed 1.4 s after landing; AGL KF held 0.07-0.08 m on both cores with RFND out of range low. Card item 1 still needs 10 s armed on the ground. |
| #32768 | Arming stepped both cores' height 2.9 m (origin 41 s, armed 154 s). Hands off. |
| #32553 | "terrain offset reopened after takeoff" on both cores at 160.7 s. |
| #32471, `7ab6409ca3` | `ACC_ZBIAS_LEARN 8`: armed releases leaving acro at 255.8 and 278.5 s ran the new path. AZ moved at most 0.02 m/s/s (0.07 on core 1 at 278.5). No A/B yet. |
| #31274, DShot error counting | Ran all flight on bdshot: ESC.Err max 0.03-0.16% per output. |
| #32238, `16fe775812` | `BRD_FAST_BOOT 1` with `ESC_CALIBRATION 0`: the ESC calibration startup check waits for the radio again. 9 skips it. |
| #32514 | Source set change in flight at 268.5 s; no EKF failsafe. |
| #34210, #34696, #32475, #32270, #34678 | Not exercised. |


## 2026-10-30: squash audit of SFD-O4 logs 54-59 and the T25/TD25 flights

Which held-back commits these flights ran: SFD-O4 log54 (`0e2c9772`), 55-57
(`6d754361`) and 58-59 (`59386e92`); Tae's T25 on `5b70a271` and twice on
`308a7e73`, and TD25 on `0e2c9772`. Evidence is a message or event only the
changed path produces, or a Replay A/B through the beta at `6307d4d424`
with the change removed (log54-59).

| PR | Change | Status |
|---|---|---|
| #33484 | range step deferral and its speed form | Flown: "flow recovery deferred, range step", only printed when the speed-error test says the range has not settled, at 176.89 s in TD25's operational flight and 123.03 s in the T25 runaway's crash. Squashed. |
| #33484 | reset only on a sample the other axis passed | Ran at three resets (log57 core 1 941.4 s, T25 122.4 and 124.0 s); Replay without it identical on all three logs. Stays on top. |
| #34630 | quiet reset messages, lane reset flag | Flown: the three resets counted in `XKF7.FVC` with `EK3_OPTIONS` bit 6 and no message. Nothing to squash: the PR had not flown, so these are features, not fixes on flown commits. |
| #34543, #34630 | OSD lane items, flow signal strength, QMIN floor | Ran every frame on both vehicles (`OSD_TYPE` 5, `OSD1_EKFn_EN` 1; QMIN 60 on the T25). What was drawn is not in the log: needs the pilots. |
| #33359 | the four flow-axis gates | Changed the decision in flight: all-axes-pass in log57 (644.2-644.4, 941.2-941.6 s) and log58 (200.4-200.6 s), the hidden-speed test in log56 (149.4 s), the stamp ordering in log56 and log57; the first gate never. With all four removed the flow lane's height moves up to 0.10 m in log57 (GPS lane primary), identical elsewhere. Not squashed: three of the four also change the body odometry path, which no flight has run. |
| #34380 | flat-ground return on fused range readings | Replay without it identical on log54-59. Not flown. |
| #34457/#33507 | floor hold when the range reads too low | Replay without it identical on log54-59: never engaged. Not flown. |
| #34696 | restore waits for a position | No EKF failsafe cleared in flight: the T25's cleared after disarm, log54's after touchdown cancelled the restore. |
| #32514 | failsafe count held through spool-down | No failsafe began during a spool-down. |
| #34292 | rest reading cleared after 1 s without flow | No flow gap over 1 s in any log. |
| #32270 | VALT offset snap and loop-rate blend (`ee9dc05040`) | The blend runs in every 200 Hz VALT flight; the snap needs a held offset or surface tracking. One commit, half flown. |
| #34851, #34933 | | Flown (log58/59 Replay; the T25 on `308a7e73`); nothing on top. |


## 2026-10-08: refresh11 log44, flight card item 1 again (#33478 step hold)

Firmware `4fc73825` (topup12). Replays exactly. The log40 sortie over the
~0.7 m step: four edge crossings, landed on top. Core 1 (flow lane, fusing
the AGL KF velocity) against core 0, with the hold and in a Replay without
it:

| Edge | Core 1 - core 0, hold | Without the hold |
|---|---|---|
| Off, 88.6 s (6-8 s after) | +0.33 m | +0.99 to +1.33 m |
| Back on top, 110.3 s | +0.63 m peak | +1.36 m |
| Off, 122.4 s | within 0.12 m | +0.79 to +1.16 m |
| Back on top, 132.0 s | -0.13 to -0.32 m | +0.30 to +0.71 m |

Landed: core 1 +0.05 m from its height after arming, against +0.41 m
without the hold (core 0 +0.26 m both ways, its baro drift). XKFA.VFuse
paused after each edge and resumed. #33478's step hold: validated. Arming
stepped both cores' height -1.66 m on the ground (#32768's arm datum, as on
log42; hands off).

## 2026-10-08: #34457 floor behaviour, logs 31-44

All fourteen logs carry #34457's floor commits. Armed on the ground before
takeoff the AGL KF height stayed within 0.02 m of its floor on every log.
After touchdown it held within 0.07 m except log39 core 1, where the main
filter believed it was climbing at 0.3-0.57 m/s on the ground after an acro
sortie, so the coast stop (which leaves anything faster than 0.25 m/s to
the IMU) never fired and the AGL KF height coasted 0.28 -> 1.8 m. Fixed on
fix2/34457 (not yet flown or in the beta): with the range last read near
the floor and reading too low for 1 s, an AGL KF height 0.3 m above that
reading is held on the floor. Replay: log39 held at the floor, the other
13 logs unchanged. log38's 0.14 m is a real hop.

## 2026-10-08: refresh11 logs 41-43, flight card items 2, 3 and 5

Firmware `9d8e8053`. All three replay exactly. No failsafes, EKF errors or
uncommanded lane switches.

| PR | Status |
|---|---|
| #34380 | Validated (log41, card 2). The flow lane climbed from 4 to 35 m at 2.5 m/s, through 9.5 m without being held, and relative position stayed valid. Back into range at 169 s both cores' HAGL stepped 1.3 m in one sample: upstream EKF3's terrain reset after a 5 s range gap, correcting the baro height drift built up out of reach, after which HAGL agreed with the range. Not a defect of this PR or #33585. |
| #33568 | Validated (log42, card 3, two flights). Aiding went to mode 2 10 s after each switch to flow (the designed fallback time) and back to 0 within 0.2 s of returning to GPS. Both climbs passed 9.5 m, and there was no limit cycle at 25 m or above. Not shown: the flow speed cap, which never became the binding limit. Flow tracking at 29-33 m was poor (5.3 m of GPS movement seen as 2.4 m, and 8.5 m seen against 1.1 m). |
| #34630 | Not provoked (log43, card 5). 62 deg of tilt and 6.7 rad/s of flow at 2-6 m, but flow quality stayed above 144 and no lockout reset happened in flight. The one reset was at touchdown. |
| #32768 | Seen, not acted on (hands off): at the second arm of log42 the height stepped -3.4 m on the ground, the GPS altitude's drift since boot. Height above home was unaffected. |

## 2026-10-08: #33478 step hold, from log40

Replay of log40 found core 1's 0.9 m climb off the edge came from #33478:
the AGL KF absorbs a range step over 3-5 s with its velocity 0.2-0.3 m/s
wrong, and core 1 fused that as velD. fix/33478 holds the AGL KF velocity
out of velD for 5 s after a step, only while a real height source outside
ground effect is trusted. Replay of 12 flights (velD error, m/s): log40
0.089 -> 0.046, log29 0.107 -> 0.043, log30 0.097 -> 0.055, log34
0.085 -> 0.036, log39 0.232 -> 0.086, log32 0.116 -> 0.266 (fusion held
off over its 61 samples), the rest unchanged. Log40's core 1 stays within
0.03 m of fusion off at the edge and lands at +0.25 m against +0.36 m. Not
yet flown: card item 1.

## 2026-10-08: refresh11 log40, flight card item 1 (#33359 step-up)

Firmware `9d8e8053`, `EK3_OPTIONS 94`, `EK3_RNG_USE_HGT 6`, core 0 (GPS)
primary throughout. Replays exactly. One sortie over a ~0.7 m step with two
excursions over the lower ground. Touchdown is measured against the altitude
before takeoff, so 0 is right.

| Replay | core 0 | core 1 |
|---|---|---|
| as flown | -0.16 m | +0.36 m |
| #33359 fix removed | -0.57 m | +0.01 m |
| `EK3_OPTIONS` bit 4 off (#33478) | -0.16 m | -0.21 m |
| fix removed, bit 4 off | -0.57 m | -0.69 m |

| PR | Status |
|---|---|
| #33359 | Helps. The third crossing reset core 0's offset ("IMU0 terrain offset reset from range") and the switch-in step was 0.15 m against 0.55 m without the fix. The second crossing did not reset: the disagreement was 0.23 m, under the 0.3 m threshold, and both cores stepped down about 0.27 m, the same with and without the fix. A 0.2 m threshold lands at +0.10/0.00 m (bit 4 off); 0.15 m overshoots to +0.26/+0.20 m. The residual is baro drift over the excursion, which the offset inherits either way, so the threshold is unchanged on one flight. Hand-back to baro off the edge was clean (core 0 within 0.11 m). |
| #33478 | Problem. Off the edge, core 1 (flow lane) fused the AGL KF velocity as velD and climbed at 0.25 m/s for 5 s while baro was the source and flat: 0.9 m of height error, and baro innovations up to 1.4 m at a test ratio of 0.14. The PR describes a step as a brief transient (0.36 m/s in SITL); here it was sustained. With bit 4 off, core 1 tracks core 0. The vehicle was not affected because core 0 was primary. |

## 2026-10-06 to 10-08: Replay of earlier flights against the current code

| PR | Status |
|---|---|
| #33359 | Replay of logs 31-35 and 39 with a probe on the height source: the switch engaged in flight with the vehicle's terrain-stable flag clear for ~72 s on log31, including a 21 s hover below 0.9 m that tracked the range to 0.10 m rms. Refresh8's log29 (a 0.84 m step) showed a defect: back up the step the switch re-engaged on a stale terrain offset and pulled the height down 0.45 m. Fixed in topup9 (`d52e4a8a8c`); Replay of log29 lands at +0.10/-0.35 m instead of -0.57/-0.63 m. Topup10 also gates the AGL height the switch reads on the observation's limits; identical on Replay of six flights. Not yet flown with the fix. |
| #34208 | Lock-free rate target (volatile sequence instead of std::atomic) in topup8. Same behaviour by design; any flight on the fast rate thread exercises it. |
| #34642 | SITL-only (gyro rate follows INS_GYRO_RATE). Nothing to fly. |
| #34380 | Review fixes are a comment and test legs; its flight is unchanged. |
| #32553 | Helps. Replaying log36 without the reopen, height above ground during the 0.6 m dwell (59-75 s) is off by 0.47 m rms on core 1 against 0.21 m as flown (core 0: 0.11 against 0.04 m); with `EK3_GND_EFF_DZ=2` it is 0.54 against 0.22 m. No difference above range. Retraction (2026-10-06): the first A/B used a no-reopen binary that was byte-identical to the beta, so its "nothing to correct" was wrong. |


## 2026-10-05: logs 35-39

Firmware `96250adaf3`. All five logs replay exactly.

| PR | Status |
|---|---|
| #33585 | Validated again with the new end timing: flow lane primary above range to 22 m, 6.4% drift, no HAGL step when the range came back. Squashed. |
| #34456 | In-flight refusal validated (log37, `EK3_OPTIONS 92`). |
| #34292 | Floor works and aiding is kept; no phantom velocity on this airframe to remove. |
| #32972 | Mixed. Negative `EK3_GND_EFF_DZ` holds height through spool-up (0.03-0.07 m against 0.21-0.27 m), but -8 is worse after liftoff (0.35 against 0.17 m rms). Replay sweep done; no more flying needed. |
| #32553 | See the 2026-10-06 row above. |
| #34380 | Not flown: in log37 the flow lane was never primary, so no limit was published. |
| #33568 | Not flown: `EK3_SRC_OPTIONS` stayed 8. |
| #34630 | No resets: log39's acro was above the range finder, so both flow axes dropped together and no single-axis lockout occurred. |
| #32471 | Not flown. |

### Done: baro as height source at takeoff (#32972, #32553), flown as log36

`EK3_RNG_USE_HGT -1`, `EK3_GND_EFF_DZ -8`, `GNDEFF_ALT 0.5`,
`GNDEFF_TMO 2`, GPS lane. Arm in LOITER, hold the motors spooled on the
ground at least 5 s, lift off and hover at about 0.4 m for 30 s, climb to
5 m, land slowly; repeat with a brisk takeoff straight to 5 m. The pass
criteria were EKF height within about 0.2 m of the range finder through
spool-up and liftoff with no height reset (#32972, baseline Replay with
`EK3_GND_EFF_DZ=8`), and "terrain offset reopened after takeoff" with the
0.4 m dwell's HAGL error falling toward the SITL 0.26 m rms (#32553,
baseline Replay with the reopen reverted). Results in the tables above.

### Done: flow floor (#34292), flown in logs 35-39

`FLOW_HGT_MIN 0.15` as a first guess: across logs 31-34 the flow innovation
ratio (XKF5.NI) rises from 3-4 above 0.3 m to 14-44 between 0.05 and 0.2 m
while OF.Qual stays near 200. Known limits of the rest reading, from the
2026-10-05 review: it is learned on the ground before takeoff from a flow
sample and kept until the EKF restarts (check OF.Qual is non-zero on the
ground before each takeoff), and it compares range readings, so land on the
same hard, level surface you took off from - soft ground, a dip or a tilted
stance reading more than 5 cm further can leave flow aiding off after
landing and trigger the EKF failsafe while landed.


## 2026-10-04: refresh10 logs 31-34

Firmware `SmallFastDrone V4.7.2-beta1 (199bc6e5)`. Those flights validated
#34456, #32473, #34362, #33585 and #33484; results are posted on each PR
and the PRs were squashed. Six more PRs in the build were not exercised:

| PR | What hid it on refresh10 |
|---|---|
| #32972 | `EK3_RNG_USE_HGT 6` makes the range finder the height source below 0.9 m, so the baro is not used through spool-up. Replay with `EK3_GND_EFF_DZ=8` matched the flight within 3 cm. |
| #32553 | Same parameter: the terrain update is skipped while the range finder is the height source, so no ground-effect error reached the offset. |
| #34380 | `AVOID_ENABLE 0`. AC_Avoid is the only consumer of the height cap, so the cap was never applied. |
| #33568 | `EK3_SRC_OPTIONS 8` runs flow on core 1 from boot, so no core went from GPS (absolute) to flow (relative). |
| #34292 | `FLOW_HGT_MIN 0` sets no focus height of the sensor's own; the floor stays at the range finder ground clearance plus 5 cm (0.15 m with the default `RNGFND1_GNDCLR` 0.10), so it acted only at liftoff, at touchdown and on the ground armed. (Corrected 2026-10-18: this said `FLOW_HGT_MIN 0` disables the floor, which the code does not do.) |
| #32471 | `ACC_ZBIAS_LEARN 8` sets only the acro bit; learning (bit 0) and applying (bit 1) are off. |

Open from these logs: log32 core 0 departs from its Replay at rounding level
from 5.2 s, just after the recorded-origin boot that only log32 has,
reaching 1.4 m in the terrain offset by 80 s and 7 cm in PD by 339 s. It is
not precision, and the cause is not yet found. Leaving the RC source set
switch on set 2 at boot, with a recorded origin, gives it another chance to
show.
