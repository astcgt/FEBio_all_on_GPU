> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_HEADROOM

Written: 2026-12-23 14:14 (+0800). **This file was written and committed before any computation that produces a conclusion was run.**

## Question and why we ask it
The PI's idea of 2026-12-22: use a learned model to give Newton's method a good first iterate. Platform pending item 81, option A (甲) (PI, 2026-12-23 11:3x): do not train a model now; first measure again, on the corrected baseline (rule E), "how much a perfect guess can save at most", with a limit of 0.5 GPU hours.
**Question: with rule E, if the first iterate of every increment is the answer itself, does the number of Newton iterations of the dynamic step fall to half or less (a saving of two times or more)?**
Picture: ask a guide who already knows the destination to lead the way. If even with his lead you cannot save half of the walking, it is not worth paying to train a guide who can only guess roughly.
This one measures the upper limit (the guess is completely correct), not the performance of any real predictor.

## Data and construction (fixed in advance)
**Program**: `gpufe/verify/v06e_stall_probe.py mode=headroom` (the solver is not changed, only hooks are used). For every converged increment it solves again from the same starting point, with the first iterate being respectively: `exact` (the accepted state of the baseline itself), `a099` / `a09` / `a05` (starting point + 99 % / 90 % / 50 % of the accepted increment), `extrap` (linear extrapolation of the previous two accepted states, which does not need to know the answer). The option `variants=[…]` solves only the listed kinds (to save time). The iteration limit the program gives to every first iterate = the number of iterations the baseline used in that increment (at least 4).
**Rule E**: `res_abs=0 cycle_accept=3.1e-5 friction_anchor="return_map_law"`; deterministic is not switched on (what is compared is the number of iterations inside the same process: the baseline and the various first iterates start from the same starting point).
**Dynamic step (enters the verdict), the same computation done twice**: names `headroom_reg_wa` and `headroom_reg_wb`. Deck `pilot_mu03rN/p014/w_extension/case.feb`; starting state `results/gpufe_verify/v2/runs/dev_v6h_p014_a/snap_t3.pt` (sha256 2b5e4731…4a82; that computation ran from the beginning to t 3 with rule E, the increments of the deck and the default `max_newton` of 60); the increments of the deck (0.05); `max_newton=240` (the same as GPUFE_V6W); `t_log=3.0`, `t_to=3.5` (the first dynamic step). `wa` uses `variants=["exact","a09","extrap"]`, `wb` uses only `variants=["exact"]` (the verdict needs only `exact`; in this way the two together fit within the limit).
Why twice: GPUFE_V6W measured that in this step two identical computations (without deterministic) differ much in the number of iterations (1302 and 815), and the saving of 2.0 on the old baseline falls exactly on the threshold. If it is done only once, the verdict is like tossing a coin.
**Release step (reported only)**: name `headroom_reg_rel`. Deck `pilot_mu03r/p065/w_extension/case.feb`; starting state `results/gpufe_verify/v2/runs/v6r_reg_p065_base/snap_t2.pt` (the t 2 state left by the registered computation of GPUFE_V6R, rule E + deterministic); the increments of the deck (0.01); `t_log=2.0`, `t_to=2.1` (10 increments); all five first iterates are done; default `max_newton`.
**Read-out**: name `headroom_reg_read`, `gpufe/verify/v06i_headroom_read.py headroom_reg headroom_reg_wa headroom_reg_wb headroom_reg_rel`.
**Card, limit, order**: GPU 0, 2 threads, placeholder `hold_gpufe_v6`, one computation at a time. Order `wa` → `wb` → `rel`. Each computation is wrapped in `timeout`: `wa` 840 seconds, `wb` 540 seconds, `rel` 180 seconds, 1560 seconds in total; together with the stand-in pass before the registration (see below), the whole of item 81 (2) does not exceed 0.5 GPU hours (1800 seconds). Through `gpufe/verify/regrun.sh`, each name is run only once. It starts only after the GPU 2 lane of GPUFE_V6R has ended.
**Stand-in pass (finished before the registration, does not enter the verdict)**: development name `dev_headroom_standin`, 14:12 to 14:13, GPU 0, used 38 seconds (counted into the 0.5 hours; 1762 seconds remain, and the limits of the three registered computations total 1560 seconds). The release step of design p014 (starting state `runs/dev_v6h_fine_p014/snap_t2.pt`, `t_log=2.0`, `t_to=2.03`, 3 increments, rule E, `variants=["exact","extrap"]`). It is not within the two verdict ranges (the dynamic step is another step, and the release step is another design). Three things were confirmed: the new option `variants` works; the report file name is `stall_probe_<名字>.json`, `stop = finished`; the whole process (model building + 3 increments, 37 iterations in total) takes 30 seconds.
One thing seen in the stand-in pass that affects the interpretation: in the first increment (t 2.01, 10 iterations for the baseline) `exact` did not converge within the limit of 10 (the contact state differs from the baseline at 2 and the stick-slip state at 4 nodes); in the other two increments `exact` uses 2 and 3 iterations (baseline 4). That is, "taking the accepted answer as the starting point" does not guarantee that the stop rule accepts it at once. The way the number is computed (a non-converged one is counted with the number of iterations of the baseline) was written in the read-out program before this was seen, and was not changed because of it.
**Source of the times**: the registered computations of GPUFE_V6W, on the same card and also without deterministic, took about 0.54 to 0.60 seconds per iteration; `dev_v6h_p014_a` used about 300 iterations from t 3 to 3.5 (22 increments, with cuts). `wa` is at most 4 times the baseline (about 1200 iterations, about 700 seconds), `wb` at most 2 times. A computation cut off by `timeout` counts as not finished.

