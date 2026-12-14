> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# gpufe verification plan (own GPU solver vs FEBio)
Version v0.2, 2026-11-05 (v0.1 revised after independent review; review record in section 9). **Stage 0 has triggered the stop-loss. From stage 1 on, we wait for the PI to decide (`human_study/PI_PENDING_DECISIONS.md`).** The thresholds are registered here in advance. A change must be entered in `docs/DECISIONS.md` with a reason. Do not change a threshold to make a test pass.
**Note 2026-12-13**: The "Status" columns of the tables in section 4 and the stop-loss statement in the line above show the state of 2026-11-05. They are left unchanged on purpose (section 10). For the current state, read only `results/gpufe_verify/VERIFICATION.md`. The thresholds have not changed.
Results go in `results/gpufe_verify/v2/`, code goes in `gpufe/verify/`. A threshold marked "Prop" is a proposal. Stage 1 starts only after the PI agrees.

## 1. Purpose (this decides how strict the verification must be)
gpufe is the L1 quick screen of the evo loop: it ranks designs fast and rejects clearly bad designs. FEBio L2 then confirms the selected designs. Restriction R04 stays until the conditions in section 8 are met.
There are two final criteria: it must not let through a design that should fail, and it must be fast enough over FEBio plus cuDSS to be worth using.
Out of scope: validation against experiments (gpufe inherits the Herron validation of the model only to the extent that equivalence is proven); the scope limits of R07 and R08 stay as they are.

## 2. Logic line (analogy: checking a new scale)
First check the scale with standard weights (analytical solutions, physical laws). Then compare it with the old scale (FEBio), but first learn how accurate the old scale is. However accurate the new scale is, there is no reason to buy it if it is slower than the old one. So measure speed first.
1. **Layers**: is the code right (code verification), then how large is the numerical error of this calculation (solution verification), then is it good enough for the use (context of use). Basis: ASME V&V 10-2019, ASME V&V 40-2018, Oberkampf & Roy 2010, Anderson, Ellis & Weiss 2007.
2. **Name the source of truth for each item**: an analytical solution or a law comes first. FEBio serves only as the reference for "are the equations the same". The reference for friction is the law (PI 2026-10-27).
3. **Measure the error of the reference itself**: with the same input, FEBio friction can differ, 0.456 vs 0.637 mm (p077 / p139, same sha256). Quasi-static frictional contact may in theory have non-unique solutions (Klarbring 1990; Andersson & Klarbring 2001), so path sensitivity is not always a bug. The friction comparison is made against a band.
4. **A test must be able to discriminate**: each test records that the feature was really used (facet force > 0, sliding fraction > 0). For a negative control, the injected amount is 2 times the threshold of that test, and the test must catch it. (If the injection is too small, failing to catch it does not mean the test is good. If it is too large, the test does not discriminate either.)
5. **Guard against fooling ourselves**: thresholds are registered in advance. One solver setting runs through all gates, with no tuning per problem. Every report carries the git hash, the input sha256 and the settings (`gpufe/verify/prov.py`). When the code changes, the lower layers rerun. No statistical test is used to judge a deterministic error. We compare the worst case against the threshold.

## 3. Preparation work (not tests, but nothing runs without it)
| ID | Work | Reason |
|---|---|---|
| P1 | Implement the single-axis rotation drive of the generic rigid joint. A partial rotation specification must not be skipped silently (newton.py:216-217) | The drive of the production window is exactly this. feb.py currently drops the whole block |
| P2 | Make the time curves of both the friction coefficient and the penalty take effect | Production μ rises from 0 to 0.35 only during t 2–2.3. feb.py drops `fric_coeff lc`, so gpufe uses 0.35 from t 0 |
| P3 | Define what the L1 approximation targets | The production window is dynamic (density term). gpufe is static. The two equations differ. The PI must decide whether L1 aligns with the static limit or with some density |

## 4. List
Truth: L = analytical solution / law; F = FEBio; I = internal consistency. Threshold source: PI = you set it; Exist = already registered; Prop = proposal.

### A. Purpose first
| ID | What to verify | How to verify | Threshold | Status |
|---|---|---|---|---|
| V22 | Is it worth it (stop-loss) | Run tied p062 over the whole course, record against FEBio plus cuDSS with the same input, with timing per part. gpufe refactorises at every iteration, FEBio does not | ≥ 5 times faster and a completion rate not lower than FEBio (Prop) | **Not passed, stop-loss**: tied p062 FEBio plus cuDSS 844 s to t 9.5; gpufe 2164 s, stopped at t 9.05. 72 % of the time is in matrix factorisation. FSU flexion 44 s vs 72–122 s |

