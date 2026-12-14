> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V11

Written: 2026-12-14 17:54 (+0800). **This file was finished and committed before any computation that produces a conclusion was run.**

## Question and why we ask
Plan item V11: when a block is dragged in sliding, is the tangential force / normal force equal to the friction coefficient mu (Coulomb law). We use the Newton solver and the node algorithm (friction exists only in the node algorithm).
The status column of the plan says "not passed: mu 0.2 stops at t 0.04". That was the state in November; today's development trial runs (mu 0.2, 0.3, 0.5) all run to the end, with a difference of 0.5 %. So we test it formally once.
This item is the closest to the verdict on "does it slip out": the verdict compares exactly the tangential force against the normal force.

## Data and construction (fixed in advance)
Program `gpufe/verify/v11_sliding_ratio.py` (threshold `TOL=0.02` and sliding segment `T_SLIDE=0.85` are written in the program).
The deck is the two blocks of gate 1c (`write` in `gpufe/gate1c_friction.py`): the bottom face of the lower block is fixed; the top face of the upper block is first pressed down by `press` (to t 0.5), then dragged 0.3 mm along x (to t 1).
Material neo-Hookean E 400 MPa; sliding-elastic, automatic penalty, one pass; static step with 40 steps. FEBio 4 and gpufe use the same input file.
Eight decks (during development gpufe did not run these indentation amounts; gate 1c used 0.02 and 5e-4):
- `reg_a` mu 0.2, `reg_b` mu 0.3, `reg_c` mu 0.35, `reg_d` mu 0.5, indentation 0.01 mm (normal force about 7 N)
- `reg_e` mu 0.2, `reg_f` mu 0.3, `reg_g` mu 0.35, `reg_h` mu 0.5, indentation 0.04 mm (normal force about 28 N)
Two gpufe legs: `shipped` (all shipped defaults: static rounding 0.005 mm, absolute residual floor 0.05 N); `narrow` (`res_abs='deck'`, `contact_delta=1e-5`).
Execution: `gpufe/verify/regrun.sh`, GPU 0, `OMP_NUM_THREADS=2`; names `v11_reg_a` to `v11_reg_h` (each runs once), and finally `v11_read`
(`v11_sliding_ratio.py read reg reg_a reg_b reg_c reg_d reg_e reg_f reg_g reg_h`).

## Read-outs (fixed in advance)
`err` = the maximum over every increment with t >= 0.85 of |Fx / Fz - mu| / mu. Fx and Fz are the resultant reaction forces of the top face (the nodes with prescribed displacement).
A leg "passes" on a deck = it converges to t = 1, no contact node is in the stick state in the sliding segment, and `err <= 0.02`. If it does not converge, record "not computable (算不出)".
Leg verdict = pass only if all eight decks pass; if one is not computable, the result is not computable.
Verdict of the whole registration = the `shipped` leg. `narrow` is listed separately.

## Yardstick check (seven gates)
**V1 Dimension**: a ratio of force to force, against a dimensionless coefficient. The same kind of quantity.
**V2 Null non-degenerate**: there is no null distribution. The read-out is not always 0: the err of FEBio on these eight decks is 0.5 % to 15 % (fact table).
**V3 Null shape**: not applicable. The denominator Fz is 7 N and 28 N, not near zero.
**V4 Reachability**: reachable. On the development deck (indentation 0.02 mm) the err of gpufe is 0.5 %. The threshold 2 % already exists in the plan.
**V5 Comparability**: the comparison object is the Coulomb law (analytic), not FEBio. The FEBio numbers are only listed and do not enter the verdict.
**V6 Composite score**: not applicable.
**V7 Scale contrast**: effect known to be detectable: on the deck with mu 0.5 and indentation 0.04, FEBio reads 0.45 (10 % to 15 % low). A difference smaller than 0.2 % (one tenth of the threshold) is not interpreted.

## Gates and criteria (if the control fails, the result is void: end early and do not look at the main result)
- All nine names must have exit code 0.
- "The sliding segment really slides": the fraction of stuck nodes in the sliding segment must be 0; otherwise that leg fails on that deck (written in the criteria).
- Control (can this program see a wrong ratio?): the own err of FEBio exceeds 2 % on 6 decks in the fact table (`results/gpufe_verify/v2/v11_facts_*.json`); in the registered computation the FEBio err must reproduce these numbers (to within 0.001); otherwise there is a problem with the read-out program and the whole registration is void.
- Why FEBio is not used as the gate: FEBio 4 itself deviates from the Coulomb law on these decks. Inferred cause (not tested): without the stick-memory option, it takes a new anchor at every time step, so the slip of one step is too small to reach the friction limit. The truth is the Coulomb law, and FEBio is not needed.

