# SFD PR status

A periodic check of every open PR in `prs.txt`. For each one it records whether
the PR needs a rebase, whether it has a CI failure of its own making, which
AI-review findings and maintainer comments are still open, and what was done
about them. Each pass adds a dated section at the top, and older passes stay
below for comparison. Per-PR detail and decisions still belong in
`../ardupilot-pr-analysis/<PR>/README.md`; this file is the cross-PR view.

## How to take a pass

```sh
Tools/SFD/ai_review_status.py --sweep     # AI round per PR, stale or current, open PRs missing from the manifest
gh pr view <N> --repo ArduPilot/ardupilot --json mergeable,mergeStateStatus   # CONFLICTING/DIRTY = rebase
git merge-tree --write-tree --name-only --no-messages upstream/master <pr-head>  # which files conflict
python3 .claude/skills/pr-checks/ci_failures.py <N> --repo ArduPilot/ardupilot # failing CI and why
Tools/SFD/ai_review_status.py --detail <N> # the latest round's text, to compare against the PR's notes
```

A PR whose head has not moved since its latest AI round still has every
finding of that round in its code. The question is whether each finding was
answered on the PR, recorded as declined or deferred in its notes, or is still
open. Check the PR's notes for the round's head SHA first. If it is missing,
the round was never triaged.

---

## 2026-12-14: rebase scan; #32232 and #33366 rebased and pushed

Scan of the 57 open manifest PRs against master `a74db4b1e6` (GitHub
mergeable plus `git merge-tree`). Only #32232 (rishabsingh3003) and #33366
(robertlong13) conflicted, both known since 12-08. Stacks checked by
patch-id: none carries a commit master has, and every stacked PR carries
its base PR's current patches (#34630's copy of #34543's lane status
commit differs only in context, from #33484 under it). 38 open PRs of ours
outside the manifest conflict; left alone.

Both rebuilt by cherry-pick in `../pr-rebase-1214`, rerere off, and pushed
as maintainer edits at Andy's word, leases pinned to the old heads:

| PR | old head | new head (commits) | resolution |
|----|----|----|----|
| #32232 | `158e8386a3` | `12facc9889` (14) | test list union beside EK3_PerCoreLogging(Gated); the rename commit also renames the `takeOffDetected` #35077 added to `FuseOptFlow()` (the beta's line) |
| #33366 | `5c87069c35` | `a6d8b8cc06` (7) | master's #34070 guard in `takeoff_check()`; TKOFF_CPU_AVG/PEAK and `takeoff_load_*` moved out of the HAL_WITH_ESC_TELEM block to `FRAME_CONFIG != HELI_FRAME && AP_CPU_IDLE_STATS_ENABLED`, indices 60/61 unchanged |

Checks:

- Each tree equals master merged with the old head apart from the
  resolutions above.
- #32232: every commit builds (SITL copter); plane and Replay at the head.
  Pass: EKF3RangeFinderOnGround, OpticalFlowFocusAlt,
  EK3YawAlignEachTakeoff, OpticalFlow, RangeFinder.
- #33366: SITL copter and heli, CubeOrange, and CubeOrange with
  HAL_WITH_ESC_TELEM 0 build at the head; with the PR's old guards the
  last fails on `takeoff_cpu_avg_max`. TakeoffCheck passes. Commits 4-6
  do not build on CubeOrange (`get_system_load()` leaves AP_HAL::Util
  before ChibiOS and Copter stop using it); range-diff shows them
  unchanged, so as on the old base.
- check_branch_conventions passes on both, flake8 on #32232.

Comments drafted for both, not posted. REFRESH_NOTES: a recipe for
#33366 against 4.7 (no #34070), and the rename fixup no longer needed for
#35077's line.

## 2026-12-10: #35599 merged; flow stack restacked, five conflicts rebased, pushed

rmackay9's #35599 (SIM_FLOW_QUAL, our two commits patch-identical plus his
OpticalFlowQuality test) merged 2026-12-09. #33484's stack and #35471
carried the two commits; they drop by patch-id. Of the open manifest PRs,
five conflicted with master `e14e58d0f3`: #32391, #32768, #32972, #34696
and #35471. 18 other open PRs of ours conflict and are not in the
manifest; left alone.

Rebuilt by cherry-pick as `rb1210/<PR>` in `../pr-rebase-1210`, rerere
off. Resolutions:

- #35471: its test registration beside #35599's OpticalFlowQuality, union.
- #32391: master's rebalanced Copter buckets (`0d59c702e7`) moved the list
  it registered in; ArmLevelCheck now follows ArmSwitchAfterReboot in
  tests1e. Its branch had been force-pushed on 12-09 onto its old base.
- #34696: FS_OPTIONS doc, master's bit 2 now "Guided or Follow" (#31412);
  kept with the PR's bit 6.
- #32768 (pure rebase, with #32972): its QuadPlane registration beside
  KalaupapaCanyonRun and VTOLMissionItemTypes, union. #32972 carries the
  resolved commit and its own six.

Checks:

- The flow stack trees equal master merged with the old head; the five
  conflicted ones do outside the conflicted file. Range-diff changes only
  the resolved commits and drops the two SIM_FLOW_QUAL commits.
- Copter SITL at every head, replay at every EKF head, plane at #35471,
  #32391, #32972 and #35312, blimp at #32972; single-precision replay and
  AP_DAL_Standalone at #35471, #32972 and #35312. #34630 onwards change
  the waf configure options, so they need a reconfigure.
