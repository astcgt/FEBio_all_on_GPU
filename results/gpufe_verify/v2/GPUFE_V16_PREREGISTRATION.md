> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V16

Written: 2026-12-14 19:55 (+0800). **This file was finished and committed before any computation that produces a conclusion was run.**

## Question and why we ask
Plan item V16: the friction results of gpufe and FEBio differ. Can this difference be explained by "the rule of the stick point (anchor) is different"? Method: let gpufe use the rule of FEBio, on the same deck and with the same increments, and see whether friction force / normal force agrees.
Intuitive picture: two people measure the same rope and read different values. Replace the ruler of one with the ruler of the other. If the readings are then the same, the ruler caused the difference; if they still differ, there is another cause.
Use of this item: both V11 and V12 saw that the friction read-out of FEBio can be off (V11: up to 15 % low). The cause was only "inferred" before; here we measure it.

## Data and construction (fixed in advance)
Program `gpufe/verify/v16_anchor_rule.py` (threshold `TOL=0.01` and `T_DRAG=0.5` are written in the program).
Deck: the sliding deck of gate 1c (`gate1c_friction.write`): the top face is pressed down (t 0 to 0.5), then dragged 0.3 mm in 20 fixed increments (t 0.5 to 1). All solvers read the same input file.
Two pairings:
- R: shipped FEBio 4 (takes a new stick point at every point in every increment) against gpufe with the same rule. The rule is swapped in by this program at run time (no solver file is changed). Leg `reset` takes a new point only at the start of the increment; leg `reset2` also takes a new point once more after the first line search of each increment (plan section 5 says the FEBio code does this; it was not measured then).
- P: FEBio with stick memory (the version used by the formal windows, `BIOCAGE_STICK_MEMORY=1`) against gpufe with `friction_anchor='return_map'`. Leg `rmap`.
Three reports:
- `reg_a`: `mu=0.2 press=0.01`
- `reg_b`: `mu=0.3 press=0.01`
- `reg_f`: `mu=0.3 press=0.04`
Reason for using only these three decks (chosen by looking at the FEBio results themselves, `v16_facts_a.json` to `v16_facts_h.json`): the plan requires "fixed identical increments"; among the eight decks of V11, shipped FEBio did not cut the increments smaller by itself only on these three. FEBio with stick memory finished with identical increments only on a and b.
gpufe already ran these three decks during development (`v16_dev_a2.json`, `v16_dev_b.json`, `v16_dev_f2.json`; of these, b is from a program version before the `reset2` leg was added). The registered computation runs the same parameters again; it is not independent data.
Execution: `gpufe/verify/regrun.sh`, GPU 0, `OMP_NUM_THREADS=2`; names `v16_reg_a`, `v16_reg_b`, `v16_reg_f` (each runs once), and finally `v16_read` (`v16_anchor_rule.py read reg reg_a reg_b reg_f`).

## Read-outs (fixed in advance)
q(t) = |Fx| / |Fz| of the top face, taken at each increment of the dragging segment (t > 0.5, 20 in all).
The difference of one pair = the largest difference of q(t) between the two solvers over these 20 increments, divided by mu.
A leg "passes" on a report = gpufe converges to t = 1, the paired FEBio ends normally with the same increment times, and the difference <= 1 % (plan). If FEBio does not finish or the increments differ, record "not computable (算不出)".
Leg verdict = pass only if all three reports pass; if one is not computable, the result is not computable.
Verdict of the whole registration = the `reset2` leg (the original text of the plan is "gpufe with the FEBio anchor rule, including one more reset after the first line search"). `reset` and `rmap` are listed separately. `shipped` (shipped default) only lists its difference from the two FEBio versions and is not judged.
"Difference divided by mu" was set by me: the plan only says "ratio difference <= 1 %". On the sliding plateau q is about equal to mu, so dividing by q or by mu is almost the same; in the first two increments before sliding, q is smaller than mu, so dividing by mu is more lenient.