### B. With the same input, does it solve the same equations
| ID | What to verify | How to verify | Truth | Threshold | Status |
|---|---|---|---|---|---|
| V1 | File reading drops nothing silently | Classify every tag and attribute (used / ignored with a reason / defect). Echo nodes, materials and curves against FEBio. An auto penalty that finds no element must report an error. Stage-switch tests (lc16, lc17, ramp force, cage_hold release, tied plus sliding both effective) | F | 0 defects (Prop) | **Not passed**: `gpufe/verify/v01_reader_audit.py` lists 4 classes of defects in the production window |
| V2a | Same internal force in the same state | Output the FEBio static state with 12 or more significant digits (log format or dmp), feed it into gpufe, compare element stress and internal force. Measure the noise floor first | F | ≤ 1e-4 or the noise floor (Prop) | New test. xplt is float32, noise is about 2e-3 MPa, so it cannot be used directly |
| V2b | Same contact resultant | Resultant force and moment per interface. FEBio reruns with rtol > 0. The nodal and Gauss formulations and the normal difference (p50 / p90 / max 1.3° / 5° / 16°, reference configuration) cause differences | F | ≤ 5 % (PI tolerance) | New test |
| V3 | Materials are right over the production strain range | Take the F distribution from the production xplt, sweep 200 F for each parameter set of each material | F | ≤ 1e-6 (Prop) | Verified only with 1 F per material |
| V4 | Objectivity | Superimpose a rigid rotation. Stress must rotate with it and produce no false force | L | ≤ 1e-8 (Prop) | New test |

### C. Newton method and numerical error
| ID | What to verify | How to verify | Truth | Threshold | Status |
|---|---|---|---|---|---|
| V5 | Tangent and residual are consistent | Taylor remainder, avoiding the stick-slip switch points; F-0028 | I | Convergence order 1.9–2.1 (Prop); a deliberate approximation must be stated | New test |
| V5b | Force is continuous at the stick-slip switch | Same position, same normal force in stick and in sliding. DELTA sweep | I | Difference ≤ 1 % (Prop) | **Known defect**: the stick normal uses k·g, sliding uses a smooth function (DELTA 0.005 mm). At g = 5.4e-5 mm the normal force of the sliding branch is only about 0.5 % (by hand, to be measured) |
| V6 | One stopping criterion passes everything | Tolerance ladder 0.05 → 5e-4 N. Compute the force and moment balance of the whole model independently. The absolute floor of 0.05 N must not by itself declare convergence (newton.py:283) | I | Difference of the last two steps ≤ 0.1 % (Exist); one setting passes all gates | **Not passed**: the bending beam needs 1e-7 N, and sliding runs to completion only at 0.05 N |
| V7 | Reproducible | Same input, same GPU, twice; and once on another GPU | I | ≤ 1e-6 (Prop) | New test; FEBio does not pass this item |

### D. Contact (analogy: first check flat on flat, then round on flat)
| ID | What to verify | How to verify | Truth | Threshold | Status |
|---|---|---|---|---|---|
| V8 | Uniform pressure transfer | Contact patch test (Taylor & Papadopoulos 1991), using the public model of Zimmerman & Ateshian 2018 §3.3, with the fine surface in one pass as primary | L + F | Pressure deviation ≤ 1 % (Prop) | New test |
| V9 | Curved contact | Hertz (same model as Zimmerman §3.4) | L | Peak pressure ≤ 5 %, contact width difference ≤ 1 element (Prop) | New test |
| V10 | Effect of the formulation difference | gpufe uses node-to-triangle, FEBio uses Gauss integration on the surface. Viceconti 2000 shows that the contact formulation changes the micromotion prediction. Quantified by V2b, V8 and V9. The Gauss formulation is ported only if a threshold is exceeded | F | ≤ 5 % on the verdict metric (PI) | Press-fit force already differs by 4.1–10 %, and V5b may be part of the cause |

### E. Friction (the truth is the law, PI 2026-10-27)
| ID | What to verify | How to verify | Truth | Threshold | Status |
|---|---|---|---|---|---|
| V11 | F/N = μ when sliding | Block drag with μ 0.2, 0.3, 0.35, 0.5, Newton method. Control: Zimmerman §3.9, accuracy of the back-calculated μ (0.296–0.299 for 0.3) | L | ≤ 2 % (Exist) | **Passed (registered 2026-12-14 as GPUFE_V11)**: 8 decks, at most 1.27 % difference. Old state (November): μ 0.2 stopped at t 0.04 |
| V12 | Stick does not drift | Constant force 0.5 and 0.9 μN hold, and 3 cycles. Beyond the limit, switch to displacement control (a constant force has no quasi-static equilibrium). Increments 10 / 20 / 40. E 10 and 650 MPa. Measure only the drift in the hold phase (the elastic displacement T/ε does not count). F-0015 changes to return-map anchor (Wriggers 2006) | L | Hold-phase drift ≤ 0.01 mm (Exist NUM-13), and independent of the number of increments | **Partly not passed** (registered 2026-12-14, normal force 6 N): with the default setting on the soft block (10 MPa) at 0.9 μN the hold-phase drift is 0.047 / 0.082 / 0.115 mm (increments 10 / 20 / 40), and the other three cells are ≤ 0.0018 mm. With `friction_anchor='return_map'` on (default off), all four cells are ≤ 0.00073 mm and independent of the number of increments. Audit `results/gpufe_verify/v2/GPUFE_V12_CONCLUSION_AUDIT.md`. Whether to make it the default: pending item 63 |
| V13 | Partial slip | Cattaneo–Mindlin: c/a = (1 − Q/μP)^(1/3). Same material, a/h ≥ 20, displacement with far-field correction (Johnson 1985) | L | c/a difference ≤ 2 elements and ≤ 10 % (Prop) | New test |
| V14 | Torsion plus shear | Use the solved pressure distribution to compute μ∫p r dA as the reference (the pressure under a rigid disc on an elastic body is not uniform, π/4 μNR is 18 % higher than 2/3, so using the formula gives a false failure). Limit surface (Goyal 1991) | L | ≤ 2 % (Prop) | New test |
| V15 | Energy and coordinate invariance | Rotating the whole contact pair by 10° must not cause slip. Dissipation ≥ 0. External work = strain energy plus dissipation | L | Slip ≤ 0.001 mm, energy difference ≤ 1 % (Prop) | **Pass (通過)** (registered 2026-12-14, shipped default): displacement difference after a 10-degree rotation 7e-12 mm; worst energy balance 0.76 %; lowest dissipation on the books −0.45 % (allowed −1 %); difference of sliding dissipation within 0.19 %. Audit `results/gpufe_verify/v2/GPUFE_V15_CONCLUSION_AUDIT.md`. Not tested: rigid-body rotation of the whole contact pair during the computation |
| V16 | The difference can be explained | gpufe adds the FEBio anchor rule (including the reset after the first line search, see V17), with the same increments fixed. Compare the friction force / normal force ratio, which avoids the normal difference of V10 | F | Ratio difference ≤ 1 % (Prop) | **Partly not passed** (registered 2026-12-14): with the FEBio rule added (including the reset after the line search) gpufe against shipped FEBio differs by 0.32 %, 0.31 % and 1.05 % on three decks. The third exceeds the threshold by 0.05 percentage points (on the sliding plateau, cause not investigated). Without the reset after the line search the difference is 10.4 %. Audit `results/gpufe_verify/v2/GPUFE_V16_CONCLUSION_AUDIT.md`. The deviation in the test method: see pending item 65 |