## Read-out (fixed in advance)
Saving (for one kind of first iterate) = total iterations of the baseline ÷ total "counted iterations" of that first iterate, over all increments that have that kind of first iterate.
- The first iterate converges within the limit: the iterations it used are counted.
- The first iterate does not converge within the limit (or errors): the iterations of the baseline are counted (its cost is at least this much). So the saving cannot be less than 1, and it is an estimate on the high side (an upper limit).
- The attempts in which the baseline did not converge and the increment was cut are not in the total (the program solves again only for converged increments); the read-out lists the number of such attempts and their iterations. When there are cuts, the "10 increments" become more, and the saving is no longer a strict upper limit; the audit must write this as it is.
**Verdict** (the read-out program is the only judge):
- "cannot be judged (無法判定)": the report of `wa` or `wb` is missing or did not finish; or one of them has fewer than 5 counted `exact` increments; or the two fall on different sides of 2.
- "pass (通過)": the `exact` saving of both is ≥ 2. Meaning: a perfect guess saves at least half in the first dynamic step, and it is worth proposing a small trial with a limit (try first predictions that need no training).
- "not passed (不通過)": both are < 2. Meaning: in this step, under this stop rule, even the upper limit does not save half.
Reported only: `a09`, `extrap` (`wa`); all numbers of the release step; the difference between the states the various first iterates converge to and the baseline; the residual when the baseline was accepted.
**Effect on plan items**: none. This is not one of the 23 verification items.

## Checks of the measure (seven gates)
**V1 Dimension**: iterations ÷ iterations, dimensionless; the same kind of quantity as the question.
**V2 Null non-degeneracy**: the saving is not always 1: in the early hours of today, 2.0 for the dynamic step and 4.5 for the release step were measured on the old baseline (the baseline of that time contained the spurious perturbation of the anchor, and the numbers are not quoted as conclusions). The read-out program was tried on those two old reports: report present → a verdict is given; report missing → cannot be judged.
**V3 Null shape**: not applicable. The denominator is a total number of iterations, at least the number of counted increments (≥ 5).
**V4 Reachability**: 2 times can be reached (it was 2.0 on the old baseline). It is exactly on the threshold, so the verdict needs both runs on the same side.
**V5 Comparability**: the baseline and every first iterate start from the same starting point of the increment (the anchor, velocity and rigid reference are all the same) and use the same stop rule.
**V6 Composite score**: not applicable.
**V7 Scale contrast**: known controls: `a05` (only half of the guess is right) was 1.4 on the old baseline, `exact` was 2.0; the threshold 2 falls within the range between the two that can be told apart.

