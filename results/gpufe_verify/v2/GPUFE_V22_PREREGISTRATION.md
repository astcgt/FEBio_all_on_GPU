> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V22

Written: 2026-12-13 11:44 (+0800). **This file was written and committed before any computation that produces a conclusion was run.**

## Question and why we ask it
gpufe (our own GPU solver, Newton's method plus cuDSS) did not pass the V22 stop-loss gate on 2026-11-05: on the full tied run p062, FEBio + cuDSS finished in 844 s, and gpufe stopped at t 9.05 after 2164 s. The PI instructed on 2026-12-13 to finish the solver. The first question to answer is still the same one: on the same input, is the rewritten gpufe more than 5 times faster than FEBio + cuDSS, and does it run to the end? The threshold follows V22 of `docs/GPUFE_VERIFICATION_PLAN.md` (≥ 5 times, and a completion rate not lower than FEBio), and is not changed.

## Data and construction (fixed in advance)
- Development input: `human_study/al_v2/physio_fix/p062_gpu2/case.feb` (sha256 e6dfada1…, the same as on 11-05). FEBio + cuDSS record: 844.6 s, 4 cores, ended normally, t 9.5, 1430 iterations.
- Held-out input (not run with gpufe during development, measured only once at the end): `physio_fix/p063_gpu3/case.feb`. FEBio record 871.3 s, ended normally, t 9.5.
- Side input: `physio_fix/p014_gpu1/case.feb` (FEBio stopped at t 4.95, 1118 s). We only record how far gpufe gets; it does not enter the threshold.
- gpufe: one commit, one set of solver options (the default values of `newton.NewtonSolver`, not set separately for this question), one GPU, at most 2 CPU threads. Measuring program `gpufe/verify/v22_speed.py`.
- The input is the same FEBio file read by gpufe; the V1 file-reader audit must have 0 defects on this file, otherwise the two sides do not solve the same problem, and the speed ratio does not count.

## Read-outs (fixed in advance)
- Speed ratio = wall-clock time recorded by FEBio ÷ wall-clock time of gpufe (including file reading and model building).
- Completion = reaching t 9.5, with every increment converged by the frozen stop condition and no skipped increment.
- Agreement of the solution (a validity gate, not V20): the six displacement / rotation components of the C3 rigid body, the difference at every FEBio output time, divided by the largest absolute value of that component over the whole run.

## Ruler verification (seven checks)
**V1 Dimension**: The read-outs are a ratio of wall-clock seconds and "whether t 9.5 is reached". The question asks about the waiting time and the completion rate of each design, the same kind of quantity.
**V2 Null not degenerate**: The control is the recorded times of FEBio (844.6, 871.3 s), two different designs, not a constant; the variation of the time of a rerun of the same input is about ±10 % in this project's records (larger when the GPU is shared).
**V3 Null shape**: There are only two inputs, so there is no talk of a distribution. The denominator is the gpufe time, and a run that stopped early does not give a speed ratio (we do not use the time of a half-finished run as a denominator).
**V4 Reachability**: On 11-05 each iteration took 0.73 s and there were 1686; 5 times needs the whole run ≤ 169 s, that is ≤ 0.10 s per iteration when the iteration count is unchanged. The costs other than the matrix factorization (residual 0.009 s) are far below this, so the threshold is reachable in principle, but it needs a large reduction in the number of factorizations or in the factorization cost. The threshold was set by the plan of 11-05, not by the result of this run.
**V5 Comparability**: The FEBio record was measured on 10-26 on GPU 2 with 4 cores; gpufe runs on another card, on another day, with 6 FEBio jobs running on the account. The load on the two sides is different, and this must be said in the report; a difference within ±20 % is not taken as a win or a loss.
**V6 Composite score**: Not applicable (there is no weighted sum).
**V7 Scale contrast**: The known detectable difference = ±10–20 % of a rerun of the same input. When the speed ratio falls between 4 and 6, write "near the threshold", and do not write pass or fail.

## Gates and criteria (if a control fails, the run is void: end early and do not look at the main result)
- Gate 1: the V1 file-reader audit has 0 defects on the p062 tied file. If it fails, no speed ratio is reported.
- Gate 2: the largest difference of the agreement of the solution is ≤ 5 % (PI tolerance). If it fails, report "speed measured, but the solutions do not agree", and V22 does not count as passed.
- Criterion: p062 and the held-out p063 both complete, and both speed ratios are ≥ 5 (if between 4 and 6, write "near the threshold") → V22 is passed. Either one not completing → fail. Completing but with a speed ratio < 4 → fail.
- Repeated runs on p062 during development are engineering debugging and do not count as a conclusion; p063 is run only once, and the code of that moment is committed before the run.

## Consistency with background (whom this prediction must agree with)
- `results/gpufe_verify/v2/v22_speed_p062_tied.json`: consistent. The old result was 0.39 times and stopped early; the new result must explain where the difference lies (number of factorizations, cost of each factorization, discarded increments).
- `docs/GPUFE_VERIFICATION_PLAN.md` V22: consistent. The threshold and the input are the same; the held-out input and the agreement gate are added, and so it is only stricter.
- `human_study/DECISIONS.md` 2026-11-06 23:42 item 3 (gpufe is paused until the FEBio gold standard is finished): open. The PI instruction of 2026-12-13 to finish the solver is read as resuming development; restriction R04 (gpufe must not be used for ranking or verdicts) is not lifted by the result of this run.

## Predictions made in advance (right or wrong, both are recorded)
Estimated from the unit costs of 11-05: reducing the number of factorizations to the FEBio proportion (372 / 1430) and removing the discarded increments gives about 3 times; to reach 5 times, the cost of each assembly plus factorization must also be reduced by more than half. Prediction: probability that p062 completes 70 %; probability that the speed ratio is ≥ 5 is 35 %, and the most likely value is 2–4 times.

## What must not be said
- Do not say gpufe is "verified" or "can be used for ranking": V22 measures only speed and completion, and R04 stays.
- Do not apply the speed ratio of a tied file to a real friction file.
- Do not call a time difference within 20 %, measured on a shared GPU on different dates, fast or slow.
- Do not report a speed ratio for a run that did not complete.

## Output
`results/gpufe_verify/v2/v22_speed_p062_tied.json` (before overwriting, save the 11-05 file as `v22_speed_p062_tied_20261105.json`), `v22_speed_p063_tied.json`, `v22_speed_p014_tied.json`, `GPUFE_V22_CONCLUSION_AUDIT.md`.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V22 的預先註冊

寫成時間：2026-12-13 11:44 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
gpufe（牛頓法＋cuDSS 的自製 GPU 求解器）在 2026-11-05 的 V22 停損關卡沒過：黏死 p062 全程，FEBio＋cuDSS 844 s 算完，gpufe 2164 s 在 t 9.05 停算。PI 2026-12-13 指示把求解器做完。第一個要回答的還是同一題：改寫後的 gpufe 在同一份輸入上，是否比 FEBio＋cuDSS 快 5 倍以上，而且算得完。門檻沿用 `docs/GPUFE_VERIFICATION_PLAN.md` V22（≥ 5 倍且完成率不低於 FEBio），不改。

## 資料與構築（事先寫死）
- 開發用輸入：`human_study/al_v2/physio_fix/p062_gpu2/case.feb`（sha256 e6dfada1…，與 11-05 相同）。FEBio＋cuDSS 紀錄：844.6 s、4 核、正常結束、t 9.5、1430 次迭代。
- 保留輸入（開發期間不拿來跑 gpufe，只在最後量一次）：`physio_fix/p063_gpu3/case.feb`。FEBio 紀錄 871.3 s、正常結束、t 9.5。
- 附記輸入：`physio_fix/p014_gpu1/case.feb`（FEBio 在 t 4.95 停算，1118 s）。只記 gpufe 算到哪裡，不進門檻。
- gpufe：一個 commit、一組求解選項（`newton.NewtonSolver` 的預設值，不為這題另設），一張 GPU，CPU 執行緒上限 2。量測程式 `gpufe/verify/v22_speed.py`。
- 輸入由 gpufe 讀同一份 FEBio 檔；V1 讀檔稽核對這份檔必須 0 缺陷，否則兩邊解的不是同一題，速度比不算數。

## 讀數（事先寫死）
- 速度比 = FEBio 紀錄的牆鐘時間 ÷ gpufe 的牆鐘時間（含讀檔與建模）。
- 完成 = 算到 t 9.5，每個增量都依凍結的停止條件收斂，沒有略過的增量。
- 解的一致性（有效性閘門，不是 V20）：C3 剛體的六個位移／轉角分量，在 FEBio 每個輸出時間點的差，除以該分量全程最大絕對值。

## 尺規驗證（七關）
**V1 量綱**：讀數是牆鐘秒數的比值與「是否算到 t 9.5」。問題問的是每個設計的等待時間與完成率，同一種量。
**V2 虛無非退化**：對照是 FEBio 的紀錄時間（844.6、871.3 s），兩個不同設計、不是常數；同輸入重跑的時間變動在本專案紀錄約 ±10 %（GPU 被分享時更大）。
**V3 虛無形狀**：只有兩個輸入，不談分布。分母是 gpufe 時間，停算的 run 不算速度比（不拿算到一半的時間當分母）。
**V4 可達性**：11-05 每次迭代 0.73 s、1686 次；5 倍需要全程 ≤ 169 s，即迭代次數不變時每次 ≤ 0.10 s。矩陣分解以外的成本（殘差 0.009 s）遠低於此，所以門檻在原理上可達，但需要大幅減少分解次數或分解成本。門檻由 11-05 的計畫定，不是由本次結果定。
**V5 可比性**：FEBio 紀錄是 10-26 在 GPU 2、4 核量的；gpufe 在另一張卡、另一天、帳號上還有 6 條 FEBio 工作在跑。兩邊負載不同，報告時明講；差距在 ±20 % 內的不當成勝負。
**V6 複合分數**：不適用（沒有加權和）。
**V7 尺度對比**：已知可偵測的差 = 同輸入重跑的 ±10–20 %。速度比落在 4–6 之間時寫「在門檻附近」，不寫過或不過。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 閘門 1：V1 讀檔稽核對 p062 黏死檔 0 缺陷。不過就不報速度比。
- 閘門 2：解的一致性最大差 ≤ 5 %（PI 容差）。不過就報「速度量到了，但解不符」，V22 不算過。
- 判準：p062 與保留的 p063 都完成，且速度比都 ≥ 5（落在 4–6 寫「在門檻附近」）→ V22 通過。任一個沒完成 → 不通過。完成但速度比 < 4 → 不通過。
- 開發期間在 p062 上反覆跑是工程除錯，不算結論；p063 只跑一次，跑之前 commit 當時的程式。

## 背景一致性（這個預測要對得上誰）
- `results/gpufe_verify/v2/v22_speed_p062_tied.json`：相容。舊結果 0.39 倍且停算；新結果要解釋差在哪裡（分解次數、每次分解成本、被丟掉的增量）。
- `docs/GPUFE_VERIFICATION_PLAN.md` V22：相容。門檻與輸入相同，新增保留輸入與一致性閘門，只有更嚴。
- `human_study/DECISIONS.md` 2026-11-06 23:42 第 3 項（gpufe 暫停到 FEBio 黃金標準完成）：待定。PI 2026-12-13 指示完成求解器，解讀為恢復開發；限制 R04（gpufe 不可用於排名或判定）不因本次結果解除。

## 事先預測（對錯都記）
依 11-05 的單位成本估：把分解次數降到 FEBio 的比例（372／1430）並消除被丟掉的增量，約 3 倍；要到 5 倍還得把每次組裝＋分解的成本降一半以上。預測：p062 完成的機率 70 %；速度比 ≥ 5 的機率 35 %，最可能落在 2–4 倍。

## 不可以用來說的話
- 不能說 gpufe「已驗證」或「可用來排名」：V22 只量速度與完成，R04 維持。
- 不能把黏死檔的速度比套到真實摩擦檔。
- 不能把共用 GPU、不同日期量到的時間差 20 % 以內說成快或慢。
- 沒完成的 run 不報速度比。

## 輸出
`results/gpufe_verify/v2/v22_speed_p062_tied.json`（覆寫前把 11-05 的檔另存為 `v22_speed_p062_tied_20261105.json`）、`v22_speed_p063_tied.json`、`v22_speed_p014_tied.json`、`GPUFE_V22_CONCLUSION_AUDIT.md`。