## Background consistency (what this prediction must agree with)
- docs/GPUFE_VERIFICATION_PLAN.md: contradicting. The status column of the plan says "mu 0.2 stops at t 0.04"; today's development trial runs to the end. Handling: the registered result prevails, and the status column of the plan is the old state.
- results/gpufe_verify/gate1c/gate1c_report.json: consistent. Gate 1c used another solver (relaxation method) on the same kind of deck and got within 0.5 %.
- results/gpufe_verify/v2/v11_dev_mu03.json: consistent. The Newton solver gets an err of 0.5 % at indentation 0.02 and mu 0.3.
- results/gpufe_verify/v2/GPUFE_V8V9_CONCLUSION_AUDIT.md: consistent. There the wide rounding makes the normal force 20 % larger; here we compare a ratio, and we predict that the ratio is not affected.

## Predictions in advance (record right and wrong)
1. Whole-registration verdict: pass. Both legs pass on all eight decks, with err between 0.3 % and 1 %.
2. The err of `shipped` and `narrow` differs by less than 0.1 percentage point (the ratio is not affected by rounding).
3. On the decks with indentation 0.01, the normal force of `shipped` is higher than that of `narrow` (wide rounding), by 5 % or more; on the decks with indentation 0.04, the difference is within 2 %.
4. The FEBio err reproduces the fact table (6 decks above 2 %).

## What cannot be claimed
- We cannot say "friction has been fully verified": this is only one kind of deck (flat, static step, displacement control). Stick holding (V12), local sliding (V13) and torsion (V14) have not yet been tested.
- We cannot state "FEBio computes friction wrongly" as a conclusion about the platform: these are small decks without the stick-memory option; the formal decks have it. List it as it is to the PI.
- We cannot say the tangential force on the formal decks is accurate: the formal decks are dynamic steps, curved, and moment-driven.
- We cannot change the defaults or the thresholds. Restriction R04 and the capability labels do not change.

## Output
- `results/gpufe_verify/v2/v11_reg_a.json` to `v11_reg_h.json`, `results/gpufe_verify/v2/v11_reg_readout.json`
- Log files `results/gpufe_verify/v2/logs/v11_*`
- Conclusion audit `results/gpufe_verify/v2/GPUFE_V11_CONCLUSION_AUDIT.md`

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V11 的預先註冊

寫成時間：2026-12-14 17:54 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
計畫的 V11：方塊被拖著滑動的時候，切向力 ÷ 正向力是不是等於摩擦係數 μ（庫倫定律）。用牛頓法求解器、節點算法（摩擦只有節點算法有）。
計畫的現況欄寫「未過：μ 0.2 在 t 0.04 停」。那是 11 月的狀態；今天的開發試跑（μ 0.2、0.3、0.5）都算到底、差 0.5 %。所以要正式考一次。
這一項最靠近「會不會滑出」的判定：判定比的就是切向力對正向力。

## 資料與構築（事先寫死）
程式 `gpufe/verify/v11_sliding_ratio.py`（門檻 `TOL=0.02`、滑動段 `T_SLIDE=0.85` 寫在程式裡）。
算例是 gate 1c 的兩塊方塊（`gpufe/gate1c_friction.py` 的 `write`）：下塊底面固定，上塊頂面先往下壓 `press`（到 t 0.5），再沿 x 拖 0.3 mm（到 t 1）。
材料 neo-Hookean E 400 MPa；sliding-elastic、自動懲罰係數、一次 pass；靜態步 40 步。FEBio 4 與 gpufe 用同一份輸入檔。
八個算例（開發時 gpufe 沒算過這些壓入量；gate 1c 用的是 0.02 與 5e-4）：
- `reg_a` μ 0.2、`reg_b` μ 0.3、`reg_c` μ 0.35、`reg_d` μ 0.5，壓入 0.01 mm（正向力約 7 N）
- `reg_e` μ 0.2、`reg_f` μ 0.3、`reg_g` μ 0.35、`reg_h` μ 0.5，壓入 0.04 mm（正向力約 28 N）
gpufe 的兩個支線：`shipped`（全部出廠預設：靜態圓角 0.005 mm、絕對殘差下限 0.05 N）；`narrow`（`res_abs='deck'`、`contact_delta=1e-5`）。
執行：`gpufe/verify/regrun.sh`，GPU 0，`OMP_NUM_THREADS=2`；名字 `v11_reg_a` 到 `v11_reg_h`（各跑一次），最後 `v11_read`
（`v11_sliding_ratio.py read reg reg_a reg_b reg_c reg_d reg_e reg_f reg_g reg_h`）。