## Gates and criteria (if the control fails, the result is void, we end early and do not look at the main result)
- The state that the `exact` run converges to should agree with the accepted state of the baseline (the read-out lists the largest difference; it is not 0, because there is still a residual when the baseline is accepted). This difference is only reported.
- The exit codes of the three names are recorded in the log file; one cut off by `timeout` counts as not finished.
- `dirty_gpufe` in the provenance record will be true (`gpufe/verify/v17g_hold_restart.py` of another work line).
- Known before the registration (the registered computation of GPUFE_V6R, read out today at 14:10): in the release step of p065 under rule E + deterministic, the repeat difference is 0 and the tolerance effect is close to 0, but halving the increment changes the slip by up to 50 times the bound. This one measures the number of iterations and is not affected by this; the numbers of the release step are only reported.
- Known before the registration and affecting the interpretation (the registered computation of GPUFE_V6W): in the first dynamic step, two identical computations without deterministic differ by more than 7 times the bound; when the baseline is accepted the residual can reach 0.5 to 1 N. So this one compares only the number of iterations "inside the same process", not the states of the two computations.

## Background consistency (whom this prediction must agree with)
- results/gpufe_verify/v2/GPUFE_V6W_CONCLUSION_AUDIT.md: consistent. That one measured 4 to 240 iterations per increment in the first dynamic step; this one measures, in the same step, "how much can be saved if the guess is right".
- results/gpufe_verify/v2/v06d_release_separation_dev_E_p014.json: consistent. The release step of rule E takes about 4 iterations per increment, close to the lower limit of Newton's method, so the release step is expected not to save two times.
- results/gpufe_verify/VERIFICATION.md: consistent. The V6 row states that the stop rule of the dynamic step has not been decided yet; this one does not change it.

## Predictions made in advance (right or wrong, both recorded)
1. The `exact` saving of the dynamic step is between 1.5 and 3 in both runs; I put the chance that the two fall on the same side of 2 at six in ten, and I have no confidence whether it passes 2.
2. `a09` (nine tenths of the guess right) is below 1.5 in the dynamic step.
3. In the dynamic step, `extrap` does not converge within the limit in more than half of the increments (saving below 1.2).
4. The `exact` saving of the release step is between 1.5 and 4; the baseline takes 3 to 5 iterations per increment.
5. The baseline of the dynamic step has at least one cut.

## What must not be said
- Do not say "a learned model can save N times": `exact` is an upper limit, and no real predictor was tested.
- Do not extend to other designs, other steps, or costs other than the number of iterations (the time of each iteration, the cost of the predictor itself).
- "Not passed" must not be stated as "a good guess is of no use": in this step the baseline is often accepted by the cycle rule (residual 0.5 to 1 N), and that accepted state is not a strictly converged point; having to take some more steps when starting from it is caused by this stop rule. "Not passed" holds only for "this step, rule E".
- Two computations can only describe the repeatability of this one design (p014) and this step; they are not an error range.
- "Pass" is not a decision to do training: it only means that it is worth proposing a small trial with a limit, and whether to do it is the PI's decision.
- Do not say gpufe is verified or can be used for ranking and verdicts; restriction R04 and the capability labels do not change.

## Output
- `results/gpufe_verify/v2/stall_probe_headroom_reg_wa.json`, `results/gpufe_verify/v2/stall_probe_headroom_reg_wb.json`, `results/gpufe_verify/v2/stall_probe_headroom_reg_rel.json`, `results/gpufe_verify/v2/v06i_headroom_read_headroom_reg.json`
- Log files `results/gpufe_verify/v2/logs/headroom_reg_*`
- Conclusion audit `results/gpufe_verify/v2/GPUFE_HEADROOM_CONCLUSION_AUDIT.md`

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_HEADROOM 的預先註冊