## Yardstick check (seven gates)
**V1 Dimension**: q is force / force, dimensionless; the difference of two q divided by mu is dimensionless. The same kind of quantity.
**V2 Null non-degenerate**: there is no null distribution. The read-out does not always pass: the `reset` leg differed by 10.4 % on `reg_f` in development (control, see the gates).
**V3 Null shape**: not applicable (the denominator mu is an input value, 0.2 or 0.3, never near 0).
**V4 Reachability**: marginal. In development `reset2` differed by 0.32 % on a and by 1.05 % on f (threshold 1 %); on b only `reset` was run in development (0.31 %), and `reset2` was not run.
**V5 Comparability**: both sides read the same input file, the same 20 increments, and the reaction force of the same top-face nodes. The normal force itself is not compared (plan: normal difference belongs to V10); the normal force of gpufe is about 2 % higher than FEBio, and whether this leaks into the ratio was not measured separately.
**V6 Composite score**: not applicable.
**V7 Scale contrast**: effect known to be detectable: a rule with one step fewer (`reset` against `reset2`) differs by 10 % of mu in the first two increments of `reg_f`. A difference smaller than 0.1 % of mu is not interpreted.

## Gates and criteria (if the control fails, the result is void: end early and do not look at the main result)
- All four names must have exit code 0.
- The FEBio facts must be reproduced: on `reg_f`, the q of the first two increments of the dragging segment of shipped FEBio is 0.1269 and 0.2334 (within 0.001), and there are exactly 20 dragging increments. If it does not reproduce, the whole registration is void.
- Detection control: the difference of the `reset` leg on `reg_f` must be > 5 % (this read-out can see a rule with one step fewer). If this does not hold, the whole registration is void.
- The `dirty_gpufe` of the source record will be true: `gpufe/verify/v17g_hold_restart.py` has uncommitted changes from another line of work, and this program does not read it.

## Background consistency (what this prediction must agree with)
- docs/GPUFE_VERIFICATION_PLAN.md: consistent. Plan section 5 says "FEBio resets once more at the first line search (derived from reading the code, not measured)"; this time it is measured.
- results/gpufe_verify/v2/GPUFE_V11_CONCLUSION_AUDIT.md: consistent. V11 recorded that the ratio of shipped FEBio is low on 6 decks, with the cause written as "inferred".
- results/gpufe_verify/v2/v17h_block_slip_onset.json: consistent. The friction plateau of shipped FEBio changes with the increment count (0.93 against 0.64), while the version with stick memory does not.
- results/gpufe_verify/v2/GPUFE_V12_CONCLUSION_AUDIT.md: consistent. The drift of shipped FEBio in the holding segment is proportional to the increment count, consistent with "a new stick point at every increment".

## Predictions in advance (record right and wrong)
The predictions come directly from development computations with the same parameters.
1. Whole-registration verdict: fail. `reset2` passes on `reg_a` (about 0.3 %), passes on `reg_b` (not run before, predicted about 0.3 %), and differs by 1.0 % to 1.1 % on `reg_f`, which fails; the difference lies on the sliding plateau, not in the first two increments.
2. The q of `reset2` in the first two increments of `reg_f` is within 0.001 of FEBio (0.127, 0.233).
3. `reset` differs by about 10 % on `reg_f` and fails; it passes on a and b.
4. `rmap`: `reg_a` passes (about 0.4 %); `reg_b` fails (about 19 %, because the FEBio with stick memory itself drops to 0.24 in the last few increments); `reg_f` is not computable (that FEBio did not finish).
5. All gpufe computations converge to t = 1.

## What cannot be claimed
- We cannot say "the friction difference between gpufe and FEBio has been fully explained": only the force ratio of three small decks was tested; the normal force difference (V10) is not included.
- We cannot say "the second reset of FEBio is a program error": here we only measure that "with this step added, gpufe agrees with FEBio".
- We cannot extend the result of `rmap` against FEBio with stick memory to the formal windows: that FEBio did not finish on 5 of 8 of these small static decks, and the formal windows are dynamic steps whose convergence is recorded separately.
- The plan only describes pairing R. Pairing P and "using only the three decks with fixed increments" are deviations that I added, listed as a separate pending item.
- We cannot change the defaults or the thresholds. Restriction R04 and the capability labels do not change.

## Output
- `results/gpufe_verify/v2/v16_reg_a.json`, `v16_reg_b.json`, `v16_reg_f.json`, `v16_reg_readout.json`
- Log files `results/gpufe_verify/v2/logs/v16_*`
- Conclusion audit `results/gpufe_verify/v2/GPUFE_V16_CONCLUSION_AUDIT.md`

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V16 的預先註冊

