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
- Optical Flow Minimum Focus Height FLOW_HGT_MIN (https://github.com/ArduPilot/ardupilot/pull/34292) - its in-flight discard has **merged** upstream as FLOW_ALT_MIN (https://github.com/ArduPilot/ardupilot/pull/35077); this branch keeps FLOW_HGT_MIN
- PX4Flow Frames Published from the Main Loop, not the I2C Thread (https://github.com/ArduPilot/ardupilot/pull/34783)
- SITL Flow Rate Offset SIM_FLOW_OFS, for testing (https://github.com/ArduPilot/ardupilot/pull/34533) - **merged**
- Inhibit Z Gyro Bias from Optical Flow without Yaw Source (https://github.com/ArduPilot/ardupilot/pull/33498) - **merged**
- Keep the Covariance Consistent for States the Flow Mask Leaves Out, fixing a regression from #33498 (https://github.com/ArduPilot/ardupilot/pull/34933)
- AGL KF Velocity Floor, Decay and Coast Fixes (https://github.com/ArduPilot/ardupilot/pull/34457)
- AGL KF Accel-Z Bias Estimation (https://github.com/ArduPilot/ardupilot/pull/33507)
- Optical Flow Relative-Aiding Fallback on GPS Loss (https://github.com/ArduPilot/ardupilot/pull/33568)
- Lift the Flow Height Limit Where Flow Nav Carries On Above It (https://github.com/ArduPilot/ardupilot/pull/34380)
- Configurable Optical Flow Nav Gain Detune Height EK3_FLOW_GAIN_H (https://github.com/ArduPilot/ardupilot/pull/33569) - **merged**
- Flow Withheld by the Tilt Check No Longer Times Out Flow Aiding (https://github.com/ArduPilot/ardupilot/pull/34941)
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
- Hover Z-Bias Learning (https://github.com/ArduPilot/ardupilot/pull/32471)
- Acro Bias Inhibit (https://github.com/ArduPilot/ardupilot/pull/32473)
- Stop Aiding at Once on a Source Set With No Horizontal Source (https://github.com/ArduPilot/ardupilot/pull/35146)
- EKF Failsafe Expects a Position Only Where the Mode or Source Set Needs One (https://github.com/ArduPilot/ardupilot/pull/32514)
- EKF Failsafe Returns to Loiter or PosHold Once It Clears, FS_OPTIONS bit 6 (https://github.com/ArduPilot/ardupilot/pull/34696)
- Range Finder Height Counts as a Ground Measurement, so a Flow Landing Keeps Its Position (https://github.com/ArduPilot/ardupilot/pull/34851)
- On-Ground Height Check Fixed and Applied without a Vertical Velocity Measurement (https://github.com/ArduPilot/ardupilot/pull/34942)
- No XY Accel Bias Learning in Unaided Flight (https://github.com/ArduPilot/ardupilot/pull/34209)
- Log XKF5 and XKFA for Every Core (https://github.com/ArduPilot/ardupilot/pull/34363)
- Source Set Selection Chooses the Lane Running It (https://github.com/ArduPilot/ardupilot/pull/34456)
- OSD Status of Each EKF3 Core (https://github.com/ArduPilot/ardupilot/pull/34543)
- Flow Lockout Resets on the OSD, Optional Reset Messages (https://github.com/ArduPilot/ardupilot/pull/34630)
- Flow Velocity Set When Relative Aiding Starts in Flight (https://github.com/ArduPilot/ardupilot/pull/35147)
- EKF O2 Pragmas Keep -fno-math-errno, so GCC 10 Inlines sq(), MIN() and MAX() on ChibiOS (https://github.com/ArduPilot/ardupilot/pull/35173) - **merged**

### Barometer & Ground Effect ###

- Baro Thrust Compensation Filter (https://github.com/ArduPilot/ardupilot/pull/32392) - **merged**
- Baro Height Datum Reset (https://github.com/ArduPilot/ardupilot/pull/32770) - **merged** (supersedes closed https://github.com/ArduPilot/ardupilot/pull/32400)
- Ground Effect Altitude/Timeout (https://github.com/ArduPilot/ardupilot/pull/32472) - **merged**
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
- Per-Loop Rate Modifiers for the Fast Rate Thread (https://github.com/ArduPilot/ardupilot/pull/34584)
- Log Every Filtered Gyro Sample with the Rate Thread (https://github.com/ArduPilot/ardupilot/pull/34601) - **merged**
- SITL Gyro Rate Follows INS_GYRO_RATE, for testing (https://github.com/ArduPilot/ardupilot/pull/34642)
- Take Off While Inverted without an Internal Error (https://github.com/ArduPilot/ardupilot/pull/35039) - **merged**
- No False Missed-Take-off Internal Error with the Fast Rate Thread (https://github.com/ArduPilot/ardupilot/pull/34678)
- INS_HNTC2 MODE and HMNCS No Longer Change across a Reboot (https://github.com/ArduPilot/ardupilot/pull/34251)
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
- Customizable ARM_DELAY (https://github.com/ArduPilot/ardupilot/pull/32398)
- Pending Arm on Switch (https://github.com/ArduPilot/ardupilot/pull/32401)

### VTX ###

- VTX Max Power (https://github.com/ArduPilot/ardupilot/pull/31500) - **merged**
- VTX Actual Power Reporting (https://github.com/ArduPilot/ardupilot/pull/32937) - **merged**
- MSP VTX Support (https://github.com/ArduPilot/ardupilot/pull/29768) - **merged**

### LEDs ###

- RGB LEDs Show a Non-GPS Position, on for the SFD Boards (https://github.com/ArduPilot/ardupilot/pull/35122)

### ESC, Motors & Logging ###

- ESC Logging Control (https://github.com/ArduPilot/ardupilot/pull/30841)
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