寫成時間：2026-12-23 14:14 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
負責人 2026-12-22 的想法：用學習模型給牛頓法一個好的初始猜測。待決第 81 題甲（負責人 2026-12-23 11:3x）：現在不訓練模型，先在修正後的基準（規則 E）上重量一次「完美的猜測最多能省多少」，上限 GPU 0.5 小時。
**問題：用規則 E，如果每個增量的第一個猜測就是答案本身，動態步的牛頓迭代數會不會降到一半以下（省兩倍以上）？**
直覺圖像：請一位已經知道終點的嚮導帶路。如果連他帶路都省不到一半的腳程，就不值得花錢訓練一位只會猜個大概的嚮導。
這一份量的是上限（猜測完全正確），不是任何實際預測器的表現。

## 資料與構築（事先寫死）
**程式**：`gpufe/verify/v06e_stall_probe.py mode=headroom`（不改求解器，只用掛鉤）。對每一個收斂的增量，從同一個起點再解，第一個猜測分別是：`exact`（基準被接受的狀態本身）、`a099`／`a09`／`a05`（起點 + 99 %／90 %／50 % 的被接受增量）、`extrap`（前兩個被接受狀態的線性外插，不需要知道答案）。選項 `variants=[…]` 只解列出的那幾種（省時間）。程式給每一種猜測的迭代上限 = 基準在那個增量用掉的迭代數（至少 4）。
**規則 E**：`res_abs=0 cycle_accept=3.1e-5 friction_anchor="return_map_law"`；不開 deterministic（比的是同一個程序內的迭代數：基準與各種猜測從同一個起點出發）。
**動態步（進判定），同一個運算做兩次**：名字 `headroom_reg_wa` 與 `headroom_reg_wb`。輸入檔 `pilot_mu03rN/p014/w_extension/case.feb`；起始狀態 `results/gpufe_verify/v2/runs/dev_v6h_p014_a/snap_t3.pt`（sha256 2b5e4731…4a82；那一次運算用規則 E、輸入檔的增量、`max_newton` 預設 60 從頭算到 t 3）；輸入檔的增量（0.05）；`max_newton=240`（與 GPUFE_V6W 相同）；`t_log=3.0`、`t_to=3.5`（第一個動態步）。`wa` 用 `variants=["exact","a09","extrap"]`，`wb` 只用 `variants=["exact"]`（判定只需要 `exact`；這樣兩次合計才放得進上限）。
為什麼做兩次：GPUFE_V6W 量到這一步裡兩次相同的運算（不開 deterministic）迭代數差很多（1302 與 815），而舊基準上的倍數 2.0 正好落在門檻上。只做一次的話，判定等於擲硬幣。
**放開段（只報告）**：名字 `headroom_reg_rel`。輸入檔 `pilot_mu03r/p065/w_extension/case.feb`；起始狀態 `results/gpufe_verify/v2/runs/v6r_reg_p065_base/snap_t2.pt`（GPUFE_V6R 的註冊運算留下的 t 2 狀態，規則 E + deterministic）；輸入檔的增量（0.01）；`t_log=2.0`、`t_to=2.1`（10 個增量）；五種猜測全做；`max_newton` 預設。
**讀出**：名字 `headroom_reg_read`，`gpufe/verify/v06i_headroom_read.py headroom_reg headroom_reg_wa headroom_reg_wb headroom_reg_rel`。
**卡、上限、順序**：GPU 0，2 個執行緒，佔位 `hold_gpufe_v6`，一次一個運算。順序 `wa` → `wb` → `rel`。每個運算外面包 `timeout`：`wa` 840 秒、`wb` 540 秒、`rel` 180 秒，合計 1560 秒；加上註冊前的替身試跑（見下），整個第 81 題 (2) 不超過 GPU 0.5 小時（1800 秒）。經 `gpufe/verify/regrun.sh`，每個名字只跑一次。GPU 2 的 GPUFE_V6R 跑道結束之後才開始。
**替身試跑（註冊前已做完，不進判定）**：開發名 `dev_headroom_standin`，14:12 到 14:13，GPU 0，用掉 38 秒（算進 0.5 小時；剩 1762 秒，三個註冊運算的上限合計 1560 秒）。設計 p014 的放開段（起始狀態 `runs/dev_v6h_fine_p014/snap_t2.pt`，`t_log=2.0`、`t_to=2.03`，3 個增量，規則 E，`variants=["exact","extrap"]`）。它不在兩個判定範圍內（動態步是另一個步驟，放開段是另一個設計）。確認了三件事：新選項 `variants` 能用；報告檔名是 `stall_probe_<名字>.json`，`stop = finished`；整個程序（建模 + 3 個增量共 37 次迭代）30 秒。
替身試跑裡看到、會影響解讀的一件事：第一個增量（t 2.01，基準 10 次迭代）的 `exact` 在 10 次的上限內沒有收斂（接觸狀態有 2 個、黏滑狀態有 4 個節點與基準不同）；另外兩個增量 `exact` 用 2 次與 3 次（基準 4 次）。也就是說，「把被接受的答案當起點」不保證馬上被停止條件接受。讀數的算法（沒收斂的算基準的迭代數）在看到這件事之前就寫在讀出程式裡了，沒有因為它而改。
**時間的來源**：GPUFE_V6W 的註冊運算在同一張卡、同樣不開 deterministic，每次迭代約 0.54 到 0.60 秒；`dev_v6h_p014_a` 在 t 3 到 3.5 用了約 300 次迭代（22 個增量，有切步）。`wa` 最多是基準的 4 倍（約 1200 次，約 700 秒），`wb` 最多 2 倍。被 `timeout` 砍掉的運算算沒有算完。

