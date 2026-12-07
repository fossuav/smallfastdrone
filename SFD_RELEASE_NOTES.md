# SmallFastDrone Release Notes

Newest release first. Each section covers what changed since the previous
SmallFastDrone release. The ArduPilot changes underneath are in
`ArduCopter/ReleaseNotes.txt`, which this branch carries unchanged.

## SmallFastDrone 4.7.2 (from SmallFastDrone 4.7.0)

SmallFastDrone 4.7.0 was built on ArduPilot 4.7.0 (4.7.0-beta8, the same
code). 4.7.2 is built on ArduPilot 4.7.2, so it also brings everything in
ArduPilot 4.7.1 and 4.7.2. Some of those changes are listed under
"ArduPilot 4.7.1 and 4.7.2" below.

### Read this before you upgrade

**Save a full parameter file on 4.7.0 before flashing 4.7.2.** Several
SmallFastDrone parameters moved inside the parameter tables between the two
releases. A parameter that moved comes back at its default, whatever you
had set. Two of them pick up the value of a different 4.7.0 parameter.
Nothing tells you this happened.

This only affects parameters that were saved on the board. A parameter you
never changed is not saved, unless you loaded a full parameter file from a
ground station, which saves every value it loads.

After upgrading, check and re-set these:

| 4.7.0 parameter | In 4.7.2 | What happens on upgrade |
|---|---|---|
| ACC_ZBIAS_LEARN | ACC_ZBIAS_LEARN | Comes back at its default: 8 on the SFD boards (acro inhibit only), 0 elsewhere. If you used hover bias learning (bits 0 and 1), set them again and let it relearn, as what it learns has changed (see below). |
| THROW_YAW_TYPE | THROW_YAW_TYPE | **Takes your 4.7.0 THROW_SRC_INI value.** If THROW_SRC_INI was 1, 2 or 3, throw mode now turns to face the throw direction, its reverse, or north (THROW_YAW_DEG) after uprighting. Set THROW_YAW_TYPE back. |
| THROW_SRC_INI, THROW_SRC_SET, THROW_DROP_AG, THROW_DROP_CNF, THROW_YAW_DEG | same names | Come back at their defaults. |
| EK3_AGL_VD_SPD | EK3_AGL_VD_SPD | **Takes your 4.7.0 EK3_FLOW_MIN_H value** (0.1 if you loaded a full parameter file). That limits AGL KF vertical velocity fusion to below 0.1 m/s of ground speed, instead of following EK3_RNG_USE_SPD (-1). Set it back to -1 or to your own value. |
| EK3_AGL_ABIAS_P | EK3_AGL_ABIAS_P | Comes back at its default (0.05). |
| TKOFF_GNDEFF_ALT, TKOFF_GNDEFF_TMO | GNDEFF_ALT, GNDEFF_TMO | Not carried over. GNDEFF_ALT defaults to 0.5 m as before. GNDEFF_TMO defaults to 2 s where 4.7.0 used 0 (see behaviour changes). |
| GND_EFFECT_COMP | GNDEFF_ALT | Converted: GND_EFFECT_COMP 0 becomes GNDEFF_ALT -1 (off). |
| EK3_FLOW_MIN_H | FLOW_HGT_MIN | Not carried over, and it works differently (see behaviour changes). |
| EK3_OPTIONS | EK3_OPTIONS | Carried over, but its bits were renumbered, so the same number now means something else. Re-set it from the table below. |
| ARMING_SKIPCHK | ARMING_SKIPCHK | Carried over, but the Level check moved from bit 21 to bit 9. If you skipped the level check, move that bit. |
| BRD_IDLE_STATS | BRD_IDLE_STATS | Carried over, but it is now a bitmask: 1 means "File", and any bit set also turns on the take-off CPU load check (TKOFF_CPU_AVG/PEAK). |
| FLOW_HF_RATEF | removed | Update the ARK Flow node firmware instead: PX4#27418 fixed the node's integration interval, which this parameter corrected for. |

#### EK3_OPTIONS bits

| Bit | 4.7.0 | 4.7.2 |
|---|---|---|
| 2 | Optflow may use terrain alt | Optflow may use terrain alt |
| 3 | - | AGL KF for optflow scaling |
| 4 | AGL KF for optflow scaling | AGL KF velocity for velD |
| 5 | AGL KF velocity for velD | - |
| 6 | Optflow assume flat ground | Quiet optical flow velocity resets |

Bits 0 and 1 are unchanged.

