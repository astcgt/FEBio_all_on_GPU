> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V5E

Written: 2026-12-22 23:25 (+0800). **This file was written and committed before any computation that produces a conclusion was run.**

## Question and why we ask it
The question is the same as in GPUFE_V5D: **is the tangent K the derivative of the residual** (plan item V5). The verdict of GPUFE_V5 (Taylor remainder) was "cannot be judged (無法判定)"; GPUFE_V5D (automatic differentiation, no step size needed) is **void**: for the third check of the method of measurement itself, I wrote a guessed range (1e-3 to 1e-2), and the worst seed exceeded the upper edge by 3.4 %; moreover, I saw the main result first and checked the check afterwards.
The answer of the project lead on 2026-12-22 to platform pending item 73 (overall answer "follow all the recommendations"): (a) open a new registration, with new names, new seeds and designs that have not been probed, and change the third check so that no range has to be guessed; (b) after the new registration passes, V5 is recorded as "pass (通過), with provisos"; (c) the method of measurement that needs no step size can serve as a criterion side by side with the Taylor order; (d) the defaults are not changed.
Intuitive picture: last time it was "look at the score first, and then find that one box of the ruler's calibration sheet did not pass". This time the calibration is made into a gate inside the program: if the gate does not pass, the program that measures the main result does not start, so it is impossible to see the score first.

## Data and construction (fixed in advance)
Program `gpufe/verify/v05e_tangent_gate.py` (the method of measurement and the verdict functions reuse `v05d_tangent_ad.py`; the constants `TOL=1e-8`, `CTL=1e-6`, `CTL_BAND=0.1`, `MIN_COVER=10` are unchanged; new constants `G1=1e-12`, `G3=1e-8`, `G3_MIN=1e-6`).
For each state and each seed (direction v random, maximum node step size 1): `all, frozen` = |K v + J v| ÷ |K v| (vertex normals fixed at x, **used for the verdict**); `all, exact`, `contact, frozen/exact`, `control` are the same as in GPUFE_V5D.
Seeds: 31, 32, 33 (V5D used 21–23, development used 0 and 5).
**Gate of the method of measurement (name `v05e_reg_gate`, run first)**:
- Check 1: slip small example `results/gpufe_verify/v2/runs/v15_reg_s035/case.feb` (t 0.9 / iteration 2), `all, frozen` of every seed < 1e-12.
- Check 2: same state, plant a relative error of 1e-6, the read-out is 1e-6 (±10 %).
- Check 3: frictionless small example `runs/v05c_reg_fl/case.feb` (t 0.9 / iteration 1), same state and same direction, compute the as-shipped symmetrized tangent K_s and the full tangent K_g. The read-out d_s = |K_s v + J v| ÷ |K_s v| must equal the difference computed directly from the two tangents, p = |K_s v − K_g v| ÷ |K_s v|, with |d_s − p| ≤ 1e-8; p < 1e-6 counts as nothing to read, and the gate does not pass. This expression holds for any direction, so no range has to be guessed.
- The result of the gate is written in `v05e_reg_gate.json` (`pass`). The `run` and `read` modes of the program refuse directly (exit code 4) when this file does not exist or `pass` is not true, and produce no main result.
Registered states (run only after the gate has passed):
| Name | Input | Probe t / iteration | Options | Group |
|---|---|---|---|---|
| `v05e_reg_slip02` | `runs/v15_reg_s02/case.feb` | 0.9/2 | default | A |
| `v05e_reg_stick10` | `runs/v15_reg_E10_r05/theta0/case.feb` | 0.75/1 | default | A |
| `v05e_reg_rot10` | `runs/v15_reg_E10_r09/theta10/case.feb` | 0.75/1 | default | A |
| `v05e_reg_fl` | `runs/v05c_reg_fl/case.feb` (μ = 0) | 0.9/1 | `matrix="general"` | A |
| `v05e_reg_p117rel` | platform `human_study/al_v2/pilot_mu03rN/p117/w_extension/case.feb` (release step, static) | 2.6/3 | default | A |
| `v05e_reg_p105win` | platform `pilot_mu03rN/p105/w_flexion/case.feb` (flexion window, dynamic) | 3.8/2 | default | A |
| `v05e_reg_p125win` | platform `pilot_mu03rN/p125/w_extension/case.feb` (extension window, dynamic) | 3.8/2 | default | A |
| `v05e_reg_p110win` | platform `pilot_mu03rN/p110/w_extension/case.feb` (extension window, dynamic) | 3.9/2 | default | A |
| `v05e_reg_p011tied` | platform `tied_cov_split/p011_gpu5/w_extension/case.feb` (tied model, extension window) | 3.8/2 | `matrix="general"` | A |
| `v05e_reg_p011sym` | same as above | 3.8/2 | default (symmetrized) | S |
Origin of the designs: p105, p110, p117, p125 (friction) and p011 (tied) were never solved by gpufe and never probed by either method of measurement (they appear only in the lists of the file reading audit and the stage switching test, and those tests do not solve). The small examples are partly the same as in V5D (s035 and fl serve as the gate of the method of measurement), and the small examples of group A are changed to two that were not used, s02 and E10.
**Effect on V6 (stated first)**: p105, p110, p117 and p125 are also in the list of hold-out designs of V6. This registration computes them up to the probe time with the as-shipped stopping conditions, reads only the tangent, reads no slip and compares no tolerances. A later registration of V6 must state that these four designs have been computed by this registration with the as-shipped settings.
In development this program was run only for: the gate (`v15_dev_s03`, `v05c_dev5_fl`, seeds 0 and 5: check 1 reads 3.4e-16, check 2 reads 1.000e-6, |d_s − p| of check 3 is below 1e-16, p = 1.1e-3); and once for "refuses when there is no gate report". None of the registered states was run.
Execution: `gpufe/verify/regrun.sh`, GPU 0, `OMP_NUM_THREADS=2`, each name is run once, in this sequence: `v05e_reg_gate`, the ten states, `v05e_reg_read` (`read reg v05e_reg` plus the 9 labels of group A), `v05e_reg_readsym` (`read reg v05e_regsym reg_p011sym`). If the exit code of the gate is not 0, the whole run stops.

