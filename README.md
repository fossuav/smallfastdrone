# Small Fast Drone Project

The canonical ArduPilot README can be found [here](https://github.com/ArduPilot/ardupilot/blob/master/README.md)

[![Test Copter](https://github.com/ArduPilot/ardupilot/workflows/test%20copter/badge.svg?branch=master)](https://github.com/ArduPilot/ardupilot/actions/workflows/test_sitl_copter.yml)

![SFD](sfd_logo2.png)

ArduPilot is the most advanced, full-featured, and reliable open source autopilot software available.
It has been under development since 2010 by a diverse team of professional engineers, computer scientists, and community contributors.
The autopilot software is capable of controlling almost any vehicle system imaginable, from conventional airplanes, quad planes, multi-rotors, and helicopters to rovers, boats, balance bots, and even submarines. It is continually being expanded to provide support for new emerging vehicle types.

However, the need to continously support all vehicle types constrains both flash usage and feature velocity. That might be fine if you are flying a 2 ton, $100k vehicle and absolute reliability is paramount - but for smaller vehicles these constraints can be prohibitive to forward progress - and yet at the same time you also don't want to be flying the master branch the whole time. For a while I have be maintaining branches off the latest stable branch of ArduPilot that also contain features - usually features that I have developed - that are either only available in master or as PRs. These features are particularly geared to the needs to smaller, faster copters - but are also can be applicable to any size of vehicle. Maintaining these
branches has become somewhat onerous, so I have instead started this new repo giving me greater flexibility in how I managed progress. The intent is:

- To be a derivative of the latest ArduPilot release (this branch tracks 4.7.x, currently 4.7.2)
- For all included features to be open source and eventually be available in either the main ArduPilot repository or one of the fossuav repositories
- For all additional features to have been flown
- For all additional features to be documented

What changed since SmallFastDrone 4.7.0, and the parameters to check after
upgrading from it, are in the [release notes](SFD_RELEASE_NOTES.md).

## Included Features ##

The branch is based on ArduPilot 4.7.2. It also includes the features below,
grouped by function.

Entries marked **merged** have landed in ArduPilot master since they were picked
up here, so they will arrive in a future stable release; they are carried on this
branch because 4.7 predates them. Entries marked **in 4.7.2** are part of the
4.7.2 release this branch is based on. Everything else is an open pull request still
under review upstream, or work local to this repo with no PR yet.

### Optical Flow & AGL Kalman Filter ###

- IMU-aided AGL Filter for Optical Flow (https://github.com/ArduPilot/ardupilot/pull/32389) - **merged**
- Ground Clearance Fusion Fix (https://github.com/ArduPilot/ardupilot/pull/32232)
- AGL KF Rangefinder Height Switch (https://github.com/ArduPilot/ardupilot/pull/33359)
- AGL KF Velocity velD Fusion (https://github.com/ArduPilot/ardupilot/pull/33478)
- Terrain State Carried across a Vertical Datum Reset (https://github.com/ArduPilot/ardupilot/pull/35014)
- Optical Flow Nav Above Rangefinder Range (https://github.com/ArduPilot/ardupilot/pull/33585)
- Optical Flow Axis Lockout Recovery (https://github.com/ArduPilot/ardupilot/pull/33484)
- Flow Lockout Recovered without the AGL KF, from the Terrain Estimate or Range Height (https://github.com/ArduPilot/ardupilot/pull/35307)
- Flow Samples Averaged between EKF Measurements (https://github.com/ArduPilot/ardupilot/pull/35308)
- A Landed Flow Lane's Velocity Variance Kept Honest, so It Cannot Lock Out on the Ground (https://github.com/ArduPilot/ardupilot/pull/35312)
- Flow Aiding Starts Only on a Usable Flow Sample (https://github.com/ArduPilot/ardupilot/pull/35471)
- Optical Flow Minimum Focus Altitude FLOW_ALT_MIN (https://github.com/ArduPilot/ardupilot/pull/35077) - **merged**; it replaces this branch's FLOW_HGT_MIN at the same parameter index, so a saved value carries over
- Ground Zeros Held Off While the Range Finder Reads Airborne, as After a Re-arm in the Air (https://github.com/ArduPilot/ardupilot/pull/34292)
- PX4Flow Frames Published from the Main Loop, not the I2C Thread (https://github.com/ArduPilot/ardupilot/pull/34783)
- SITL Flow Rate Offset SIM_FLOW_OFS, for testing (https://github.com/ArduPilot/ardupilot/pull/34533) - **merged**
- Inhibit Z Gyro Bias from Optical Flow without Yaw Source (https://github.com/ArduPilot/ardupilot/pull/33498) - **merged**
- Keep the Covariance Consistent for States the Flow Mask Leaves Out, fixing a regression from #33498 (https://github.com/ArduPilot/ardupilot/pull/34933)
- AGL KF Velocity Floor, Decay and Coast Fixes (https://github.com/ArduPilot/ardupilot/pull/34457)
- AGL KF Accel-Z Bias Estimation (https://github.com/ArduPilot/ardupilot/pull/33507)
- Optical Flow Relative-Aiding Fallback on GPS Loss (https://github.com/ArduPilot/ardupilot/pull/33568)
- Lift the Flow Height Limit Where Flow Nav Carries On Above It (https://github.com/ArduPilot/ardupilot/pull/34380)
- Configurable Optical Flow Nav Gain Detune Height EK3_FLOW_GAIN_H (https://github.com/ArduPilot/ardupilot/pull/33569) - **merged**
- Flow Withheld by the Tilt Check No Longer Times Out Flow Aiding (https://github.com/ArduPilot/ardupilot/pull/34941) - **merged**
- SRTM Height Sign Fix for Flow Scaling (https://github.com/ArduPilot/ardupilot/pull/34360) - **in 4.7.2**

### EKF & Inertial Navigation ###

- Recorded Origin Fix (https://github.com/ArduPilot/ardupilot/pull/32469) - **in 4.7.2**
- EK3_MAG_CAL=7 Ground and In-flight Mode (https://github.com/ArduPilot/ardupilot/pull/32200) - **merged**
- Yaw Anchoring while Ground-Learning in MAG_CAL=7 (https://github.com/ArduPilot/ardupilot/pull/34057) - **merged**
- EKF Zero Velocity Fusion (https://github.com/ArduPilot/ardupilot/pull/32396) - **merged**
- Zero Velocity Fusion Takeoff Fix (https://github.com/ArduPilot/ardupilot/pull/33115) - **merged**
- EKF Bootstrap Reset (https://github.com/ArduPilot/ardupilot/pull/32202) - **merged**
- Low Noise IMU Support (https://github.com/ArduPilot/ardupilot/pull/32399) - **merged**
- getLLH Returns GPS Only When GPS Is the Position Source (https://github.com/ArduPilot/ardupilot/pull/32945) - **merged**
- EKF Failsafe Message Says Whether a Variance or the Position Failed (https://github.com/ArduPilot/ardupilot/pull/32397) - **merged**
- A Landed Copter Is on the Ground in EKF3 (https://github.com/ArduPilot/ardupilot/pull/35105) - **merged**
- Replay Copes with Logged Messages of a Different Length (https://github.com/ArduPilot/ardupilot/pull/34491) - **merged**
- Replay Reads Range Finder Records Logged by 4.1 to 4.6 (https://github.com/ArduPilot/ardupilot/pull/35306) - **merged**
- Hover Z-Bias Learning (https://github.com/ArduPilot/ardupilot/pull/32471)
- Acro Bias Inhibit (https://github.com/ArduPilot/ardupilot/pull/32473)
- Stop Aiding at Once on a Source Set With No Horizontal Source (https://github.com/ArduPilot/ardupilot/pull/35146)
- EKF Failsafe Expects a Position Only Where the Mode or Source Set Needs One (https://github.com/ArduPilot/ardupilot/pull/32514)
- EKF Failsafe Returns to Loiter or PosHold Once It Clears, FS_OPTIONS bit 6 (https://github.com/ArduPilot/ardupilot/pull/34696)
- Range Finder Height Counts as a Ground Measurement, so a Flow Landing Keeps Its Position (https://github.com/ArduPilot/ardupilot/pull/34851)
- On-Ground Height Check Fixed and Applied without a Vertical Velocity Measurement (https://github.com/ArduPilot/ardupilot/pull/34942)
- No XY Accel Bias Learning in Unaided Flight (https://github.com/ArduPilot/ardupilot/pull/34209)
- Log XKF5 and XKFA for Every Core (https://github.com/ArduPilot/ardupilot/pull/34363, closed) - **merged** as https://github.com/ArduPilot/ardupilot/pull/35524, for EK3_AFFINITY or per-core sources only
- Source Set Selection Refused Where Each Lane Runs Its Own Set (https://github.com/ArduPilot/ardupilot/pull/34456) - **merged**
- RC Switch Selects the IMU of the EKF Primary Core, RCx_OPTION 188 (https://github.com/ArduPilot/ardupilot/pull/35366)
- Notch-Filtered Gyro for the EKF3 Output Predictor, EK3_OPTIONS bit 7 here, bit 4 upstream (https://github.com/ArduPilot/ardupilot/pull/35570, IamPete1's)
- OSD Status of Each EKF3 Core (https://github.com/ArduPilot/ardupilot/pull/34543)
- Flow Lockout Resets on the OSD, Optional Reset Messages (https://github.com/ArduPilot/ardupilot/pull/34630)
- Flow Velocity Set When Relative Aiding Starts in Flight (https://github.com/ArduPilot/ardupilot/pull/35147)
- EKF O2 Pragmas Keep -fno-math-errno, so GCC 10 Inlines sq(), MIN() and MAX() on ChibiOS (https://github.com/ArduPilot/ardupilot/pull/35173) - **merged**

### Barometer & Ground Effect ###

- Baro Thrust Compensation Filter (https://github.com/ArduPilot/ardupilot/pull/32392) - **merged**
- Baro Height Datum Reset (https://github.com/ArduPilot/ardupilot/pull/32770) - **merged** (supersedes closed https://github.com/ArduPilot/ardupilot/pull/32400)
- Ground Effect Altitude/Timeout (https://github.com/ArduPilot/ardupilot/pull/32472) - **merged**
- Height Kept when Aiding Stops with a Baro Offset or Origin Height Correction (https://github.com/ArduPilot/ardupilot/pull/35347) - **merged** (#32768's AID_NONE fix, with rmackay9's origin correction)
- Baro Drift Reset on Arming (https://github.com/ArduPilot/ardupilot/pull/32768)
- Reopen the Terrain Variance after Takeoff Ground Effect (https://github.com/ArduPilot/ardupilot/pull/32553)
- Protect Height Fusion from Baro Ground Effect at Takeoff (https://github.com/ArduPilot/ardupilot/pull/32972)
- Stop touchdown_expected Latching in Cruise (https://github.com/ArduPilot/ardupilot/pull/34362)
- Keep Baro Ground Effect out of a Height Source Switch (https://github.com/ArduPilot/ardupilot/pull/34432) - **merged**

### Rates, Notch & Control ###

- Quintuple Notch (https://github.com/ArduPilot/ardupilot/pull/30994) - **in 4.7.2**
- Notch Count Cap for Quintuple Notches (https://github.com/ArduPilot/ardupilot/pull/33587) - **merged**
- Fast Rates (https://github.com/ArduPilot/ardupilot/pull/27893 - **merged**, https://github.com/ArduPilot/ardupilot/pull/29000, https://github.com/ArduPilot/ardupilot/pull/30980 - **merged**)
[![Fast rates](https://img.youtube.com/vi/B8Dp2jwDamU/0.jpg)](https://www.youtube.com/playlist?list=PL_O9QDs-WAVyBpf7URQQgCmNQwv_aTcMf)
- Loiter Control Feel When the EKF Limits Ground Speed (https://github.com/ArduPilot/ardupilot/pull/33639) - **merged**
- Loiter Drag Feed-forward, LOIT_DRAG_COEF (https://github.com/ArduPilot/ardupilot/pull/33318)
- Rate Target Interpolation in the Fast Rate Thread (https://github.com/ArduPilot/ardupilot/pull/34208) - **merged**
- Throttle-Gain Boost and Throttle Mix with the Fast Rate Thread (https://github.com/ArduPilot/ardupilot/pull/34583) - **merged**
- Per-Loop Rate Modifiers for the Fast Rate Thread (https://github.com/ArduPilot/ardupilot/pull/34584) - **merged**
- Log Every Filtered Gyro Sample with the Rate Thread (https://github.com/ArduPilot/ardupilot/pull/34601) - **merged**
- SITL Gyro Rate Follows INS_GYRO_RATE, for testing (https://github.com/ArduPilot/ardupilot/pull/34642)
- Fast Rate Loop Timed by the Gyro It Takes Samples From, across a Lane Switch (https://github.com/ArduPilot/ardupilot/pull/35472)
- Take Off While Inverted without an Internal Error (https://github.com/ArduPilot/ardupilot/pull/35039) - **merged**
- No False Missed-Take-off Internal Error with the Fast Rate Thread (https://github.com/ArduPilot/ardupilot/pull/34678)
- INS_HNTC2 MODE and HMNCS No Longer Change across a Reboot (https://github.com/ArduPilot/ardupilot/pull/34251) - **in 4.7**
- Persist the FFT Notch Tune Tracking Mode (https://github.com/ArduPilot/ardupilot/pull/33879)
- NTF Log Units Fix (https://github.com/ArduPilot/ardupilot/pull/34122) - **in 4.7.2**

### Flight Modes ###

- VALT Velocity Alt-Hold Mode, and FS_EKF_ACTION 4 to fail over to it (https://github.com/ArduPilot/ardupilot/pull/32270)
- Advanced Land Failsafe, LAND_FS_OPTIONS (https://github.com/ArduPilot/ardupilot/pull/34210)
- SmartRTL Return Point Reset in Flight from Lua, with a Switch Applet (https://github.com/ArduPilot/ardupilot/pull/35119)
- Throw Mode Improvements (https://github.com/ArduPilot/ardupilot/pull/32475): drop detection and
  recovery, quaternion uprighting, operation without GPS, next-mode selection,
  EKF source-set switching on completion, stage feedback on the OSD and to the
  GCS, and mid-stick arming with the motors stopped

### Fences ###

- Fence Alt-Frame Thresholds (https://github.com/ArduPilot/ardupilot/pull/31619) - **in 4.7.2**
- Fence Min-Alt Disarm (https://github.com/ArduPilot/ardupilot/pull/31005)

### Arming ###

- Arming Consistency Check Fix (https://github.com/ArduPilot/ardupilot/pull/32022) - **merged**
- Separate LEVEL Arming Check (https://github.com/ArduPilot/ardupilot/pull/32391)
- Customizable ARM_DELAY (https://github.com/ArduPilot/ardupilot/pull/32398) - **merged**
- Pending Arm on Switch (https://github.com/ArduPilot/ardupilot/pull/32401)

### VTX ###

- VTX Max Power (https://github.com/ArduPilot/ardupilot/pull/31500) - **merged**
- VTX Actual Power Reporting (https://github.com/ArduPilot/ardupilot/pull/32937) - **merged**
- MSP VTX Support (https://github.com/ArduPilot/ardupilot/pull/29768) - **merged**

### RC & Telemetry ###

- CRSF Read in Blocks Rather than a Byte at a Time (https://github.com/ArduPilot/ardupilot/pull/35280)
- CRSF Parameter Menu Field Numbering (https://github.com/ArduPilot/ardupilot/pull/34944) - **merged**

### LEDs ###

- RGB LEDs Show a Non-GPS Position, on for the SFD Boards (https://github.com/ArduPilot/ardupilot/pull/35122)

### ESC, Motors & Logging ###

- ESC Logging Control (https://github.com/ArduPilot/ardupilot/pull/30841) - **merged**
- Motortest Error Rate (https://github.com/ArduPilot/ardupilot/pull/31274)
- Reject Invalid GCR Quintets in DShot Telemetry (https://github.com/ArduPilot/ardupilot/pull/33990) - **merged**
- True CPU Load from the Idle Threads, Logged in PM2 and Checked before Take-off, TKOFF_CPU_AVG/PEAK (https://github.com/ArduPilot/ardupilot/pull/33366)

### Sensors & Calibration ###

- IIS2MDC Compass Correctness Fixes and Enable by Default (https://github.com/ArduPilot/ardupilot/pull/33780) - **in 4.7.2**
- Keep the Board Rotation on the Accel during Gyro Calibration (https://github.com/ArduPilot/ardupilot/pull/33988) - **in 4.7.2**
- ICP201XX Lower Noise Mode and FIR Settling Fix (https://github.com/ArduPilot/ardupilot/pull/34120) - **merged**

### Boards & Boot ###

- iFlight Borg H7 (https://github.com/ArduPilot/ardupilot/pull/31216)
- DFU Mode via System Bootloader (https://github.com/ArduPilot/ardupilot/pull/31770)
- Fast Boot Parameter (https://github.com/ArduPilot/ardupilot/pull/32238)
- Per-board feature enables for MambaH743v4, MatekH743 (and bdshot),
  MicoAir405v2, MicoAir743v2, MicoAir743-AIO, BETAFPV-F405, BlitzF745 (and AIO)
  and ARK_FPV - local to this branch, no PR

### Scripting & Parameters ###

- Scripting OSD (https://github.com/ArduPilot/ardupilot/pull/32045) - **merged**
- A Script's OSD Writes Go Out in the Same Frame as the Screen (https://github.com/ArduPilot/ardupilot/pull/34809) - **merged**
- MSP DisplayPort Requests Answered from the OSD Thread (https://github.com/ArduPilot/ardupilot/pull/34882) - **merged**
- Loaded Defaults Count Fix (https://github.com/ArduPilot/ardupilot/pull/33543)

## Upstreaming Order ##

The list above groups features by function. This one sequences the **open** PRs in
the order that makes them easiest to merge: dependencies before dependents, small
and already-approved work first, and the heavy diffs last so they rebase onto a
smaller backlog.

Annotations are the state on 2026-11-11 (merges to 2026-11-17), not a promise - re-check before acting on
them. "AI" is the automated review's verdict at the PR's current head, with its
date; "stale" means the PR has been pushed since that round. "Conflicts" means
GitHub reports a merge conflict with master. Regenerate the AI column with
`Tools/SFD/ai_review_status.py`.

### 1. Approved, waiting only on a merge

1. #34457 AP_NavEKF3: AGL KF velocity decay and floor wind-up - 8 files, no human review - AI: accept (11-07). Merge first: #33507 is stacked on it.
2. #33507 AP_NavEKF3: estimate accel-Z bias in the AGL KF - 11 files, approved by rishabsingh3003 - AI: comment (11-07). Carries #34457's twelve commits.
3. #32391 Copter: add separate LEVEL arming check for lean angle - 3 files, approved by peterbarker - AI: request changes (09-30)
4. #29000 Copter: switch off fast rate while doing temperature calibration - 2 files, approved by tridge - AI: accept (10-31)

#33879 pairs with #34251 (merged into 4.7 on 2026-11-24): the latter stops seeding the INS_HNTC2 defaults, the former forces the tuned values into storage so they survive a default change. No human has reviewed it.

6. #33879 FFT notch tune: persist the tracking mode and name the notch used - 4 files, no human review - AI: accept (11-02)

### 2. Small self-contained fixes

1. #34678 Copter: avoid a false missed-take-off internal error with the fast rate thread - 1 file - AI: accept (11-11)
2. #33543 AP_Param: publish actual loaded defaults count, not the pre-count - 1 file - AI: accept (11-02)
3. #34642 AP_InertialSensor: let the SITL gyro rate follow INS_GYRO_RATE - 3 files, SITL only - AI: accept (11-02)
4. #35146 AP_NavEKF3: stop aiding at once on a source set with no horizontal source - 5 files, shares its helper commit with #32514 - AI: accept (11-13)
5. #32514 Copter: expect a position in the EKF failsafe only where the mode or source set needs one - 6 files, changes requested by peterbarker (10-06) - AI: accept (11-03)
6. #33318 AC_WPNav: feed the vehicle's own drag forward in Loiter (LOIT_DRAG_COEF) - 5 files - AI: accept (11-07)
7. #31005 Copter: don't fall out of the sky at zero throttle on min alt fences - 3 files - AI: accept (11-07)
8. #32238 Add FAST_BOOT bitmask parameter - 5 files - AI: comment (10-30)
9. #31274 Motortest error rate - 22 files, rebased onto tridge's bdshot fix (11-19) - AI: comment (11-19)
10. #32232 AP_NavEKF3: ground clearance fusion fix - 7 files, changes requested by tridge - AI: comment (10-30)
11. #34696 Copter: return to Loiter or PosHold when the EKF failsafe clears - 6 files, self-reviewed in three rounds - no AI review yet
12. #35122 AP_Notify: show a non-GPS position on RGB LEDs - 5 files, off by default - no AI review yet
13. #35119 AP_SmartRTL: add an in-flight return point reset for Lua scripts - 10 files - AI: comment (11-11)
14. #35280 AP_RCProtocol: read CRSF in blocks rather than a byte at a time - 9 files - AI: accept (11-19)

### 3. Baro and ground effect

#32972 is stacked on #32768, so that pair merges in order. #32768 is under maintainer review; its AID_NONE baro offset fix merged on 2026-11-25 as part of rmackay9's #35347.

1. #32768 AP_NavEKF3: clear baro temperature drift on arming - 26 files, changes requested by peterbarker and tridge - AI: comment (11-04)
2. #32972 AP_NavEKF3: protect height fusion from baro ground effect at takeoff - 26 files - AI: comment (11-05)
3. #32553 AP_NavEKF3: reopen the terrain variance after takeoff ground effect - 5 files, changes requested by rishabsingh3003 - AI: accept (10-11)
4. #34362 AP_GroundEffect: stop touchdown_expected latching in cruise - 3 files - AI: accept (10-04)

### 4. Optical flow and the AGL Kalman filter

#34933 fixes a master regression from #33498 and #34783 a PX4Flow threading race; neither depends on the rest. #33359 introduces the AGL-KF height the rest build on. #33585 is stacked on #35014, which was split out of it, and #34380 on #33585, and #33568 must follow #34380: once #33568 turns the flow height limit on, master's AC_Avoid turns a climb above it into a descent. #34851 changes what the ground offset's validity means, which #33585 and #34380 also read, so whichever merges second re-checks them. #34630 is stacked on #33484 and #34543, and #35147 on #34630.

1. #34933 AP_NavEKF3: keep the covariance consistent for states flow leaves out - 1 file, fixes #34932 - AI: accept (10-29)
2. #34783 AP_OpticalFlow: publish PX4Flow frames from the main loop - 2 files - AI: accept (10-18)
3. #33359 AP_NavEKF3: use the AGL KF for the optical-flow rangefinder height switch and observation - 7 files - AI: comment (11-04)
4. #33478 AP_NavEKF3: fuse AGL KF velocity as a velD observation, and fix its decay - 9 files - AI: comment (11-07)
5. #35014 AP_NavEKF3: carry the terrain state across a vertical datum reset - 7 files, no human review; peterbarker reviews #33585 after it - AI: accept (11-05)
6. #33585 AP_NavEKF3: keep optical flow nav alive above the rangefinder range - 14 files, changes requested by peterbarker (11-11) - AI: accept (11-05)
7. #34380 AP_NavEKF3: lift the flow height limit where flow nav carries on above it - 14 files - AI: request changes (11-05)
8. #33568 AP_NavEKF3: fall back to relative aiding when optical flow replaces lost GPS - 4 files - AI: request changes (11-04), on merge order only; rmackay9 linked a 4.7.1 user report it fixes
9. #34851 AP_NavEKF3: count range finder height as a ground measurement - 5 files - AI: comment (11-03)
10. #33484 AP_NavEKF3: recover horizontal velocity from single-axis optical flow lockout - 21 files - AI: comment (11-11)
11. #34292 AP_NavEKF3: hold ground zeros off while the range finder reads airborne - 7 files, re-scoped onto #35077 and #35105 (11-18), changes requested by peterbarker and tridge on the earlier scope - AI: accept (11-18)
12. #34543 AP_OSD: show the status of each EKF3 core - 24 files - AI: comment (11-02)
13. #34630 AP_NavEKF3: show flow resets and the quality floor on the OSD, make reset messages optional - 38 files - AI: comment (11-11)
14. #35147 AP_NavEKF3: set the flow velocity when relative aiding starts in flight - 6 files, stacked on #34630; its zero flow commit dropped (11-19), its ground leg restored (11-20) - AI: comment (11-19)
15. #35307 AP_NavEKF3: recover a single-axis flow lockout without the AGL KF - 6 commits, stacked on #35147 - no AI review yet
16. #35308 AP_NavEKF3: average the flow samples between measurements - 4 files - no AI review yet
17. #35312 AP_NavEKF3: keep a landed flow lane's velocity variance honest - 2 commits, stacked on #35307 - no AI review yet
18. #34942 AP_NavEKF3: fix the on-ground height check and apply it without a vertical velocity - 9 files - AI: comment (11-19)

### 5. Accel bias

#32473 overlaps #32471 across 30 files, so merging them the other way round means redoing the conflict.

1. #32471 AP_NavEKF3: hover Z-bias learning for vibration rectification - 38 files, approved by priseborough - AI: accept (11-07)
2. #32473 Copter: add ACC_ZBIAS_LEARN bit 3 to inhibit accel bias learning in acro - 39 files - AI: accept (11-07)
3. #34209 AP_NavEKF3: do not learn XY accel bias in unaided flight - 3 files, approved by rishabsingh3003, changes requested by peterbarker and tridge - AI: accept (10-30)

### 6. Fast rates

#27893, #30980, #34208, #34583 and #34584 have merged upstream; #29000 is in group 1.

### 7. Larger features and boards

Bigger diffs and new parameters; these want the small fixes out of the way first.

1. #32401 Copter: add pending arm on switch for in-air arming - 12 files, changes requested by peterbarker - AI: accept (11-11)
2. #34210 Copter: add advanced land failsafe (LAND_FS_OPTIONS bit 0) - 10 files - AI: accept (10-31)
3. #32475 Copter: throw mode improvements - 7 files - AI: accept (11-11)
4. #32270 Copter: add VALT velocity alt-hold flight mode - 18 files - AI: request changes (10-13)
5. #31216 AP_HAL_ChibiOS: iFlight Borg H7 - 8 files, changes requested by Hwurzburg - AI: accept (11-02)
6. #31770 AP_Bootloader: add DFU mode via STM32 system bootloader - 5 files, changes requested by tpwrules - AI: request changes, stale since 09-12
7. #35366 RC_Channel: add an aux function to select the EKF primary IMU - 4 commits, the lane selection #34456 used to make, by the IMU the lane runs on since 11-30 - no AI review yet

#33366 (robertlong13's true CPU load) is carried here but is not ours to sequence.


## TBS_LUCID_H7 and SmallFastDronev1 Targets ##

TBS_LUCID_H7, with its V3 and OEM variants, builds as a SmallFastDrone quad: the SFD
feature enables and parameter defaults, and -O2 for the fast rate loop, with the
features an electric quad cannot use left out to make room. TBS_LUCID_H7_WING, a
plane on the same hardware, stays a standard build.

SmallFastDronev1 is the same hardware (the TBS_LUCID_H7 v2) and the same build, with
a ready-made quad setup on top: motor outputs and bidirectional DShot, the fast rate
loop, a throttle-referenced harmonic notch, the board rotation of the SFD reference
quad, and its LED, VTX and DisplayPort OSD outputs.

## The ArduPilot project is made up of: ##

- ArduCopter: [code](https://github.com/ArduPilot/ardupilot/tree/master/ArduCopter), [wiki](https://ardupilot.org/copter/index.html)

## Developer Information ##

- Github repository: <https://github.com/fossuav/smallfastdrone>

## License ##

The ArduPilot project is licensed under the GNU General Public
License, version 3.

- [Overview of license](https://ardupilot.org/dev/docs/license-gplv3.html)

- [Full Text](https://github.com/ArduPilot/ardupilot/blob/master/COPYING.txt)