## 讀數（事先寫死）
`err` = t ≥ 0.85 的每個增量裡 |Fx ÷ Fz − μ| ÷ μ 的最大值。Fx、Fz 是頂面（指定位移的節點）的反力合力。
一個支線在一個算例上「過」= 收斂到 t = 1、滑動段裡沒有任何接觸節點是黏著狀態、`err ≤ 0.02`。沒收斂記「算不出」。
支線判定 = 八個算例都過才是過；有一個算不出就是算不出。
整份註冊的判定 = `shipped` 支線。`narrow` 另外列。

## 尺規驗證（七關）
**V1 量綱**：力對力的比，對一個無因次的係數。同一種量。
**V2 虛無非退化**：沒有虛無分布。讀數不是恆為 0：FEBio 在這八個算例上的 err 是 0.5 % 到 15 %（事實表）。
**V3 虛無形狀**：不適用。分母 Fz 是 7 N 與 28 N，不接近零。
**V4 可達性**：可達。開發算例（壓入 0.02 mm）上 gpufe 的 err 是 0.5 %。門檻 2 % 是計畫既有的。
**V5 可比性**：比較對象是庫倫定律（解析），不是 FEBio。FEBio 的數字只列出，不進判定。
**V6 複合分數**：不適用。
**V7 尺度對比**：已知可偵測的效應：FEBio 在 μ 0.5、壓入 0.04 的算例上讀到 0.45（低 10 % 到 15 %）。差距小於 0.2 %（門檻的十分之一）不解讀。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 九個名字都要結束碼 0。
- 「滑動段真的在滑」：滑動段裡黏著節點比例必須是 0，否則該算例該支線不過（寫在判準裡）。
- 對照（這支程式看得出不對的比值嗎）：FEBio 自己的 err 在事實表上有 6 個算例超過 2 %（`results/gpufe_verify/v2/v11_facts_*.json`）；註冊運算裡 FEBio 的 err 要重現這些數字（差 0.001 以內），否則讀數程式有問題，整份作廢。
- 為什麼不拿 FEBio 當閘門：FEBio 4 在這些算例上自己就偏離庫倫定律。推測原因（沒有測）：沒開 stick-memory 選項時，它每個時間步重新取錨點，一步的滑移量太小就到不了摩擦上限。真值是庫倫定律，不需要 FEBio。

## 背景一致性（這個預測要對得上誰）
- docs/GPUFE_VERIFICATION_PLAN.md：矛盾。計畫現況欄寫「μ 0.2 在 t 0.04 停」；今天的開發試跑算到底。處理：以註冊結果為準，計畫的現況欄是舊狀態。
- results/gpufe_verify/gate1c/gate1c_report.json：相容。gate 1c 用另一個求解器（鬆弛法）在同一種算例上得到 0.5 % 以內。
- results/gpufe_verify/v2/v11_dev_mu03.json：相容。牛頓法在壓入 0.02、μ 0.3 上 err 0.5 %。
- results/gpufe_verify/v2/GPUFE_V8V9_CONCLUSION_AUDIT.md：相容。那裡寬圓角讓正向力多 20 %；這裡比的是比值，預測比值不受影響。

## 事先預測（對錯都記）
1. 整份判定：通過。兩個支線在八個算例上都過，err 在 0.3 % 到 1 %。
2. `shipped` 與 `narrow` 的 err 相差不到 0.1 個百分點（比值不受圓角影響）。
3. 壓入 0.01 的算例上，`shipped` 的正向力比 `narrow` 高（寬圓角），差 5 % 以上；壓入 0.04 的算例上差 2 % 以內。
4. FEBio 的 err 重現事實表（6 個算例超過 2 %）。

## 不可以用來說的話
- 不能說「摩擦已經驗證完」：這只有一種算例（平面、靜態步、位移控制）。黏著保持（V12）、局部滑動（V13）、扭轉（V14）都還沒考。
- 不能說「FEBio 的摩擦算錯」當成平台結論：這是沒開 stick-memory 的小算例；正式算例有開。照實列給負責人。
- 不能說正式算例上的切向力準：正式算例是動態步、曲面、力矩驅動。
- 不能改預設、不能動門檻。限制 R04 與能力標籤不變。

## 輸出
- `results/gpufe_verify/v2/v11_reg_a.json` 到 `v11_reg_h.json`、`results/gpufe_verify/v2/v11_reg_readout.json`
- 紀錄檔 `results/gpufe_verify/v2/logs/v11_*`
- 結論稽核 `results/gpufe_verify/v2/GPUFE_V11_CONCLUSION_AUDIT.md`