## Read-out (fixed in advance)
A state of group A passes = `all, frozen` of every seed ≤ 1e-8, and the control read-out is 1e-6 (±10 %). `all, frozen` > 1e-8 → fail. The control cannot be read (while `all, frozen` ≤ 1e-8) or the probe point is not reached → not computable.
Coverage: each of the three contact states stick, slip and frictionless must have at least 10 slave surface nodes in some state with a pass; in addition at least one state that is "a dynamic step with friction contact" must pass.
**Verdict of the whole registration (`v05e_reg_readout.json`)**: `pass` → "pass (通過)"; any `fail` → "fail (不通過)"; `not computable` → "not computable (算不出)"; `not covered` → "cannot be judged (無法判定)". Gate does not pass → the whole registration is void, there is no verdict, write "not computable" and state that it is the gate of the method of measurement.
Reported only, not judged: `all, exact`, `contact, exact` (simplification 1: size of treating the contact surface normals as constants); `all, frozen`, `contact, frozen` of group S and p in the gate (simplification 2: size of the symmetrization).
The threshold 1e-8 was set by me, not by the plan; the project lead has agreed that it can stand side by side with the Taylor order (item 73 (c)).
**Mapping to the status of plan item V5 (fixed now; following item 73 (b) of the project lead)**:
- "pass" → V5 is recorded as `PASSED`, with the provisos stated: the as-shipped form has two stated simplifications (sizes written as measured by this registration and GPUFE_V5); the Taylor order of the as-shipped form is 1; the verdict of the first registration (Taylor) was "cannot be judged" and the second was void; the threshold 1e-8 was set by me.
- "fail" → V5 is recorded as `FAILED`. All others → stays `DEV`.

## Ruler checks (seven gates)
**V1 Dimension**: d is force ÷ force, dimensionless; the question asks "is K the derivative of the residual", and d is the relative size of the difference between the two. The same kind of quantity.
**V2 Null non-degeneracy**: the read-out is not always 0: `exact` read 1e-3 in development, d_s of check 3 read 1.1e-3, and the control reads 1e-6.
**V3 Null shape**: not applicable (this is not a statistical test; the development values of the denominator |K v| are 1.7e3 or more, and it does not come close to 0).
**V4 Reachability**: it can be reached. In development and in V5D (void, taken only as observation) frozen is at most 5.8e-16, 7 orders of magnitude from the threshold.
**V5 Comparability**: K v and J v use the same x and the same v; frozen and exact differ only in whether the normals are fixed; group A and group S differ only in the `matrix` option; K_s and K_g of check 3 differ only in the `matrix` option.
**V6 Composite score**: not applicable.
**V7 Scale contrast**: known detectable effect: a planted 1e-6 must read 1e-6 (±10 %); the real symmetrization term of 1e-3 must read the same as the direct subtraction (within 1e-8). A difference smaller than 1e-8 is not interpreted.