## 讀數（事先寫死）
省的倍數（某一種猜測）= 基準的迭代數總和 ÷ 該猜測「計入的迭代數」總和，範圍是有那一種猜測的全部增量。
- 猜測在上限內收斂：計入它用掉的迭代數。
- 猜測在上限內沒有收斂（或出錯）：計入基準的迭代數（它的成本至少這麼多）。所以倍數不會小於 1，而且是偏高的估計（上限）。
- 基準沒有收斂而切步的那幾次嘗試不在總和裡（程式只對收斂的增量重解）；讀出列出這種嘗試的次數與迭代數。有切步時，「10 個增量」會變多，倍數也不再是嚴格的上限，稽核要照實寫。
**判定**（讀出程式是唯一的裁判）：
- 「無法判定」：`wa` 或 `wb` 的報告缺、沒有算完；或其中一次 `exact` 計入的增量少於 5 個；或兩次落在 2 的不同側。
- 「通過」：兩次的 `exact` 倍數都 ≥ 2。意義：完美的猜測在第一個動態步至少省一半，值得提一個有上限的小試驗（先試不用訓練的預測）。
- 「不通過」：兩次都 < 2。意義：在這一步、這個停止條件下，連上限都省不到一半。
只報告：`a09`、`extrap`（`wa`）；放開段的全部數字；各猜測收斂到的狀態與基準的差；基準被接受時的殘差。
**對計畫項目的影響**：沒有。這不是 23 個驗證項目之一。