### F. FEBio reference band
| ID | What to verify | How to verify | Output | Status |
|---|---|---|---|---|
| V17 | Uncertainty of FEBio friction | (a) Hold at a fixed angle and measure the drift per increment directly, predicted value 2T/ε. (b) Repeat with the same input. (c) Fixed-step density ladder (1e-6, 1e-7, 1e-8, 1e-9). (d) rtol on and off | A band; the suspicion in section 5 is confirmed or refuted | (a) At a fixed angle the cage drifts 0.06–0.18 mm, which violates the law. Fixed-density increment ladder: p139 extension 21 increments 0.462, 202 increments 0.616 mm, not converged; rtol does not solve it. Hold phase differs only in the number of increments: p062 54 increments 0.047, 355 increments 0.303 mm; p139 71 increments 0.167, 251 increments 0.461 mm, confirmed as an increment artefact. (e) Block: drift is proportional to the number of increments and inversely proportional to stiffness |

### G. Whole model
| ID | What to verify | How to verify | Truth | Threshold | Status |
|---|---|---|---|---|---|
| V18 | Gate 2, full segment in six directions | Rotation control (PI 2026-10-28; the gate2 code is still moment control). The main angle is prescribed, so it must pass the comparison; therefore compare M(θ) (normalised by 1.5 N·m), the θ at which the target is reached, the coupled rotation, the resultant facet force vector, and the ligament force. The AL tolerance of the FEBio reference is tightened to 0.02. It counts only if facet force > 0. "The two controls have the same end point" holds only for the full segment without friction. Verify it first with FEBio, and do not extrapolate it to the cage | F | Target θ 5 % (Exist), M(θ) 5 % (Prop), facet force 10 % (Prop) | 1 of 6, and the only direction that passed did not reach contact |
| V19 | Output connects to the verdict code | gpufe outputs the FEBio format and goes through the same e03 / e04 / e05 / e07. Feeding FEBio data must give the same result as the original | F | Identical (Prop) | None yet |
| V20 | Gate 3, tied cage | p062 plus radial plus family B, 3 designs in total, inserted into the two windows, compare the verdict metrics | F | ≤ 5 % (PI), 0 verdict flips | Not run |
| V21 | Gate 4, friction cage | Increment convergence ≤ 2 % (PI); penalty ≤ 5 % (PI); μ sweep monotonic; μ → large converges to the one-sided no-slip solution (not tied: 38–47 % of the area of a tied surface is in tension, F-0021); compare with the FEBio band | L + I + F | Outside the band by more than 5 % counts as a mismatch, unless the cause is already quantified | Not run |
| V23 | Release safety | Three classes (pass, grey zone (灰區), fail (不通過)). The width of the grey zone is taken from the band of V17. False releases 0. Sample L2 audits in each generation so that evolution does not exploit numerical loopholes (F-0015). The statistical power must be stated clearly: 0 false releases among 10 fails only guarantees a false-release rate ≤ 26 % (95 %) | F | At least 30 fail samples (upper limit about 10 %), false releases 0 (Prop) | Not run |