## Gates and criteria (if the control fails, the result is void, we end early and do not look at the main result)
- The gate of the method of measurement (three checks) is executed by the program; if it does not pass, there will be no main result. This item is guaranteed by the program and does not rely on the sequence in which I do things.
- All 13 names (1 gate, 10 states, 2 read-outs) must have exit code 0.
- `dirty_gpufe` in the provenance record will be true: `gpufe/verify/v17g_hold_restart.py` has uncommitted changes from another work line, and this program does not read it.
- During the registered computation no file in gpufe/ is changed, and none of my other work is put on GPU 0.

## Background consistency (whom this prediction must agree with)
- docs/GPUFE_VERIFICATION_PLAN.md: pending. The plan says Taylor order 1.9–2.1; this registration uses a method of measurement that needs no step size, and the threshold was set by me; item 73 (c) of the project lead has agreed to use them side by side.
- results/gpufe_verify/v2/v05c_reg_readout.json: consistent. The Taylor test gives frozen order 2.00 in 7 states; this method is expected to read below 1e-12 on states of the same kind.
- results/gpufe_verify/v2/v05d_reg_readout.json: consistent (that registration is void, it is taken only as observation). In 9 states frozen is at most 5.8e-16; this registration expects the same order of magnitude.
- results/gpufe_verify/v2/v05c_regsym_readout.json: consistent. For the symmetrized tangent the Taylor test read 3.3e-3 (small example, denominator of the contact part) and 1.4e-3 (tied model); group S of this registration and p in the gate are expected to be of the same order of magnitude or smaller (denominator of the full model).

## Predictions made in advance (right or wrong, both recorded)
1. Gate: all three checks pass; p of check 3 is between 3e-4 and 5e-3, and |d_s − p| is below 1e-12.
2. Whole verdict: pass. `all, frozen` of the 9 states of group A are all below 1e-12; all three window states pass.
3. `all, exact`: small examples 5e-5 to 2e-3; production models 1e-6 to 1e-4. `contact, exact`: 1e-3 to 1e-2.
4. Group S `v05e_reg_p011sym`: if frictionless contact is active in the model, `all, frozen` 1e-7 to 5e-3; otherwise below 1e-12 like `v05e_reg_p011tied` (I do not know in advance whether p011 has it).
5. All controls read 1.0e-6. Coverage: stick, slip and frictionless are all present; 3 dynamic states with friction pass.

## What must not be said
- Do not say the tangent has "no simplification": the as-shipped form has two stated simplifications, and the Taylor order is 1; the meaning of a pass is "apart from these two simplifications, K is the derivative of the residual (to 1e-8)".
- Do not say this method of measurement is independent of automatic differentiation: the contact part of K is itself built from `pair_forces*` with automatic differentiation; what is compared here is two program paths. The evidence that does not rely on automatic differentiation is the Taylor test of the first registration (7 states).
- Do not extend to things not tested: the step that reduces to rigid body and joint degrees of freedom (`_assemble`), integration point contact (off by default), the inertia terms of the rigid bodies themselves.
- Do not infer the convergence speed or the accuracy of the answer from the size of the simplifications (that is V6).
- Do not say gpufe is verified or can be used for ranking and verdicts; do not change the defaults and do not move the thresholds. Restriction R04 and the capability labels do not change.

## Output
- `results/gpufe_verify/v2/v05e_reg_gate.json`, `v05e_reg_gateslide.json`, `v05e_reg_*.json` (10 states), `v05e_reg_readout.json`, `v05e_regsym_readout.json`
- Log files `results/gpufe_verify/v2/logs/v05e_reg_*`
- Conclusion audit `results/gpufe_verify/v2/GPUFE_V5E_CONCLUSION_AUDIT.md`

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V5E 的預先註冊