- Pass: EK3_FlowNoUsableSampleNoAiding and OpticalFlowQuality (#35471),
  ArmLevelCheck, EKFFailsafeRestoreMode, QuadPlane
  AmslAltPreservedAfterUpdateHomeAtDifferentElevation (#32972),
  OpticalFlowQuality and EK3_FlowAxisLockoutRecovery (#33484),
  OpticalFlowQuality, EK3_FlowAxisLockoutRecovery,
  EK3_FlowVelocityAtAidingStart and OSDEKFLanes (#35312).
- check_branch_conventions and flake8 pass on all ten; all ten merge
  cleanly with the later master `2def6cfed0` (board additions only).

Pushed in one atomic push, leases pinned to the old heads; all ten
mergeable afterwards.

| PR | old head (commits) | new head (commits) |
|----|----|----|
| #33484 | `6c5552db49` (19) | `a0078290ef` (17) |
| #34630 | `c34aebb479` (49) | `5a24d2cebb` (47) |
| #35147 | `1eb09471cc` (57) | `30fab140ac` (55) |
| #35307 | `1b153e02e0` (68) | `933c9f149a` (66) |
| #35312 | `8590b717ac` (72) | `47e4fc2781` (70) |
| #35471 | `8250f3e021` (4) | `410eb5fb38` (2) |
| #32391 | `c15eaa1ddf` (3) | `d6ad4a2305` (3) |
| #34696 | `89a96878eb` (5) | `cdad2e8bd0` (5) |
| #32768 | `1f5b43d7fc` (42) | `7820b173ff` (42) |
| #32972 | `442a65ff36` (48) | `ed3f3c58fd` (48) |

#35614 redesigned after Andy's talk with rmackay9 (a default set at
startup, ground clearance plus 5 cm, documented): Copter sets
FLOW_ALT_MIN's default once, in `read_rangefinder()` the first time a
downward range finder exists while disarmed (DroneCAN backends appear on
the first reading, after CAN has started, so a default at init varied
by boot; Andy chose this over documenting or skipping DroneCAN). EKF and
DAL commits dropped. Full self-review, APPROVE; the review found the
test left 1.55 stored for the next test in a CI session (fixed and shown
in one SITL session) and refuted an on-ground EKF failsafe. Force-pushed
`a44984e5e6` -> `60935eaa0d`. The 12-09 record's "a boot-time default loses a stored 0" was
wrong for ground stations (PARAM_SET forces the save); corrected in
`../ardupilot-pr-analysis/35614/` (`cf5489c`). Title and description
posted; added to `prs.txt` at Andy's word.

#34380 restacked on #35614 (Andy): #35614's three commits between
#33585's 25 and #34380's own 7, base unchanged (`9eebb3a8b2`).
Force-pushed `893ca338bc` -> `6220b4de84` (35 commits); the tree differs
by exactly #35614's patch and range-diff marks the own commits `=`.
Copter, plane and replay build; 16 of 17 flow and fence tests pass, and
the high landings disarm 8 of 8 (4 of 8 before). ModeFlowHold's "HEST
did not converge" is the stack's own flake: 1 of 5 on the old head, 0 of
5 on the new. #33568 is not stacked on #34380 in git and is unchanged.
In `prs.txt` #35614 now sits above #34380. #34380's description update
drafted, not posted.

#34380, rmackay9 against keeping EKF2's limit: removing the limit
everywhere measured on `6220b4de84` and two scratch builds (record
`../ardupilot-pr-analysis/34380/`, `86ea951`). With the flat-ground
fallback's 2.86 m gate dropped as well, a 2 m range finder keeps
relative position above its range and still refuses a failure low
down; EKF2 and a range finder short of its configured maximum lose
position about 13 m above their reach. Andy's plan: the no-origin EKF
failsafe first, then #34380 back to a full removal with the gate.

#34380 reworked as the full removal and force-pushed `6220b4de84` ->
`ebaea0fa7e` (43 commits): the limit out of AC_Avoid, AHRS, EKF2 and
EKF3, the 2.86 m gate dropped, and stacked on #35615 as well, so the EKF
failsafe runs without an origin where flow navigation cannot carry on.
28 of 28 tests at the head, every commit builds, the new
EK3_OptflowShortRangeFinderAboveRange fails on the old head and with the
gate kept. #35614 v16 `bad8eb3031` pushed with it: OpticalFlowFocusAlt
needed SIM_TERRAIN 0 (it failed every time where terrain tiles are
cached), and FLOW_ALT_MIN's wording for touchdown to land complete.
#34380's title and description posted, and the reply to AP-Review's
blocking finding (SFD Review header):
https://github.com/ArduPilot/ardupilot/pull/34380#issuecomment-7585463962 Records `../ardupilot-pr-analysis/34380/`, `35614/`.

#35615 opened (`9d0932a4eb`, full self-review): Copter's EKF failsafe
no longer returns when the AHRS has no origin, so a flow copter with no
GPS gets it as one with an origin does. `EKFFailsafeNoOrigin` fails on
master, passes on EKF3 and EKF2; 39 no-GPS and flow tests pass. Record
`../ardupilot-pr-analysis/35615/` (`217cead`). Added to `prs.txt` after
#34696 at Andy's word; it touches the lines beside #34696's in
`ekf_check.cpp`.

Descriptions updated: #33484's SIM_FLOW_QUAL line now cites #35599;
#35471's "drop out when either merges" bullet is gone. prs.txt lists
#35599 among the merged PRs, since #33484 no longer brings its commits.

## 2026-12-09: dev call comments; #34933 answered with Replay evidence, pushed

Taken to the 12-09 dev call: #34933, #34362, #35146, #35471, #34783 for
merging; #34457/#33507 and #35014/#33585 to ask rmackay9 what he still
needs; #33568's height-limit question. Written comments that followed:

- #34933: rmackay9 asked for `uint16_t` loop indices; peterbarker for an
  autotest that fails before and passes after, and passes before #33498.
- #34362: peterbarker asked whether the takeoff point should follow
  AC_PosControl's reset method (`MoveTarget`/`MoveVehicle`).
- #35146: peterbarker noted Andy will find a more mainline test, without
  throw mode.
- #33484: rmackay9 split SIM_FLOW_QUAL into his #35599, which carries our
  two commits patch-identical; #33484 and #35471 drop them by patch-id once
  it merges.

#34933, done:

- `uint16_t` folded into the PR's one commit: `47d399e569` -> `3607ed983c`
  (same base `6743a33579`), force-pushed with the lease on the old head.
  Its instrumented replay is identical to the old head's.
- SITL cannot reproduce the hand-launch failure (#34932), so the flight
  that found it was replayed through master before #33498 (`3e5edb9d5a`),
  with it (`2ddafaf0ed`), at the PR's base and with the fix, with a counter
  on `FinishFusion()` refusals and an LDL^T check of P after every update:
  0 refused / 661 to disarm (2472 to the end) / identical / 0, and the
  fix keeps #33498's point (in-flight Z gyro bias -1.23..+1.49 deg/s
  before #33498, at most 0.11 with the fix). Posted with a figure:
  https://github.com/ArduPilot/ardupilot/pull/34933#issuecomment-7547075219
- Then four SITL flights of master's tests on `3607ed983c` with
  `--replay`: `OpticalFlowLimits` (compass yaw) replays bit-identically
  through the fix and the base; the three `FlowGyroZBiasNoYawReference`
  cases replay only through the fix (the GPS-yaw-lost log not exactly
  through either), and the base leaves P indefinite for 386, 701 and 255
  updates, the fix for none. No update refused in SITL. Posted:
  https://github.com/ArduPilot/ardupilot/pull/34933#issuecomment-7547588390
- Record, figure, logs and scripts: `../ardupilot-pr-analysis/34933/`
  (`5a92cec`, `c3b3a15`). Its `clean_bin.py` drops the replayed XKF4/XKFA
  records whose master lengths differ from the beta log's FMT, so the
  replayed XKF1 of an SFD log on master parses (REPLAY_LOGS.md had recorded
  that it did not).

Found along the way, not this PR: every SITL flow flight has 9-21 updates
at boot that leave P indefinite, the same with and without #34933, after
yaw, position/height and declination fusion: the `FuseVelPosNED()`
short-form update #34932 mentions. Not yet raised upstream.

#35146, done: rmackay9 asked at the call why the EKF should not keep
aiding while it can, so the test had to show master doing harm, not the PR
stopping.

- `EK3_NoHorizontalSourceReportsNoPosition` (`28dadbece9`, fast-forward
  from `718eed6734`): a copter holding in LOITER on GPS switches to a
  compass and baro set with a 0.3 m/s/s accel bias the EKF has not
  learned. Master reports a position as valid for 6.8-7.0 s after the
  switch, its error growing to 8.1-8.2 m, and AHRS gives one for 15 s,
  while LOITER holds on it until the variance failsafe lands the copter;
  the PR reports none. Fails on master, passes on the PR, two runs each
  on the committed test (nine more on earlier versions).
- Where the copter lands does not discriminate (master 5.8 and 12.5 m
  from the switch, the PR 4.0 and 15.5 m, ideal IMU and bias): in LAND
  without a position it drifts on either build. A first probe that had
  the PR landing within 0.2 m was a broken sampling loop.
- Three Codex cold reads on the test, findings taken or rejected in the
  record. Comment posted
  (https://github.com/ArduPilot/ardupilot/pull/35146#issuecomment-7553087826),
  description rewritten to open with the LOITER case.
- Record and SITL logs: `../ardupilot-pr-analysis/35146/` (`9db3430`,
  `1db1cb0`, not yet pushed).

#34362: reply posted, a vertical reset and unknown height handled, the
per-reference heights given their own names (STYLE-13 in aap), title and
description rewritten, pushed `18d63c4cf5`. AP-Review then asked (COMMENT,
one should-fix) for the reset step to survive a height outage: it was
measured from the last height the EKF gave, so a descent during the outage
went with it. Now measured from the previous update's height, given or
withheld, as AC_PosControl does; `TouchdownGroundEffectHeightOutage`
fails on `18d63c4cf5` and on a build with no reset handling, passes on the
fix. Folded into the unflown reset commit and force-pushed `ada96ee43d`,
description updated. Record: `../ardupilot-pr-analysis/34362/` (`c88fba6`,
not yet pushed).

#34362, later: AP-Review (COMMENT, at `05e7cea0c2` and `18d63c4cf5`) found
the height reset step taken from before an EKF height outage, so a
descent during it went with the step. Now measured from the previous
update's height, given or withheld, as AC_PosControl does;
TouchdownGroundEffectHeightOutage fails on `18d63c4cf5` and with no reset
handling, passes on the fix. Folded into the unflown reset commit,
force-pushed `ada96ee43d`, description updated.

#34380 and #33568, the height-limit question: rmackay9 suggested on
#33585 removing the flow height limit once flow navigation carries on
above the range. Measured in SITL against master and the old head: the
full removal matches the old head wherever the range finder reaches near
its maximum, but a 2 m range finder (too short for the flat-ground
fallback) climbed to 37 m and lost relative position at 14 m where
master holds it at 1 m, and EKF2 has no navigation above the range.
Andy chose to keep the limit only there: EKF3 now drops it with a usable
height source and `RNGFND1_MAX` of 2.86 m or more, one condition in
place of the lift and band. Pushed `893ca338bc` (force), title,
description and a comment to rmackay9 posted. Full SFD set on the beta
with the change: 167 of 170, the failures tests of the old design and
ThrowTossFlowLostHoldsPosition, which fails 2 of 5 on the unchanged beta
too. AP-Review then blocked on a range finder short of its configured
maximum (27.5 m on 40 m climbs on); answered as an accepted trade-off
(issuecomment-7563835310), waiting on a maintainer. #33568 still lands
after #33585 and #34380; its fall back test passes with the change.
Records: `../ardupilot-pr-analysis/34380/` and `33568/` (`2dc5b74`,
`1a8ad69`).

Not raised yet: Copter's EKF failsafe returns at once without an EKF
origin, so a flow vehicle with no origin that loses relative position
gets no failsafe; the hyperbolic analog range finder clamps an
over-range reading to its maximum and reports it Good.

The stuck landing after a high flow climb is back. After a 45 s full-stick
climb to about 120 m on flow, 4 of 8 LANDs on #34380's head reach the
ground and do not disarm, 6 of 8 with #34292's fix added: flow fused
within centimetres of the ground at touchdown drags a position loosely
coupled to the velocity after the long flow-only flight, LAND's target
does not follow and the land detector never completes. FLOW_ALT_MIN at
0.15 m (ground clearance + 5 cm) or 0.3 m clears it, 8 of 8 each. The
floor that covered it went when #34292 was re-scoped onto #35077, and
FLOW_ALT_MIN defaults to 0. #34380's description and archive record were
corrected (they had credited #34292). Taken to rmackay9: an automatic
floor or a non-zero default, ahead of #33585 and #34380. Records:
`../ardupilot-pr-analysis/34292/`, `34380/` (`c6a53d7`, `ab15235`,
`2fb3ee4`).

#32391: rmackay9's #32713 was closed on 2026-04-14 (plane uses for the
safety switch check), and he then agreed to a stand-alone bit. Level
moved to bit 21, as on SFD 4.7.0, with `CHECK_LAST` at 22, the failure
reported under LEVEL, and ArmLevelCheck added (fails on master and on
the old head). Force-pushed `c15eaa1ddf`, description rewritten. Record
`c2aaff4`.

#35614 opened for the stuck landing, Andy's design: FLOW_ALT_MIN -1 on
Copter and Heli, which EKF3 reads as 0.05 m above the range it holds on
the ground at the range finder's ground clearance; 0 still turns it
off, and the default sits in the parameter table so a stored 0 stays.
Four commits on master at `a44984e5e6`, full self-review (APPROVE). SITL:
the high landings on #34380's head with it 8 of 8 (4 of 8 at 0),
in-range LOITER and LAND landings unchanged, OpticalFlowFocusAlt fails
on master. Position offsets are not applied, by design: an earlier
version that corrected for them broke Replay with an unused RNGFND1.
On master the stuck landing has not been seen; the description says it
needs #34380. Not in `prs.txt`: the beta still has FLOW_ALT_MIN at 0
unless an airframe sets it. Record `0cc9f67`.

Open: the verbal outcomes for the rest of the dev call list.

## 2026-12-08 (evening): rebase sweep, 15 PRs rebased onto master and pushed

Master at `9eebb3a8b2`. 84 PRs in the manifest: 28 merged, 56 open, 18 of
the open ones conflicting with master (16 of them ours). Every head was
fetched fresh and checked with `git merge-tree`; stacks were checked for a
dependent that carries an older copy of its base (none does).

Causes, all merged on 2026-12-08 unless dated:

- rmackay9's #35524 (the narrower #34363, below) appended
  `EK3_PerCoreLogging` and `EK3_PerCoreLoggingGated` to the end of the
  test list that #32471, #32473, #32553, #34362, #34209, #32475 and the
  flow stack also append to. Its `f727d34a16` put a `// log XKn:` comment
  above every EKF3 log function, where #33484 adds `Log_Write_XKF7`.
- tridge's `DroneCANLuaRequest` (`53624c71a2`) landed where #32768 adds
  `AmslAltPreservedOnRearmAtDifferentElevation`; Leonard Hall's
  `FenceBreachEKFFailsafeLand` (`4a384da1ff`, 12-01) where #34380 adds
  `FlowCeilingBacksDownIntoRange`.
- tridge's libstdc++ terminate stub (`0fd0119ade`, 12-05) sits above the
  `__entry_hook` block #31770 removes.

Rebuilt by cherry-pick as `rb1208/<PR>` in `../pr-rebase-1208`, with
rerere off so one-off resolutions stay out of the archived cache. The test
list and method collisions are unions (`resolve_additive.py`, autotest
files only: on the EKF C++ it put master's comments above XKF7, so those
were done by hand). XKF7's function and declaration now come before
master's XKQ and XKFS comments and carry a `// log XKF7:` comment of their
own; #31770 keeps master's stub and drops the hook. `Log_Write_XKF7` is
called beside `Log_Write_XKF5`, outside #35524's gate, so it is still
written for every core.

Checks:

- Each tree equals master merged with the old head outside the conflicted
  files; commit counts unchanged; range-diff shows only context, except
  the XKF7 comments and #31770's blank line.
- check_branch_conventions and flake8 pass on all 15.
- Copter SITL at every head and at #33484's resolved commit; plane at each
  stack top; blimp for #32972; replay at every EKF head; single-precision
  replay and AP_DAL_Standalone at each stack top; CubeOrange firmware and
  bootloader for #31770.
- At #35312: EK3_FlowAxisLockoutRecovery, EK3_FlowVelocityAtAidingStart,
  OSDEKFLanes, EK3_PerCoreLogging, EK3_PerCoreLoggingGated and Rover's
  OSDEKFLanesDCMFallback pass.

Pushed in one atomic push, leases pinned to the old heads; all 15
mergeable afterwards.

| PR | old head | new head |
|----|----------|----------|
| #32471 | `4130ed9fde` | `2dd0bab8e4` |
| #32473 | `283e9583fd` | `bda7daf4ee` |
| #32553 | `c583bb5b92` | `d2dd35f56a` |
| #34362 | `124bf38526` | `6267fa7255` |
| #34209 | `634669a051` | `035a9cb4d2` |
| #32475 | `be66da2b6a` | `27daad7457` |
| #32768 | `28920aa955` | `1f5b43d7fc` |
| #32972 | `5ed9099253` | `442a65ff36` |
| #34380 | `decd568940` | `008d330b9c` |
| #33484 | `13c9f2a221` | `6c5552db49` |
| #34630 | `550cdfac6c` | `c34aebb479` |
| #35147 | `79d7264e5e` | `1eb09471cc` |
| #35307 | `a695df72ce` | `1b153e02e0` |
| #35312 | `7949577a00` | `8590b717ac` |
| #31770 | `ce7c7303c5` | `2fe8f48cef` |

Done after the sweep, the same evening:

- #34363 closed: #35524 ("an alternative to #34363") logs XKF5/XKFA for
  the other cores only under EK3_AFFINITY or per-core sources
  (EK3_SRC_OPTIONS bit 3). prs.txt carries #35524 in its place; the SFD
  test vehicles fly per-core sources, so their logs keep every core.
- #35307's description cited `747f6c8e9c` (#33484's latch ordering); now
  `849a8c8e56`, nothing else changed.
- #35280 failed clang-scan-build on a finding of its own, "Called C++
  object pointer is null" at `AP_RCProtocol.cpp:447`. Its `read_blocks`
  test of `backend[_detected_protocol] != nullptr`, redundant as a
  detected protocol always has a backend, gave the analyzer the null path.
  `c1f6cf2e6e` drops the test (no change in behaviour), pushed on top of
  `2cf1a2c0a9`; the analyzer finds nothing in the file with it. Record:
  `../ardupilot-pr-analysis/35280/README.md`.

Left open:

- Not ours: #32232 (test list tail) and #33366 (master dropped
  `HAL_WITH_ESC_TELEM` from the `#if` its CPU check sits in).
- CI not caused by the PRs: QAUTOTUNE on #34210, #32232 and #32238 (the
  known flake), QURT artifact upload on #34678 (infrastructure),
  MinAltFence on #35014.

`applied.lock` no longer matches these heads. Their code differs from the
locked heads only by master and, on the flow stack, the XKF7 comments.

## 2026-12-08: #33507, #33585 with #34380, and #32553 squashed after the log115/log21 audit, pushed

The squash audit of SFD-O4 log115 and the throw quad's log21
(`FLIGHT_VALIDATION.md`, 2026-12-08) found one commit on top of each of
three PRs run by those flights. Each is folded into the commit it fixes,
its message carried into that commit's with the flight that ran it, and
its tests into the test commit they extend.

- #33507: the on-ground bias gate (`2b3d2c0145`) into the bias estimate
  (`38df56c770`, now `c21aaa2cb9`), moved back past four build option
  commits; its two tests into `221ccecf23` (now `87574b35fc`), whose
  floor subtest figures are now the armed ones.
- #33585: the arming warning (`018681381c`) into `309bda65b2` (now
  `ed0b69e2c2`), whose last paragraph described the 20 m warning at boot;
  its test (`63f42ce809`) into `569b9487e6` (now `234aa3a382`), by hand
  at two conflicts: that commit's own `ekf_flags()` and
  `wait_terrain_loaded`, which `ff549edd4b` later shares out. #34380,
  which carries #33585, restacked on it.
- #32553: the reopen message drop (`987982e519`) into `a773bfa93f` (now
  `63e3bcd391`), and its XKF5 test (`f74c0e33d6`) into `a3ec1e8016` (now
  `c583bb5b92`).

Checks:

- Every tree is identical to its old head; #33585's also at the commit
  after the hand-resolved one, against the old `63f42ce809`.
- Copter SITL builds at each of the eleven commits whose code changed.
- At the folded test commits OpticalFlowAGLKalmanFilter and
  OpticalFlowAGLKfFloorVelocity (#33507) and EK3_OptflowAboveRangefinder
  (#33585) pass.
- check_branch_conventions passes on all four, and no PR description
  cites a rewritten hash.

Pushed to `andyp1per` from this clone with the old heads as leases.
Backups are at `pre-squash/<PR>-1208`.

| PR | old head | new head |
|----|----------|----------|
| #32553 | `987982e519` | `c583bb5b92` (4 -> 2) |
| #33507 | `8c12507850` | `2cef512e8d` (25 -> 22) |
| #33585 | `a0b981f17e` | `4a2f53305b` (27 -> 25) |
| #34380 | `2b1e09671f` | `decd568940` (37 -> 35) |

`applied.lock` no longer matches these heads, so `refresh.sh changed`
will list them; their trees are unchanged.

## 2026-12-07: #33484's flown restarts folded, the flow stack pushed

The rest of the log114 squash audit, restacked on 2026-12-05. #33484's
dip and spell restarts (`3eca060946`, `14b992c7ca`) are folded into its
recovery commit, now `160e08aa9b`. The comment fix `d5844036c5` is folded
into the base test commit. The dip and spell legs are folded together
into one test commit, `907ed2ce94`, left where they were. That takes
#33484 from 23 commits to 19. #34630, #35147, #35307 and #35312 are
restacked on it with every patch unchanged.

Checks:

- Every tree is identical to its old head.
- Copter SITL builds at each #33484 commit whose code changed.
- check_branch_conventions passes.

Pushed to `andyp1per` with the remote heads as leases. Backups are at
`pre-squash/<PR>-1205`.

| PR | old head | new head |
|----|----------|----------|
| #33484 | `e38e350409` | `13c9f2a221` (23 -> 19) |
| #34630 | `976953077b` | `550cdfac6c` |
| #35147 | `f7cc26500b` | `79d7264e5e` |
| #35307 | `8d5eeed4d1` | `a695df72ce` |
| #35312 | `c331138ef8` | `7949577a00` |

`applied.lock` no longer matches these heads, so `refresh.sh changed`
will list them. The local branches of these names are older still
(`71719dd7d4`, `6ed939c51b`, `fd2a96d8f8`, `e6b3835829`, `ad4a44e7af`).
#35307's description cites `0be392bd9e`, which is now `747f6c8e9c`. The
one-hash edit is drafted but not posted.

## 2026-12-05: #35308 squashed after the log114 audit, pushed

The squash audit of SFD-O4 log114 (`FLIGHT_VALIDATION.md`, 2026-12-05)
found both of #35308's code commits flown. Pushed to `andyp1per` with the
old head as the lease, tree unchanged (backup `pre-squash/35308-1205`):
#35308 `ed842aef96` -> `70e8cc8dcc` (4 -> 2), the Z rate in the averaging
commit and the 100 Hz Replay leg in its test. `applied.lock` no longer
matches its head; the next refresh sees no change. The local
`pr-ekf3-flow-average` is still at the old head.

Owed from the same audit: #33484's dip and spell restarts into its
recovery commit, at the next restack of #34630, #35147, #35307 and
#35312.

## 2026-11-24 (evening): COMMENT rounds that could become ACCEPT

A pass over our open PRs whose current AP-Review round is COMMENT.
`ai_review_status.py` lists #34436 as COMMENT; its round says APPROVE.
Andy chose #34305 and #35308, and opened #32768 to fixes. Quick-reviewed
(Codex cold read and audit), pushed 2026-11-24 by refspec from these
branches with leases on the old heads:

| PR | Local branch, head | What changed |
|---|---|---|
| #34305 | `sq/34305-1124f`, `babeeb2c04` | on master; the mechanism corrected (zero-initialised flow, not uninitialised), rmackay9's one-line comment, `Plane.TerrainEstimatorWithoutFlowSensor` fails on master |
| #35308 | `sq/35308-1124m`, `ed842aef96` | on master (for #35306); Z rate averaged over the flow samples; Replay flow bit at 100 Hz. The review's literal fix (`delAngBodyOF` before its reset) replayed worse: +394 s flow out |
| #32768 | `sq/32768-1124b`, `f4b84d7dd7` | fast-forward; EKF2 takes the baro offset after a reset (4.86 m climb -> 0.08 m), two EKF2 tests |
| #32972 | `sq/32972-1124b`, `53490d488b` | restacked on #32768, all `=` |

#34305's title and description, #35308's and #32768's description edits
and replies on all four were posted the same day. Not taken up:
#34442 (peterbarker asked for `scripts` to be dropped on 09-29; Andy's
call), #35119 (squash and the aux-function reply, Andy's), #34543 (the REJ
should-fix plus test gaps), #33478, #34851, #33359, #32514, #32475, #34304.
EKF2's terrain estimator has #34305's gap too; not changed.

---

## 2026-11-24: the rounds on the 11-23 heads, three merges

Merged, each patch-identical to the head the beta's lock carries
(`git cherry` all `-`): #30841 (tridge, 11-23, after peterbarker's
approval), #35306 (peterbarker, 11-24) and j-w9's #34944 (peterbarker,
11-20). prs.txt marks them merged, not in 4.7.