## 5. Problems found this time
- **File reading silently drops** the production rotation drive, the friction coefficient curve and the analysis type (P1–P3).
- **Gate 2 did not follow the PI rotation control of 10-28**. The "1 of 6" is a number from the old control. The facet force of gate2 also sums only the |force| of the first pass (gate2_fsu.py:43).
- **The friction formulation differs from FEBio**: node vs Gauss; keeping the stick point vs resetting at every increment. FEBio also resets once more at the first line search (derived from reading the code, consistent with the factor of 2 in 0.0151 vs 0.0075 mm, not measured).
- **The normal force is discontinuous at the stick-slip switch** (V5b).
- **FEBio translation grows with the number of increments (measured on two designs)**: with fixed density 1e-6 and only the step limit changed, at t 3.5, before any rotation, p139 grows from 0.004 to 0.147 mm and p062 from 0.006 to 0.133 mm; at t 3.9, p139 goes from 0.462 to 0.616 mm. The reviewer's hand-calculated production ε (40 to 50 thousand) underestimates this effect: the ε of the p139 surface layer is about 7400. There is no fine-step limit value yet.
- **Density has little effect on the moment**: p062 extension at t≈3.9 has moment 584 for 1e-6 and 550 N·mm for 1e-9, and neither reaches 1500. The 6224 of fric3 is a single false state (the largest of c3ramp2 at the same density is 589).

## 6. Order and stop-loss
1. **Stage 0 (in progress)**: V22 speed, V1 file-reading audit, V17(a) hold test, provenance.
2. **Stop-loss point**: when the V22 result is out, if it is not clearly faster than FEBio plus cuDSS and we cannot say where the speed is gained, stop and ask the PI whether to keep investing. This saves most of the work compared with the earlier placement in stage 4.
3. Stage 1: P1–P3 (the PI must decide P3), V3, V4, V5, V5b, V7, V2a.
4. Stage 2: V6, V8–V16. The friction law and the stopping criterion are settled here and the settings are frozen.
5. Stage 3: V2b, V18, V19, V20.
6. Stage 4: V21, V23.

## 7. Approaches not adopted, and why
- Manufactured solution (MMS, Roy 2005): when the discretisation is the same as FEBio, V2a and V3 are more direct. MMS does not easily cover friction with a history band. Add it when V2a cannot locate a difference.
- Kinetic energy ratio check: the old gate 5 was for explicit solvers. The current Newton method has no inertia term (F-0026).
- Using FEBio friction as the truth (rejected by the PI on 2026-10-27).
- V17 does not use a three-point extrapolation of the number of increments → 0 (three points cannot support an extrapolation, and the path is not monotonic).

## 8. Conditions for lifting R04
V1–V23 all pass, or the items not passed are accepted in writing by the PI; independent cross-check; `results/gpufe_verify/VERIFICATION.md` rewritten (F-0026).

## 9. Literature and review
**Bibliographic data checked online**: Zimmerman & Ateshian 2018, J Biomech Eng 140(8):081013 (public model repo.febio.org project 68); Andersson & Klarbring 2001, Phil Trans R Soc A 359:2519–2539 (full text not read); Klarbring 1990 (abstract only, relayed); Laursen & Simo 1993, IJNME 36(20):3451–3485; Alart & Curnier 1991, CMAME 92(3):353–375; Goyal, Ruina & Papadopoulos 1991, Wear 143(2):307–330; Viceconti et al. 2000, J Biomech 33(12):1611–1618; Anderson, Ellis & Weiss 2007, CMBBE 10(3):171–184; ASME V&V 10-2019; Oberkampf & Roy 2010; Roy 2005, J Comput Phys 205:131–156; Zavarise & De Lorenzis 2009.
**Seen only as secondary citations**: Taylor & Papadopoulos 1991. **Textbooks not checked this time**: Johnson 1985; Wriggers 2006. **Already in `paper/LITERATURE.md`**: ASME V&V 40 / FDA 2023, Maas 2012.
**Independent review (2026-11-05, the reviewer had not seen the conclusions and read only the code and the plan)**: 12 findings, 11 adopted into this version. Not all were adopted: for "density makes a large difference in the moment", after rereading drive.txt I confirmed only that 6224 is a single false state; 18755 was not reproduced, and the plateaus of the two densities differ by about 6 %. "Do friction only if the PI still needs it" was not adopted, because the PI made friction a design gate on 2026-11-03, but "measure speed first" was adopted. The reviewer ran no code, and hand calculations in the numbers are marked as such.

## 10. 2026-12-13 development resumed (v0.3 addendum, all other clauses unchanged)
- On 2026-12-13 the PI instructed us to finish the GPU implicit solver. Reading: the pause of 11-06 is lifted, and development and verification continue; restriction R04 is unchanged, and the lifting conditions in section 8 are unchanged.
- All thresholds marked "Prop" are adopted at the values written in this document (self-authorised (revocable), the PI can withdraw it) and are not adjusted by results.
- P1 rewritten: the production window no longer uses a rigid joint. It uses the relative prescribed angles of the rigid body (`prescribed type="relative"`, all three angles prescribed at the same time, translation free). This is what gpufe must support. A partial angle specification must still report an error and must not be skipped.
- P3 (originally to be decided by the PI) takes the recommended value first: gpufe solves the same equations as the production file, that is, steps whose analysis is dynamic carry the density term and the FEBio time-integration parameters. In addition, the read-out difference of the same problem in the static limit is reported as a sensitivity. Reason: first make "both sides solve the same equations" hold, so that differences can be attributed. It is listed as a pending item, and the PI can change it.
- The object of V1 changes to the current production files (`pilot_mu03rN` and the like: μ 0.3, relative-angle drive, stick memory, full Newton, min_residual). The defect list of 11-05 must be redone.
- The retest of V22 follows `results/gpufe_verify/v2/GPUFE_V22_PREREGISTRATION.md` (keep input p063, consistency gate of the solution).
- Write a conclusion audit for every gate before stating its result (`postflight --check`).

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# gpufe 驗證計畫（自製 GPU solver vs FEBio）
版本 v0.2，2026-11-05（v0.1 經獨立審查後修訂，審查紀錄見第 9 節）。**階段 0 已觸發停損，階段 1 起等 PI 決定（`human_study/PI_PENDING_DECISIONS.md`）。**門檻事前登記於此；要改須記入 `docs/DECISIONS.md` 並說明原因，不可為了過關而改。
**2026-12-13 註**：本檔第 4 節各表的「現況」欄與上一行的停損說明是 2026-11-05 的狀態，刻意不改（第 10 節）。現行狀態只看 `results/gpufe_verify/VERIFICATION.md`。門檻沒有變。
結果放 `results/gpufe_verify/v2/`，程式放 `gpufe/verify/`。標「提」的門檻是提案，等 PI 同意後才進階段 1。