寫成時間：2026-12-14 19:55 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
計畫的 V16：gpufe 和 FEBio 的摩擦結果有差。這個差能不能用「黏著點（錨點）的規則不同」解釋？做法是讓 gpufe 改用 FEBio 的規則，同一份算例、同樣的增量，看摩擦力 ÷ 正向力是否對得上。
直覺圖像：兩個人量同一條繩子，讀數不同。把其中一人的尺換成另一人的尺，如果讀數就一樣了，差別就是尺造成的；如果還是不一樣，就還有別的原因。
這一項的用處：V11 與 V12 都看到 FEBio 的摩擦讀數會偏（V11 最多低 15 %）。原因之前只是「推測」，這裡要實測。

## 資料與構築（事先寫死）
程式 `gpufe/verify/v16_anchor_rule.py`（門檻 `TOL=0.01`、`T_DRAG=0.5` 寫在程式裡）。
算例：gate 1c 的滑動算例（`gate1c_friction.write`）：頂面壓下（t 0 到 0.5），再用 20 個固定增量拖 0.3 mm（t 0.5 到 1）。所有解算器讀同一份輸入檔。
兩組配對：
- R：出廠的 FEBio 4（每個增量每個點都重取黏著點）對 gpufe 加同一條規則。規則由本程式在執行時換進去（不改任何解算器檔案）。支線 `reset` 只在增量開始時重取；支線 `reset2` 另外在每個增量第一次線搜尋之後再重取一次（計畫第 5 節寫 FEBio 的程式是這樣，當時沒有實測）。
- P：有黏著記憶的 FEBio（正式窗口用的版本，`BIOCAGE_STICK_MEMORY=1`）對 gpufe 的 `friction_anchor='return_map'`。支線 `rmap`。
三份報告：
- `reg_a`：`mu=0.2 press=0.01`
- `reg_b`：`mu=0.3 press=0.01`
- `reg_f`：`mu=0.3 press=0.04`
只用這三個算例的理由（看 FEBio 自己的結果選的，`v16_facts_a.json` 到 `v16_facts_h.json`）：計畫要求「固定相同增量」；V11 的八個算例裡，出廠 FEBio 只有在這三個上沒有自己切小增量。有黏著記憶的 FEBio 只在 a、b 兩個上算完而且增量相同。
這三個算例 gpufe 開發時已經算過（`v16_dev_a2.json`、`v16_dev_b.json`、`v16_dev_f2.json`；其中 b 是加 `reset2` 支線之前的程式版本）。註冊運算是同樣的參數再跑一次，不是獨立資料。
執行：`gpufe/verify/regrun.sh`，GPU 0，`OMP_NUM_THREADS=2`；名字 `v16_reg_a`、`v16_reg_b`、`v16_reg_f`（各跑一次），最後 `v16_read`（`v16_anchor_rule.py read reg reg_a reg_b reg_f`）。

## 讀數（事先寫死）
q(t) = 頂面的 |Fx| ÷ |Fz|，取拖動段的每一個增量（t > 0.5，共 20 個）。
一對的差 = 兩個解算器的 q(t) 在這 20 個增量裡最大的差，除以 μ。
一個支線在一份報告上「過」= gpufe 收斂到 t = 1，配對的 FEBio 正常結束且增量時間相同，差 ≤ 1 %（計畫）。FEBio 沒算完或增量不同記「算不出」。
支線判定 = 三份報告都過才是過；有一份算不出就是算不出。
整份註冊的判定 = `reset2` 支線（計畫的原文是「gpufe 加 FEBio 錨點規則，含第一次線搜尋再重設一次」）。`reset` 與 `rmap` 另外列出。`shipped`（出廠預設）只列出它對兩個 FEBio 的差，不判定。
「差除以 μ」是我定的：計畫只寫「比值差 ≤ 1 %」。在滑動平台上 q 約等於 μ，除以 q 或除以 μ 幾乎一樣；在還沒滑動的前兩個增量 q 比 μ 小，除以 μ 比較寬。

