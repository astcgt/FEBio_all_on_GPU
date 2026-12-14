> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V21C

Written: 2026-12-13 16:19 (+0800). **This file was written and committed before any computation that produces a conclusion was run.**

## Question and why we ask it
V21a (friction production input files against FEBio, three held-out windows) did not pass. The gap does not arise inside the window: at the end of the "follower load" step before the window (t 3.0–3.5), the FEBio cage slip is about twice the gpufe slip (0.03–0.09 mm against 0.02–0.05 mm).
During development on the tuning design p014 we saw that the gpufe slip in this step changes with the size of the time increment (increment 0.05 → 0.030 mm; 0.025 → 0.040 mm; 0.01 → 0.120 mm, x component). The reason is that the C3 vertebra bounces a little after it is released at t 3.0, and how high it bounces depends on the increment size.
FEBio uses its own automatic increments in this step (0.003–0.05, 47 in total). So there is only one question to ask:
**when gpufe steps on the FEBio time points in this step, does the slip at t 3.5 match FEBio?**
If it matches: the gap of V21a is caused by "the two sides stepping on different time points", and when V21a is registered again, it must be specified that gpufe steps on the FEBio time points. If it does not match: there is another difference in the follower-load step, and the search must go on.
This is the "quantify the cause" in the plan's V21 rule "a difference outside the band of 5 % counts as a mismatch, unless the cause has been quantified". It is not verification evidence.

## Data and construction (fixed in advance)
- Input file: `human_study/al_v2/physio_fric3/p014/case.feb` (parent run, four steps, ending at t 3.5; friction coefficient 0.35). Reason for choosing it: among the FEBio computations of p014, only this one has both an increment record (`case.log`, 47 converged time points in t 3.0–3.5) and a nodal displacement record at every time point (`cage_nodes.txt`, `C4_endplate_nodes.txt`, `C3pot.txt`).
- It is not a held-out input: it is the same design and the same mesh as the tuning file (`pilot_mu03rN/p014`, friction coefficient 0.3), differing only in the friction coefficient. gpufe has not computed this one.
- FEBio reference values: the record files above. FEBio is not rerun.
- gpufe: commit `b6cc2c6` (the reports of both computations must record this commit). The only uncommitted files inside `gpufe/` are two files that this run does not use: `verify/v17g_hold_restart.py` (changed by another work session) and the untracked `verify/v03_materials.py`; check with `git status --short gpufe` before and after the run. Default options of `newton.NewtonSolver`.
  - **Arm A (control)**: default increments (follower-load step 10 increments, each 0.05). Compute from t 0 to t 3.5, and save a restart at t 3.0. Label `v21c_A`.
  - **Arm B**: `time_points` = the 46 converged time points of FEBio inside (3.0, 3.5) (read from `case.log` by `gpufe/verify/v21c_matched_points.py points`). Continue from the restart of arm A at t 3.0 (the same input file, the same code version, and before t 3.0 the two arms are exactly the same). Label `v21c_B`.
  - Each arm is run only once. GPU 0, 2 CPU threads, time limit 3000 s.
- Known differences: the static steps (t 0–3.0) do not step on the FEBio time points (gpufe uses the nominal increments of the input file); the times in the FEBio log file have only 6 significant digits (difference < 1e-5).

## Read-outs (fixed in advance)
- Slip vector s(t) = mean displacement of all cage nodes − mean displacement of the C4 endplate nodes (mm), the same as R1 of V21a.
- **D = |s_gpufe − s_FEBio| at t 3.5** (used for the verdict). One for each arm: D_A, D_B.
- Tolerance **0.010 mm** (fixed in advance). Source: "below 0.01 mm is not interpreted" of the V21a registration; on the tuning file the difference of the two sides at the end of the static steps (t 2, t 3) is 0.004 mm, so 0.010 mm is above the floor left by the static part. The gap to explain is 0.016–0.047 mm (the differences at t 3.5 of the three V21a inputs and the tuning file).
- For the report (no verdict): the largest |s_gpufe − s_FEBio| over the FEBio time points inside the step; the largest x and z of the C3 reference point (bounce height) against FEBio; the number of increments, the number of halvings and the number of iterations of arm B.