## 1. 用途（決定要驗到多嚴）
gpufe 的用途是 evo 迴圈的 L1 快篩：快速排名、淘汰明顯不行的設計，入選者再由 FEBio L2 確認。限制 R04 在第 8 節條件達成前不解除。
最終判準有兩個：不把該 fail 的設計放行，而且確實比 FEBio＋cuDSS 快到值得用。
不在範圍：對實驗的 validation（gpufe 只在證明等價的範圍內繼承模型的 Herron 驗證）；R07／R08 的範圍限制照舊。

## 2. 邏輯線（比喻：驗一台新秤）
先用標準砝碼驗秤（解析解、物理定律），再跟舊秤比（FEBio），但要先知道舊秤自己準到哪裡；秤再準，比舊秤慢就沒有買的理由，所以先量速度。
1. **分層**：程式對不對（code verification）→ 這次算的數值誤差多大（solution verification）→ 用途夠不夠（context of use）。依據 ASME V&V 10-2019、ASME V&V 40-2018、Oberkampf & Roy 2010、Anderson, Ellis & Weiss 2007。
2. **每項指定真相來源**：解析解或定律優先；FEBio 只當「方程式是否相同」的參考。摩擦的參考是定律（PI 2026-10-27）。
3. **參考本身要量誤差**：FEBio 摩擦相同輸入可差 0.456 vs 0.637 mm（p077／p139，sha256 相同）。準靜態摩擦接觸理論上可能解不唯一（Klarbring 1990；Andersson & Klarbring 2001），路徑敏感不一定是 bug。摩擦比對的對象是一個帶。
4. **測試要有鑑別力**：每個測試記錄功能真的被用到（小面力 > 0、滑動比例 > 0）；負對照的注入量設為該測試門檻的 2 倍，測試必須抓到（注入太小抓不到不代表測試好，太大也沒有鑑別力）。
5. **防自己騙自己**：門檻事前登記；一組求解設定跑完所有關卡，不准每題調參；每份報告帶 git hash、輸入 sha256、設定（`gpufe/verify/prov.py`）；程式一改，下層重跑。不用統計檢定評 deterministic 誤差，看最壞案例對門檻。

## 3. 前置工作（不是測試，是沒有它就跑不了）
| 編號 | 工作 | 原因 |
|---|---|---|
| P1 | 實作 generic rigid joint 的單軸旋轉驅動；部分旋轉指定不可默默略過（newton.py:216-217） | 生產窗口的驅動就是它，feb.py 目前整段丟掉 |
| P2 | 摩擦係數與罰則的時間曲線都要生效 | 生產 μ 在 t 2–2.3 才由 0 升到 0.35；feb.py 丟掉 `fric_coeff lc`，gpufe 從 t 0 就是 0.35 |
| P3 | 定義 L1 逼近的對象 | 生產窗口是 dynamic（密度項），gpufe 是靜態。兩者方程不同，要 PI 決定 L1 對齊靜態極限還是某個密度 |

## 4. 清單
真相：L = 解析解／定律；F = FEBio；I = 內部一致性。門檻來源：PI = 你定過；既 = 既有登記；提 = 提案。

### A. 用途先行
| 編號 | 驗什麼 | 怎麼驗 | 門檻 | 現況 |
|---|---|---|---|---|
| V22 | 值不值得（停損） | 黏死 p062 全程，同輸入對 FEBio＋cuDSS 紀錄，分項計時；gpufe 每次迭代都重分解，FEBio 不用 | ≥ 5 倍快且完成率不低於 FEBio（提） | **未過，停損**：黏死 p062 FEBio＋cuDSS 844 s 到 t 9.5；gpufe 2164 s 在 t 9.05 停算。72 % 時間在分解矩陣。FSU 前屈 44 s vs 72–122 s |