rmackay9 split #32768's AID_NONE baro offset fix out as #35340 (11-23,
open, Andy approved it). Same one-line change with his own comment, and a
test with the same name as #32768's. Noted in prs.txt as not carried. When
it merges, #32768 drops `6e41ed4663` and `7e32942d59` (#32768 is hands-off
without Andy's word).

AP-Review ACCEPT, nothing asked: #31274 `85637708f4`, #32398 `c8589e753c`
(the optional negative `ARMING_DELAY_MS` `#error`, declined before),
#33484 `255fe24724`, #34251 `69dca4c23c`, #34457 `f3121b1ccb`, #34630
`59e895f182`, #35147 `e55b2fac24`, #35306 `08580d258c`.

Open:

- #33507 (round 21 at `79e11816d0`, should-fix): the two floor subtests
  never arm, so `onGround` holds the gate by itself and `onFloor` has no
  test. AP-Review measured 1.0003/1.0006 with `onFloor = false`. It wants
  the floor checks run armed after land_complete clears (the lift-off case
  the 11-24 reply gives for keeping `onFloor`), and the 0.042/0.030 and
  0.024/0.019 comment figures and the description's "0.030 without"
  brought up to date. Checked by reading the test (tier 3), not changed.
- #32553: rishabsingh3003 requested changes on 11-23 with one comment, that
  the "terrain offset reopened after takeoff" GCS message tells the user
  nothing (LOG-2 agrees). No reply. Left for Andy.
- #34456: rishabsingh3003 (11-23) asks for the selection to be refused
  under bit 3 rather than move the lane, with a lane switch as its own
  aux function if wanted. That drops the DAL change. No reply. A design
  decision for Andy.
- #35312 (round 5): optional, the `EK3_OPTIONS` description still says a
  single-axis lockout is always recovered, without #34630's 4 Hz limit.
  The sentence is #35307's (`415f4b9800`).
- #35307 (round 5): the same two lows as on 11-23.
- #35119 (round 2): peterbarker's aux function suggestion still has no
  reply.
- #35306 (merged): peterbarker's inline note that the comment above
  `LR_MsgHandler.cpp:238` belongs inside the code, and AP-Review's wording
  (the sensor count reads zero, not nonsense). A follow-up if wanted.

Later the same day, fixed on local branches, quick-reviewed, not pushed.
Each branch fast-forwards its PR except #35312, which is restacked:

| PR | Local branch, head | What changed |
|---|---|---|
| #33507 | `fc/33507-1124k`, `b32ef70b3c` | floor subtests armed and not landed in STABILIZE; 1.0004 against 0.069 with onGround alone |
| #32553 | `fc/32553-1124b`, `987982e519` | reopen message dropped; the test reads the reopen from XKF5.Herr |
| #35307 | `fc/35307-1124b`, `e6b3835829` | EK3_OPTIONS gives the 250 ms sample gap; a range height restarted by a 5 s timeout is confirmed, with a leg that fails 3 of 3 without it; Replay 423 of 423 unchanged |
| #35312 | `fc/35312-1124`, `ad4a44e7af` | restacked on #35307, same patch |

#35307's thread-ordering low is not changed: #34783 removes the
cross-thread access. All four pushed 2026-11-24 (#35312 by force, the
restack). Descriptions and replies posted the same day.
#34456: Andy's word on 11-24 is to cut it to the bug fix (refuse a
source set selection that changes nothing under bit 3) and put lane
selection in a new PR as its own aux function.

Done on local branches, reviewed, not pushed:
- #34456 on `fc/34456-refuse4` (`a2c786613f`), rebuilt on master: under
  `EK3_SRC_OPTIONS` bit 3 a source set selection is refused (MAVLink and
  the aux command FAILED, the switch says so, Lua false). No DAL change.
- A new PR on `fc/ekf-primary-aux6` (`f47655a6df`): RCx_OPTION 188, EKF
  Primary Core, sets `EK3_PRIMARY` from a switch (in flight only with
  `EK3_OPTIONS` bit 1). +392 bytes on MatekF405. Opened as #35366.
- Both pushed 2026-11-24: #34456 at `a2c786613f` (force), #35366 at
  `f47655a6df`. #34456's new title, description and reply posted.
- At the next refresh the beta takes the refusal: a vehicle that moved
  lanes with a source set switch under bit 3 needs RCx_OPTION 188 instead,
  and the new PR goes into prs.txt once it has a number.

---

## 2026-11-23: the flow lockout stack after its review fixes

Pushed and the three descriptions posted the same day. CI on these heads had
not finished when this was written.

| PR | Head | What moved |
|---|---|---|
| #33484 | `255fe24724` (+1) | the both-axes leg's flake fixed: failed 3 runs in 24, now 24 of 24 |
| #34630 | `b450f1a400` | restacked, every commit `=` |
| #35147 | `fc082533e1` | restacked; description now says six commits |
| #35307 | `186c96fa4a` | builds with the range finder compiled out; each deferral reason has its own report timer; description says eight commits |
| #35312 | `36fd5a2254` | landed range compared at the sensor, new 0.15 m leg; description states it needs #32232 on real logs |