寫成時間：2026-12-22 23:25 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
問題與 GPUFE_V5D 相同：**切線 K 是不是殘差的導數**（計畫項目 V5）。GPUFE_V5（Taylor 餘項）判「無法判定」；GPUFE_V5D（自動微分，不需步長）**作廢**：量法本身的第三個檢查，我寫了一個猜出來的範圍（1e-3 到 1e-2），最壞的種子超出上緣 3.4 %；而且我是先看到主結果、後核對檢查。
負責人 2026-12-22 對平台待決第 73 題的回答（總括回答「全都依照建議」）：(a) 另開新註冊，新名字、新種子、沒探測過的設計，第三個檢查改成不用猜範圍；(b) 新註冊通過後 V5 記「通過，附但書」；(c) 不需步長的量法可以和 Taylor 階並列當判準；(d) 預設不改。
直覺圖像：上次是「先看了成績，才發現尺的校正單有一格沒過」。這次把校正做成程式裡的一道門：門沒過，量主結果的程式不會啟動，所以不可能先看到成績。

## 資料與構築（事先寫死）
程式 `gpufe/verify/v05e_tangent_gate.py`（量法與判定函式沿用 `v05d_tangent_ad.py`，常數 `TOL=1e-8`、`CTL=1e-6`、`CTL_BAND=0.1`、`MIN_COVER=10` 不變；新常數 `G1=1e-12`、`G3=1e-8`、`G3_MIN=1e-6`）。
每個狀態、每個種子（方向 v 隨機，最大節點步長 1）：`all, frozen` = |K v + J v| ÷ |K v|（頂點法向固定在 x，**判定用**）；`all, exact`、`contact, frozen／exact`、`control` 同 GPUFE_V5D。
種子：31、32、33（V5D 用 21–23，開發用 0、5）。
**量法的門（名字 `v05e_reg_gate`，最先跑）**：
- 檢查 1：滑動小算例 `results/gpufe_verify/v2/runs/v15_reg_s035/case.feb`（t 0.9／迭代 2）每個種子 `all, frozen` < 1e-12。
- 檢查 2：同一狀態，植入 1e-6 的相對誤差，讀數是 1e-6（±10 %）。
- 檢查 3：無摩擦小算例 `runs/v05c_reg_fl/case.feb`（t 0.9／迭代 1），同一個狀態、同一個方向，算出廠的對稱化切線 K_s 與完整切線 K_g。讀數 d_s = |K_s v + J v| ÷ |K_s v| 要等於由兩個切線直接算出的差 p = |K_s v − K_g v| ÷ |K_s v|，|d_s − p| ≤ 1e-8；p < 1e-6 視為沒有東西可讀，門不過。這條式子對任何方向都成立，所以不用猜範圍。
- 門的結果寫在 `v05e_reg_gate.json`（`pass`）。程式的 `run` 與 `read` 模式在這個檔不存在或 `pass` 不是 true 時直接拒絕（結束碼 4），不產生任何主結果。
註冊的狀態（門過了才跑）：
| 名字 | 輸入 | 探測 t／迭代 | 選項 | 組 |
|---|---|---|---|---|
| `v05e_reg_slip02` | `runs/v15_reg_s02/case.feb` | 0.9／2 | 預設 | A |
| `v05e_reg_stick10` | `runs/v15_reg_E10_r05/theta0/case.feb` | 0.75／1 | 預設 | A |
| `v05e_reg_rot10` | `runs/v15_reg_E10_r09/theta10/case.feb` | 0.75／1 | 預設 | A |
| `v05e_reg_fl` | `runs/v05c_reg_fl/case.feb`（μ = 0） | 0.9／1 | `matrix="general"` | A |
| `v05e_reg_p117rel` | 平台 `human_study/al_v2/pilot_mu03rN/p117/w_extension/case.feb`（釋放步，靜態） | 2.6／3 | 預設 | A |
| `v05e_reg_p105win` | 平台 `pilot_mu03rN/p105/w_flexion/case.feb`（前屈窗口，動態） | 3.8／2 | 預設 | A |
| `v05e_reg_p125win` | 平台 `pilot_mu03rN/p125/w_extension/case.feb`（後伸窗口，動態） | 3.8／2 | 預設 | A |
| `v05e_reg_p110win` | 平台 `pilot_mu03rN/p110/w_extension/case.feb`（後伸窗口，動態） | 3.9／2 | 預設 | A |
| `v05e_reg_p011tied` | 平台 `tied_cov_split/p011_gpu5/w_extension/case.feb`（綁定模型，後伸窗口） | 3.8／2 | `matrix="general"` | A |
| `v05e_reg_p011sym` | 同上 | 3.8／2 | 預設（對稱化） | S |
設計的來歷：p105、p110、p117、p125（摩擦）與 p011（綁定）gpufe 從來沒有求解過、兩種量法也都沒探測過（它們只出現在讀檔稽核與階段切換測試的清單裡，那些測試不求解）。小算例與 V5D 部分相同（s035、fl 當量法的門），A 組的小算例換成沒用過的 s02、E10 兩個。
**對 V6 的影響（先講明）**：p105、p110、p117、p125 也在 V6 保留設計的名單裡。本註冊用出廠的停止條件把它們算到探測時間，只讀切線，不讀滑移、不比容差。V6 之後的註冊要寫明這四個設計被本註冊用出廠設定算過。
這個程式開發時只跑過：門（`v15_dev_s03`、`v05c_dev5_fl`，種子 0、5：檢查 1 讀 3.4e-16，檢查 2 讀 1.000e-6，檢查 3 的 |d_s − p| 在 1e-16 以下、p = 1.1e-3）；以及「沒有門的報告就拒絕」一次。註冊的狀態一個都沒跑過。
執行：`gpufe/verify/regrun.sh`，GPU 0，`OMP_NUM_THREADS=2`，每個名字各跑一次，順序：`v05e_reg_gate`、十個狀態、`v05e_reg_read`（`read reg v05e_reg` 加 A 組 9 個標籤）、`v05e_reg_readsym`（`read reg v05e_regsym reg_p011sym`）。門的結束碼不是 0 就整條停下。

