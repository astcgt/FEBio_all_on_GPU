> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_V15 conclusion audit

**Audit time**: 2026-12-14 20:05 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_V15_PREREGISTRATION.md
**Verdict**: pass (通過)

## Conclusion sentence

V15 (coordinate invariance, balanced energy account) is registered as "pass" (looking at the shipped default). When the whole deck is rotated by 10 degrees and computed again, the rigid plate displacement rotated back differs from the original by at most 7e-12 mm (threshold 0.001 mm); the contact force under rotation plus translation differs by a relative 2.9e-13 at most; the worst energy balance is 0.76 % (threshold 1 %); the lowest account value of dissipation is −0.45 % of the external work (tolerance −1 %); the dissipation during sliding is within 0.19 % of mu x normal force x travel.
The leg with the option `friction_anchor='return_map'` switched on also passes.

## 1. Method

- Physical quantity measured by the instrument: A is a displacement difference (mm); B is the ratio of the contact force difference to the largest contact force; C1, C2, C3 are ratios of an energy difference to an energy (external work, strain energy, penalty spring energy, dissipation, unit N·mm).
- Physical quantity of the truth / comparison object: the exact answer of A is 0 mm (the coordinates are rotated, and the answer just rotates with them); the exact answer of B is 0 (the force rotates with them); the exact answer of C1 is 0 (energy conservation); the exact answer of C2 is that dissipation is not smaller than 0; the exact answer of C3 is the Coulomb dissipation mu x normal force x slip travel.
- Same kind of physical quantity: yes
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: each read-out is one definite number against a line fixed in advance; there is no sampling distribution; the denominators (maximum external work, final value of D, maximum contact force) are not near 0 on any report (the smallest external work is 0.0385 N·mm).

- Sample size: n = 6 reports (4 block, 2 slide) x 2 legs = 12 verdict cells; each block cell is two computations (rotated and unrotated, 160 increments each), each slide cell is one computation (40 increments), 20 gpufe computations in all. The 7 registered names each ran once, all exit codes are 0.
- Coverage: all 20 computations converged to t = 1; the read-out controls fired in all 12 cells. Block: stiffness 10 and 650 MPa, tangential force 0.5 and 0.9 times the limit, normal force 8 N. Slide: mu 0.35 (press 0.04 mm) and mu 0.2 (press 0.01 mm). gpufe had not run any of the six parameter sets before.
- Denominator / null distribution shape: not applicable (see the non-statistical conclusion above; results/gpufe_verify/v2/v15_reg_readout.json).

## 3. Background

- This conclusion must be consistent with the following earlier results / literature:
  - docs/GPUFE_VERIFICATION_PLAN.md: consistent. V15 is a new test listed by the plan, and the thresholds follow the plan (slip 0.001 mm, energy 1 %).
  - results/gpufe_verify/v2/GPUFE_V12_CONCLUSION_AUDIT.md: consistent. V12 judged that the default algorithm drifts on the soft block at 0.9 times. The same is seen this time (plate displacement of `reg_E10_r09`, default 0.534 mm, option 0.226 mm); the drift is a positive dissipation in energy (0.71 of the external work of 1.98 N·mm), so it does not violate the energy check. That V15 passes does not mean that the V12 problem does not exist.
  - results/gpufe_verify/v2/GPUFE_V11_CONCLUSION_AUDIT.md: consistent. V11 confirmed that the force ratio during sliding is mu; here, on the same kind of deck, the dissipation also matches mu x normal force x travel.
  - results/gpufe_verify/v2/v15_dev160_E650_r05.json: consistent. In development, the final value of D on the fully stuck hard block is −0.5 % of the external work; this time it is −0.3 % to −0.4 % (`reg_E650_r05`), with the lowest point −0.45 %. When stuck the law is elastic and D should be 0. Found out afterwards (development, 2026-12-14 20:15, `results/gpufe_verify/v2/v15_dev_b0_E650_r05_n20.json`, `v15_dev_b0_E650_r05_n160.json`): this is caused by the starting point of the accounting of this test program. When the two faces just touch (gap 0), the centred rounded penalty already has a contact force of 3.2 N and the matching spring energy; the registered account starts from "force 0, energy 0". With the same parameters, when the starting point is changed to the actual contact state, the lowest value of C2 goes from -2.77 % (20 increments) and -0.445 % (160 increments) to -0.0007 % and -0.00013 %. The registered numbers are kept as they are and were not rerun; the verdict does not change.

## 4. Logic