Still open:

- #35312: on its own stack the hold changes none of the landed lanes that go
  wrong, as their range finders read out of range low on the floor. With
  #32232, 8 of 93 lanes over 0.5 m/s on the ground become 1.
- #35307: a 5 s height timeout with the range finder as the height source
  restarts the height through `ResetHeight()` without arming
  `rngHgtRestartConfirm` (AP-Review, low). Flight code, not changed.
- #35308: AP-Review asks for its Replay test to run at `SIM_FLOW_RATE` 100.
  The unaveraged Z body rate is recorded in its archive entry as pre-existing.
- Replies to #35307 and #35312 are drafted and held at Andy's word. The text
  is in their archive entries.

Later the same day, a pass over the PRs at COMMENT that were close to ACCEPT.
The bot has never reviewed the same head twice (0 of 131 rounds across 16
PRs), so a fix made only in a description needs a new head before it is seen.
CI and AP-Review on these heads had not finished when this was written.

| PR | Head | What moved |
|---|---|---|
| #33507 | `581ae5f429` | same tree, new head; the description was already fixed |
| #34251 | `69dca4c23c` | rebased on 4.7, same patch; title and description already fixed |
| #32398 | `c8589e753c` | rebased on master, same patch; retitle already done |
| #31274 | `85637708f4` | ESC.Err wording; description credits master's two DShot fixes |
| #35119 | `ebd956ae15` | cleanup waits for a pending path reset |
| #34630 | `59e895f182` | comment and description state the 4 Hz minimum for lockout recovery |
| #35147 | `e55b2fac24` | restacked; ACCEPT was at `fc082533e1` |
| #35307 | `21597f0586` | restacked |
| #35312 | `81e38e253b` | restacked |

#33484 is ACCEPT at `255fe24724`. Also open:

- #35307: AP-Review's second low finding, that the compiler may reorder the two
  plain stores the PX4Flow bus thread reads (`AP_NavEKF3_OptFlowFusion.cpp:847`).
  Not reproduced here, not changed.
- #35119: peterbarker's 2026-11-15 suggestion of an auxiliary function that does
  the reset, for the script to call, has no reply. Left for Andy.

Fleet counts in the passes below were taken on the Replay cache's 423 files,
which are 381 distinct logs. They stand as measured.

---

## 2026-11-19: survey after the 11-18 pushes, before the next refresh

The archive was brought up to date first (the 11-18 pushes of #32768,
#32972, #33484, #34630, #35147, #34941 and #34292, and the merges of
#35077, #35105, #35173, #34583 and #34584; staged in
`../ardupilot-pr-analysis`, not committed). Then the latest live AP-Review
round of every open manifest PR was read and checked against the PR's
replies and its archive record. Rounds up to the 2026-11-14 afternoon pass
are as recorded below; what follows is what is new or still open.

Open and ours, nothing answered yet:

- #33484 (found on #34630's round 15 at `d1b0dab77a`): after a dip below
  #35077's FLOW_ALT_MIN, `really_fuse` is false, so neither
  `flowFuseTimeAxis_ms` refreshes and the recovery block is skipped; the
  first sample back above it that passes one axis and fails the other
  resets the velocity at once, without the 500 ms persistence, as the
  sensor regains focus. Derived from the source at `6f0dd1ecfc`, not
  measured. The bot's fix: refresh both timers while `flowRngBelowAltMin`
  holds. An interaction neither PR had alone; it reaches the fleet with
  FLOW_ALT_MIN at the refresh (floor skims like T25 RED's on 11-17).
  Restack #34630 and #35147 after.
- #35147 (rounds 6 and 7): the description still says "only the top six
  commits" (there are seven) and lists not fusing the sample again as
  unflown, where the core commit says the six flown throws ran it.
  Description only.
- #32768 (round 10 at `41320d3b89`): new should-fix in Andy's 11-18 test
  commit: HeightDatumKeptOnMidairRearm sets LOG_REPLAY and LOG_DISARMED
  on the default log buffer, and SITL panicked "Failed to log replay
  block" in 2 of 47 runs on the bot's box; add `LOG_FILE_BUFSIZE` 32767.
  New minor in `f6f06af2f7`: a copter re-armed in the air that falls to
  rest at zero throttle is not reported landed to EKF3 until it disarms
  (the rest check runs only while disarmed; auto-disarm bounds it). The
  per-core datum reset should-fix is still deferred. Hands-off since
  10-06; the 11-18 push was Andy's, so these two need his word. #32972's
  round repeats them.
- #30841 (round at `c15a37c45d`, 11-07, recorded as open): ESCTelemLogRate
  can drop ESC rows on the default buffer; LOG_FILE_BUFSIZE 32767 with a
  reboot, a longer drain and `assert_log_has_no_dropped_blocks()`. Test
  only.
- #34292 (round 18 at `3f8f6f29c1`, ACCEPT): one minor, the first Good
  sensor's GNDCLR shared by two range finders; optional line in the
  description's Limits.

Before the refresh, from #35105 rather than a round on our PRs
(REFRESH_NOTES "Current state"): #32768's `disarmed_in_air` part is done
(`f6f06af2f7`). #34942's `!motorsArmed` in `onGroundHgtError()` is not
(head `4eec3d0dbf`, 11-07). The THROW part is a decision: rmackay9
declined calling `set_vehicle_landed(false)` from THROW on #35105 (the
vehicle and EKF would disagree; the in-flight yaw alignment waiting for
the throw may be preferable), which is the SFD plan's fix; #32475 is
unchanged since 11-13.

Waiting on others or decided, no action:

- #34380 REQUEST CHANGES (11-14, `2b1e09671f`): the short-reach band,
  pinned by a test under both height sources; waits on a maintainer.
- #33568 REQUEST CHANGES (11-04, `1b5de6d876`): merge order behind #33585
  and #34380. The round is not in its archive record.
- #33359 should-fix (11-04, `83ce4e09d6`, a rebase): the AGL KF height's
  accel-bias error; lands after #33507. The round is not in its archive
  record.
- #34851 should-fix (terrainState across a height reset): answered
  11-05 (the carry is #35014's) and 11-14.
- #34456 should-fixes (description, peterbarker's retry question):
  answered 10-31; the bot has not re-run since.
- #34251 should-fix (title and description): retitled 10-31.
- #32238 (rishabsingh3003's): the DroneCAN boot limit is documented; the
  bot also wants the warning to name AllFeatures. Not ours to post.
- #32391, #32270 and #31770 (stale): as recorded on 10-29 and 11-05.
- Minor-only COMMENT rounds, all triaged at their heads: #31274, #32232,
  #32475, #32514, #33478, #33484, #33507, #34543, #34630, #34942,
  #35119.

Never AI-reviewed: #34696 and #35122 (ours), #33366 (robertlong13's).
`ai_review_status.py --tag` would label the first two; not done.

No archive directory: #35122, #34933, #33879.

### Done later on 2026-11-19, pushed the same day (andyp1per, by refspec from `sq/*-1119`)

Andy: fix the first four, touch #32768, and carry the THROW fix inside
#32475. Each fix A/B'd in SITL (a test that fails without it), then
`/pr-review --quick` (gate, Codex cold read, audit of the answered
findings). Records in each PR's archive entry, 2026-11-19.

| PR | head | what |
|---|---|---|
| #33484 | `8316113fbb` (+2) | axis timers restarted below FLOW_ALT_MIN; reset 0.10-0.12 s after the return without, 0.50-0.57 s with |
| #34630 | `f7be321b60` | restacked, 29 commits `=` |
| #35147 | `06299bca20` | restacked (additive test conflict), library patch unchanged; description fix drafted |
| #32768 | `9a2e86c914` (+3) | LOG_FILE_BUFSIZE in the re-arm test; the rest check ends a mid-air disarm while armed too (new MidairRearmLandedAtRest: never without, 2.1 s with) |
| #32972 | `3b8e67784a` | restacked on #32768, six commits `=` |
| #30841 | `8ea1891fc6` (+1) | ESCTelemLogRate: 32767 buffer, read once the final change is logged, dropped-block check |
| #32475 | `be66da2b6a` (+3, on master `321896137f`) | rebased for #35105; `Mode::is_carried()` and one `update_vehicle_landed()`, so a vehicle waiting in THROW is not reported landed; ThrowCarryNotLanded fails four ways without its parts; 30 of 30 THROW tests |

Later the same day: the #32768, #32475 and #35147 descriptions posted.
#34942's `!motorsArmed` gate made on local `sq/34942-1119` (rebased onto
master with #35105) and pushed (`84c0266f92`), its description updated. #33484's
stale-timer family swept in Replay (423 logs, two prototypes, archive
entry): no GPS-measured gain, general rule not adopted. #35147's zero-flow commit dropped and the flow stack restacked onto
master with #35105 (pushed). Rebase pass before the refresh: #31274
(`d51f368fbb`, past tridge's bdshot fix), #32471 (`be3fc44afe`, past
#35105) and #32473 (`ec8adac0eb`) rebased onto `321896137f` and pushed,
all mergeable; every other manifest PR merges with master and every
stack carries its base PR's current commits. #31770 (parked) and
#33366 (robertlong13's) still conflict. #32471's flag moves to RFRN
Flags2 bit 1 (Andy chose B+; `ca52de2e10`, #32473 `73bd8c79e7`, both
pushed) and the SFD reads the beta's Flags bit 1 by a permanent
post-merge fixup. Open: two
Codex points on #31274's design (BLHeli serial with DShot never
decoding; a stale percentage at the micros() wrap).


## 2026-11-14 (afternoon): the 11:45-12:16 AP-Review rounds answered, three PRs pushed

Nine rounds came in at the heads pushed that morning. Six only repeat
open items after the rebases (#34941 ACCEPT; #34543, #34630, #31274 and
#32972 minors or notes; #32768 hands off, its per-core datum reset
should-fix still open). Three carried something new, all answered and
pushed to `andyp1per` with the old head as the lease:

- #33585 `9709e5fd42..2a676c10d3` (ff), test only: the short range
  finder leg retries a takeoff that misses its band, and the switch check
  fails on fewer than 2 innovation values (it pauses up to 0.40 s with no
  switch, so 3 failed a good run; a switch in the return's last ~0.5 s
  is unseen, stated in the comment).
- #34380 `18d69e5ccf` -> `da37165080` (force): the band reproduces
  centred under range finder height (held 28.2-28.4 m, lost at 28.2 m, as
  on baro), pinned by a fifth FlowCeilingShortRangeFinder leg; restacked
  on #33585's new head. Still waits on a maintainer. GitHub then showed it
  conflicting with master (`c0a06ca560`'s FenceTypeChangeTakesEffect
  lands where its tests go; the old head conflicted too). The stack was
  then replayed onto master `74f0f83f08` (one additive hunk, both kept;
  seven tests pass there) and pushed, force: #35014
  `547d40894c...bd3e5c1442`, #33585 `2a676c10d3...a0b981f17e`, #34380
  `da37165080...2b1e09671f`. All four PRs mergeable after.
- #35147 `24e0e6970f` -> `021bfa1b95` (force): the set's 5 s wait ends
  ahead of the AGL KF update, so a late restart request ends with it
  (Replay of the throw quad's logs 13-19 unchanged); the core commit's
  message says which of its evidence ran the sample kept out of fusion.

Replies to the #33585, #34380 and #35147 rounds posted the same day, and
#34380's description updated (the band under both height sources). Per-PR
detail is in each PR's archive record (2026-11-14, later).

Conflict pass after the pushes (`git merge-tree` against master
`74f0f83f08`): every open manifest PR merges cleanly except #33366
(robertlong13's, `ArduCopter/takeoff_check.cpp`, as before); #34251
targets ArduPilot-4.7 and is clean there.

## 2026-11-14: the 11-13/14 AP-Review rounds answered, six PRs rebased for CI, pushed

Pushed to `andyp1per`, each with its old head as the lease (backups
`pre-push/<PR>-1114`):

- #34380 `d9116efc7c` -> `18d69e5ccf` (force): the round's new blocker
  (range finder height, short reach, lost at 28.1 m) fixed by carrying
  #34851's two commits, plus `02ea1b667c`, as #34851's 5 s hold delayed
  #33585's flat-ground fallback and let a brief return retake range height
  (7.4 m step in SITL). Restacked on #33585's new head. The baro band
  blocker still waits on a maintainer.
- #33585 `7b5453dd35..9709e5fd42` (ff): the should-fix (EK3_RNG_USE_HGT's
  switch held off while flat ground holds) and the minor (retry loops'
  wait_altitude timeouts).
- #34941 `77c66ce184` -> `d59e9cb00d` (force): the armed subtest at
  SIM_SPEEDUP 2, folded into the test commit.
- Rebased onto master because they conflicted and CI was not running:
  #34543 `04a38ebd1b`, #34630 `533725d5e3`, #35147 `24e0e6970f` (AP_AHRS,
  both functions kept), #31274 `292563f1f8` (AP_ESC_Telem timeout guard),
  #32768 `d2dd52eb3d` and #32972 `02a102ad36` (a pure rebase, test
  registrations only; the #32768 hands-off allows it).

Not acted on: #33568's REQUEST CHANGES is merge order only (its
description was fixed 2026-11-06); #32475, #35146, #35014 and #31274 have
minors only; #33366 is robertlong13's and still conflicts. Replies to the
#34380, #33585 and #34941 rounds and a note on #34851 posted the same day,
and #34380's description updated; nothing posted for the pure rebases.
Per-PR detail is in each PR's archive record (2026-11-14).

