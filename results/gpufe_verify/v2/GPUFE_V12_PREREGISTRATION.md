> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V12

Written: 2026-12-14 18:35 (+0800). **This file was finished and committed before any computation that produces a conclusion was run.**

## Question and why we ask
Plan item V12: when a block is under a fixed tangential force (below the friction limit), it should stay stuck and not move; however long it is held, and however many steps it is split into, it should not drift.
This item bears directly on "does it slip out": if the solver itself creeps forward step by step, the slip of the cage will be computed too large.
The status column of the plan says "not passed: 0.03-0.06 mm at 0.9 uN", and gives the fix (return-mapped anchor, Wriggers 2006). Today the fix was made into the option `friction_anchor='return_map'` (default unchanged), and we test it formally once: does the default pass, does the option pass.

## Data and construction (fixed in advance)
Program `gpufe/verify/v12_stick_hold.py` (commit 52a9fa4; threshold `TOL=0.01` mm and increment counts `NS=(10, 20, 40)` are written in the program).
The deck comes from the block deck (`write` in `gpufe/verify/block_deck_v07.py`): the upper block (E_up) is pressed on a fixed lower block, mu 0.3, automatic penalty; a rigid plate on top is force-controlled, with normal force Fn and tangential force T = ratio x mu x Fn; static step.
Two load histories: `hold` (the tangential force is held fixed from t 0.5 to t 1) and `cycle` (the tangential force is switched on and off three times, with a final hold). Each is run with 10, 20 and 40 increments.
Four reports (Fn 6 N; development and verification used 4 N before, and gpufe has not run 6 N):
- `reg_E10_r05`: `E=10 ratio=0.5 Fn=6`
- `reg_E10_r09`: `E=10 ratio=0.9 Fn=6`
- `reg_E650_r05`: `E=650 ratio=0.5 Fn=6`
- `reg_E650_r09`: `E=650 ratio=0.9 Fn=6`
Four gpufe legs: `shipped` (all shipped defaults); `narrow` (`res_abs='deck'`, `contact_delta=1e-5`); `rmap` (shipped defaults plus `friction_anchor='return_map'`); `rmap_narrow` (`narrow` plus the same option).
Execution: `gpufe/verify/regrun.sh`, GPU 0, `OMP_NUM_THREADS=2`; names `v12_reg_E10_r05`, `v12_reg_E10_r09`, `v12_reg_E650_r05`, `v12_reg_E650_r09` (each runs once), and finally `v12_read`
(`v12_stick_hold.py read reg reg_E10_r05 reg_E10_r09 reg_E650_r05 reg_E650_r09`).

## Read-outs (fixed in advance)
x = the position of the rigid plate along the direction of the tangential force.
- `drift` = x(1.0) - x(0.5) (the holding segment of the hold history).
- `ratchet` = x(0.9) - x(0.5) (the third load to full load of the cycle history against the first); `hold` = x(1.0) - x(0.9).
- `spread_over_n` = the maximum difference of x(1.0) of the hold history among the three increment counts.
A leg "passes" on a report = all six computations converge to t = 1, all |drift|, |ratchet|, |hold| <= 0.01 mm, and spread_over_n <= 0.01 mm. If a computation does not converge, record "not computable (算不出)".
Leg verdict = pass only if all four reports pass; if one is not computable, the result is not computable.
Verdict of the whole registration = the `shipped` leg. The other three are listed separately, with their settings stated.
The numeric threshold for "independent of the increment count" (spread <= 0.01 mm) was set by me: the plan only says "independent of the increment count" and gives no number; I take the same value as the drift threshold.

## Yardstick check (seven gates)
**V1 Dimension**: displacement difference (mm) against displacement threshold (mm). The same kind of quantity. The elastic displacement is not counted (drift is the difference over the holding segment).
**V2 Null non-degenerate**: there is no null distribution. The read-out is not always 0: the drift of FEBio 4 on the same decks is 0.002 to 0.46 mm (fact table).
**V3 Null shape**: not applicable (a difference against a fixed threshold, no denominator).
**V4 Reachability**: reachable. On the development deck (E 10, 0.9, Fn 4) the drift with the option on is below 0.0005 mm. The threshold 0.01 mm already exists on the platform (NUM-13).
**V5 Comparability**: the comparison object is the exact answer "stuck, no motion", not FEBio. The FEBio numbers are only listed.
**V6 Composite score**: not applicable.
**V7 Scale contrast**: effect known to be detectable: on the development deck the drift of the default algorithm is 0.026 to 0.077 mm (2.6 to 7.7 times the threshold). A difference smaller than 0.001 mm (one tenth of the threshold) is not interpreted.