## Ruler verification (seven checks)
**V1 Dimension**: D is a displacement difference (mm), and the question asks whether the slip matches (mm), the same kind of quantity.
**V2 Null not degenerate**: The control is arm A (default increments). The D of arm A must be larger than the tolerance; otherwise there is no gap to explain on this input file, and this run is void.
**V3 Null shape**: There are only two numbers (D_A, D_B), so there is no talk of a distribution. Denominator: the ratios use the tolerance 0.010 mm and D_A as denominators; if D_A is smaller than the tolerance, this run is already void, so a degenerate denominator does not occur.
**V4 Reachability**: 0.010 mm is reachable in principle: at the end of the static steps the two sides differ by 0.004 mm. The threshold is not set by the result of this run.
**V5 Comparability**: The two arms use the same input file, the same code version and the same options, and differ only in the time points of the follower-load step. The other known differences between gpufe and FEBio follow the V21a registration (contact rounding, contact discretization, convergence criterion, and the fact that FEBio accumulates velocity for the rigid body in the static step and gpufe does the same).
**V6 Composite score**: Not applicable (there is no weighted sum).
**V7 Scale contrast**: The known detectable effect = the difference of 0.09 mm in the t 3.5 slip between increment 0.05 and increment 0.01 on the tuning file, and the D_A of arm A. If D_B is between the tolerance and half of D_A, the verdict is "partly explained (部分解釋)"; if it is larger than half of D_A, the verdict is "not explained (沒有解釋)".

## Gates and criteria (if a control fails, the run is void: end early and do not look at the main result)
- Gate 1: the `gpufe/` version passes gate 1, 1b, 1c, 1d, 1e and the p062 tied-file regression (961 iterations unchanged) before the run. Already run: the gate reports of commit `b6cc2c6` and `v22_speed_regress2_p062_tied.json`, all passed.
- Gate 2: both arms reach t 3.5; otherwise "not computable (算不出)".
- Gate 3: arm A has D_A > 0.010 mm; otherwise void (no gap to explain).
- Gate 4: every increment of arm B falls on a FEBio time point (no halving). If there is a halving, arm B did not step on the FEBio time points, and the run is void; report "could not be computed on the FEBio time points (無法照 FEBio 的時間點算完)".
- Verdict:
  - D_B ≤ 0.010 mm → **explained (已解釋)**: the gap before the window comes from the different time points.
  - 0.010 < D_B ≤ 0.5 × D_A → **partly explained**.
  - D_B > 0.5 × D_A → **not explained**: the follower-load step has another difference.
- Each arm is run only once. After the run, the code is not changed to improve the result and run again on the same input.

## Consistency with background (whom this prediction must agree with)
- `results/gpufe_verify/v2/GPUFE_V21A_CONCLUSION_AUDIT.md`: consistent. The fail verdict of V21a does not change with the result of this run; this run only quantifies the cause.
- `results/gpufe_verify/v2/v21a_window_start.json`: consistent. It shows that the gap appears in t 3.0–3.5; this run tests one explanation of it.
- `results/gpufe_verify/v2/v20_window_dev_p014_inc2.json`: open. At increment 0.025, the C3 bounce height (x 0.40, z 0.97) is higher than FEBio (x 0.27, z 0.88), and at increment 0.05 (x 0.25, z 0.86) it is instead close to FEBio; the first increment of FEBio is also 0.05. If arm B does not match, this is the first thing to check.
- `human_study/PI_PENDING_DECISIONS.md` pending item 14 (2026-11-22): consistent. When FEBio itself reduced the time step by a factor of 10 in the cycle window, the read-out differed by 0.022–0.025 mm (stick-slip jitter ±0.02–0.03 mm); so there is precedent that the FEBio slip read-out is sensitive to the time step, but the follower-load step has not been measured.
- `docs/GPUFE_VERIFICATION_PLAN.md` V21: consistent. This run is "quantify the cause", not a pass of any sub-item of V21.
- `human_study/DECISIONS.md` 2026-11-06 item 3 and restriction R04: consistent. The result of this run does not lift R04.