## 2026-11-13: four PRs folded after the flight audit, pushed

The audit (`FLIGHT_VALIDATION.md`, 2026-11-13) of SFD-O4 logs 89-96 and
the throw quad's logs 13-19 found flown fixes to fold on four PRs.
Pushed to `andyp1per`, each with its old head as the lease, every tree
unchanged:

- #35147 `1ad3f411a7` -> `fc67118e73` (7 -> 6)
- #34941 `1f53fe0477` -> `77c66ce184` (4 -> 2)
- #31274 `c922349b3c` -> `ef790efa0b` (14 -> 13)
- #32475 `5b5dd1a4fb` -> `fe3213222c` (62 -> 55)

#35147's description said seven commits; now six. #32475's description
cites `e730ee0cd6`, now `421797cd48`; left, as nothing is posted on that
PR. Open, for Andy: #33484's other-axis gate (six actions on two
airframes, none better), its `daaca832c4` fold and the test comment for
the next restack; #34942's optional merge; #32401's three folds under
review; #32514's optional fold; #32475's optional zero-descent fold;
splitting #32270's `ee9dc05040`.

## 2026-11-07 (night): AP-Review at the squashed heads, rebases and docs fixed

AP-Review re-read the squashed heads: ACCEPT on #32471, #32473, #34457,
#34941, #32401, #33318 and #34630; COMMENT, nothing blocking, on #31005,
#31274, #30841, #33478, #33507, #34942 and #32475. Every round confirms
the squashes left the trees unchanged. The user asked for the rebases and
the documentation-only points; pushed with a lease each, descriptions
patched:

- #31005 `a2dcc51bb7` and #30841 `c15a37c45d`: rebased onto master
  `b7c08d4dbc` (force), the tests registered in master's new lists;
  builds clean, MinAltFenceZeroThrottle and ESCTelemLogRate pass, both
  mergeable again.
- #31274 `c922349b3c` (ff): the ESC.Err field doc and the description
  say bidirectional DShot now reads the 250-frame percentage, 100 until
  250 replies are counted.
- #33478 `d1bf6d5093` (force, tip rebuilt): the test comment, its commit
  message and the description give the noisy-range leg's real catch rate
  (3 of 3 runs here, 3 of 17 in the bot's).
- #33507: the stacking sentence, already fixed.

Open, code or test changes for a later round: #33478's leg should count
hold onsets in its window; #34942's rest latch should clear in
updateMovementCheck(); #32475's nextmode_requires_position() should
answer true when nextmode() is null; #30841's test should guard against
dropped log blocks. Each is in its PR's archive README.

## 2026-11-07 (evening): eleven PRs squashed after the flight audit, pushed

The audit (`FLIGHT_VALIDATION.md`, 2026-11-07) found flown fixes to fold
on three PRs, an unflown pair on #31005, and test or doc folds on seven.
Pushed to `andyp1per` in one atomic push, each with its old head as the
lease, every tree unchanged (backups `pre-squash/<PR>-1107`):

- #34942 `94f24cdd9c` -> `4eec3d0dbf` (23 -> 17)
- #33478 `74c4ceb8c4` -> `bf9810a469` (11 -> 7)
- #31274 `2b31e43213` -> `0f9555fb6f` (14 -> 13)
- #30841 `5e6288c3b1` -> `af27953c1b` (3 -> 2)
- #31005 `806fd8d2cf` -> `2a11dfad65` (5 -> 3)
- #34457 `e1c95f7d8c` -> `e6d636fab3` (16 -> 12)
- #33507 `651b648a9b` -> `a869b2ac57` (19 -> 14, restacked on #34457)
- #34941 `38635910f0` -> `76bdb6617a` (3 -> 2)
- #32475 `9149e72d4f` -> `e730ee0cd6` (34 -> 32)
- #32471 `ed77480c74` -> `3b3b5009d9` (68 -> 65)
- #32473 `7c0932de0b` -> `c1a80e5209` (72 -> 69, restacked on #32471)

Description to patch: #33507's stacking sentence names `e1c95f7d8c`,
`6e218cb0ef`, `fae59a24fc` and `651b648a9b`; it is now twelve commits
ending at `e6d636fab3`, then `b47647db89` and `a869b2ac57`. No other
description cites a commit the squash removed. The local `pr-*` branches
are still at the old heads (three are checked out in other worktrees);
the squashes are on `sq/<PR>-1107`, `-1107r` where messages were
reworded.

Open, for Andy: #33484's other-axis gate (worse on the T25's ground
resets), folding #32471's four first-flight fixes, splitting #32270's
`ee9dc05040`, #34457's fused floor at the merge squash, #33585's flown fix
under review, and #32972's two messages that name the T25.

## 2026-11-07: the overnight AP-Review round, fixed

AP-Review read the 11-06 heads: ACCEPT on #31005, #32473, #33478, #33484,
#34457 and #34877, COMMENT on #30841, #32401, #32471, #33318, #33507 and
#34630. The user asked for every point, should-fix, minor and optional,
to be fixed. Local branches are `r1107/<PR>-*` (push plan in the session
scratchpad):

- #32401 rebased on master (force), plus three fixes: the buzzer and
  logger refresh on quiet retries, and the duplicate pre-arm print.
- #34630 restacked on #34543's `871498e4aa` (force), which fixes the
  blank lane items in a DCM fallback.
- #32471: a bounded lead on the seed's zero-time age (ff). #32473
  restacked on it (force).
- #30841: the rate text, and an ESCTelemLogRate test (ff).
- #33318 squashed to one commit per subsystem (force, same tree).
- #33478: the noisy-range span limit at 5.2 s (ff).
- #34457: a finiteness check in the touchdown test (ff). #33507
  restacked on it (force).

Descriptions to patch: #33507 (the bound and the stack sentence), #30841
(the rate sentence) and #34630 (the stack count and a stale paragraph).
The rest of #32401's review is left for maintainers: the primed EKF
reset, the Lua race, and the cross-vehicle and surprise-arming questions.

## 2026-11-06: the AP-Review fix round on ten PRs, pushed and answered

The fixes for each PR's current round were pushed to `andyp1per` with a
lease, and each PR has a reply. Per-PR detail is in
`../ardupilot-pr-analysis/<PR>/README.md`.

- #33478 `d322e6c4d0`: the settled-start rule for the step hold.
  Description updated.
- #32401 `749911703c` (force, `c2a704089d` reworded): a GCS disarm cancels
  a pending arm, there is no reset once armed, the reset happens only when
  the AHRS pre-arm check fails, failure messages come every 3 s, and there
  is a new PendingArmOnSwitch test. Kept Copter-only, with an answer to
  peterbarker's request that it not be. Description updated.
- #31005 `806fd8d2cf`: the fence floor's RTL now flies at zero throttle,
  except with the interlock or e-stop off. New MinAltFenceZeroThrottle
  test.
- #32471 `279457aa35`: a zero time counts as a zeroing only while under
  1 s old, with a new leg in HoverBiasSavedFirstFlightAfterRest. #32473
  `16a9f14b47` restacked on it (force).
- #34457 `d8da8db695`: the touchdown test needs 50 valid XKFA samples per
  landing. #33507 `1ed5fa2dc4` restacked on it, with the floor bias std
  bound at 0.95 (force). Description updated.
- #30841 `9816840ba6` (force, squashed): ESC logging in AP_ESC_Telem at
  ESC_TLM_LOG_RATE, default 100 Hz, as peterbarker asked. Description
  rewritten.
- #33484 `707e0e621f`: comment only. The bus-thread finding was answered
  with no change. #34630 `b9e7518181` restacked (force), with the reset's
  yaw covariance term measured and left out.
- #33318 is now LOIT_DRAG_COEF (`079952af70` after its own AP-Review
  fixes), pushed earlier the same day.

The 11-05 list's #32471 accel switch fix, #34457 SIM_TERRAIN fix and
#34877 example fix (`9377f42416`) were pushed before this round, and
#33318's source-set rework was superseded. Still open: peterbarker's
changes-requested on #32401, and #31005's ALT_MIN plus polygon recovery
window, left for a separate PR. The bot's rounds at the new heads have not
been read yet. refresh13 carries every head above.

## 2026-11-05: AI-review pass over the REQUEST CHANGES and COMMENT rounds

25 open PRs had a current AP-Review round that was not ACCEPT; three were
new since the morning sweep (#32471, #32972, #34380).

VALT (#32270) and Throw (#32475) are active SFD work, not parked: keep their
branches, tests and descriptions current, but do not promote them upstream
(no replies pressing for review or re-opening the design question with
lthall) unless Andy asks. #32270's open items: the companion mavlink PR for
mode 29 (COPTER_MODE_VALT) is not opened, Andy to decide.

Fixed locally, not pushed:
- #32471: an accel switch on the ground since the EKF last zeroed the bias
  now refuses the first-flight save ("accel switched on ground"); EKF
  reports each accel's bias from the core set up on it. `r1105/32471-switch2`
  (`cab832f2f7`, `c7fcf29ee3`, `0c4475f079`); #32473 restacked as
  `r1105/32473-switch`. In the beta from topup11.
- #34877: the example keeps a timed wait (UINT32_MAX in SITL, 1 s on
  hardware) so it still tests the SITL semaphore fix. `r1105/34877-fix3`.
- #33318: Andy rejected the LOIT_OPTIONS opt-in (again). Reworked as
  `r1105/33318-srcset` (`ff59584ac8`): the drag subtraction applies only
  while the primary core's source set takes velocity from optical flow;
  GPS is as master. A source-set switch at 3.8 m/s steps the feed-forward
  by the whole drag (4.3 m/s/s, speed swings to 1.3 m/s); a 1 s ramp only
  trims it. With EK3_SRC_OPTIONS 8 the beta's primary-lane switches would
  flip it the same way (not measured). The beta flies the subtraction on
  every source set today. Andy: fly it on and off first; topup11 carries
  a temporary LOIT_OPTIONS bit 6 for that.
- #34457: OpticalFlowAGLKfTouchdown waits for a zero range on the ground,
  which the CMAC terrain tile in CI puts at 0.55 m; fixed with SIM_TERRAIN 0
  as `717595bef8` on `r1105/34457-sf`, #33507 restacked on it as
  `r1105/33507-flat`. Not pushed.

Drafted, not posted: replies on #32471, #34941 (correction to the reply to
tridge on short tilts), #33568, #34584, #34251, #32398, #33478, #34583,
#34877; description edits for #33478, #33568, #34583. #32972's should-fix
belongs to #32768 (hands off). Old blockers on #30841, #31005, #32391,
#32401, #34443, #34871 and #32270's mode number are still open; #34871's
param_parse failure comes from `@Vehicles` on parameters, which is only
valid on log messages (`@Param{Copter}:` is the parameter form).

## 2026-11-03: the gyro bias across an EKF reset (#34942)