### B. 同一份輸入，是否解同一組方程式
| 編號 | 驗什麼 | 怎麼驗 | 真相 | 門檻 | 現況 |
|---|---|---|---|---|---|
| V1 | 讀檔沒有默默丟東西 | 每個 tag 與屬性分類（使用／有理由忽略／缺陷）；節點、材料、曲線對 FEBio 回顯；auto penalty 找不到元素要報錯；階段切換測試（lc16、lc17、ramp 力、cage_hold 釋放、tied＋sliding 同時有效） | F | 0 缺陷（提） | **未過**：`gpufe/verify/v01_reader_audit.py` 列出生產窗口 4 類缺陷 |
| V2a | 同一狀態內力相同 | FEBio 靜態狀態以 12 位以上有效數字輸出（log format 或 dmp），灌進 gpufe 比元素應力與內力；先量噪音底 | F | ≤ 1e-4 或噪音底（提） | 新測試。xplt 為 float32，噪音約 2e-3 MPa，不能直接用 |
| V2b | 接觸合力相同 | 每介面合力與力矩，FEBio 用 rtol > 0 重跑；節點式與 Gauss 式、法向差（p50／p90／max 1.3°／5°／16°，參考構形）會造成差異 | F | ≤ 5 %（PI 容差） | 新測試 |
| V3 | 材料在生產應變範圍都對 | 從生產 xplt 取 F 分佈，每材料每組參數掃 200 個 F | F | ≤ 1e-6（提） | 只驗過每材料 1 個 F |
| V4 | 客觀性 | 疊加剛體旋轉，應力跟著轉、不生假力 | L | ≤ 1e-8（提） | 新測試 |

### C. 牛頓法與數值誤差
| 編號 | 驗什麼 | 怎麼驗 | 真相 | 門檻 | 現況 |
|---|---|---|---|---|---|
| V5 | 切線與殘差一致 | Taylor 餘項，避開黏滑切換點；F-0028 | I | 收斂階 1.9–2.1（提）；刻意近似須明說 | 新測試 |
| V5b | 黏滑切換時力連續 | 同一位置黏著與滑動的法向力相同；DELTA 掃描 | I | 差 ≤ 1 %（提） | **已知缺陷**：黏著法向用 k·g，滑動用平滑函數（DELTA 0.005 mm），g = 5.4e-5 mm 時滑動分支法向力只剩約 0.5 %（手算，待實測） |
| V6 | 一個停止條件過全部 | 容差階梯 0.05 → 5e-4 N；獨立算全模型力與力矩平衡；0.05 N 的絕對下限不可單獨宣告收斂（newton.py:283） | I | 最後兩階差 ≤ 0.1 %（既）；同一設定過所有關卡 | **未過**：彎曲桿要 1e-7 N，滑動只有 0.05 N 跑得完 |
| V7 | 可重現 | 同輸入同 GPU 兩次、換 GPU 一次 | I | ≤ 1e-6（提） | 新測試；FEBio 此項不過 |

### D. 接觸（比喻：先驗平面壓平面，再驗圓面壓平面）
| 編號 | 驗什麼 | 怎麼驗 | 真相 | 門檻 | 現況 |
|---|---|---|---|---|---|
| V8 | 均勻壓力傳遞 | 接觸 patch test（Taylor & Papadopoulos 1991），用 Zimmerman & Ateshian 2018 §3.3 公開模型，一次 pass 細面為 primary | L＋F | 壓力偏差 ≤ 1 %（提） | 新測試 |
| V9 | 曲面接觸 | Hertz（Zimmerman §3.4 同模型） | L | 峰值壓力 ≤ 5 %、接觸寬度差 ≤ 1 元素（提） | 新測試 |
| V10 | 公式差異的影響 | gpufe 節點對三角形，FEBio 面上 Gauss 積分；Viceconti 2000 顯示接觸公式會改變微動預測。由 V2b、V8、V9 定量，超標才移植 Gauss 式 | F | 對判定指標 ≤ 5 %（PI） | 壓合力已差 4.1–10 %，V5b 可能是部分原因 |

### E. 摩擦（真相是定律，PI 2026-10-27）
| 編號 | 驗什麼 | 怎麼驗 | 真相 | 門檻 | 現況 |
|---|---|---|---|---|---|
| V11 | 滑動時 F/N = μ | 塊體拖曳 μ 0.2、0.3、0.35、0.5，牛頓法；對照 Zimmerman §3.9 反算 μ 的精度（0.296–0.299 對 0.3） | L | ≤ 2 %（既） | **已過（2026-12-14 註冊 GPUFE_V11）**：8 個算例最多差 1.27 %。舊狀態（11 月）：μ 0.2 在 t 0.04 停 |
| V12 | 黏著不漂移 | 定力 0.5、0.9 μN 保持與 3 循環；超過極限改位移控制（定力無準靜態平衡）；增量 10／20／40；E 10 與 650 MPa；只量保持段漂移（彈性位移 T/ε 不算）；F-0015 改回映錨點（Wriggers 2006） | L | 保持段漂移 ≤ 0.01 mm（既 NUM-13），且與增量數無關 | **部分未過**（2026-12-14 註冊，法向力 6 N）：預設設定在軟塊（10 MPa）0.9 μN 保持段漂 0.047／0.082／0.115 mm（增量 10／20／40），其餘三格 ≤ 0.0018 mm；打開 `friction_anchor='return_map'`（預設關）四格都 ≤ 0.00073 mm、與增量數無關。稽核 `results/gpufe_verify/v2/GPUFE_V12_CONCLUSION_AUDIT.md`；要不要改成預設：待決第 63 題 |
| V13 | 局部滑動 | Cattaneo–Mindlin：c/a = (1 − Q/μP)^(1/3)；同材料、a/h ≥ 20、位移做遠場修正（Johnson 1985） | L | c/a 差 ≤ 2 元素且 ≤ 10 %（提） | 新測試 |
| V14 | 扭轉＋剪力 | 用解算的壓力分佈算 μ∫p r dA 當參考（剛性圓盤壓彈性體的壓力不均勻，π/4 μNR 比 2/3 高 18 %，用公式會假失敗）；limit surface（Goyal 1991） | L | ≤ 2 %（提） | 新測試 |
| V15 | 能量與座標不變 | 整對接觸旋轉 10° 不該滑；耗散 ≥ 0；外功 = 應變能＋耗散 | L | 滑移 ≤ 0.001 mm、能量差 ≤ 1 %（提） | **通過**（2026-12-14 註冊，出廠預設）：轉 10 度後位移差 7e-12 mm；能量平衡最差 0.76 %；耗散帳面最低 −0.45 %（容許 −1 %）；滑動耗散差 0.19 % 以內。稽核 `results/gpufe_verify/v2/GPUFE_V15_CONCLUSION_AUDIT.md`。沒考：計算過程中整對接觸剛體轉動 |
| V16 | 差異能被解釋 | gpufe 加 FEBio 錨點規則（含第一次線搜尋再重設一次，見 V17），固定相同增量；比摩擦力／法向力比，避開 V10 的法向差 | F | 比值差 ≤ 1 %（提） | **部分未過**（2026-12-14 註冊）：gpufe 加 FEBio 規則（含線搜尋後重設）對出廠 FEBio，三個算例差 0.32 %、0.31 %、1.05 %；第三個超出門檻 0.05 個百分點（在滑動平台上，原因未查）。不加線搜尋後重設差 10.4 %。稽核 `results/gpufe_verify/v2/GPUFE_V16_CONCLUSION_AUDIT.md`；考法偏離見待決第 65 題 |