## Gates and criteria (if the control fails, the result is void: end early and do not look at the main result)
- All five names must have exit code 0.
- Control (can this program see drift?): the drift of FEBio 4 on the hold history of `reg_E10_r05` must reproduce the fact table (0.114, 0.228, 0.456 mm, within 0.001). If it does not reproduce, the whole registration is void.
- Why FEBio is not used as the gate: when FEBio 4 runs without stick-memory, it takes a new anchor at every increment and drifts by nature (`results/gpufe_verify/v2/v17h_block_slip_onset.json`); on the group `E=10 ratio=0.9 Fn=6` it cannot even finish (fact table). The truth is "no motion".
- The default path is not changed by this option: all five gates pass; the two decks that can be reproduced bit for bit are bit-for-bit identical to the registered `v07_T_a` and `v07_F_a` (`results/gpufe_verify/v2/v07_repeat_dev_v12_T.json`, `v07_repeat_dev_v12_F.json`).

## Background consistency (what this prediction must agree with)
- docs/GPUFE_VERIFICATION_PLAN.md: consistent. The plan says the current algorithm drifts 0.03 to 0.06 mm at 0.9 uN, and names the return-mapped anchor as the fix.
- results/gpufe_verify/v2/v12_dev_E10_r09b.json: consistent. On the development deck (Fn 4) the default drifts 0.026 to 0.077 mm and the option is below 0.0005 mm.
- results/gpufe_verify/v2/GPUFE_V11_CONCLUSION_AUDIT.md: consistent. V11 tests "keeps sliding", V12 tests "stays stuck"; with the option on, the sliding ratio stays within 1 % (`results/gpufe_verify/v2/v11_dev_rmap_f.json`, development).
- results/gpufe_verify/v2/v17h_block_slip_onset.json: consistent. The behaviour of FEBio taking a new anchor at each increment has been recorded before.

## Predictions in advance (record right and wrong)
These predictions come from the development deck (Fn 4, E 10, 0.9); they are not independent.
1. Whole-registration verdict: fail (`shipped` fails on `reg_E10_r09`, with a drift of 0.02 to 0.10 mm that grows with the increment count).
2. `shipped` passes on the two E 650 reports (a hard block hardly slides locally), and also passes on `reg_E10_r05`.
3. `narrow` goes in the same direction as `shipped` (E10, 0.9 fails).
4. `rmap` and `rmap_narrow` pass on all four reports: |drift|, |ratchet|, |hold| <= 0.001 mm, spread <= 0.001 mm.
5. All computations converge to t = 1.

## What cannot be claimed
- We cannot record the "pass" of the `rmap` leg as an item pass: the item verdict looks only at the shipped default. Whether to make the option the default is the PI's decision; changing the default means V11 and the gates must be confirmed again with the new default.
- We cannot say "the slip of the formal decks was overestimated by X": these are small blocks, static steps, force control. The formal decks are dynamic steps; how much the current algorithm drifts on the formal decks has not been measured.
- We cannot say "FEBio drifts, so the platform verdict is wrong": the formal FEBio decks have stick-memory on; the FEBio here has it off.
- We cannot say this is an independent verification: the decks are of the same kind as the development decks, with only the normal force and the stiffness changed.
- We cannot change the defaults or the thresholds. Restriction R04 and the capability labels do not change.

## Output
- `results/gpufe_verify/v2/v12_reg_E10_r05.json`, `v12_reg_E10_r09.json`, `v12_reg_E650_r05.json`, `v12_reg_E650_r09.json`, `v12_reg_readout.json`
- Log files `results/gpufe_verify/v2/logs/v12_*`
- Conclusion audit `results/gpufe_verify/v2/GPUFE_V12_CONCLUSION_AUDIT.md`

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V12 的預先註冊