Users report yaw jitter without a compass and poor VALT on the new betas.
One cause found so far: every bootstrap zeroed the gyro biases, and with no
yaw reference #33498 holds the Z bias in flight at what was learned at
rest, so a quick re-arm after the forced reset this PR makes routine flew
with what had been relearned from zero (SITL 0.6 deg/s, armed 6.8 s after:
15.1 deg of drift in a 60 s hover, 2.8 deg kept). Andy's call: the EKF's
own reset keeps the biases, the EKF_RESET switch zeroes them. Refresh12
`dfd8194b85`, `80cbb8106b`, `19e5ca3831`, `76a16f3278` (EKFResetGyroBias);
port `sq/34942-1103b` (`c83b148144`, `713ca4946f`). Unflown. Also found:
VALT_POS_EXPO moved from var_info2 29 to 30 on 10-31, so a value set on a
4.7.1 or 4.7.2 beta before then reads 0, or a saved TKOFF_CPU_AVG; fix
not decided. Record in ../ardupilot-pr-analysis/34942/README.md.

## 2026-11-02 (night): third AP-Review sweep

ACCEPT: #31274 and #34942 (both at the heads before the evening squash),
#32475, #33543. COMMENT, all small:
- #34630: the EKFn_EN one-liners now say the strength floor needs
  EK3_OPTIONS bit 3 (`38acc82154`). Port `355d45685c`.
- #34642: the Sim on Hardware fix folded into "let the SITL gyro rate
  follow INS_GYRO_RATE" (SITL-only code, cannot fly). `49312747a0`.
- #31216: bootloader LED on PE3, the status LED, rather than PA8, the LED
  strip pad; bootloader rebuilt. `ba01eac9ac`. Refresh12 brought up to
  the released-board version (`de64bcd386`, `9e4067f7e0`), which it had
  not carried.
- #34584: description only (three new commits, five vectors).
- #34543: only the test-gap minor (DRK, QUAL, REJ, tilt arrows) left.
- T25: two more logs on c46a09ec after TD's VRFB learning (0.0131 saved).
  Loiter holds a baro height the prop wash biases 1.6 m high (SURFTRAK_MODE
  0, EK3_RNG_USE_HGT -1, BARO1_THST_SCALE -150); another forced reset after
  a landing. Record in ../ardupilot-pr-analysis/34942/README.md.

## 2026-11-02 (evening): T25 garage logs, #34942 static yaw, two squashes

Two T25 garage loiter logs on c46a09ec (flow only, baro height, no yaw
source; record in ../ardupilot-pr-analysis/34942/README.md). A landing
with the EKF 2.2 m above the baro let #34942's ground height check hold
the status at zero, and upstream's disarmed forced reset fired after 5 s.
The static yaw reference survived that bootstrap, so the old yaw was fused
against the new one: a 2.9 deg/s Z gyro bias, and the vehicle turned
about 2.5 deg/s in the next Loiter flight with the stick centred.
- #34942: the static yaw reference is stored through one function and
  retaken after every bootstrap and yaw reset (`ba9712dbdb`,
  `c06189bb8d`), with EKFBootstrapResetStaticYaw and
  StaticYawKeepsCompassYaw (`826c2dfd73`, `55d75d80a4`). A 30 s hold on
  the forced reset for a height error alone was tried and dropped
  (`a8ed785070`, removed by `b5121d648a`): the 5 s reset was written for
  that height test, and with the static fix the replayed status recovers
  7.5 s after the disarm, sooner than with the hold.
- Squash audit against the T25 logs
  (../ardupilot-pr-analysis/squash-audit-2026-10-31/T25-2026-11-02.md):
  two on-top commits flew and are folded: #31274's full-window error rate
  into "report the bdshot error rate as a percentage" (ESC.Err 100% until
  the first window filled, then at most 1%), and #34942's static yaw
  reference at boot into "keep a shock from holding off the on-ground
  stillness check" (yaw held within 0.03 deg from power-on). Everything
  else stays on top.
- Mode 29 on SFD is VALT, not RATE_ACRO as the log tools name it.
- Open: INS_ACC_VRFB_Z on the T25 is still 0.0417 (the card asks for 0).

## 2026-11-02 (later)

Second AP-Review sweep after the morning pushes: #32471, #32473, #34678,
#34941 and #33879 ACCEPT (the last three newly labelled); COMMENT on
#31274, #32475, #34543, #34630, #33543, #34584, #34642 and #34942. Fixed on
refresh12, then ported (not pushed); cold reads by Claude, Codex being out
until 11-04:
- #31274: the stored DShot percentage latches stale in update(), so the
  32-bit micros() wrap cannot revive it (`aa789238ce`; host probe 84 of
  1.8M checks passing at the wrap before, none after). Port `05edaf83de`.
- #32475: leaving throw, or completing with THROW_SRC_SET 0, restores the
  pre-throw source set only while THROW_SRC_INI's set is still active, and
  says "keeping" when a picked set wins (`0aa542c7ef`, test `69ee81e93b`).
  Port `9149e72d4f`.
- #34584: ATSC.AngPSc logged from the recorded copy (`d7a07b2217`). Port
  `474a5f073b`.
- #34642: Sim on Hardware keeps its base gyro rate (`c6c03d649e`). Port
  `d464e2156a`.
- #34543/#34630: the EKF lane OSD items behind AP_OSD_EKF_LANES_ENABLED,
  off on boards and on in SITL, one-line EKFn_EN descriptions, build option
  OSD_EKF_LANES (`9b0cd90701`, `d071c1ebdd`, `1351f2a70c`); on for the ten
  SFD boards (`670b9812e4`). 1036/1132 bytes on JHEM_JHEF405. Ports
  `871498e4aa`, `0b2644e19d`.
- #34942: the reset at rest waits for the fusion horizon, and the rejected
  ground height clip is no tighter than 2 m (`4795b33bc8`, `742952b71f`,
  test `fe3b070713`). Port `b39c0e9485`.