1. The 7 registered names each ran once with exit code 0; the program and the registration are in the same commit (d1e7684); the `dirty_gpufe` of the source record is true, because of `gpufe/verify/v17g_hold_restart.py` from another line of work, and the execution record shows that this is the only file of `gpufe/` that differs from HEAD (evidence: results/gpufe_verify/v2/v15_reg_readout.json, results/gpufe_verify/v2/GPUFE_V15_PREREGISTRATION.md)
2. The read-out controls fired in all 12 cells: A without rotating back 0.0015 to 0.104 mm (> 0.001); B without rotating back 0.115 to 0.129 (> 1e-6); C1 with the strain energy multiplied by 1.1 is 3.9 % to 7.2 % (> 1 %); C2 with the sign reversed is −0.52 to −1.11 (< −1 %); C3 with mu multiplied by 1.05 is 4.6 % (> 1 %) (evidence: results/gpufe_verify/v2/v15_reg_readout.json)
3. A: four block reports, two legs, maximum 7.0e-12 mm -> pass (evidence: results/gpufe_verify/v2/v15_reg_E650_r05.json, results/gpufe_verify/v2/v15_reg_E10_r09.json)
4. B: six reports, two legs, original and rotated deck, the largest relative force difference is 2.9e-13, the stick-slip flags are all the same, the largest gap difference is 7.5e-16 mm -> pass (evidence: results/gpufe_verify/v2/v15_reg_E650_r05.json, results/gpufe_verify/v2/v15_reg_s02.json)
5. C1: the four reports of `shipped` are 0.009 %, 0.76 %, 0.06 %, 0.28 %; the four reports of `rmap` are 0.009 %, 0.10 %, 0.06 %, 0.11 % -> pass (evidence: results/gpufe_verify/v2/v15_reg_E10_r09.json, results/gpufe_verify/v2/v15_reg_readout.json)
6. C2: block lowest −0.45 % (`reg_E650_r05`, the same for both legs), the rest −0.39 % to −0.004 %; slide lowest −0.25 % and −0.06 % -> pass (evidence: results/gpufe_verify/v2/v15_reg_E650_r05.json, results/gpufe_verify/v2/v15_reg_s02.json)
7. C3: two slide reports, two legs, 0.10 % to 0.19 %; no node is stuck in the sliding window -> pass (evidence: results/gpufe_verify/v2/v15_reg_s035.json, results/gpufe_verify/v2/v15_reg_s02.json)
8. Predictions right and wrong: the verdict is right; A, B, C3, the same verdict for `rmap`, convergence and controls are right; the hard-block C2 falls inside the predicted range. C1 was wrong: predicted <= 0.6 %, the actual maximum is 0.76 % (`shipped` of `reg_E10_r09`) (evidence: results/gpufe_verify/v2/GPUFE_V15_PREREGISTRATION.md, results/gpufe_verify/v2/v15_reg_E10_r09.json)

## 5. Scale

- This effect: the read-out closest to the threshold is C1 = 0.76 % (`reg_E10_r09`, `shipped`); next is C2 = −0.45 % (`reg_E650_r05`). A is 8 orders of magnitude from the threshold, and B is more than 3 orders of magnitude from the threshold.
- Effect known to be detectable in the same data: threshold 1 %; the control "strain energy 10 % too large" is 3.9 % on the same report.
- Ratio: 0.76 (0.76 % / 1 %). The two energy items are "pass, but less than 3 times from the threshold"; the two coordinate-invariance items pass by a wide margin.

## 6. What cannot be claimed

- We cannot say "the contact is also objective when it follows a large rigid-body rotation during the computation": A rotates the whole deck statically by one angle, and B rotates at one state. The stick point stores barycentric coordinates on the master triangle, which should be objective by structure; this is said from the program, not measured.
- We cannot read the registered C2 numbers (−0.45 % and so on) as the dissipation error of the solver: it is the error of the accounting starting point of this test program (see background item 4, found out afterwards in development, not a registered result). At registration I wrote it as "inferred to be account and convergence error", and the "convergence error" half of that is wrong.
- Recording V15 as pass carries three points that I set or did not test (C2 tolerance −1 %; the increment count 160 was chosen after seeing development results; rigid-body rotation during the run was not tested), listed as platform pending item 66.
- We cannot say "the drift of V12 is not a problem": the drift is legal in energy (positive dissipation), so this item cannot see it.
- We cannot extend this to the formal decks: small blocks, static steps, hexahedra, normal force 8 N; the formal decks are dynamic steps with tetrahedral bone.
- We cannot record the result of the `rmap` leg as an item verdict; we cannot lift restriction R04 or change the capability labels; neither the defaults nor the thresholds were changed. The 1e-9 of B and the −1 % of C2 were set by me; the plan only says "dissipation >= 0".

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V15 結論稽核