For example, a 4.7.0 value of 52 (bits 2, 4 and 5: terrain, AGL KF flow
scaling and velD) means terrain and velD only in 4.7.2, without AGL KF flow
scaling. The 4.7.2 equivalent is 28. The flat-ground option is gone because
its behaviour is now the default (see below).

### Parameter changes

Renamed:

- TKOFF_GNDEFF_ALT and TKOFF_GNDEFF_TMO are now GNDEFF_ALT and GNDEFF_TMO,
  and GND_EFFECT_COMP is folded into GNDEFF_ALT (-1 is off). This is
  ground effect compensation as merged in ArduPilot.
- EK3_FLOW_MIN_H is now FLOW_HGT_MIN, among the optical flow parameters.
- PSC_JERK_NE and PSC_JERK_D are now PSC_NE_JERK and PSC_D_JERK (ArduPilot
  4.7.1). Their values carry over.
- The baro thrust compensation filter was documented as BARO1_THST_FILT in
  4.7.0, but the parameter has always been BARO_THST_FILT, and the docs now
  say so.

Removed: FLOW_HF_RATEF, and BRD_FAST_BOOT bit 2 (ESC calibration).

New:

| Parameter | Default | What it does |
|---|---|---|
| FLOW_HGT_MIN | 0 | Height below which the flow sensor cannot focus; EKF3 discards its flow there in flight |
| EK3_FLOW_QMIN | 0 (off) | Flow quality needed before a single-axis flow lockout is recovered |
| LOIT_DRAG_COEF | 0 (0.01 on SFD boards) | The vehicle's own drag, fed forward in Loiter |
| ESC_TLM_LOG_RATE | 100 Hz (25 on SFD boards) | ESC telemetry log rate |
| TKOFF_CPU_AVG, TKOFF_CPU_PEAK | 95 %, 99.5 % | Take-off refused above these CPU loads; only active with BRD_IDLE_STATS set |
| OSDn_EKF0/1/2_EN, _X, _Y | off | OSD status of each EKF3 lane (SFD boards) |
| SRTL_RST_ENABLE, SRTL_RST_FN | - | Lua applet: reset the SmartRTL return point in flight from a switch |

New values for existing parameters:

- FS_EKF_ACTION 4: switch to VALT when the EKF failsafe triggers in a mode
  that needs a position.
- FS_OPTIONS bit 6: return to Loiter or PosHold when an EKF failsafe that
  changed the mode to AltHold or VALT clears.
- ACC_ZBIAS_LEARN bit 3: inhibit accelerometer bias learning in acro. This
  was always on in 4.7.0, and is now an option. The hover learning (bit 0)
  now saves the hover bias less the bias the EKF held at arming, unless
  bit 2 stops the EKF learning on the ground, so relearn after upgrading.
  Bit 2 covers all three axes.
- THROW_NEXTMODE: Acro and VALT added.
- EK3_FLOW_GAIN_H can now be set down to 1 (was 4).

#### SFD board defaults

On the SFD boards, 4.7.2 sets these defaults
(`hwdef/include/sfd_defaults.parm`). A default only applies where you have
not saved your own value. The SFD boards are SmallFastDronev1, TBS_LUCID_H7
(and V3, OEM), MatekH743 (and bdshot), MambaH743v4, MicoAir405v2,
MicoAir743v2, MicoAir743-AIO, BETAFPV-F405, BlitzF745 (and AIO) and ARK_FPV.

| Parameter | SFD board default | Why |
|---|---|---|
| ACC_ZBIAS_LEARN | 8 | Keeps the acro bias-learning inhibit that 4.7.0 always applied |
| LOIT_DRAG_COEF | 0.01 | Keeps Loiter's drag feed-forward fix that 4.7.0 always applied |
| ESC_TLM_LOG_RATE | 25 | Keeps 4.7.0's 25 Hz ESC log rate. 4.7.0 logged ESC at the full loop rate when LOG_BITMASK included fast notch logging; 4.7.2 logs at most 100 Hz, set by this |
| EK3_OPTIONS | 92 | Terrain for flow, AGL KF flow scaling and velD, quiet flow resets. **New for 4.7.0 users who never set EK3_OPTIONS**: 4.7.0 had none of these on by default |

If you build this branch for any other board, set the first three yourself
to keep 4.7.0's behaviour.

### Behaviour changes with your existing settings

These apply without any parameter change:

- **Optical flow keeps navigating above the range finder's range.** In
  4.7.0 that needed EK3_OPTIONS bit 6 (flat ground). It is now the
  default, gated on height and anchored to terrain data where the EKF has
  it (#33585).
- **Below the flow sensor's focus height, flow is now discarded rather
  than fused as zero motion.** 4.7.0 treated flow below EK3_FLOW_MIN_H
  (0.1 m) as zero motion. 4.7.2 discards flow in flight below FLOW_HGT_MIN
  and within 0.05 m of the range finder's ground clearance, and fuses zero
  flow only on the ground. With FLOW_HGT_MIN at its default 0, only the
  ground clearance check applies. Set FLOW_HGT_MIN to your sensor's focus
  limit (#34292).
- **Ground effect compensation stays on for at least 2 s after take-off**
  (GNDEFF_TMO 2, where 4.7.0's TKOFF_GNDEFF_TMO defaulted to 0).
- **TBS_LUCID_H7, H7V3 and H7_OEM are now SmallFastDrone quad builds**, as
  SmallFastDronev1 was. They are built at -O2 for the fast rate loop, quad
  frames only, and without the features an electric quad does not use:
  airspeed, ICE engines, EFI, advanced failsafe, sprayer, winch, and
  several GPS, gimbal and range finder drivers. Use TBS_LUCID_H7_WING for a
  plane.
- RGB LEDs show a non-GPS position (optical flow, external navigation) as
  a position on the SFD boards (#35122).
- The IIS2MDC compass is enabled by default (ArduPilot 4.7.2), and the
  QMC5883P on 1 MB boards (4.7.2).
- INS_HNTC2_MODE and INS_HNTC2_HMNCS are no longer changed at boot when the
  second notch is enabled (#34251).
- XKF5 and XKFA are logged for every EKF core (#34363), so logs are
  slightly larger.
- The XKVL and EKFC log messages of 4.7.0 are gone.

EKF and optical flow fixes that change how the estimate behaves:

- The EKF failsafe expects a position only where the mode or source set
  needs one (#32514).
- Range finder height counts as a ground measurement, so a flow landing
  keeps its position (#34851).
- On-ground height check fixed (#34942); no XY accelerometer bias learning
  in unaided flight (#34209).
- Selecting a source set selects the lane running it (#34456). A source
  set with no horizontal source stops aiding at once (#35146).
- Flow aiding is no longer timed out by flow the tilt check withheld
  (#34941). Flow velocity is set when relative aiding starts in flight
  (#35147). The flow height limit is lifted where flow navigation carries
  on above it (#34380).
- AGL filter: velocity floor, decay and coast fixes (#34457); terrain
  state carried across a vertical datum reset (#35014); covariance kept
  consistent for states the flow mask leaves out (#34933).
- Baro ground effect is kept out of height fusion at take-off (#32972) and
  out of a height source switch (#34432); touchdown_expected no longer
  latches in cruise (#34362); the terrain variance reopens after take-off
  ground effect (#32553).
- PX4Flow frames are published from the main loop, not the I2C thread
  (#34783).
- Fast rate thread: rate target interpolation (#34208), throttle-gain boost
  and throttle mix (#34583), and no false missed-take-off internal error
  (#34678).

### New features

- VALT as the EKF failsafe action, and the return to Loiter/PosHold once the
  failsafe clears (FS_EKF_ACTION 4, FS_OPTIONS bit 6).
- Throw mode: drop detection and recovery, uprighting by quaternion,
  operation without GPS, EKF source set switching on completion, stage
  feedback on the OSD and GCS, and mid-stick arming with the motors stopped
  (#32475).
- SmartRTL return point reset in flight from a switch (Lua applet, #35119).
- OSD status of each EKF3 lane (#34543), and flow lockout resets on the OSD
  with optional reset messages (#34630, EK3_OPTIONS bit 6).
- True CPU load from the idle threads, logged in PM2 and checked before
  take-off (#33366).
- MatekH743, MambaH743v4, the MicoAir boards, BETAFPV-F405, BlitzF745 and
  ARK_FPV now carry the full set of SFD feature enables and the SFD board
  defaults, with all frame types kept. Only SmallFastDronev1 and the
  TBS_LUCID_H7 family are quad-only builds.

### ArduPilot 4.7.1 and 4.7.2

The full list is in `ArduCopter/ReleaseNotes.txt`. For a SmallFastDrone
user, the main changes are:

- PSC_JERK_NE and PSC_JERK_D renamed (values kept).
- Simple mode fixed; Auto fixes for arc waypoints and RTL final descent.
- Follow: target state discarded when FOLL_SYSID changes, and no more
  automatic sysid detection.
- EKF: drag fusion with GPS yaw fixed; the optical flow terrain scale
  height sign fixed.
- IIS2MDC and QMC5883P compass changes (above); the board rotation is kept
  during gyro calibration.