## Predictions made in advance (right or wrong, both are recorded)
- Probability that arm A has D_A > 0.010 mm: 85 % (on the tuning file the difference under the same conditions is 0.029 mm).
- Probability that arm B has no halving and reaches t 3.5: 70 % (FEBio itself failed once near t 3.16 and then reduced the increment).
- Probability that arm B has D_B ≤ 0.010 mm (explained): 50 %. Reason: the FEBio bounce height is close to the gpufe result at increment 0.05, which supports "the same time points give agreement"; but FEBio uses very small increments after the bounce, and gpufe slips more under small increments, and it is not certain whether this part will agree.

## What must not be said
- Do not say V21a passes, or that any sub-item of V21 passes.
- Do not say gpufe is "verified" or "can be used for ranking or verdicts": R04 stays.
- Do not say "the FEBio slip also changes with the increment" is a measured fact: this run did not run FEBio with a second increment. It can be written only as an inference (推測).
- Do not use the result of this one (a tuning design) as evidence on held-out inputs.
- "Explained" is limited to the slip at the end of the follower-load step (t 3.5); the difference inside the window must be measured separately.
- Do not say which side is more accurate: on this step neither side has converged with respect to the time increment (with gpufe increment 0.0025 the C3 bounce height is 2.4 times that at increment 0.05).

## Output
`results/gpufe_verify/v2/v20_window_v21c_A.json`, `v20_window_v21c_B.json`, `v21c_matched_points.json`, `logs/v21c_*.log` and `.done`, `GPUFE_V21C_CONCLUSION_AUDIT.md`.

## Addendum (2026-12-13 16:23, written while arm A was still in the static step (t 2.5) and neither arm had any read-out)
After the registration commit and before any read-out, we found that "comparability" (V5) missed one item, and we add it as it is:
- The `case.log` of the reference FEBio computation `physio_fric3/p014` (2026-11-03) does not have the line "BIOCAGE patch 7 … stick_memory = 1": it is a FEBio **without the static friction memory** (stock rule: the stick points are reset at every increment, and are known to drift with the number of increments, see section 5 of the plan and V17). The default rule of gpufe **has** the static friction memory (gate 1d). The three FEBio references of V21a (`pilot_mu03rN`) have it on.
- For p014 there is no FEBio parent run that has both an increment record and the static friction memory on (the parent-run log file of `pilot_mu03rN/p014` was not kept).
- Both arms are run as originally registered, once each, and the read-outs and thresholds do not change. The way of reading the verdict changes to:
  - D_B ≤ 0.010 mm → "explained" holds as before (and it means that in this step the difference between the two stick rules is smaller than the tolerance).
  - D_B > 0.010 mm → we can only write "**cannot be attributed (無法歸因)**": the gap may come from solver differences other than the time points, or from the fact that that FEBio run used another stick rule. It must not be written as "gpufe has another difference in the follower-load step".
- The two verdict words "partly explained" and "not explained" are therefore no longer used alone; the read-out program outputs them as before, and the audit reads them according to this addendum.
- To separate "cannot be attributed", we need a FEBio parent run that has the static friction memory on and keeps the increment record (it must run through the platform scheduler, and is listed as a PI option), or a gpufe arm computed again with the stock stick rule (the control rule of gate 1d; whether it is identical item by item to the FEBio stock rule has not been measured, see plan V16). If the latter is to be done, a separate registration is written.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V21C 的預先註冊