**稽核時間**：2026-12-14 20:05 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_V15_PREREGISTRATION.md
**判定**：通過

## 結論句

V15（座標不變、能量帳平衡）註冊判「通過」（看出廠預設）。整份算例轉 10 度再算，剛性板位移轉回來與原來最多差 7e-12 mm（門檻 0.001 mm）；接觸力在轉動加平移之下相對差最多 2.9e-13；能量平衡最差 0.76 %（門檻 1 %）；耗散的帳面最低值是外功的 −0.45 %（容許 −1 %）；滑動時的耗散與 μ × 正向力 × 行程差 0.19 % 以內。
打開選項 `friction_anchor='return_map'` 的支線同樣通過。

## 一、方法

- 器材量的物理量：A 是位移差（mm）；B 是接觸力差對最大接觸力的比；C1、C2、C3 是能量差對能量的比（外功、應變能、懲罰彈簧能、耗散，單位 N·mm）。
- 真值／比較對象的物理量：A 的精確答案是 0 mm（轉了座標，答案只是跟著轉）；B 的精確答案是 0（力跟著轉）；C1 的精確答案是 0（能量守恆）；C2 的精確答案是耗散不小於 0；C3 的精確答案是庫倫耗散 μ × 正向力 × 滑移行程。
- 同一種物理量嗎：是
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：每個讀數是一個確定的數對一條事先寫死的線，沒有抽樣分布；分母（外功最大值、D 的終值、最大接觸力）在每份報告上都不接近 0（外功最小 0.0385 N·mm）。

- 樣本數：n = 6 份報告（4 份方塊、2 份滑動）× 2 個支線 = 12 個判定格；方塊每格是轉與不轉兩個運算（各 160 個增量），滑動每格一個運算（40 個增量），共 20 個 gpufe 運算。7 個註冊名稱各跑一次，結束碼都是 0。
- 覆蓋度：20 個運算全部收斂到 t = 1；12 格的讀數對照全部跳出來。方塊：硬度 10 與 650 MPa、切向力 0.5 與 0.9 倍極限、正向力 8 N。滑動：μ 0.35（壓 0.04 mm）與 μ 0.2（壓 0.01 mm）。六組參數 gpufe 之前都沒有算過。
- 分母／虛無的分布形狀：不適用（見上面的非統計結論；results/gpufe_verify/v2/v15_reg_readout.json）。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - docs/GPUFE_VERIFICATION_PLAN.md：相容。V15 是計畫列的新測試，門檻照計畫（滑移 0.001 mm、能量 1 %）。
  - results/gpufe_verify/v2/GPUFE_V12_CONCLUSION_AUDIT.md：相容。V12 判預設算法在軟塊 0.9 倍會漂。這一次同樣看得到（`reg_E10_r09` 的板位移，預設 0.534 mm、選項 0.226 mm）；漂移在能量上是正的耗散（外功 1.98 N·mm 裡 0.71），所以不違反能量檢查。V15 通過不代表 V12 的問題不存在。
  - results/gpufe_verify/v2/GPUFE_V11_CONCLUSION_AUDIT.md：相容。V11 確認滑動時力的比值是 μ；這裡同一類算例上耗散也對得上 μ × 正向力 × 行程。
  - results/gpufe_verify/v2/v15_dev160_E650_r05.json：相容。開發時全黏著的硬塊上 D 的終值是外功的 −0.5 %；這一次 −0.3 % 到 −0.4 %（`reg_E650_r05`），最低點 −0.45 %。黏著時定律是彈性的，D 應該是 0。事後查明（開發，2026-12-14 20:15，`results/gpufe_verify/v2/v15_dev_b0_E650_r05_n20.json`、`v15_dev_b0_E650_r05_n160.json`）：這是本測試程式記帳的起點造成的。兩個面剛好貼著（間隙 0）時，置中的圓角懲罰已經有 3.2 N 的接觸力與對應的彈簧能；註冊的帳從「力 0、能量 0」開始記。同一組參數把起點改成實際的接觸狀態，C2 的最低值從 -2.77 %（20 個增量）、-0.445 %（160 個增量）變成 -0.0007 % 與 -0.00013 %。註冊的數字照原樣留著，沒有重跑；判定不變。

## 四、邏輯