## 尺規驗證（七關）
**V1 量綱**：迭代數 ÷ 迭代數，無因次；與問題同一種量。
**V2 虛無非退化**：倍數不恆為 1：今天凌晨在舊基準上量到動態步 2.0、放開段 4.5（那一次的基準含錨點的假擾動，數字不引用為結論）。讀出程式在那兩份舊報告上試過：有報告 → 給出判定；缺報告 → 無法判定。
**V3 虛無形狀**：不適用。分母是迭代數總和，至少是計入的增量數（≥ 5）。
**V4 可達性**：2 倍達得到（舊基準上是 2.0）。它正好在門檻上，所以判定要兩次都在同一側。
**V5 可比性**：基準與每一種猜測從同一個增量起點出發（錨點、速度、剛體參考都相同），用同一條停止條件。
**V6 複合分數**：不適用。
**V7 尺度對比**：已知的對照：`a05`（只猜對一半）在舊基準上是 1.4，`exact` 是 2.0；門檻 2 落在兩者之間可以分辨的範圍。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- `exact` 那一次收斂到的狀態要與基準的被接受狀態一致（讀出列出最大差；它不是 0，因為基準被接受時還有殘差）。這個差只報告。
- 三個名字的結束碼記在紀錄檔；被 `timeout` 砍掉算沒有算完。
- 來源紀錄的 `dirty_gpufe` 會是 true（別條工作線的 `gpufe/verify/v17g_hold_restart.py`）。
- 註冊前已知的事（GPUFE_V6R 的註冊運算，今天 14:10 讀出）：p065 的放開段在規則 E + deterministic 下，重跑差 0、容差效應接近 0，但增量減半會讓滑移改變到界限的 50 倍。本份量的是迭代數，不受這件事影響；放開段的數字只報告。
- 註冊前已知而且會影響解讀的事（GPUFE_V6W 的註冊運算）：第一個動態步裡，不開 deterministic 的兩次相同運算差到界限的 7 倍以上；基準被接受時殘差可以到 0.5 到 1 N。所以這一份只比「同一個程序內」的迭代數，不比兩次運算之間的狀態。

## 背景一致性（這個預測要對得上誰）
- results/gpufe_verify/v2/GPUFE_V6W_CONCLUSION_AUDIT.md：相容。那一份量到第一個動態步每個增量 4 到 240 次迭代；本份在同一步量「猜對了能省多少」。
- results/gpufe_verify/v2/v06d_release_separation_dev_E_p014.json：相容。規則 E 的放開段每個增量約 4 次迭代，接近牛頓法的下限，所以放開段預期省不到兩倍。
- results/gpufe_verify/VERIFICATION.md：相容。V6 列寫明動態步的停止條件還沒有定；本份不改變它。

## 事先預測（對錯都記）
1. 動態步 `exact` 的倍數兩次都在 1.5 到 3 之間；兩次落在 2 的同一側的機會我估六成，過不過 2 沒有把握。
2. `a09`（猜對九成）在動態步低於 1.5。
3. `extrap` 在動態步有一半以上的增量在上限內不收斂（倍數低於 1.2）。
4. 放開段 `exact` 的倍數在 1.5 到 4 之間；基準每個增量 3 到 5 次。
5. 動態步的基準至少有一次切步。

## 不可以用來說的話
- 不能說「學習模型可以省 N 倍」：`exact` 是上限，沒有任何實際的預測器被測。
- 不能推到其他設計、其他步驟、迭代數以外的成本（每次迭代的時間、預測器本身的成本）。
- 「不通過」不能說成「好的猜測沒有用」：基準在這一步常常是靠循環規則被接受的（殘差 0.5 到 1 N），那個被接受的狀態不是嚴格的收斂點，從它出發還要再走幾步是這條停止條件造成的。「不通過」只對「這一步、規則 E」成立。
- 兩次運算只能說明這一個設計（p014）、這一步的重複性，不是誤差範圍。
- 「通過」不是做訓練的決定：它只表示值得提一個有上限的小試驗，做不做是負責人的決定。
- 不能說 gpufe 已驗證或可用於排名與判定；限制 R04 與能力標籤不變。

## 輸出
- `results/gpufe_verify/v2/stall_probe_headroom_reg_wa.json`、`results/gpufe_verify/v2/stall_probe_headroom_reg_wb.json`、`results/gpufe_verify/v2/stall_probe_headroom_reg_rel.json`、`results/gpufe_verify/v2/v06i_headroom_read_headroom_reg.json`
- 紀錄檔 `results/gpufe_verify/v2/logs/headroom_reg_*`
- 結論稽核 `results/gpufe_verify/v2/GPUFE_HEADROOM_CONCLUSION_AUDIT.md`