寫成時間：2026-12-13 16:19 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
V21a（摩擦生產輸入檔對 FEBio，三份保留窗口）沒有通過。差距不是在窗口裡產生的：在窗口之前的「隨動載荷」步驟（t 3.0–3.5）結束時，FEBio 的 cage 滑動量大約是 gpufe 的兩倍（0.03–0.09 mm 對 0.02–0.05 mm）。
開發時在調參設計 p014 上看到：gpufe 在這一步的滑動量隨時間增量大小改變（增量 0.05 → 0.030 mm；0.025 → 0.040 mm；0.01 → 0.120 mm，x 分量）。原因是 C3 椎體在 t 3.0 被放開後會彈一下，彈多高取決於增量大小。
FEBio 在這一步用自己的自動增量（0.003–0.05，共 47 個）。所以要問的問題只有一個：
**gpufe 在這一步踩 FEBio 自己的時間點時，t 3.5 的滑動量對得上 FEBio 嗎？**
對得上：V21a 的差距是「兩邊踩的時間點不同」造成的，重新註冊 V21a 時要規定 gpufe 踩 FEBio 的時間點。對不上：隨動載荷步驟裡還有別的差異，要繼續找。
這是計畫 V21「帶外超過 5 % 視為不符，除非已量化成因」裡的「量化成因」。它不是驗證證據。

## 資料與構築（事先寫死）
- 輸入檔：`human_study/al_v2/physio_fric3/p014/case.feb`（母流程，四個步驟，結束在 t 3.5；摩擦係數 0.35）。選它的理由：p014 的各次 FEBio 計算裡，只有這一次同時留有增量紀錄（`case.log`，t 3.0–3.5 共 47 個收斂時間點）和每個時間點的節點位移紀錄（`cage_nodes.txt`、`C4_endplate_nodes.txt`、`C3pot.txt`）。
- 它不是保留輸入：與調參檔（`pilot_mu03rN/p014`，摩擦係數 0.3）是同一個設計、同一份網格，只差摩擦係數。gpufe 沒有算過這一份。
- FEBio 參考值：上述紀錄檔。不重跑 FEBio。
- gpufe：commit `b6cc2c6`（兩次計算的報告都必須記到這個 commit）。`gpufe/` 內未 commit 的只有兩個本次不用的檔案：`verify/v17g_hold_restart.py`（另一個工作階段改的）與未追蹤的 `verify/v03_materials.py`；跑前與跑後用 `git status --short gpufe` 核對。`newton.NewtonSolver` 預設選項。
  - **A 臂（對照）**：預設增量（隨動載荷步驟 10 個，每個 0.05）。從 t 0 算到 t 3.5，在 t 3.0 存檔。標籤 `v21c_A`。
  - **B 臂**：`time_points` = FEBio 在 (3.0, 3.5) 內的 46 個收斂時間點（由 `gpufe/verify/v21c_matched_points.py points` 從 `case.log` 讀出）。從 A 臂在 t 3.0 的存檔接續（同一份輸入檔、同一版程式，t 3.0 之前兩臂完全相同）。標籤 `v21c_B`。
  - 每臂只跑一次。GPU 0，CPU 執行緒 2，時間上限 3000 s。
- 已知的不同：靜態步驟（t 0–3.0）不踩 FEBio 的時間點（gpufe 用輸入檔的名目增量）；FEBio 紀錄檔的時間只有 6 位有效數字（差 < 1e-5）。

## 讀數（事先寫死）
- 滑動向量 s(t) = cage 全部節點位移的平均 − C4 終板節點位移的平均（mm），與 V21a 的 R1 相同。
- **D = |s_gpufe − s_FEBio| 在 t 3.5**（判定用）。兩臂各一個：D_A、D_B。
- 容許值 **0.010 mm**（事先寫死）。來源：V21a 註冊的「小於 0.01 mm 不解讀」；調參檔上兩邊在靜態步驟結束時（t 2、t 3）的差是 0.004 mm，所以 0.010 mm 高於靜態段留下的底。要解釋的差距是 0.016–0.047 mm（V21a 三份與調參檔在 t 3.5 的差）。
- 報告用（不判定）：步驟內各 FEBio 時間點的最大 |s_gpufe − s_FEBio|；C3 參考點 x、z 的最大值（彈跳高度）對 FEBio；B 臂的增量數、切半次數、迭代數。