1. 7 個註冊名稱各跑一次、結束碼 0；程式與註冊在同一個 commit（d1e7684）；來源紀錄的 `dirty_gpufe` 是 true，原因是別條工作線的 `gpufe/verify/v17g_hold_restart.py`，執行紀錄顯示 `gpufe/` 只有這一個檔與 HEAD 不同（證據：results/gpufe_verify/v2/v15_reg_readout.json、results/gpufe_verify/v2/GPUFE_V15_PREREGISTRATION.md）
2. 讀數對照 12 格全部跳出來：A 不轉回來 0.0015 到 0.104 mm（> 0.001）；B 不轉回來 0.115 到 0.129（> 1e-6）；應變能乘 1.1 的 C1 是 3.9 % 到 7.2 %（> 1 %）；正負號弄反的 C2 是 −0.52 到 −1.11（< −1 %）；μ 乘 1.05 的 C3 是 4.6 %（> 1 %）（證據：results/gpufe_verify/v2/v15_reg_readout.json）
3. A：四份方塊、兩個支線，最大 7.0e-12 mm → 過（證據：results/gpufe_verify/v2/v15_reg_E650_r05.json、results/gpufe_verify/v2/v15_reg_E10_r09.json）
4. B：六份報告、兩個支線、原算例與轉過的算例，力的相對差最大 2.9e-13，黏滑旗標全同，間隙差最大 7.5e-16 mm → 過（證據：results/gpufe_verify/v2/v15_reg_E650_r05.json、results/gpufe_verify/v2/v15_reg_s02.json）
5. C1：`shipped` 四份是 0.009 %、0.76 %、0.06 %、0.28 %；`rmap` 四份是 0.009 %、0.10 %、0.06 %、0.11 % → 過（證據：results/gpufe_verify/v2/v15_reg_E10_r09.json、results/gpufe_verify/v2/v15_reg_readout.json）
6. C2：方塊最低 −0.45 %（`reg_E650_r05`，兩個支線相同），其餘 −0.39 % 到 −0.004 %；滑動最低 −0.25 % 與 −0.06 % → 過（證據：results/gpufe_verify/v2/v15_reg_E650_r05.json、results/gpufe_verify/v2/v15_reg_s02.json）
7. C3：兩份滑動、兩個支線，0.10 % 到 0.19 %；滑動窗口裡沒有節點在黏著 → 過（證據：results/gpufe_verify/v2/v15_reg_s035.json、results/gpufe_verify/v2/v15_reg_s02.json）
8. 預測對錯：判定對；A、B、C3、`rmap` 同判定、收斂與對照都對；硬塊 C2 落在預測範圍內。C1 寫錯：預測 ≤ 0.6 %，實際最大 0.76 %（`reg_E10_r09` 的 `shipped`）（證據：results/gpufe_verify/v2/GPUFE_V15_PREREGISTRATION.md、results/gpufe_verify/v2/v15_reg_E10_r09.json）

## 五、尺度

- 本效應：最接近門檻的讀數是 C1 = 0.76 %（`reg_E10_r09`，`shipped`）；其次是 C2 = −0.45 %（`reg_E650_r05`）。A 離門檻 8 個數量級，B 離門檻 3 個數量級以上。
- 同批資料裡已知可偵測的效應：門檻 1 %；對照「應變能多 10 %」在同一份報告上是 3.9 %。
- 比值：0.76（0.76 % ÷ 1 %）。能量兩項是「過，但離門檻不到 3 倍」；座標不變兩項是遠遠通過。

## 六、不能宣稱

- 不能說「接觸在計算過程中跟著剛體大轉動也客觀」：A 是把整份算例靜態地轉一個角度，B 是在一個狀態上轉。黏著點存的是主面三角形上的重心座標，依結構應該客觀；這是依程式說的，不是量的。
- 不能把註冊的 C2 數字（−0.45 % 等）讀成解算器的耗散誤差：它是本測試程式記帳起點的誤差（見背景第四條，事後開發查明，不是註冊結果）。註冊時我把它寫成「推測是帳面與收斂誤差」，其中「收斂誤差」這一半是錯的。
- V15 記通過帶著三個我定的或沒考的點（C2 容許 −1 %；增量數 160 是看開發結果選的；途中剛體轉動沒考），列在平台待決第 66 題。
- 不能說「V12 的漂移不是問題」：漂移在能量上合法（正的耗散），所以這一項看不到它。
- 不能推到正式算例：小方塊、靜態步、六面體、正向力 8 N；正式算例是動態步、四面體骨頭。
- 不能把 `rmap` 支線的結果記成項目判定；不能解除限制 R04 或改能力標籤；預設與門檻都沒有動。B 的 1e-9 與 C2 的 −1 % 是我定的，計畫只寫「耗散 ≥ 0」。