寫成時間：2026-12-14 18:35 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
計畫的 V12：方塊受一個固定的切向力（低於摩擦極限）時，應該黏住不動；保持得再久、切成幾步算，都不該漂移。
這一項直接關係「會不會滑出」：如果求解器自己會一步一步往前爬，籠體的滑移量就會被算大。
計畫的現況欄寫「未過：0.9 μN 下 0.03–0.06 mm」，並寫了修法（回映錨點，Wriggers 2006）。今天把修法做成選項 `friction_anchor='return_map'`（預設不動），要正式考一次：預設過不過、選項過不過。

## 資料與構築（事先寫死）
程式 `gpufe/verify/v12_stick_hold.py`（commit 52a9fa4；門檻 `TOL=0.01` mm、增量數 `NS=(10, 20, 40)` 寫在程式裡）。
算例取自方塊算例（`gpufe/verify/block_deck_v07.py` 的 `write`）：上塊（E_up）壓在固定的下塊上，μ 0.3，自動懲罰係數；頂上一片剛性板用力控制，正向力 Fn、切向力 T = ratio × μ × Fn；靜態步。
兩種載重歷程：`hold`（t 0.5 起切向力固定到 t 1）與 `cycle`（切向力開、關三次，最後保持）。每種各用 10、20、40 個增量算。
四份報告（Fn 6 N；開發與驗證者以前用的是 4 N，gpufe 沒有算過 6 N）：
- `reg_E10_r05`：`E=10 ratio=0.5 Fn=6`
- `reg_E10_r09`：`E=10 ratio=0.9 Fn=6`
- `reg_E650_r05`：`E=650 ratio=0.5 Fn=6`
- `reg_E650_r09`：`E=650 ratio=0.9 Fn=6`
gpufe 的四個支線：`shipped`（全部出廠預設）；`narrow`（`res_abs='deck'`、`contact_delta=1e-5`）；`rmap`（出廠預設加 `friction_anchor='return_map'`）；`rmap_narrow`（`narrow` 加同一個選項）。
執行：`gpufe/verify/regrun.sh`，GPU 0，`OMP_NUM_THREADS=2`；名字 `v12_reg_E10_r05`、`v12_reg_E10_r09`、`v12_reg_E650_r05`、`v12_reg_E650_r09`（各跑一次），最後 `v12_read`
（`v12_stick_hold.py read reg reg_E10_r05 reg_E10_r09 reg_E650_r05 reg_E650_r09`）。

## 讀數（事先寫死）
x = 剛性板沿切向力方向的位置。
- `drift` = x(1.0) − x(0.5)（hold 歷程的保持段）。
- `ratchet` = x(0.9) − x(0.5)（cycle 歷程第三次加到滿載對第一次）；`hold` = x(1.0) − x(0.9)。
- `spread_over_n` = hold 歷程的 x(1.0) 在三種增量數之間的最大差。
一個支線在一份報告上「過」= 六個運算都收斂到 t = 1，所有 |drift|、|ratchet|、|hold| ≤ 0.01 mm，且 spread_over_n ≤ 0.01 mm。有運算沒收斂記「算不出」。
支線判定 = 四份報告都過才是過；有一份算不出就是算不出。
整份註冊的判定 = `shipped` 支線。其他三支各自列出，寫明設定。
「與增量數無關」的數字門檻（spread ≤ 0.01 mm）是我定的：計畫只寫「與增量數無關」，沒有給數字；取和漂移門檻同一個值。