## 尺規驗證（七關）
**V1 量綱**：q 是力 ÷ 力，無因次；兩個 q 相減再除以 μ，無因次。同一種量。
**V2 虛無非退化**：沒有虛無分布。讀數不會恆過：`reset` 支線在 `reg_f` 上開發時差 10.4 %（對照，見閘門）。
**V3 虛無形狀**：不適用（分母 μ 是輸入值，0.2 或 0.3，不會接近 0）。
**V4 可達性**：邊緣。開發時 `reset2` 在 a 上差 0.32 %，在 f 上差 1.05 %（門檻 1 %）；b 上開發只跑過 `reset`（0.31 %），`reset2` 沒跑過。
**V5 可比性**：兩邊讀同一份輸入檔、同樣的 20 個增量、同一組頂面節點的反力。正向力本身不比（計畫：法向差歸 V10）；gpufe 的正向力比 FEBio 高約 2 %，會不會漏進比值沒有單獨量。
**V6 複合分數**：不適用。
**V7 尺度對比**：已知可偵測的效應：規則少一個步驟（`reset` 對 `reset2`）在 `reg_f` 的前兩個增量差 10 % 的 μ。差距小於 0.1 % 的 μ 不解讀。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 四個名字都要結束碼 0。
- FEBio 的事實要重現：`reg_f` 上出廠 FEBio 拖動段前兩個增量的 q 是 0.1269、0.2334（差 0.001 以內），並且恰好 20 個拖動增量。不重現就整份作廢。
- 偵測對照：`reset` 支線在 `reg_f` 上的差要 > 5 %（這個讀數看得出規則少一步）。不成立就整份作廢。
- 來源紀錄的 `dirty_gpufe` 會是 true：`gpufe/verify/v17g_hold_restart.py` 有別條工作線未 commit 的修改，本程式不讀它。

## 背景一致性（這個預測要對得上誰）
- docs/GPUFE_VERIFICATION_PLAN.md：相容。計畫第 5 節寫「FEBio 在第一次線搜尋還會再重設一次（讀程式得出，未實測）」；這次實測。
- results/gpufe_verify/v2/GPUFE_V11_CONCLUSION_AUDIT.md：相容。V11 記了出廠 FEBio 的比值在 6 個算例上偏低，原因寫「推測」。
- results/gpufe_verify/v2/v17h_block_slip_onset.json：相容。出廠 FEBio 的摩擦平台隨增量數變（0.93 對 0.64），有黏著記憶的版本不變。
- results/gpufe_verify/v2/GPUFE_V12_CONCLUSION_AUDIT.md：相容。出廠 FEBio 在保持段的漂移與增量數成正比，與「每個增量重取黏著點」一致。

## 事先預測（對錯都記）
預測直接來自同參數的開發運算。
1. 整份判定：不通過。`reset2` 在 `reg_a` 過（約 0.3 %），在 `reg_b` 過（沒跑過，預測約 0.3 %），在 `reg_f` 差 1.0 % 到 1.1 %，不過；差落在滑動平台上，不在前兩個增量。
2. `reset2` 在 `reg_f` 前兩個增量的 q 與 FEBio 差 0.001 以內（0.127、0.233）。
3. `reset` 在 `reg_f` 差約 10 %，不過；在 a、b 過。
4. `rmap`：`reg_a` 過（約 0.4 %）；`reg_b` 不過（約 19 %，因為有黏著記憶的 FEBio 自己在最後幾個增量掉到 0.24）；`reg_f` 算不出（那個 FEBio 沒算完）。
5. gpufe 所有運算收斂到 t = 1。

## 不可以用來說的話
- 不能說「gpufe 與 FEBio 的摩擦差異已經完全解釋」：只考了三個小算例的力比值；正向力差（V10）不在內。
- 不能說「FEBio 的第二次重設是程式錯誤」：這裡只量「加了這一步 gpufe 就對得上 FEBio」。
- 不能從 `rmap` 對有黏著記憶 FEBio 的結果推到正式窗口：那個 FEBio 在這批靜態小算例上有 5／8 算不完，正式窗口是動態步，收斂情形另外有紀錄。
- 計畫只寫了配對 R。配對 P 與「只用增量固定的三個算例」是我加的偏離，另列待決題。
- 不能改預設、不能動門檻。限制 R04 與能力標籤不變。

## 輸出
- `results/gpufe_verify/v2/v16_reg_a.json`、`v16_reg_b.json`、`v16_reg_f.json`、`v16_reg_readout.json`
- 紀錄檔 `results/gpufe_verify/v2/logs/v16_*`
- 結論稽核 `results/gpufe_verify/v2/GPUFE_V16_CONCLUSION_AUDIT.md`