## 讀數（事先寫死）
A 組一個狀態 pass = 每個種子 `all, frozen` ≤ 1e-8，而且對照讀數是 1e-6（±10 %）。`all, frozen` > 1e-8 → fail。對照讀不到（而 `all, frozen` ≤ 1e-8）或探測點沒到 → not computable。
涵蓋：黏、滑、無摩擦三種接觸狀態，各要在某個 pass 的狀態裡有至少 10 個從面節點；另外至少一個「動態步而且有摩擦接觸」的狀態 pass。
**整份註冊的判定（`v05e_reg_readout.json`）**：`pass` → 「通過」；有 `fail` → 「不通過」；`not computable` → 「算不出」；`not covered` → 「無法判定」。門不過 → 整份作廢，沒有判定，寫「算不出」並說明是量法的門。
只報告、不判定：`all, exact`、`contact, exact`（簡化 1：接觸面法向當常數的大小）；S 組的 `all, frozen`、`contact, frozen` 與門裡的 p（簡化 2：對稱化的大小）。
門檻 1e-8 是我定的，不是計畫的；負責人已同意它可以和 Taylor 階並列（第 73 題 (c)）。
**計畫項目 V5 狀態的對應（現在就寫死；依負責人第 73 題 (b)）**：
- 「通過」→ V5 記 `PASSED`，但書寫明：出廠原樣有兩個明說的簡化（大小照本註冊與 GPUFE_V5 量到的寫）；出廠原樣的 Taylor 階是 1；第一次註冊（Taylor）判「無法判定」、第二次作廢；門檻 1e-8 是我定的。
- 「不通過」→ V5 記 `FAILED`。其餘 → 維持 `DEV`。

