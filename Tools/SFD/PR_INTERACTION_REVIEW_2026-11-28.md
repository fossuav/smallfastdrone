# SFD PR interaction review, 28 November 2026

**Three interactions merit fixes before the next promotion.** In software-in-the-loop (SITL)
on the reviewed beta, a fence disarmed a vehicle that had just re-armed in the air, a gyro
change left the rate controller using the previous sensor's timestep, and zero-quality optical
flow repeatedly made the EKF advertise a valid relative position. Each has a different
regression test below.

This AI-assisted review covers the 81 entries in [prs.txt](prs.txt), including local adaptations,
on `SmallFastDrone-4.7-beta` at [e78fa9ff22][tip] (V4.7.3-beta6, refresh5 topup1).
The integrated difference from SFD base `a2b3fcd314` spans 513 commits and 249 files.
Of the 81 upstream PRs, 28 were merged and 53 were open on the review date. Their diffs
include stacked parents. For example, 59 touch the Copter test suite, 29 the EKF3 core
header, and 23 the optical-flow fusion file. The [per-PR table](#per-pr-review) records the
interface examined for each. Runtime evidence covers the cases identified below.

## Findings reproduced in SITL

### The floor fence can disarm an airborne vehicle after an ordinary re-arm

**#31005, #32768, #32398, #35105.** An in-air disarm sets both `disarmed_in_air` and
`land_complete`. The EKF accounts for the first flag when reporting a landing. The fence
can act on the second flag alone, while re-arming can also move an unlocked home and
therefore move the minimum-altitude fence.

In Stabilize with a manually enabled 25 m floor and `FENCE_ACTION=1`, the simulation
forced an in-air disarm at **67.949476 s** to establish the case. The vehicle accepted an
ordinary MAVLink re-arm at **67.966969 s** (`ARM.Forced=0`). Home moved from 584.08 to
624.35 m AMSL. At **68.039440 s** a new minimum-altitude breach disarmed the motors
(method 15), **72.47 ms after re-arming, about 40.1 m above the original ground**.
A separate run with a forced re-arm produced the same fence action after 55 ms.
A host check of the AltHold decision path also selected disarm for the fence and the
radio failsafe. The radio result has host evidence only.

Review both the home reset and the decisions that rely on a presumed landing. A
regression should exercise the ordinary re-arm above a manually enabled floor, a genuine
landing as a positive control, and continued availability of an explicit emergency disarm.
[Home on re-arm][home-on-re-arm] · [Disarm state][disarm-state] · [Land detector][land-detector] · [Fence decision][fence-decision] · [Failsafe decision][failsafe-decision]

### A primary gyro change leaves the rate controller on the old timestep

**#35366, #34208, #34642 and the fast-rate stack.** Both simulated IMUs were healthy.
At 30.06 s, with the motors disarmed, auxiliary function 188 switched the primary EKF core
from 0 to 1. The sensors sampled at 3,999 Hz and 760 Hz respectively. With decimation 1,
the median `RTDT.dtAvg` stayed at **250.06 µs** before and after the switch (100 and 99
observations). The new sensor period was **1,315.79 µs**, over five times the controller's
timestep. The buffer follows the AHRS primary gyro, while the raw-rate getter reads the
first usable gyro even when its caller supplies an instance.

Derive the controller timestep and the cached motor, notch, logging and target-interpolation
rates from the sensor feeding the buffer. Test switches in both directions with different
physical sensor rates and unchanged decimation. Include automatic lane selection when
reviewing the fix. The disarmed run establishes the timing error only. [Buffer selection][buffer-selection] · [Raw-rate getter][raw-rate-getter] · [Controller timing][controller-timing] · [Rate updates][rate-updates]

### Zero-quality optical flow repeatedly restores relative-position validity

**#33568, #34941, #35147, #35308, #34292.** An all-invalid collection window advances
`flowMeaTime_ms` without buffering a usable measurement. The relative-aiding entry check
accepts the recent callback time, and entering the mode stamps both the valid and fused
clocks. A sensor that keeps transmitting rejected reports can therefore restart aiding.

In AltHold at 3.62–3.64 m, **182 consecutive zero-quality samples over 18.2 s** produced
three stop/restart pairs, five seconds apart. Each restart followed the stop by 2.5 ms.
The EKF flags changed from `0x67` to `0x16f`, advertising current and predicted relative
position for one second each time. Fusion resumed within 0.12 s of restoring good flow.
The observed effect was estimator status. The run stayed in AltHold throughout.

Give the entry check a timestamp or flag for a usable sample and preserve the deliberate
startup grace period. Cover continuous rejected reports, a silent sensor and the return
of good flow. Preserve landed and below-focus behavior in the same test set. [Flow input][flow-input] · [Aiding readiness][aiding-readiness] · [Aiding entry][aiding-entry]

The local SITL evidence is under `build/sfd-reviews/e78fa9ff22/`. The DataFlash files
are `fence-ordinary-rearm.BIN`, `fence-rearm.BIN`, `gyro-switch.BIN` and
`flow-quality.BIN`. This build directory is ignored by Git.

## Other findings

### Navigation and mode transitions

- **A failed flow update can refresh the two-axis measurement time** (#33359, #33484,
  #34543, source trace). After a good sample, an ill-conditioned X variance can exit the
  next loop with both old axis bits set. An exit on Y can retain the old Y bit. The bits
  can renew the 500 ms measured-velocity window used for range-height switching. Innovation
  acceptance can also advance a timer before covariance checks reject the correction.
  Accumulate successfully updated axes for the current sample and test a numerical failure
  immediately after a good two-axis update. An unintended height switch remains unverified.
  [Axis loop][axis-loop] · [Fusion timers][fusion-timers] · [Two-axis timestamp][two-axis-timestamp] · [Range-height gate][range-height-gate]
- **Flow fusion and Loiter control limits can use different heights** (#33318, #33569,
  #33585, #33568, #34380, source trace). With fresh terrain-database data, an expired ground
  offset and no valid AGL-filter override, fusion can use the terrain database while the
  horizontal speed limit and gain still use the old estimate. The existing slope test flies
  with GPS and checks innovations. Exercise relative aiding on a slope, log both horizontal
  outputs, and agree on a common height-selection rule if the two consumers should match.
  The vertical climb ceiling has its own logic. [Fusion height][fusion-height] · [Horizontal control limits][horizontal-control-limits] · [Slope test][slope-test]
- **SmartRTL can accept an empty path** (#35119, host reproduction). Starting from a valid
  home, resetting the path without position produced `active=1, home_saved=1, points=0`.
  Position recovery before the next saved point can admit SmartRTL and reach its empty-path
  error. The stale home flag can also prevent a first-home retry after timeout. This state
  predates the queued reset in #35119. Invalidate the old path when discarding its points
  and test mode entry between position recovery and the first new point. [Path reset][path-reset] · [Home save][home-save] · [Mode entry][mode-entry] · [Empty-path handling][empty-path-handling]
- **THROW never sets the documented takeoff ground-effect flag** (#32972, #32553, local
  integration). THROW disables compensation while landed. When it enables compensation
  after liftoff, the detector has lost the condition needed to latch it. Across seven
  earlier flights on three builds, core 0 set `takeoff_expected` in 0/37 spool-up samples
  and 0/216 uprighting samples. Correct the refresh note. The evidence establishes flag
  behavior only. An altitude effect would need its own measurement. [THROW gate][throw-gate] · [Ground-effect latch][ground-effect-latch] · [Refresh note][refresh-note]
- **THROW reports a refused EKF source-set change as successful** (#32475, #34456,
  source trace). With a source set per core, the setter returns false. Three mode paths
  ignore it. Entry records a switch and completion can wait for a change that never took
  place. Use the return value for bookkeeping, messaging and the settling wait. RC and
  MAVLink already handle refusal. [Setter refusal][setter-refusal] · [THROW entry][throw-entry] · [Restoration] · [Completion]

### Motor control, timing and startup

- **Ordinary spool-up can remain blocked without ESC telemetry** (#31274, #33366,
  preprocessing and state-machine trace). With `HAL_WITH_ESC_TELEM=0`, the entire
  `Copter::takeoff_check()` body disappears. The motor state machine sets its block at
  ground idle, and ordinary AltHold and Stabilize then have no writer to release it.
  SkyViper Journey selects this configuration. SFD H7 enables telemetry. Give the latch
  an owner whenever the motor code sets it, and cover feature-off takeoff and feature-on
  refusal. The base already contains the mismatch. [Spool state][spool-state] · [Takeoff checks][takeoff-checks] · [Board configuration][board-configuration]
- **Peak CPU load can wrap before division** (#33366, compiled arithmetic probe).
  For 480,000 run cycles and 1,200 idle cycles, the 32-bit multiplication by 10,000
  reported **10.49%** load for **99.75%** utilization. A peak-only takeoff check can
  miss the overload. The interval average already uses wider arithmetic. Widen the
  multiplication and exercise both sides of the overflow threshold. [Load calculation][load-calculation] · [Peak accounting][peak-accounting] · [Peak consumer][peak-consumer]
- **Medium-rate logging can run at 250 Hz** (#34642, #30841 and the fast-rate stack,
  compiled decimator probe). The 8-bit divisor and counter turn intended divisors of
  400 and 800 into 144 and 32. Over ten seconds the medium RATE/PID path scheduled
  277 callbacks at 4 kHz and 2,500 at 8 kHz, versus the intended 100. Widen both values
  or schedule by elapsed time. Count emitted records in the high-rate regression.
  [Rate counter][rate-counter] · [Medium log divisor][medium-log-divisor] · [Log scheduling][log-scheduling]
- **A failed fast-rate buffer allocation can leave neither controller running** (inherited
  fast-rate path, source trace). A non-throwing allocation can fail while
  `using_rate_thread` still transfers ownership. The main loop yields and the worker
  gets no samples. Transfer ownership after allocation succeeds. A fault-injection test
  should verify that the main controller continues running. [Buffer allocation][buffer-allocation] · [Worker ownership][worker-ownership] · [Sample loop][sample-loop] · [Main-loop control][main-loop-control]
- **A partial ICP201XX FIFO failure can stall startup** (#34120, host A/B). A responsive
  barometer returning one packet indefinitely let the base initializer return. The new
  routine was still polling after 50 reads, holding the device semaphore while waiting
  for 14 packets. A permanent zero count already stalled the base. Preserve the settling
  threshold, bound the wait and propagate failure through initialization. The SFD notes
  list this sensor as future hardware. [FIFO wait][fifo-wait] · [Settling sequence][settling-sequence] · [Sensor initialization][sensor-initialization]

### Operator display and firmware delivery

- **The CRSF menu labels auxiliary function 188 as 105** (#34944, #35366, encoding trace).
  The default RC7/RC8 OSD parameter table ends at 105 (`GPSYAW_DIS`). The CRSF text
  encoder clamps the EKF Primary Core selection to that label. A read preserves stored
  value 188. The bitmap OSD displays the number, but its first local edit clamps it.
  Preserve unknown numeric values or extend the mapping. Cover both read and edit.
  [Menu labels][menu-labels] · [Bitmap edit][bitmap-edit] · [CRSF encoder][crsf-encoder] · [RC function number][rc-function-number]
- **DFU availability depends on the delivered bootloader and the MCU family** (#31770,
  #31216, artifact inspection and compiler probe). SmallFastDronev1 embeds a TBS_LUCID_H7
  binary built before the DFU change. Separately, the opted-in clock reset compiles against
  H743 headers and fails on four H7 register names with F405/F745 headers. The in-tree
  configurations enabling it resolve to H7. Verify the embedded bootloader per board and
  compile the option for each family claimed. Hardware DFU remains unverified. [Embedded image][embedded-image] · [Clock reset][clock-reset] · [Bootloader delivery note][bootloader-delivery-note]

## Simplifications and their limits

1. **Build the optical-flow Kalman gain mask once per sample.** The X and Y builders repeat
   the same 25 lines and read the same inhibition flags (#34933, #32471, #33498, #34209).
   Keep the two gain and covariance updates sequential because Y sees the result of X.
   [X gain mask][x-gain-mask] · [Y gain mask][y-gain-mask]
2. **Skip VALT's unit-weight blend for `0 < VALT_POS_EXPO ≤ 1`** (#32270). The sum of the
   two powers clamps to one over the entire stick range. An early return after the ordinary
   target update saves three `powf` calls. A float32 check across 10,001 stick positions,
   129 exponents and three loop periods found zero deviation from one. Zero itself selects
   a hard cutoff and needs its own branch. [VALT target][valt-target] · [VALT weighting][valt-weighting]
3. **Cancel the speed-limit factor in Loiter's modelled drag** (#33318, #33639). The same
   positive factor multiplies pilot acceleration and divides the drag term. The largest
   relative difference under float32 reassociation in the sampled grid was 1.94 × 10⁻⁷.
   Keep the final speed clip and the airframe drag feed-forward. [Acceleration scale][acceleration-scale] · [Drag term][drag-term] · [Velocity clip][velocity-clip]
4. **Decide the intended flow-rate limit before sharing a predicate** (#33484, #35307).
   At `EK3_FLOW_MAX=2.5`, a passing innovation admits −3 rad/s in ordinary fusion and
   rejects +3 rad/s. Initialization and recovery reject both magnitudes. Both signs pass
   at 2.4 rad/s. Changing this predicate changes behavior. Cover both directions first.
   [Ordinary fusion][ordinary-fusion] · [Axis recovery][axis-recovery] · [Initialization check][initialization-check]
5. **Try normal DroneCAN service during fast-boot discovery** (#32238). The special worker
   warmup spends five one-second intervals on discovery and status, delaying other normal
   publications. The normal loop already handles discovery and rate-limits status. Measure
   time to first normal publication on a bus before removing the warmup. The default
   synchronous startup uses a separate path. [Fast-boot discovery][fast-boot-discovery] · [Worker loop][worker-loop] · [Normal publications][normal-publications]
6. **Track shared commits once when restacking.** #34584 carries #34583, #33585 carries
   #35014, and #33507 carries #34457. #34630 joins the #33484 and #34543 stacks. Record
   these dependencies before changing manifest order and compare the resulting trees and
   test registrations. [Manifest dependencies][manifest-dependencies] · [Refresh parentage][refresh-parentage]
7. **Keep the two horizontal-velocity requirements distinct** (#33359, #33478). Range-height
   switching requires recent measured horizontal velocity. AGL vertical velocity can still
   help in unaided hover with synthetic horizontal position. Prior SITL measured a hover
   benefit and a cost over sloping ground. Applying the stronger predicate to both changes
   that tradeoff. Clarify the option description. [AGL velocity gate][agl-velocity-gate] · [Measured-velocity gate][measured-velocity-gate]

## Test coverage and refresh bookkeeping

The reviewed revision built for SITL Copter. The parameter scan covered 1,640 files with
zero reported problems. Six vehicle suites loaded with 864 test registrations. The earlier
topup full run recorded 161/165 on its first pass. Three exceptions passed alone, and one
THROW test remained intermittent in grouped runs. The full suite and fleet Replay figures
are from that topup. This review added the targeted runs above. [Topup test record][topup]

- **The generated test list misses Rover.** Against the 4.7 base `4197cedfb5`, the
  generator listed 165 tests and skipped `rover.py`, including #34543's
  `OSDEKFLanesDCMFallback`. Separately, #34292's airborne re-arm legs return early under
  #32768. Include Rover in test discovery and report which test legs actually ran.
  [Test generator][test-generator] · [Rover registration][rover-registration] · [Copter early return][copter-early-return]
- **Seven script API diagnostics were false positives.** Six tests install Lua text
  supplied by the test. The seventh passes the existing `crsf-menu.lua` example through
  a helper. Distinguish content installers from file installers in the checker and resolve
  the helper's literal argument. [API checker][api-checker] · [Content installer][content-installer] · [File installer][file-installer]
- **The standard Replay comparison cannot validate landed-state interactions.** All 423
  inputs matched refresh5. The cache represents 381 distinct logs, and none of the input
  files carries `RFRN.Flags2`. The comparison therefore cannot exercise the recorded
  armed-and-landed input shared by #35105, #32232 and #35312. The earlier analysis that
  reconstructed events has a different input basis. [Replay inventory][replay-inventory] · [Reconstructed inputs][reconstructed-inputs]
- **The lock alone does not identify topup1.** Seven upstream heads had moved from
  `applied.lock`. Four had targeted ports (#33484, #34292, #35147, #35280) and three
  were parent restacks (#34630, #35307, #35312). The table records both hashes wherever
  they differ. Record the incorporated heads alongside future topups so a refresh can
  distinguish new work from an existing port. [Locked heads][locked-heads] · [Topup deltas][topup-deltas]

## Per-PR review

Rows follow [manifest order](prs.txt). Each gives the interaction examined on the integrated
beta. The commit column gives the [refresh5 lock](applied.lock), followed by the upstream
head on 28 November when it differed. The public analysis archive had an individual
record for 65 PRs. Each available record is linked in its row.

| Upstream PR | Interaction on the reviewed beta | Upstream state | Commit |
| --- | --- | --- | --- |
| [#32397](https://github.com/ArduPilot/ardupilot/pull/32397) | Reports the reason for the EKF failsafe. Read its messages with the position expectation in #32514 and mode restoration in #34696. | Merged | `63e3849262` |
| [#33639](https://github.com/ArduPilot/ardupilot/pull/33639) | Scales pilot acceleration under the EKF speed cap. Its scale cancels in #33318’s modelled drag term, but the actual speed cap still applies. | Merged | `1f2dd08d03` |
| [#34057](https://github.com/ArduPilot/ardupilot/pull/34057) | Ground yaw learning shares observability assumptions with #33498 and #34942. Keep the stationary yaw reference separate from flow-based corrections. | Merged | `f2d42a175e` |
| [#34120](https://github.com/ArduPilot/ardupilot/pull/34120) | Low-noise barometer startup feeds the height stack. The increased FIFO settling threshold widens the set of sensor faults that stall boot. | Merged | `01e03202ed` |
| [#33990](https://github.com/ArduPilot/ardupilot/pull/33990) | Rejects invalid digital ESC telemetry symbols. #31274 consumes the resulting error signal. #30841 controls recording independently of that signal. | Merged | `4f5c0720fe` |
| [#27893](https://github.com/ArduPilot/ardupilot/pull/27893) | The Invensense fast-sampling backend supplies the rate thread. Mixed sensor sample rates matter when #35366 changes the primary IMU. | Merged | `5c1bf145dc` |
| [#33498](https://github.com/ArduPilot/ardupilot/pull/33498) | Limits learning of yaw gyro bias without a yaw reference. #34933 maintains covariance for excluded states. Both flow axes must agree on the mask. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/33498) | Merged | `d6eea72cd9` |
| [#34432](https://github.com/ArduPilot/ardupilot/pull/34432) | Separates the barometer ground-effect correction from a height-source transition. Check alongside #32972’s takeoff deweighting and #32553’s recovery. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34432) | Merged | `f2be29f74e` |
| [#33569](https://github.com/ArduPilot/ardupilot/pull/33569) | Configures height-dependent navigation gain. It consumes the same height calculation as #33318’s flow speed limit. Neither picks direct SRTM here. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/33569) | Merged | `d5eacd52fd` |
| [#30980](https://github.com/ArduPilot/ardupilot/pull/30980) | Moves motor output work relative to the rate loop. Keep #31274’s error reporting and ordinary output checks independent of motor pulse cadence. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/30980) | Merged | `95f9a69238` |
| [#34491](https://github.com/ArduPilot/ardupilot/pull/34491) | Makes Replay tolerate records with shorter historical layouts. It prevents over-read. A landed bit absent from an old log still has no measurement. | Merged | `d30e710e95` |
| [#34882](https://github.com/ArduPilot/ardupilot/pull/34882) | Services DisplayPort requests from the OSD thread even under scripted drawing. #34809 controls drawing and flushing the same frame. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34882) | Merged | `2ea4382b32` |
| [#34809](https://github.com/ArduPilot/ardupilot/pull/34809) | Makes script and screen drawing share a frame. The DisplayPort reply service from #34882 must continue while a script owns drawing. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34809) | Merged | `ea1a881ad7` |
| [#34208](https://github.com/ArduPilot/ardupilot/pull/34208) | Interpolates attitude targets between main-loop updates. The interpolation cadence and controller timing both depend on the selected gyro’s real rate. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34208) | Merged | `d9825b9c83` |
| [#34533](https://github.com/ArduPilot/ardupilot/pull/34533) | Supplies SITL flow offset injection to #33484 and #34292. Its single merged implementation is sufficient for both sets of tests. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34533) | Merged | `c70437775c` |
| [#35039](https://github.com/ArduPilot/ardupilot/pull/35039) | Addresses inverted takeoff detection. #34678 retains the separate fast-loop ordering case. Evidence for one condition does not cover the other. | Merged | `c177dc2466` |
| [#35173](https://github.com/ArduPilot/ardupilot/pull/35173) | Changes EKF compiler optimization settings. It replaces the old local flash-saving edits and has no separate control-state dependency. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/35173) | Merged | `fde5fe5a87` |
| [#35077](https://github.com/ArduPilot/ardupilot/pull/35077) | Adds the flow focus-altitude gate. #34292 handles the landed-zero exception. Preserving the parameter storage slot preserves the numeric value across the rename, although its meaning changed. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/35077) | Merged | `9c25e44f45` |
| [#34583](https://github.com/ArduPilot/ardupilot/pull/34583) | Samples throttle-gain boost once per loop and uses the relevant timestep for mix slew. #34584 carries the shared commits and records the modifiers. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34583) | Merged | `b23058ae09` |
| [#34584](https://github.com/ArduPilot/ardupilot/pull/34584) | Publishes rate modifiers for the faster controller. Keep main-loop state publication distinct from running the controller once per gyro sample. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34584) | Merged | `e35809e6c0` |
| [#35105](https://github.com/ArduPilot/ardupilot/pull/35105) | Makes armed-and-landed state available to the EKF and Replay. Interacts with #32232’s substituted range and #35312’s landed variance hold. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/35105) | Merged | `d09477970a` |
| [#34944](https://github.com/ArduPilot/ardupilot/pull/34944) | CRSF exposes OSD parameter slots to the transmitter. The RC7/RC8 auxiliary-function metadata inherited by this path cannot represent #35366’s option 188. | Merged | `2eddf8ce0c` |
| [#30841](https://github.com/ArduPilot/ardupilot/pull/30841) | Lets users choose which ESC telemetry is logged. Fast-rate medium logging can still flood the same logger even with ESC logging reduced. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/30841) | Merged | `8ea1891fc6` |
| [#35306](https://github.com/ArduPilot/ardupilot/pull/35306) | Decodes older rangefinder records for Replay. It restores rangefinder input for old logs. Recovering the landed indication is a separate issue. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/35306) | Merged | `08580d258c` |
| [#35347](https://github.com/ArduPilot/ardupilot/pull/35347) | Corrects AID_NONE height, including the origin correction. #32768 dropped its copy and #35146 dropped its competing keep-height implementation. | Merged | `7fd6de4c80` |
| [#34941](https://github.com/ArduPilot/ardupilot/pull/34941) | Discounts tilt-withheld flow from the timeout. Distinguish this deliberate hold from claiming fresh measurements after invalid callbacks. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34941) | Merged | `9e0dbfd526` |
| [#34456](https://github.com/ArduPilot/ardupilot/pull/34456) | Refuses manual source-set changes under per-core source selection. #35366 provides a separate lane switch. Some callers still announce success on refusal. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34456) | Merged | `a2c786613f` |
| [#32398](https://github.com/ArduPilot/ardupilot/pull/32398) | Allows zero arming delay. This makes it important to check the airborne re-arm case separately from failsafe behavior deliberately tied to the delay. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/32398) | Merged | `6f1a1fad49` |
| [#31005](https://github.com/ArduPilot/ardupilot/pull/31005) | The floor fence protects against a manual zero-throttle disarm. Its independent landed branch can still disarm after an airborne re-arm. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/31005) | Open | `a2dcc51bb7` |
| [#32232](https://github.com/ArduPilot/ardupilot/pull/32232) | Supplies ground clearance before movement. Together with #35105 and #35312 this changes whether the landed hold can operate with a low-range reading. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/32232) | Open | `158e8386a3` |
| [#31274](https://github.com/ArduPilot/ardupilot/pull/31274) | Motor diagnostics consume ESC errors after #33990. Copter’s ordinary spool-up gate shared with #33366 has an inherited feature-off mismatch. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/31274) | Open | `85637708f4` |
| [#32391](https://github.com/ArduPilot/ardupilot/pull/32391) | Separates level checking from other arming checks. The level-check bit and its stored configuration also affect pending arm retries under #32401. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/32391) | Open | `504742adf1` |
| [#32238](https://github.com/ArduPilot/ardupilot/pull/32238) | Fast boot changes startup timing. Treat sensor initialization that can block indefinitely (#34120) separately from optional boot delays. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/32238) | Open | `47714568af` |
| [#32471](https://github.com/ArduPilot/ardupilot/pull/32471) | Hover Z-bias learning interacts with #32473 and #34209. The confirmed covariance admission rules must survive any consolidation. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/32471) | Open | `4130ed9fde` |
| [#32768](https://github.com/ArduPilot/ardupilot/pull/32768) | Protects the vertical datum during airborne re-arm and maintains disarmed_in_air. Fence and failsafe disarm paths still consult land_complete alone. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/32768) | Open | `ed26188628` |
| [#32553](https://github.com/ArduPilot/ardupilot/pull/32553) | Resets terrain offset after ground effect clears. An input window that never latches has no corresponding falling edge. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/32553) | Open | `987982e519` |
| [#32972](https://github.com/ArduPilot/ardupilot/pull/32972) | Changes barometer height treatment around takeoff on top of #32768. The branch’s documented ground-effect window is unreachable in THROW. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/32972) | Open | `467dfa2fff` |
| [#34362](https://github.com/ArduPilot/ardupilot/pull/34362) | Tightens the ground-effect detector’s touchdown decision. Keep its touchdown and takeoff state transitions independently testable. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34362) | Open | `124bf38526` |
| [#35146](https://github.com/ArduPilot/ardupilot/pull/35146) | Stops horizontal aiding when the selected set has no source. #32514 uses its source predicate. #35347 already handles the overlapping height case. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/35146) | Open | `718eed6734` |
| [#32514](https://github.com/ArduPilot/ardupilot/pull/32514) | Controls when Copter expects a horizontal solution. #32270 and #34696 consume the resulting failsafe state when entering and restoring a mode. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/32514) | Open | `b76fca4d78` |
| [#33366](https://github.com/ArduPilot/ardupilot/pull/33366) | Adds CPU load windows, takeoff limits and PM2. The peak path inherits a 32-bit overflow. The takeoff code also sits inside the ESC telemetry guard. | Open | `5c87069c35` |
| [#29000](https://github.com/ArduPilot/ardupilot/pull/29000) | Coordinates temperature calibration and fast-loop ownership. The mixed-gyro timing and logging width findings apply to the same running controller. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/29000) | Open | `16f83c1f3b` |
| [#31216](https://github.com/ArduPilot/ardupilot/pull/31216) | Adds the Borg H7 board and bootloader assets. A rebuilt binary for one target does not update other boards’ embedded bootloaders. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/31216) | Open | `ba01eac9ac` |
| [#31770](https://github.com/ArduPilot/ardupilot/pull/31770) | Adds a DFU path. H7 clock register names are used on an opt-in path with F4/F7 branches. The SFD embedded bootloader has its own release dependency. | Open | `ce7c7303c5` |
| [#32401](https://github.com/ArduPilot/ardupilot/pull/32401) | Pending arming can request an EKF bootstrap reset. Replay needs the DAL event added by the stack. Old logs cannot recover an unrecorded reset. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/32401) | Open | `9a088df07f` |
| [#32473](https://github.com/ArduPilot/ardupilot/pull/32473) | Adds mode-dependent bias inhibition on top of #32471. Its effects reach the covariance and gain calculations used by both flow axes. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/32473) | Open | `283e9583fd` |
| [#32270](https://github.com/ArduPilot/ardupilot/pull/32270) | Introduces VALT and an EKF failsafe action. The positive expo interval through one is an exact mathematical simplification in its target blend. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/32270) | Open | `16e20eba19` |
| [#34696](https://github.com/ArduPilot/ardupilot/pull/34696) | Restores Loiter or PosHold after recovery. A valid horizontal position and the failsafe clearing are separate conditions, relevant to invalid-flow re-entry. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34696) | Open | `89a96878eb` |
| [#33318](https://github.com/ArduPilot/ardupilot/pull/33318) | Loiter feeds forward modelled braking and consumes EKF limits. The direct-SRTM height mismatch and the cancellable drag scale are independent findings. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/33318) | Open | `532c337a89` |
| [#33359](https://github.com/ArduPilot/ardupilot/pull/33359) | Range-height switching requires recent measured horizontal velocity. A retained flow-axis bit can refresh the clock after a numerical fusion exit. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/33359) | Open | `de30870b32` |
| [#33478](https://github.com/ArduPilot/ardupilot/pull/33478) | Uses AGL-filter vertical velocity. The archive records useful unaided-hover behavior. Substituting #33359’s stricter measured-speed gate would change it. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/33478) | Open | `d1bf6d5093` |
| [#35014](https://github.com/ArduPilot/ardupilot/pull/35014) | Carries terrain state across a vertical datum reset and is already in #33585. Preserve the common commits once for both PRs. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/35014) | Open | `bd3e5c1442` |
| [#33585](https://github.com/ArduPilot/ardupilot/pull/33585) | Keeps flow navigation operating above rangefinder reach. #34851 changes when ground is considered recent and #34380 changes the controller ceiling. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/33585) | Open | `a0b981f17e` |
| [#34363](https://github.com/ArduPilot/ardupilot/pull/34363) | Logs EKF height/flow diagnostics per core. Use the core field when validating #35366 switches and landed/flow behavior on non-primary lanes. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34363) | Open | `0eb1fc7a2f` |
| [#33484](https://github.com/ArduPilot/ardupilot/pull/33484) | Recovers a rejected flow axis. Numerical failures still reach recovery, but can leave stale evidence for #33359. Its signed-rate and ordinary-fusion gates also disagree. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/33484) | Open | `2d41aa6397` → `e38e350409` |
| [#34292](https://github.com/ArduPilot/ardupilot/pull/34292) | Inhibits synthetic ground zeros on airborne evidence. #32768 prevents the isolated PR’s two re-arm test legs reaching their intended path in this build. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34292) | Open | `2fa1398001` → `5179acea23` |
| [#34783](https://github.com/ArduPilot/ardupilot/pull/34783) | Publishes PX4Flow data from the main loop. It removes a producer/consumer race underlying older ordering workarounds. #35308 still needs coherent samples. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34783) | Open | `c0c1aeab19` |
| [#34851](https://github.com/ArduPilot/ardupilot/pull/34851) | Keeps measured ground valid briefly after range height ends. Keep the #34380 fallback interaction in checks covering the #33585 range transition. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34851) | Open | `52c23e263f` |
| [#34933](https://github.com/ArduPilot/ardupilot/pull/34933) | Corrects covariance for states excluded from the flow gain. The same gate-building code is repeated across axes alongside #32471 and #33498. | Open | `47d399e569` |
| [#33507](https://github.com/ArduPilot/ardupilot/pull/33507) | Estimates AGL Z bias and shares the floor-state work with #34457. The landed substitution and hold must be tested with a real landed flag. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/33507) | Open | `8c12507850` |
| [#34457](https://github.com/ArduPilot/ardupilot/pull/34457) | Stops vertical velocity accumulating at the AGL floor. Its commits are carried by #33507. Preserve a single implementation when restacking. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34457) | Open | `f3121b1ccb` |
| [#35366](https://github.com/ArduPilot/ardupilot/pull/35366) | Selects a primary EKF core. With physical IMUs of different rates it exposes a rate-controller timing defect. Its option also exceeds the transmitter menu table. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/35366) | Open | `9dbd5880df` |
| [#34543](https://github.com/ArduPilot/ardupilot/pull/34543) | Displays per-lane state. Numerical fusion outcomes affect the displayed status, and the only Rover DCM-fallback test is omitted by the SFD runner. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34543) | Open | `e559e10629` |
| [#34630](https://github.com/ArduPilot/ardupilot/pull/34630) | Displays per-axis flow recovery and its quality floor. It consumes #33484’s axis state and #34543’s display. Check what each timestamp actually measures. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34630) | Open | `c2b2e05146` → `976953077b` |
| [#35147](https://github.com/ArduPilot/ardupilot/pull/35147) | Initializes velocity at relative-aiding entry. It inherits the distinction between callback arrival and a usable sample. The topup also resets tilt-withheld time here. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/35147) | Open | `0aa8103c10` → `f7cc26500b` |
| [#35307](https://github.com/ArduPilot/ardupilot/pull/35307) | Extends single-axis recovery to terrain or range height. Preserve its height restart confirmation and the flow-rate checks when sharing common predicates. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/35307) | Open | `0dbca93b8a` → `8d5eeed4d1` |
| [#35308](https://github.com/ArduPilot/ardupilot/pull/35308) | Averages usable flow samples between EKF updates. All-invalid windows can still advance the receive timestamp read by the relative-aiding entry predicate. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/35308) | Open | `ed842aef96` |
| [#35312](https://github.com/ArduPilot/ardupilot/pull/35312) | Holds landed flow velocity variance. Its benefit depends on landed status and on the valid/substituted range supplied by other stack pieces. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/35312) | Open | `d467de19e3` → `c331138ef8` |
| [#33543](https://github.com/ArduPilot/ardupilot/pull/33543) | Counts loaded defaults. A clean parameter-table scan validates structural indices. Saved-index compatibility and changed meanings still need separate checks. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/33543) | Open | `9f1b08db4e` |
| [#33568](https://github.com/ArduPilot/ardupilot/pull/33568) | Allows flow fallback on GPS loss. The entry predicate can accept continuing callbacks without any usable flow measurement. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/33568) | Open | `1b5de6d876` |
| [#34380](https://github.com/ArduPilot/ardupilot/pull/34380) | Relaxes the flow height ceiling where navigation can continue. Keep the explicit #33585/#34851 handling separate from the horizontal-speed limit finding. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34380) | Open | `2b1e09671f` |
| [#34942](https://github.com/ArduPilot/ardupilot/pull/34942) | Handles height and vertical-velocity corrections at rest. Airborne re-arm and convincing evidence of rest must remain distinguishable to all consumers. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34942) | Open | `641c394960` |
| [#33879](https://github.com/ArduPilot/ardupilot/pull/33879) | Persists the notch tracking mode. The 4.7 base stopped seeding the second-notch defaults. Persist-on-tune and rate-thread sample-rate changes are different concerns. | Open | `fc86a44d6a` |
| [#34209](https://github.com/ArduPilot/ardupilot/pull/34209) | Suppresses horizontal accel-bias learning in unaided flight. Any shared flow mask must retain axis-specific inhibition and the existing covariance treatment. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34209) | Open | `634669a051` |
| [#34642](https://github.com/ArduPilot/ardupilot/pull/34642) | Models different gyro rates in SITL. It made the wrong fast-loop timestep observable on the exact shipping source with a disarmed lane switch. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34642) | Open | `b7da352cc3` |
| [#34210](https://github.com/ArduPilot/ardupilot/pull/34210) | Advanced LAND failsafe controls a distinct fallback. Preserve that mode choice when fixing the earlier landed-state disarm decision. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34210) | Open | `4836c83d44` |
| [#34678](https://github.com/ArduPilot/ardupilot/pull/34678) | Handles the fast rate thread running after flight-mode code during takeoff. It shares land_complete with #35039 and #32768, which cover different transitions. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/34678) | Open | `d4be1a090c` |
| [#35119](https://github.com/ArduPilot/ardupilot/pull/35119) | Queues SmartRTL path reset. A home reset without position can leave active/home-saved flags from an earlier path even though all points were cleared. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/35119) | Open | `ebd956ae15` |
| [#35122](https://github.com/ArduPilot/ardupilot/pull/35122) | Non-GPS position LEDs use the estimator’s relative-position status. False freshness is an upstream input concern. No independent LED failure was demonstrated. | Open | `2939e3daca` |
| [#35280](https://github.com/ArduPilot/ardupilot/pull/35280) | Block-reads detected CRSF traffic. It shares RX/telemetry timing with the parameter menu, but the option-188 display error occurs after decoding. | Open | `9ce3e5a737` → `2cf1a2c0a9` |
| [#32475](https://github.com/ArduPilot/ardupilot/pull/32475) | Source-set requests now return a refusal that this caller ignores. The local barometer gate is also inconsistent with the ground-effect latch. [Record](https://github.com/fossuav/ardupilot-pr-analysis/tree/main/32475) | Open | `be66da2b6a` |

[tip]: https://github.com/fossuav/smallfastdrone/tree/e78fa9ff2237b765f19a827933324778c897f882
[topup]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/SFD/REFRESH_NOTES.md#L19
[buffer-selection]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_InertialSensor/FastRateBuffer.cpp#L79
[raw-rate-getter]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_InertialSensor/AP_InertialSensor.h#L171
[controller-timing]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/rate_thread.cpp#L306
[rate-updates]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/rate_thread.cpp#L467
[home-on-re-arm]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/AP_Arming_Copter.cpp#L763
[disarm-state]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/AP_Arming_Copter.cpp#L955
[land-detector]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/land_detector.cpp#L251
[fence-decision]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/fence.cpp#L66
[failsafe-decision]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/events.cpp#L482
[flow-input]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF3/AP_NavEKF3_Measurements.cpp#L327
[aiding-readiness]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF3/AP_NavEKF3_Control.cpp#L692
[aiding-entry]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF3/AP_NavEKF3_Control.cpp#L542
[axis-loop]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF3/AP_NavEKF3_OptFlowFusion.cpp#L632
[fusion-timers]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF3/AP_NavEKF3_OptFlowFusion.cpp#L857
[two-axis-timestamp]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF3/AP_NavEKF3_OptFlowFusion.cpp#L944
[range-height-gate]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF3/AP_NavEKF3_PosVelFusion.cpp#L1648
[fusion-height]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF3/AP_NavEKF3_OptFlowFusion.cpp#L432
[horizontal-control-limits]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF3/AP_NavEKF3_Outputs.cpp#L503
[slope-test]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/autotest/arducopter.py#L21661
[path-reset]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_SmartRTL/AP_SmartRTL.cpp#L969
[home-save]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_SmartRTL/AP_SmartRTL.cpp#L287
[mode-entry]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/mode_smart_rtl.cpp#L20
[empty-path-handling]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/mode_smart_rtl.cpp#L133
[spool-state]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_Motors/AP_MotorsMulticopter.cpp#L731
[takeoff-checks]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/takeoff_check.cpp#L10
[board-configuration]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_HAL_ChibiOS/hwdef/skyviper-journey/hwdef.dat#L139
[load-calculation]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_HAL_ChibiOS/hwdef/common/sysperf.c#L255
[peak-accounting]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_HAL_ChibiOS/hwdef/common/sysperf.c#L266
[peak-consumer]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/takeoff_check.cpp#L52
[rate-counter]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/rate_thread.cpp#L158
[medium-log-divisor]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/rate_thread.cpp#L480
[log-scheduling]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/rate_thread.cpp#L352
[throw-gate]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/baro_ground_effect.cpp#L12
[ground-effect-latch]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_GroundEffect/AP_GroundEffect.cpp#L91
[refresh-note]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/SFD/REFRESH_NOTES.md#L2724
[setter-refusal]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF/AP_NavEKF_Source.cpp#L156
[throw-entry]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/mode_throw.cpp#L121
[restoration]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/mode_throw.cpp#L150
[completion]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/mode_throw.cpp#L1263
[menu-labels]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_OSD/AP_OSD_ParamSetting.cpp#L223
[bitmap-edit]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_OSD/AP_OSD_ParamScreen.cpp#L320
[crsf-encoder]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_RCTelemetry/AP_CRSF_Telem.cpp#L1706
[rc-function-number]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/RC_Channel/RC_Channel.h#L379
[fifo-wait]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_Baro/AP_Baro_ICP201XX.cpp#L428
[settling-sequence]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_Baro/AP_Baro_ICP201XX.cpp#L126
[sensor-initialization]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_Baro/AP_Baro_ICP201XX.cpp#L98
[embedded-image]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_HAL_ChibiOS/hwdef/SmallFastDronev1/hwdef.dat#L7
[clock-reset]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/AP_Bootloader/AP_Bootloader.cpp#L285
[bootloader-delivery-note]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/SFD/REFRESH_NOTES.md#L2238
[buffer-allocation]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_InertialSensor/FastRateBuffer.cpp#L40
[worker-ownership]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/rate_thread.cpp#L489
[sample-loop]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/rate_thread.cpp#L248
[main-loop-control]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/Attitude.cpp#L17
[x-gain-mask]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF3/AP_NavEKF3_OptFlowFusion.cpp#L650
[y-gain-mask]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF3/AP_NavEKF3_OptFlowFusion.cpp#L816
[valt-target]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/mode_valt.cpp#L83
[valt-weighting]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/ArduCopter/mode_valt.cpp#L102
[acceleration-scale]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AC_WPNav/AC_Loiter.cpp#L344
[drag-term]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AC_WPNav/AC_Loiter.cpp#L364
[velocity-clip]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AC_WPNav/AC_Loiter.cpp#L391
[ordinary-fusion]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF3/AP_NavEKF3_OptFlowFusion.cpp#L855
[axis-recovery]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF3/AP_NavEKF3_OptFlowFusion.cpp#L961
[initialization-check]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF3/AP_NavEKF3_OptFlowFusion.cpp#L1134
[fast-boot-discovery]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_DroneCAN/AP_DroneCAN.cpp#L521
[worker-loop]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_DroneCAN/AP_DroneCAN.cpp#L537
[normal-publications]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_DroneCAN/AP_DroneCAN.cpp#L538
[manifest-dependencies]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/SFD/prs.txt#L35
[refresh-parentage]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/SFD/prs.txt#L80
[agl-velocity-gate]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF3/AP_NavEKF3_PosVelFusion.cpp#L886
[measured-velocity-gate]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/libraries/AP_NavEKF3/AP_NavEKF3_PosVelFusion.cpp#L1648
[test-generator]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/SFD/run_sfd_tests.sh#L65
[rover-registration]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/autotest/rover.py#L7562
[copter-early-return]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/autotest/arducopter.py#L9583
[api-checker]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/SFD/check_test_api.py#L121
[content-installer]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/autotest/vehicle_test_suite.py#L5394
[file-installer]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/autotest/vehicle_test_suite.py#L15577
[replay-inventory]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/SFD/REFRESH_NOTES.md#L1826
[reconstructed-inputs]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/SFD/REFRESH_NOTES.md#L1837
[locked-heads]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/SFD/applied.lock#L1
[topup-deltas]: https://github.com/fossuav/smallfastdrone/blob/e78fa9ff2237b765f19a827933324778c897f882/Tools/SFD/REFRESH_NOTES.md#L19