## 尺規驗證（七關）
**V1 量綱**：D 是位移差（mm），問題問的是滑動量對不對得上（mm），同一種量。
**V2 虛無非退化**：對照是 A 臂（預設增量）。A 臂的 D 必須大於容許值，否則這一份輸入檔上沒有差距可解釋，本次作廢。
**V3 虛無形狀**：只有兩個數（D_A、D_B），不談分布。分母：比值用容許值 0.010 mm 與 D_A 當分母，D_A 若小於容許值本次已作廢，不會出現退化的分母。
**V4 可達性**：0.010 mm 在原理上可達：靜態步驟結束時兩邊差 0.004 mm。門檻不是由本次結果定的。
**V5 可比性**：兩臂同一份輸入檔、同一版程式、同一組選項，只差隨動載荷步驟的時間點。gpufe 與 FEBio 之間其他已知的不同照 V21a 註冊所列（接觸圓角、接觸離散、收斂準則、FEBio 在靜態步驟替剛體累積速度而 gpufe 照做）。
**V6 複合分數**：不適用（沒有加權和）。
**V7 尺度對比**：已知可偵測的效應 = 調參檔上增量 0.05 與 0.01 的 t 3.5 滑動量差 0.09 mm，以及 A 臂的 D_A。D_B 若介於容許值與 D_A 的一半之間，判「部分解釋」；大於 D_A 的一半，判「沒有解釋」。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 閘門 1：`gpufe/` 版本在跑之前通過 gate 1、1b、1c、1d、1e 與 p062 黏死檔回歸（961 次迭代不變）。已跑：commit `b6cc2c6` 的關卡報告與 `v22_speed_regress2_p062_tied.json`，全過。
- 閘門 2：兩臂都算到 t 3.5，否則「算不出」。
- 閘門 3：A 臂 D_A > 0.010 mm，否則作廢（沒有差距可解釋）。
- 閘門 4：B 臂每個增量都落在 FEBio 的時間點上（沒有切半）。有切半則 B 臂踩的不是 FEBio 的時間點，作廢，改報「無法照 FEBio 的時間點算完」。
- 判定：
  - D_B ≤ 0.010 mm → **已解釋**：窗口前的差距來自時間點不同。
  - 0.010 < D_B ≤ 0.5 × D_A → **部分解釋**。
  - D_B > 0.5 × D_A → **沒有解釋**：隨動載荷步驟另有差異。
- 每臂只跑一次。跑完之後不為了改善結果改程式再跑同一份。

## 背景一致性（這個預測要對得上誰）
- `results/gpufe_verify/v2/GPUFE_V21A_CONCLUSION_AUDIT.md`：相容。V21a 不通過的判定不因本次結果改變；本次只量化成因。
- `results/gpufe_verify/v2/v21a_window_start.json`：相容。它顯示差距出現在 t 3.0–3.5；本次檢驗其中一個解釋。
- `results/gpufe_verify/v2/v20_window_dev_p014_inc2.json`：待定。增量 0.025 時 C3 彈跳高度（x 0.40、z 0.97）高於 FEBio（x 0.27、z 0.88），增量 0.05 時（x 0.25、z 0.86）反而接近 FEBio；FEBio 的第一個增量也是 0.05。若 B 臂對不上，這是第一個要查的。
- `human_study/PI_PENDING_DECISIONS.md` 第 14 項（2026-11-22）：相容。FEBio 自己在循環窗口把時間步縮小 10 倍時，讀值差 0.022–0.025 mm（黏滑抖動 ±0.02–0.03 mm）；所以 FEBio 的滑動讀值對時間步敏感已有先例，但隨動載荷步驟沒有量過。
- `docs/GPUFE_VERIFICATION_PLAN.md` V21：相容。本次是「量化成因」，不是 V21 的任何一個小項通過。
- `human_study/DECISIONS.md` 2026-11-06 第 3 項與限制 R04：相容。本次結果不解除 R04。