## 尺規驗證（七關）
**V1 量綱**：d 是力 ÷ 力，無因次；問題問「K 是不是殘差的導數」，d 就是兩者之差的相對大小。同一種量。
**V2 虛無非退化**：讀數不會恆為 0：`exact` 開發讀到 1e-3，檢查 3 的 d_s 讀到 1.1e-3，對照讀到 1e-6。
**V3 虛無形狀**：不適用（不是統計檢定；分母 |K v| 開發值 1.7e3 以上，不會接近 0）。
**V4 可達性**：達得到。開發與 V5D（作廢，只當觀察）裡 frozen 最大 5.8e-16，離門檻 7 個數量級。
**V5 可比性**：K v 與 J v 用同一個 x、同一個 v；frozen 與 exact 只差法向是否固定；A 組與 S 組只差 `matrix` 選項；檢查 3 的 K_s、K_g 只差 `matrix` 選項。
**V6 複合分數**：不適用。
**V7 尺度對比**：已知可偵測的效應：植入 1e-6 要讀到 1e-6（±10 %）；對稱化的真實項 1e-3 要讀到與直接相減相同（1e-8 以內）。比 1e-8 小的差不解讀。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 量法的門（三個檢查）由程式執行；不過就不會有主結果。這一條由程式保證，不靠我自己的順序。
- 13 個名字（1 個門、10 個狀態、2 個讀出）都要結束碼 0。
- 來源紀錄的 `dirty_gpufe` 會是 true：`gpufe/verify/v17g_hold_restart.py` 有別條工作線未 commit 的修改，本程式不讀它。
- 註冊運算期間不改 gpufe/ 任何檔案，GPU 0 上不放我自己的其他工作。

## 背景一致性（這個預測要對得上誰）
- docs/GPUFE_VERIFICATION_PLAN.md：待定。計畫寫 Taylor 階 1.9–2.1；本註冊用不需步長的量法，門檻是我定的；負責人第 73 題 (c) 已同意並列。
- results/gpufe_verify/v2/v05c_reg_readout.json：相容。Taylor 在 7 個狀態 frozen 階 2.00；本量法預期同類狀態讀到 1e-12 以下。
- results/gpufe_verify/v2/v05d_reg_readout.json：相容（那份註冊作廢，只當觀察）。9 個狀態 frozen 最大 5.8e-16；本註冊預期同量級。
- results/gpufe_verify/v2/v05c_regsym_readout.json：相容。對稱化的切線 Taylor 讀到 3.3e-3（小算例，接觸部分的分母）與 1.4e-3（綁定模型）；本註冊 S 組與門裡的 p 預期同量級或更小（全模型分母）。

## 事先預測（對錯都記）
1. 門：三個檢查都過；檢查 3 的 p 在 3e-4 到 5e-3 之間，|d_s − p| 在 1e-12 以下。
2. 整份判定：通過。A 組 9 個狀態 `all, frozen` 都在 1e-12 以下；三個窗口狀態都過。
3. `all, exact`：小算例 5e-5 到 2e-3；正式模型 1e-6 到 1e-4。`contact, exact`：1e-3 到 1e-2。
4. S 組 `v05e_reg_p011sym`：如果模型有無摩擦接觸在作用，`all, frozen` 1e-7 到 5e-3；否則與 `v05e_reg_p011tied` 一樣在 1e-12 以下（p011 有沒有，我事先不知道）。
5. 對照全部讀到 1.0e-6。涵蓋：黏、滑、無摩擦都有；動態且有摩擦的狀態 3 個過。

## 不可以用來說的話
- 不能說切線「沒有簡化」：出廠原樣有兩個明說的簡化，Taylor 階是 1；通過的意思是「除了這兩個簡化，K 是殘差的導數（到 1e-8）」。
- 不能說這個量法獨立於自動微分：K 的接觸部分本身就是用自動微分從 `pair_forces*` 做出來的；這裡比的是兩條程式路徑。不靠自動微分的證據是第一次註冊的 Taylor 測試（7 個狀態）。
- 不能推到沒考的東西：縮減到剛體與關節自由度的那一步（`_assemble`）、積分點接觸（預設關）、剛體自身的慣性項。
- 不能從簡化的大小推論收斂速度或答案的準確度（那是 V6）。
- 不能說 gpufe 已驗證或可用於排名與判定；不能改預設、不能動門檻。限制 R04 與能力標籤不變。

## 輸出
- `results/gpufe_verify/v2/v05e_reg_gate.json`、`v05e_reg_gateslide.json`、`v05e_reg_*.json`（10 個狀態）、`v05e_reg_readout.json`、`v05e_regsym_readout.json`
- 紀錄檔 `results/gpufe_verify/v2/logs/v05e_reg_*`
- 結論稽核 `results/gpufe_verify/v2/GPUFE_V5E_CONCLUSION_AUDIT.md`