### F. FEBio 參考帶
| 編號 | 驗什麼 | 怎麼驗 | 輸出 | 現況 |
|---|---|---|---|---|
| V17 | FEBio 摩擦的不確定度 | (a) 定角度保持，直接量每增量漂移，預測值 2T/ε；(b) 相同輸入重複；(c) 固定步長密度階梯（1e-6、1e-7、1e-8、1e-9）；(d) rtol 開與關 | 帶；第 5 節的懷疑成立或推翻 | (a) 定角度下 cage 漂移 0.06–0.18 mm，違反定律；固定密度增量階梯：p139 後伸 21 增量 0.462、202 增量 0.616 mm，未收斂；rtol 不解決；保持段只差增量數：p062 54 增量 0.047、355 增量 0.303 mm；p139 71 增量 0.167、251 增量 0.461 mm，確認為增量假象。(e) 方塊：漂移正比增量數、反比勁度 |

### G. 全模型
| 編號 | 驗什麼 | 怎麼驗 | 真相 | 門檻 | 現況 |
|---|---|---|---|---|---|
| V18 | gate 2 完整節段六向 | 旋轉控制（PI 2026-10-28，gate2 程式還是力矩控制）；主角度是指定的，比它必過，所以比 M(θ)（以 1.5 N·m 正規化）、達到目標的 θ、耦合轉角、小面力向量合力、韌帶力；FEBio 參考的 AL 容差收緊到 0.02；小面力 > 0 才算數。「兩種控制終點相同」只對無摩擦完整節段成立，先用 FEBio 驗證，不外推到 cage | F | 達標 θ 5 %（既）、M(θ) 5 %（提）、小面力 10 %（提） | 1／6，且唯一通過的方向沒測到接觸 |
| V19 | 輸出接判定程式 | gpufe 輸出 FEBio 格式，走同一支 e03／e04／e05／e07；餵 FEBio 資料必須與原結果相同 | F | 完全相同（提） | 尚無 |
| V20 | gate 3 黏死 cage | p062＋radial＋family B 共 3 設計，插入到兩窗口，判定指標比對 | F | ≤ 5 %（PI），0 個判定翻轉 | 未跑 |
| V21 | gate 4 摩擦 cage | 增量收斂 ≤ 2 %（PI）；罰則 ≤ 5 %（PI）；μ 掃描單調；μ→大 收斂到單邊不滑解（不是黏死：黏死面有 38–47 % 面積受拉，F-0021）；與 FEBio 帶比 | L＋I＋F | 帶外超過 5 % 視為不符，除非已量化成因 | 未跑 |
| V23 | 放行安全 | 三分類（通過、灰區、不通過），灰區寬度取 V17 的帶；假放行 0；每代抽樣 L2 稽核防演化鑽數值漏洞（F-0015）。統計力要講清楚：10 個 fail 裡 0 假放行，只能保證假放行率 ≤ 26 %（95 %） | F | 至少 30 個不通過樣本（上限約 10 %）、假放行 0（提） | 未跑 |