- #33543 rebased onto master for a re-review, description to match (`9f1b08db4e`).
- Refresh-only: AHRS reports no primary core (-1) while DCM, SIM or External
  fly, as #34543 does on master (`5b816923f3`). Rover OSDEKFLanesDCMFallback
  had failed on refresh12 since the fallback leg arrived, the OSD marking
  lane 0 as flying during a DCM fallback; Copter no longer treats a DCM
  fallback as the primary changing to 0 (inertial frame reset, "EKF primary
  changed:0"). Unflown.

Combined refresh12: SmallFastDronev1 copter builds clean, and the changed
tests pass, Rover OSDEKFLanesDCMFallback included.

## 2026-11-02

AP-Review sweep over every open SFD PR: nine new rounds since 10-31, all at
the squashed heads. #29000, #34210 and #34292 ACCEPT; #31274, #32471, #32473,
#32475 and #34543 COMMENT; #34630 REQUEST CHANGES. Fixed on refresh12, then
ported (not pushed):
- #31274: a short DShot window divides its errors by at least 250 frames
  (`35c5b6ae2d`), so one miss after a restart reads 0.4% rather than 100% for
  half a second; a dead ESC now shows after 3 replies rather than 1. Port
  `eea919627c`.
- #32471: `_rsem` on the two accel bias wrappers a Lua or DDS arm reaches
  (`915f070c11`), what bit 2 costs on the ground in ACC_ZBIAS_LEARN
  (`2e7a5f895c`), the AccelBiasMovingPlatform docstring (`7094e5ccd6`). The
  PR alone also gets the 1 Hz loop driving the inhibit both ways
  (`0581269c93`), which #32473, and so refresh12, already does. #32473
  restacked on it, `863cc99654`.
- #32475: throw stops writing THPH and sending "Throw position regained" once
  the next mode runs (`e48795b46f`; the bot's `return` would raise an internal
  error in the next mode's controller), the hold drift read from SIMSTATE
  (`b5de7f578a`, the location ratchet), the SIM_IMU_POS comments
  (`4aa7810362`), a handoff test (`ccd6da4d3d`). Port `df174b0731`.
- #34543 and #34630 rebased onto master 1d44127b86, keeping master's
  ScriptingOSDDrawScreen. #34630's OSDEKFLanes flake fixed with SIM_TERRAIN 0,
  as #34543 already has (5 of 6 to 10 of 10 with CI's tile). No refresh12
  change.
- #33543's commit message reworded as hardening (same tree); #32398 retitled.
- Open: on #31274 a channel getting under about 50 replies/s never fills a
  250-frame window, so it reads 100% (from 988f8abb9e; read from the code,
  not seen on hardware). Codex is out until 11-04; the cold reads were by
  Claude.

Records: `../ardupilot-pr-analysis/<PR>/README.md`, "2026-11-02".

## 2026-10-31

No sweep. The day's changes, all on Andy's PRs:

- #34942 added to prs.txt and taken by refresh12 topup3. Its CI failure,
  MAV_CMD_SET_EKF_SOURCE_SET in sitltest-copter-tests1e at `3da7a8cf2e`,
  was commit 5's stillness cap leaving the static yaw reference unset.
  Fixed and pushed, `3da7a8cf2e` -> `dc76e048a6`.
  - Quick review: COMMENT. Codex's one finding is master behaviour the fix
    restores: 60 s still on a set with no yaw source pulls the yaw 97 deg,
    the same with and without the PR.
  - PR body updated: the T25 row now reads 9 refused, 7 of them re-arms.
  - CI passes at `dc76e048a6` (110 of 110), sitltest-copter-tests1e
    included. No AI review yet.
  - Later the same day, `dc76e048a6` -> `2a52c965e2`: the reset at rest
    waits while a measured vertical velocity is being fused. An SFD ship
    test had a deck bump reset a GPS-fused velocity mid bias-learning.
    Codex's three findings on the first version (latching, slow sources,
    body velocity per axis) are closed by the audit. Quick review APPROVE.
    The PR body does not mention it yet; a draft is waiting for Andy.
- #32471 pushed `04e501e13d` -> `54d41e98c1` -> `5afa8d69fb`, and #32473
  `3ca94847db` -> `f945737262`: test changes only. The bit 2 tests now arm
  where the EKF is right on the ground, with or without #34942. Quick
  reviews APPROVE. Andy keeps bit 2 as it is. CI on both new heads was
  still running at the time of writing.
- AP-Review's rounds at the 10-30 and 10-31 heads (17 PRs, `ai_review_status.py
  --sweep`). Blockers on #31274 and #32475, both confirmed in the code and fixed
  on refresh12, then ported (not pushed):
  - #32475: throw starts horizontal control when a position returns while it
    holds on (`b12501f5af`, test `b1bfb811be`); SITL drift 120.5 m to 0.0 m in
    20 s, all 20 Throw tests pass on the stack and on the PR alone.
    `r1031/32475c`.
  - #31274: the DShot error rate keeps a full window's rate across a restart
    (`213ce15bb2` and five follow-ups from Codex's cold reads); probe, no
    failing ESC reads under 1% in any case tried. `r1031/31274g`.
  - Should-fix items left as measured and decided, needing replies: #32471's
    quick re-arm, #34210's saturation feedback. Most other rows are
    description items the unposted 10-30 drafts cover. Records:
    `../ardupilot-pr-analysis/<PR>/README.md`, "2026-10-31".
- Posted the same evening, at Andy's word: descriptions on #29000, #31274,
  #34210, #34456, #34630, #32475 and #34251 (retitled), the 10-30 drafts brought
  up to date with the day's flights and fixes; replies on #29000 (the why),
  #31274 and #32475 (the blocker fixes), #32471 (the quick re-arm, and the
  flights), #34210 (rmackay9's question, and the saturation feedback) and
  #34456 (peterbarker's retry question). Not posted: #32232 and #32238
  (rishabsingh3003's PRs) and #34543's reworded commit messages, which belong
  to its squash.
- Andy's decisions the same evening: #31274 keeps its 5 s error-rate window
  (late-starting failures dilute; listed as a known limit), and #32475 keeps
  THROW_ALT_DCSND's new release-relative meaning, now stated in its
  description with a reply to the bot's should-fix.
- #32473's CI: one sitltest-quadplane-tests1c job failed after 53 min with no
  failed step and no log; looks like a runner timeout, rerun needed.
- Found on the way, master's and not filed: the static yaw reference is
  taken before the initial yaw alignment and not refreshed by a yaw reset
  while the vehicle stays still.

## 2026-10-30

The AI review bot re-reviewed 18 PRs at the heads pushed on 10-29. Andy
asked for every suggested change to be made (except on #32768 and
#32972, left alone), #34251 reworded rather than given the save, and the
descriptions updated. Each fix went in as a new commit with an A/B,
then a quick review: a Codex cold read per commit plus an audit of the
bot's findings (Claude reviewers once the Codex quota ran out). Records:
`../ardupilot-pr-analysis/<PR>/README.md`, "2026-10-30".

| PR | Pushed (old -> new) | What changed |
|---|---|---|
| #29000 | `4cc85b68cf` -> `fbf9c380f9` | start-up fast rates no longer left applied under tcal; RateThreadTempCal |
| #34251 | `64b0c17788` -> `dff8813535` (force) | commits reworded to what the diff does; re-measured in SITL |
| #34809 | `d65d3b4baa` -> `ea1a881ad7` (force) | AP_OSD message: flush() no longer services the port since #34882 |
| #34543 | `17f017fb8c` -> `af50a66828` | lanes kept through a DCM fallback; Rover test; flash check tightened |
| #34630 | `d402ac272a` -> `9a64b9bc5f` | flow floor shown only with bit 3 or while latched; test tightened |
| #34210 | `93dcf216c0` -> `aa2cf2ddcf` | ceiling winds down at any land speed (two airframes, no dive); FS_OPTIONS doc |
| #32471 | `b399a6ab1b` -> `d9e7d85f5c` (force) | ACC_ZBIAS_LEARN AP_UInt8 (folded); restarted-log inhibit fix moved here |
| #32473 | `9396a8ee52` -> `3ca94847db` (force) | restacked on #32471 |
| #31216 | `758b814166` -> `2f220cecef` (force) | on master `278a68a57a`; retired ALLOW_ARM_NO_COMPASS; iFlight photos |
| #31274 | `4ef30eefe0` -> `db7371c4d8` | gate narrowed to FC bidirectional DShot; three DShot stats fixes (need hardware) |
| #32475 | `f7a5aeb84f` -> `60cee67154` | four blockers and five review rounds; 19 Throw tests |
| #32232 | `5e0c45cf62` -> `158e8386a3` (rishabsingh3003) | two-range-finder substitution; XKF5 filter |
| #32238 | `f4361d8b65` -> `47714568af` (rishabsingh3003) | ESC_CALIBRATION=9 early return replaces bit 2; DroneCAN limit documented |
| #34456 | none | description and reply drafted; the late-REV3 fix measured to change nothing |

Open after the round:
- Description and reply drafts for 11 PRs are unposted (session
  scratchpad `r1030/DRAFTS.md`).
- #32238's DroneCAN bit misses DroneCAN baro/airspeed at boot; kept and
  documented by Andy's decision, so the bot will keep raising it.
- #32475: after THROW_SRC_SET switches to an unaided set, EKF3 dead-reckons
  a position for about 7 s, so a next mode needing a position takes over
  and the EKF failsafe lands it. Closing it means reading the set's source
  configuration (ARCH-3); Andy to decide.
- #32475 against #32514: on refresh12 ThrowDropTwiceWithoutReentry and
  ThrowNextModeAutoStaleSubmode fail every time and ThrowSrcSetHandoff
  sometimes, because #32514 no longer raises the EKF failsafe for a
  source set with no horizontal source. One of the two has to adapt
  before both can merge (ARCH-1). Later the same day: four test
  problems, not a code clash. #32475's tests are fixed on refresh12
  (`28223b9b5b`..`c0c0f45759`) and on #32475, pushed `60cee67154` ->
  `3d634e4a5f`; neither PR's code changes.
- CI on the pushed heads was still running; #34456 and #34696 had
  infrastructure/flaky jobs rerun.
- Added to prs.txt the same evening and taken by refresh12 topup1: #33366
  (robertlong13, the CPU load measurement behind SFD-O4 log64's blocked
  takeoff) and #34941 (Andy's, opened that day, the flow lane timeout
  behind log61's Loiter). Neither has had an AI review. #33366 still
  carries Andy's CHANGES_REQUESTED of 2026-07-29 ("I will need to test on
  my hardware"): the code comments were answered, the hardware test has
  not run (log64 shows the bug, not the fix). Andy's field-data comment of
  2026-10-30 leaves open whether the 99.5% peak default has margin at an
  87% average with the rate thread. #33366's TKOFF_CPU_AVG/PEAK and
  #32475's THROW_SRC_SET/THROW_DROP_CNF both take var_info2 60/61 against
  master, so whichever merges second renumbers; SFD moves #33366's to
  41/42, on 30/31 until 2026-10-31 (REFRESH_NOTES.md, "Parameter indices").
- Later still: #34543 pushed `af50a66828` -> `351aea9eaa`, test only:
  `SIM_TERRAIN 0` in OSDEKFLanes, whose no-flow-data leg missed its flash
  whenever SITL had the CMAC terrain tile cached (quick review, COMMENT
  for the bot's four minor rows, unchanged). #32471 pushed by Andy
  `d9e7d85f5c` -> `04e501e13d` (v3: the motors-on part saved with bit 2
  clear), after refresh12 topup1's lock; taken by refresh12 topup2.

The beta took the code fixes as refresh11 topup5 (`0cb49e7dfb`), and a
full refresh12 was built on the new heads (REFRESH_HISTORY.md).

## 2026-10-29

Master at `5b36047100`. 61 PRs in the manifest: 49 open, 12 merged (#34882
merged 2026-10-27; #33569, #34601 and #30980 also merged but are not marked as
merged in `prs.txt`). No open PR had been pushed since its latest AI round.

### Summary

**Needs rebase.** Each conflicts with master in one hunk:

| PR | Conflicts in | Note |
|---|---|---|
| #31274 | `Tools/autotest/arducopter.py` | also flake8 E303/E301 |
| #32238 | `AP_BoardConfig.h` | rishabsingh3003's PR |
| #34809 | `Tools/autotest/arducopter.py` | conflicting since #34882 merged |
| #34456 | `AP_NavEKF3.cpp`, `bindings.desc` | also a Replay link failure |
| #32475 | `ArduCopter/mode_throw.cpp` | master renamed AHRS accessors |
| #32471 | `Tools/Replay/LR_MsgHandler.cpp` | master changed how Replay applies EKF events to the other EKF, so this merge needs care |
| #32473 | the same Replay file | stacked on #32471; its copy lacks #32471's `eff85fc256` |
| #32768 | `Tools/autotest/quadplane.py` | frozen for a maintainer's review; rebased by the user's decision |
| #32972 | `quadplane.py`, `AP_NavEKF3.h` (`_primary_core` became `AP_UInt8`) | carries all 32 of #32768's commits |

After #34933 lands, check #33484, #33359, #33585 and #34380 for conflicts.
They all edit `FuseOptFlow()` too. This has not been checked yet.

**CI failures the PRs cause:**
- #34456 fails to link Replay, every run since 2026-10-04. The EKF3 frontend
  now calls `sources.setPosVelYawSourceSet()`, which writes
  `AP::logger().Write_Event()`. That cannot link into `AP_DAL_Standalone`.
  The SFD branch carries the same call (`AP_NavEKF3.cpp`).
- flake8 E131 fails on #34209, #34210, #32475 and #32232. Test registrations
  are indented by 13 spaces. This came from the 2026-10-03 rebase sweep, and
  the fix that went onto #32471 never reached these four.
- #31274 has flake8 E303/E301, and QuadPlane TakeoffCheck still expects the
  old "ESC RPM out of range" message.
- #30841 fails DynamicRpmNotches, because ESC logging now needs the Motors log
  bit. This is one of the bot's blockers, and fixing it is a design change.
- #31216 fails markdownlint, with 30 README errors.
- Probably flakes or unrelated failures, to rerun:
  - #33568 tracker LoggerMsgChunks
  - #33507 MinAltFence
  - #34457 and #33359 QAUTOTUNE
  - #34543 and #34630 Renode
  - #31770 copter-tests2b
  - #29000 and #32553 ROS2 build-test
  - #34251, two autotest jobs
  - #34696 copter-tests1d

**Unanswered maintainer comments.** These carry more weight than the bot.

- #34457
  - peterbarker, 2026-10-14, three inline comments on `OptFlowFusion.cpp`:
    L811 "no reading the EKF can consume?", L818 "0.25?" and L833 "0.3?".
  - rmackay9, 2026-10-14: "struggled to convince ourself that it was correct
    and safe... graph of the estimated velocity before and after (even in
    SITL)".
  - Neither is in the notes.
- #34456
  - peterbarker, 2026-10-14, inline at `AP_NavEKF3.cpp:940`: "What makes this
    event so special...". It is the same Replay retry path as the link failure.
  - tridge's CHANGES_REQUESTED from 2026-09-30 has not been re-reviewed.
- #34363: peterbarker, 2026-10-12: "narrow that to only log for the lanes
  actually using the relevant sources?"
- #34210: rmackay9, 2026-08-30: "I'd much prefer if we could improve the
  existing failsafe" (ARCH-5).
- #32475: lthall, 2026-06-27, objects to custom throw handling in the takeoff
  check and the RC code.
- #32391: rmackay9 and IamPete1, 2026-04-14: "use a stand-alone bit". This
  agrees with the bot's blocker.
- #31770
  - tpwrules' CHANGES_REQUESTED of 2026-04-02, with 7 inline comments.
  - tpwrules, 2026-04-04: "does not work on my Cube Orange".
- #31005: IamPete1, 2025-08-27; peterbarker inline, 2025-09-29.
- #30841: peterbarker, 2025-08-19: "Allocate a new logging bit... interval as
  a parameter".
- #31274
  - peterbarker, 2025-10-29: the `#endif` comment.
  - IamPete1: "test all" only checks the last ESC.
- #33543: peterbarker, 2026-06-23, asked for instrumentation and the actual
  effect. His questions have not been answered.
- #29000: tridge and rmackay9, 2025-01-07; peterbarker, 2025-05-01. The PR
  carries the NeedAnswer label.
- #32398: peterbarker, 2026-08-31: "@bnsgeyer is planning on making this value
  a parameter now".
- #32401: peterbarker, 2026-03-08: "shouldn't be Copter-specific". Still
  unresolved.

### AI findings still open

**Blocking findings (REQUEST CHANGES):**

- #32391, LEVEL check
  - It reuses AIRSPEED bit 9, and the ARMING_CHECK to SKIPCHK conversion
    silently drops the lean check. In SITL it "arms while rolled 90 degrees".
  - The failure is reported as `Check::INS`, not LEVEL.
  - The SFD firmware has this.
- #31005, min-alt fence
  - `ap.auto_armed` is already cleared, so RTL runs
    `make_safe_ground_handling()` and the copter still falls. The bot's fix is
    `set_auto_armed(true)`.
  - It needs a zero-stick STABILIZE test.
  - The SFD firmware has this.
- #32401, pending arm
  - An acknowledged GCS disarm does not cancel a pending arm. It self-armed
    about 60 s later in SITL.
  - The one-shot EKF reset can run while armed.
  - Plus 7 suggestions.
- #34210, land failsafe
  - The ground wind-down only works for `LAND_SPD_MS` below 1.0, because the
    integrator band is a fixed 1 m/s. At 2.0, servo1 sits near 1505 PWM for
    60 s. The beta has the same code.
  - The description's scope is wrong, and the vertical controller's
    integrator can wind up.
  - Fails flake8.
- #32475, throw
  - The uprighting drop gate has no time bound, so with DCSND=5 the vehicle is
    left armed in THROW on the ground.
  - Drop confirmation is timer-only under CONST_POS_MODE.
  - `requires_position()` is false, so the EKF failsafe is report-only in
    PosHold.
  - `THROW_ALT_DCSND` changes meaning.
  - The source-set restore and handoff are not retried after a rejected
    `set_mode`, and nothing is restored with NEXTMODE=18.
  - Fails flake8.
  - Plus 3 minor findings.
- #31274, motortest
  - `motor_test_seq` is 1-based but is used as a 0-based channel.
  - The fixed 1.0 limit does not fit DroneCAN's cumulative `error_count`,
    which can block takeoff.
  - The test expects the old message, and flake8 fails.
- #30841, ESC logging: Rover, Sub, Blimp and Tracker lose ESC, ESCX and EDT2
  logging, and DynamicRpmNotches fails.
- #31770, DFU
  - Interrupts, SysTick and NVIC are not stopped before the jump.
  - `VTOR=0` is ITCM on H7.
  - The F4/F7 RCC names do not compile.
- #31216, Borg H7 (draft): README lint errors, a missing and misnamed image,
  and no LED defaults.
- #34209: flake8 only. The design notes were answered; tridge and peterbarker
  have not re-reviewed.
- #34251
  - The bot is wrong when it says "superseded by master". The PR targets
    ArduPilot-4.7, where those lines still exist, so it needs a reply.
  - The "after" table cannot be reproduced; expect MODE 1, HMNCS 3.
  - The title says "persist", but the diff only deletes.
- #33318: parked until the O4 flies #33639.
  - Local `fix/33318` has 13 unpushed commits (opt-in `LOIT_OPTIONS` bit 1 and
    others).
  - The bot's finding (4) is not covered: "EKF nav-gain scaler floored by
    rngOnGnd even with the option off".
- #34380: the short-reach band was put to a maintainer on 2026-10-07 with no
  answer since. With a 27.5 m reach on RNGFND1_MAX 40, the vehicle holds
  28.3-28.7 m and loses relative position.
- #33568
  - Blocked on merge order (#33585, #34380).
  - The description is stale: "Validated by replaying a real flow flight", and
    #34380 "being reworked".
- #32270: parked by the 2026-10-14 decision. Mode 29 is not in
  `ardupilotmega.xml`.

**Non-blocking findings with no decision recorded:**

- #32398: retitle the PR to the commit subject; optionally add
  `#if ARMING_DELAY_MS < 0 #error`.
- #32514: line 36 of the description names `has_horiz_pos_vel_source()`, which
  is now `configured_to_use_horizontal_position_or_velocity_source()`.
- #34583
  - The angle P boost returns, up to 4x, so it needs a release note.
  - The test checks the ATSC log, not the scale actually used.
  - `RTDT.dtAvg` holds the nominal dt.
- #34543
  - Lane items go blank under the DCM fallback on Plane and Rover.
  - There is no compile-time option or `build_options` entry.
  - The `EKFn_EN` descriptions are 766 characters each.
  - `8f2e289008` and `3d3a382b3f` still carry squashed subjects.
  - The test misses QUAL, TILT, REJ, DRK and a single-axis arrow.
- #34630
  - The OSD treats `EK3_FLOW_QMIN` as a floor even without the AGL KF option.
  - `ResetVelocityToFlow` leaves out the attitude and yaw covariance terms. That
    code comes from #33484's commits.
- #34851: three options for #33585's `terrainState += posResetD` line: move it
  into this PR, land #33585 first, or answer with a reason.
- #33478
  - `EK3_FEATURE_OPTFLOW_AGL_KF` has no `build_options.py` entry.
  - The `|| posVelFusionDelayed` change has no regression test.
- #32553
  - The description is stale: "then climbs out", "reset commit is kept".
  - The log36 Replay has not been posted.
- #32972: trim the squashed fixup messages in `1bc26699c4`, `de7062749a` and
  `08146e80d9`.
- #33359: it must go in after #33507, but nothing enforces that. The bias
  sweep has not been re-run on top of #33507.
- #33543: reword the commit and title as defensive hardening. The bot showed
  that the "stale object_ptr" case does not happen.
- #29000: reply to the maintainers with the `set_primary()` FIFO re-timing
  rationale.
- #32232 (rishab's)
  - The XKF5 `C != 0` filter lets a bad offset pass after a lane switch.
  - On a baro-primary vehicle the movement detector releases on baro drift
    alone.
  - The description's figures are stale.
  - The commits need squashing.
- #32238 (rishab's)
  - DroneCAN baro and airspeed are probed only once, so slow nodes go missing.
  - The ESC calibration value stays latched.
  - There are no tests.

**Nothing owed:** #33484, #34292, #34783, #34809, #34933, #33585, #34362,
#32471, #32473, #34208 (waiting on lthall), #33507 (blocked on #34457),
#33879, and #32768 (one deferred finding).

**Never AI-reviewed, and none has the AIReview label:**
- #34696: its own `/pr-review` rounds only; copter-tests1d is red.
- #34642: Codex reads only.
- #34584: the notes say draft until #34583 merges, but GitHub shows it ready.
- #34678: the pilot's log and a hardware test are still owed.

**Notes gaps in `../ardupilot-pr-analysis`.** The latest round is not recorded
for #32471 (rounds 8-9), #32473 (round 8), #34209, #32232, #32553 (round 5),
#32972 (round 11), #33478, #34456, #34543, #34630, #34583, #34851, #32401,
#32398 and #32514. There is no directory for #34933 or for the older non-EKF
PRs.

### Done in this pass

Scope set by the user: rebase what conflicts and fix CI failures, with nothing
structural. Review findings and replies are left for later. The user lifted
#32768's freeze for this rebase only.

The branches were rebuilt as local `rb1029/<PR>` branches in the scratch
worktree `../pr-rebase-scratch`. Each was cherry-picked onto
master `5b36047100` (#34251 onto ArduPilot-4.7 `fbd0a3160c`).

Each branch passed:
- `check_branch_conventions.py` (markdownlint was run separately through `npx`)
- flake8 and pre-commit on the changed files
- `check_param_tables.py`
- the SITL builds for the vehicles it touches
- for EKF branches, CI's replay job reproduced locally: `./waf replay` plus
  `tool/AP_DAL_Standalone`
- `git range-diff` against the original, which showed only the conflict hunks
  as changed

Hardware builds: CubeOrangePlus (#34543, #32238), IFLIGHT_BORG_H7 (#31216) and
the CubeOrange bootloader (#31770).

| PR | Old head | New head | What changed besides the new base |
|---|---|---|---|
| #31274 | `8c2326eb22` | `4ef30eefe0` | Master moved `test_takeoff_check_mode` into `vehicle_test_suite.py`, so the Copter-only copy was dropped and the shared helper now expects "ESC RPM or errors out of range". This fixes the conflict, the QuadPlane TakeoffCheck failure and the flake8 E303/E301 together. |
| #32238 | `03bad59f95` | `f4361d8b65` | Kept master's `AP_UInt8 _alt_config`. rishabsingh3003's PR, pushed as a maintainer edit. |
| #34809 | `466ca4d393` | `d65d3b4baa` | Added the registration after master's `ScriptingOSDDisplayPortReplies`. |
| #34456 | `44fe0dba8b` | `62e7e604d0` | Took master's `AP_UInt8 _primary_core` and its renamed `get_variances` binding. New commit `AP_DAL: stub Write_Event in the standalone example`, placed before the EKF3 commit that first needs it, fixes the Replay CI link. |
| #32475 | `0a6dc7eea1` | `f7a5aeb84f` | `ahrs.has_status()` became `configured_backend_has_status()` (renamed on master in `86a5ac8231`) in every commit that adds one. The 13-space test registrations were fixed in the commits that add them. Each commit builds. |
| #32471 | `eff85fc256` | `b399a6ab1b` | Dropped `f4dbf5fce4` "Replay: do not read past a log record that predates a message field". Master's `9610cb59b7` does the same thing (it zeroes the struct and copies `MIN(logged, struct)`). 42 commits. |
| #32473 | `b7c4f1601d` | `9396a8ee52` | Restacked on the rebuilt #32471, which now includes `eff85fc256` (#32473's copy of #32471 lacked it), plus its 4 own commits, including the other session's `6118e47b19` and `b7c4f1601d`. 46 commits. |
| #32768 | `873d61cf47` | `f9f5c05e7f` | Added the registration after master's `TiltrotorVectoringRoll`. |
| #32972 | `08146e80d9` | `a7c55d69db` | Restacked on the rebuilt #32768. Kept master's `AP_UInt8 _primary_core` beside the PR's dead-zone comment. |
| #34209 | `6458b0e27e` | `634669a051` | Same base. Indent fix folded into the autotest commit. |
| #34210 | `7d66105e4a` | `93dcf216c0` | Same base. Indent fix folded into the autotest commit. |
| #32232 | `8b490c6438` | `5e0c45cf62` | Same base. Indent fix folded into `autotest: cover the range finder on-ground assumption`. rishabsingh3003's PR, pushed as a maintainer edit. |
| #31216 | `64387d5333` | `758b814166` | Same base. `markdownlint-cli2 --fix` on the README; whitespace and blank lines only. |
| #34543 | `023c651ac8` | `17f017fb8c` | Clean rebase, done to pick up master's Renode CI fix (`e26395c47c`, 10-17). A rerun reuses the old pinned Renode revision and fails again. |
| #31770 | `390b750db2` | `9b6ecff7b3` | Clean rebase. Its CI run is too old to rerun, so a new push is the only way to run CI again. |
| #29000 | `dfff83a3a3` | `4cc85b68cf` | Clean rebase, for the same reason (ROS2 build-test). |
| #34251 | `edc71a20d7` | `64b0c17788` | Clean rebase onto ArduPilot-4.7, for the same reason. |

The two fixes that change code or what a test checks (#31274's message move
and #34456's stub) got a cold read from a single reviewer agent with no Codex
cross-check. It found no code defect. The stub's commit message was reworded at
its suggestion ("the next AP_NavEKF3 commit needs it", not "now that").

Failed jobs rerun with no code change: #33568, #33507, #34457, #33359, #32553
and #34696.

**Not fixed, deliberately:**

- #30841 DynamicRpmNotches/DataFlashErase: the PR gates ESC logging on the
  Motors log bit, so the tests find no ESC data. This is the bot's blocker and
  a design decision.
- #34630 Renode: it needs a push to pick up master's Renode fix. Its copy of
  #34543 is one commit out of date (`baac7de7a8`), so that push means a
  deliberate restack on #33484 and #34543.

**Tooling noted along the way:** `Tools/SFD/resolve_registration_union.py`
crashes with `NameError: io` (missing `import io`). It also expects diff3
conflicts, while a plain cherry-pick gives two-sided ones.

**Push status:**
- 2026-10-30: the 15 andyp1per branches were pushed (`--force-with-lease` on the
  old heads above). GitHub shows each at its new head, MERGEABLE.
- #32238 and #32232 were pushed to rishabsingh3003's fork as maintainer
  edits. Both MERGEABLE.

**After the push (2026-10-30 morning):**

- The reruns passed: #33568, #33507, #33359, #32553.
- #34457 failed QAUTOTUNE on its rerun too. QAUTOTUNE is flaky on master
  as well (master plane runs on 2026-10-26 and 2026-10-27 failed on it), so
  this failure is not the PR's.
- #34696 failed SuperSimpleCircle on its rerun as well ("Prearm bit never went
  true"). The PR causes this:
  - its own EKFFailsafeRestoreMode ends with the battery failsafe latched (it
    drops `SIM_BATT_VOLTAGE` to 11.4), so the next test in tests1d cannot arm.
  - Fix: after the final `do_RTL()`, set `SIM_BATT_VOLTAGE` back to 12.5 and
    call `clear_battery_failsafe()`, as master's battery tests do. It is
    folded into `autotest: cover the EKF failsafe mode restore`, and the new
    head is `89a96878eb` on the same base.
  - A/B in SITL with `EKFFailsafeRestoreMode,SuperSimpleCircle`: before, it
    reproduced CI ("PreArm: Battery failsafe"); after, both pass.
  - Pushed 2026-10-30 (`ec0722bbed` -> `89a96878eb`).
- #31216: markdownlint now passes. CI then reached `test_new_boards.py`, which
  fails because the README references `blitz_h7_pro.png` (copied from the
  Blitz board) and the branch carries no image. It needs a real Borg H7 image;
  that is the same item Hwurzburg asked for.
- #31274: the macOS `build (sitl)` job failed on an infrastructure error (the
  runner could not reach github.com for `modules/gbenchmark`). Rerun it once
  its workflow run completes.