## 尺規驗證（七關）
**V1 量綱**：位移差（mm）對位移門檻（mm）。同一種量。彈性位移不算在內（drift 是保持段的差）。
**V2 虛無非退化**：沒有虛無分布。讀數不是恆為 0：FEBio 4 在同樣的算例上 drift 是 0.002 到 0.46 mm（事實表）。
**V3 虛無形狀**：不適用（差值對固定門檻，沒有分母）。
**V4 可達性**：可達。開發算例（E 10、0.9、Fn 4）上打開選項的 drift 是 0.0005 mm 以下。門檻 0.01 mm 是平台既有的（NUM-13）。
**V5 可比性**：比較對象是「黏著不動」這個精確答案，不是 FEBio。FEBio 的數字只列出。
**V6 複合分數**：不適用。
**V7 尺度對比**：已知可偵測的效應：開發算例上預設算法的 drift 0.026 到 0.077 mm（門檻的 2.6 到 7.7 倍）。差距小於 0.001 mm（門檻的十分之一）不解讀。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 五個名字都要結束碼 0。
- 對照（這支程式看得出漂移嗎）：FEBio 4 在 `reg_E10_r05` 的 hold 歷程 drift 要重現事實表（0.114、0.228、0.456 mm，差 0.001 以內）。不重現就整份作廢。
- 為什麼不拿 FEBio 當閘門：FEBio 4 沒開 stick-memory 時每個增量重新取錨點，本來就會漂（`results/gpufe_verify/v2/v17h_block_slip_onset.json`）；`E=10 ratio=0.9 Fn=6` 這一組它自己算不完（事實表）。真值是「不動」。
- 預設路徑沒有被這個選項改到：五個 gate 全過；兩個可逐位元重現的算例與註冊的 `v07_T_a`、`v07_F_a` 逐位元相同（`results/gpufe_verify/v2/v07_repeat_dev_v12_T.json`、`v07_repeat_dev_v12_F.json`）。

## 背景一致性（這個預測要對得上誰）
- docs/GPUFE_VERIFICATION_PLAN.md：相容。計畫寫現行算法在 0.9 μN 下漂 0.03 到 0.06 mm，並指定回映錨點為修法。
- results/gpufe_verify/v2/v12_dev_E10_r09b.json：相容。開發算例（Fn 4）預設漂 0.026 到 0.077 mm，選項 0.0005 mm 以下。
- results/gpufe_verify/v2/GPUFE_V11_CONCLUSION_AUDIT.md：相容。V11 考的是「一直滑」，V12 考的是「黏住」；選項打開後滑動比值仍在 1 % 內（`results/gpufe_verify/v2/v11_dev_rmap_f.json`，開發）。
- results/gpufe_verify/v2/v17h_block_slip_onset.json：相容。FEBio 每個增量重取錨點的行為已經記錄過。

## 事先預測（對錯都記）
這些預測來自開發算例（Fn 4、E 10、0.9），不是獨立的。
1. 整份判定：不通過（`shipped` 在 `reg_E10_r09` 不過，drift 0.02 到 0.10 mm，隨增量數變大）。
2. `shipped` 在 E 650 的兩份報告上過（硬的方塊幾乎不局部滑動），在 `reg_E10_r05` 也過。
3. `narrow` 與 `shipped` 同方向（E10、0.9 不過）。
4. `rmap` 與 `rmap_narrow` 四份報告都過：|drift|、|ratchet|、|hold| ≤ 0.001 mm，spread ≤ 0.001 mm。
5. 所有運算都收斂到 t = 1。

## 不可以用來說的話
- 不能把 `rmap` 支線的「過」記成項目通過：項目判定只看出廠預設。要不要把選項改成預設是負責人的決定；改預設等於 V11 與 gate 要用新預設重新確認。
- 不能說「正式算例的滑移量被高估了 X」：這是小方塊、靜態步、力控制。正式算例是動態步；現行算法在正式算例上漂多少，沒有量。
- 不能說「FEBio 會漂所以平台的判定錯」：正式的 FEBio 算例有開 stick-memory；這裡的 FEBio 沒開。
- 不能說這是獨立驗證：算例與開發算例同一類，只換了正向力與硬度。
- 不能改預設、不能動門檻。限制 R04 與能力標籤不變。

## 輸出
- `results/gpufe_verify/v2/v12_reg_E10_r05.json`、`v12_reg_E10_r09.json`、`v12_reg_E650_r05.json`、`v12_reg_E650_r09.json`、`v12_reg_readout.json`
- 紀錄檔 `results/gpufe_verify/v2/logs/v12_*`
- 結論稽核 `results/gpufe_verify/v2/GPUFE_V12_CONCLUSION_AUDIT.md`