## 5. 這次查到的問題
- **讀檔默默丟棄**生產的旋轉驅動、摩擦係數曲線、analysis 型別（P1–P3）。
- **gate 2 沒照 PI 10-28 的旋轉控制**，「1／6」是舊控制下的數字；gate2 的小面力也只算第一個 pass 的 |力| 總和（gate2_fsu.py:43）。
- **摩擦公式與 FEBio 不同**：節點 vs Gauss；保留黏著點 vs 每增量重設。FEBio 在第一次線搜尋還會再重設一次（讀程式得出，與 0.0151 vs 0.0075 mm 的 2 倍相符，未實測）。
- **黏滑切換法向力不連續**（V5b）。
- **FEBio 平移隨增量數增加（兩個設計已量到）**：固定密度 1e-6、只改步長上限，t 3.5 尚未旋轉時 p139 從 0.004 增到 0.147 mm，p062 從 0.006 增到 0.133 mm；t 3.9 時 p139 0.462 到 0.616 mm。審查者手算的生產 ε（4–5 萬）低估了這個效應：p139 面層 ε 約 7400。尚無細步極限值。
- **密度對力矩影響不大**：p062 後伸 t≈3.9 力矩 1e-6 為 584、1e-9 為 550 N·mm，兩者都傳不到 1500。fric3 的 6224 是單一假狀態（同密度 c3ramp2 最大 589）。

## 6. 順序與停損
1. **階段 0（進行中）**：V22 速度、V1 讀檔稽核、V17(a) 保持測試、provenance。
2. **停損點**：V22 結果出來，若沒有明顯快於 FEBio＋cuDSS，也說不出快在哪裡，停下來問 PI 要不要繼續投入。這比原先放在階段 4 省下大部分工。
3. 階段 1：P1–P3（P3 要 PI 決定）、V3、V4、V5、V5b、V7、V2a。
4. 階段 2：V6、V8–V16。摩擦定律與停止條件在此定案並凍結設定。
5. 階段 3：V2b、V18、V19、V20。
6. 階段 4：V21、V23。

## 7. 不採用的做法與理由
- 製造解（MMS，Roy 2005）：離散與 FEBio 相同時 V2a、V3 更直接；MMS 不易涵蓋帶歷史的摩擦。V2a 定位不了差異時再加。
- 動能比檢查：舊 gate 5 是給顯式求解器的，現行牛頓法沒有慣性項（F-0026）。
- 拿 FEBio 摩擦當真相（PI 2026-10-27 已否決）。
- V17 不用三點外推增量數 → 0（三點撐不起外推，路徑又不單調）。

## 8. 解除 R04 的條件
V1–V23 全過，或未過項由 PI 書面接受；獨立核對；`results/gpufe_verify/VERIFICATION.md` 改寫（F-0026）。

## 9. 文獻與審查
**上網核對到書目**：Zimmerman & Ateshian 2018, J Biomech Eng 140(8):081013（公開模型 repo.febio.org project 68）；Andersson & Klarbring 2001, Phil Trans R Soc A 359:2519–2539（全文未讀）；Klarbring 1990（摘要轉述）；Laursen & Simo 1993, IJNME 36(20):3451–3485；Alart & Curnier 1991, CMAME 92(3):353–375；Goyal, Ruina & Papadopoulos 1991, Wear 143(2):307–330；Viceconti et al. 2000, J Biomech 33(12):1611–1618；Anderson, Ellis & Weiss 2007, CMBBE 10(3):171–184；ASME V&V 10-2019；Oberkampf & Roy 2010；Roy 2005, J Comput Phys 205:131–156；Zavarise & De Lorenzis 2009。
**只見二手引用**：Taylor & Papadopoulos 1991。**未於本次核對的教科書**：Johnson 1985；Wriggers 2006。**已在 `paper/LITERATURE.md`**：ASME V&V 40／FDA 2023、Maas 2012。
**獨立審查（2026-11-05，審查者未看過結論，只讀程式與計畫）**：12 條發現，採納 11 條寫入本版。未全採納：「密度讓力矩差很多」我重讀 drive.txt 後只確認 6224 是單點假狀態，18755 未重現，兩密度的平台差約 6 %；「摩擦只在 PI 還需要時才做」未採納，因 PI 2026-11-03 已把摩擦定為設計閘，但採納「先量速度」。審查者未執行任何程式，數字中的手算已標明。

## 10. 2026-12-13 恢復開發（v0.3 增補，其餘條文不動）
- PI 2026-12-13 指示完成 GPU 隱式求解器。解讀：11-06 的暫停解除，開發與驗證繼續；限制 R04 不變，第 8 節的解除條件不變。
- 標「提」的門檻一律照本文件所寫的數值採用（授權自行決定，PI 可撤回），不因結果調整。
- P1 改寫：生產窗口現在不用 rigid joint，改用剛體的相對指定轉角（`prescribed type="relative"`，三個轉角同時指定，平移自由）。gpufe 要支援的是這個；部分轉角指定仍須報錯，不可略過。
- P3（原定由 PI 決定）先採建議值：gpufe 解與生產檔相同的方程式，即 analysis 為 dynamic 的步驟帶密度項與 FEBio 的時間積分參數；另外回報同一題在靜態極限的讀值差當敏感度。理由：先讓「兩邊解同一組方程式」成立，差異才有辦法歸因。列入待決事項，PI 可改。
- V1 的對象改為現行生產檔（`pilot_mu03rN` 一類：μ 0.3、相對轉角驅動、stick memory、全牛頓法、min_residual），11-05 的缺陷清單要重做。
- V22 的重測依 `results/gpufe_verify/v2/GPUFE_V22_PREREGISTRATION.md`（保留輸入 p063、解的一致性閘門）。
- 每個關卡的結果在說出口之前寫結論稽核（`postflight --check`）。