## 事先預測（對錯都記）
- A 臂 D_A > 0.010 mm 的機率 85 %（調參檔上同樣條件的差是 0.029 mm）。
- B 臂沒有切半、算到 t 3.5 的機率 70 %（FEBio 自己在 t 3.16 附近失敗過一次再縮小增量）。
- B 臂 D_B ≤ 0.010 mm（已解釋）的機率 50 %。理由：FEBio 的彈跳高度接近 gpufe 增量 0.05 的結果，這支持「時間點相同就會一致」；但 FEBio 在彈跳之後用很小的增量，gpufe 在小增量下滑得比較多，這一段會不會一致沒有把握。

## 不可以用來說的話
- 不能說 V21a 通過，或 V21 的任何小項通過。
- 不能說 gpufe「已驗證」或「可用來排名或判定」：R04 維持。
- 不能說「FEBio 的滑動量也隨增量改變」是已量到的事實：本次沒有跑第二種增量的 FEBio。它只能寫成推論。
- 不能把這一份（調參設計）的結果當成保留輸入上的證據。
- 「已解釋」只限隨動載荷步驟結束時（t 3.5）的滑動量；窗口內的差要另外量。
- 不能說哪一邊比較準：兩邊在這一步都還沒有對時間增量收斂（gpufe 增量 0.0025 時 C3 彈跳高度是增量 0.05 時的 2.4 倍）。

## 輸出
`results/gpufe_verify/v2/v20_window_v21c_A.json`、`v20_window_v21c_B.json`、`v21c_matched_points.json`、`logs/v21c_*.log` 與 `.done`、`GPUFE_V21C_CONCLUSION_AUDIT.md`。

## 補充（2026-12-13 16:23，A 臂還在靜態步驟（t 2.5）、兩臂都還沒有讀數時寫）
註冊 commit 之後、任何讀數出來之前，發現「可比性」（V5）漏了一項，照實補記：
- 參考用的 FEBio 計算 `physio_fric3/p014`（2026-11-03）的 `case.log` 裡沒有「BIOCAGE patch 7 … stick_memory = 1」這一行：它是**沒有開靜摩擦記憶**的 FEBio（原廠規則：黏著點每個增量重設，已知會隨增量數漂移，見計畫第 5 節與 V17）。gpufe 的預設規則是**有**靜摩擦記憶（gate 1d）。V21a 的三份 FEBio 參考（`pilot_mu03rN`）是有開的。
- p014 沒有任何一次 FEBio 母流程同時留有增量紀錄又開了靜摩擦記憶（`pilot_mu03rN/p014` 的母流程紀錄檔沒有保留）。
- 兩臂照原註冊跑完，各一次，讀數與門檻不改。判定的讀法改成：
  - D_B ≤ 0.010 mm →「已解釋」照舊成立（而且表示在這一步，兩種黏著規則的差小於容許值）。
  - D_B > 0.010 mm → 只能寫「**無法歸因**」：差距可能來自時間點以外的求解器差異，也可能來自 FEBio 那一次用的是另一條黏著規則。不能寫成「gpufe 在隨動載荷步驟另有差異」。
- 「部分解釋」與「沒有解釋」兩個判定詞因此不再單獨使用；讀出程式照原樣輸出，稽核時依本補充改讀。
- 要把「無法歸因」分開，需要一次開了靜摩擦記憶、且保留增量紀錄的 FEBio 母流程（要經平台排程器跑，列為 PI 選項），或 gpufe 改用原廠黏著規則再算一臂（gate 1d 的對照規則；與 FEBio 原廠規則是否逐項相同尚未實測，見計畫 V16）。後者若要做，另寫註冊。
