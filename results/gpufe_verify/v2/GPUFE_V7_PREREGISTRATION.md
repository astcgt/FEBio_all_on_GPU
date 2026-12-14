> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V7

Written: 2026-12-14 05:44 (+0800). **This file was finished and committed before any computation that produces a conclusion was run.**

## Question and why we ask
Item V7 of the verification plan (reproducibility): the same input, computed twice on the same GPU and once on another GPU, must give results that agree to 1e-6.
Current state: this does not hold with the default settings. With the same input computed twice, stick case p063 differs by 1.2e-4 mm, and friction case p038 extension differs by 0.003 mm (the two computations of the first V19 registration). The cause was found during development: when the GPU sums a large number of values, the order is different each time, so the last digit differs. The linear solver does the same. The stopping condition then magnifies this difference into a different iteration count.
Analogy: give the same stack of invoices to two people and ask each to add it up once. If they start with different invoices, the last cent may differ. That one-cent difference then decides whether to do one more reconciliation, and the later results drift further apart.
This registration asks two things:
- Main question: with the new option `deterministic=true` (fixed summation order, linear solver in reproducible mode), does the same input give results that agree to 1e-6 when recomputed? Two runs on the same GPU and one run on another GPU of the same model.
- Side record: how large is the difference with the default settings (option off)? Read it from the two computations that were already registered and run. No new computation is added.

## Data and construction (fixed in advance)
- Code: `gpufe/` at commit `b162cbf` (option `deterministic` in `newton.py`, `verify/v20_window.py`, `verify/v07_repeat.py`). Each command runs once through `gpufe/verify/regrun.sh`, with 2 CPU threads and the environment variable `CUBLAS_WORKSPACE_CONFIG=:4096:8`. FEBio is not run.
- Two cases (development used only stick p062 and friction p014):
  - T: `human_study/al_v2/physio_fix/p063_gpu3` (stick, full run, six directions).
  - F: `human_study/al_v2/pilot_mu03rN/p038/w_extension` (friction, full run: insertion, release, preload, extension).
- Computations (all other options are defaults, including the absolute floor of 0.05 N):
  - `v20_window.py <T> 3000 v07_T_a deterministic=true` and `... v07_T_b deterministic=true`, on GPU 0;
  - `... v07_T_c deterministic=true`, on another GPU: at launch time, the first of GPU 3, 4, 5, 6 with utilisation <= 25 % and free memory >= 20 GB (same model, A100 40 GB). If none of the four qualifies, the run is not made and that cell is written as "not decidable".
  - `v20_window.py <F> 6000 v07_F_a deterministic=true` and `... v07_F_b deterministic=true`, on GPU 0. The friction case does not change GPU (each run takes about 20 minutes and about 22 GB of memory; we do not take other people's cards).
- Read-outs: `v07_repeat.py v07_T v07_T_a v07_T_b v07_T_c` and `v07_repeat.py v07_F v07_F_a v07_F_b`.
- Side record: `v07_repeat.py v07_T_default v19c_T_plot v19c_T_noplot` and `v07_repeat.py v07_F_default v19c_F1_plot v19c_F1_noplot` (computations of the first V19 registration; the V19 added registration confirmed that the output code does not change the solver state, so these two pairs are "same input, computed twice with default settings").
- New labels `v07_*`. The registered computations of V19, V21 and V22 are not rerun. Speed is recorded only, not judged.

## Read-outs (fixed in advance)
- For each pair (the first computation against each other computation): the increment times are the same; for each increment, the maximum absolute difference of the C3 position (mm) and rotation vector (rad), the mean displacement of the cage nodes, and the mean displacement of the C4 endplate nodes (mm).
- Also recorded: whether the iteration count of each increment is the same, whether it is bit-for-bit identical, and the maximum difference of the C3 reaction force and moment (recorded only).
- Threshold: maximum absolute difference <= 1e-6 (mm or rad), the value written in plan item V7.

## Yardstick check (seven gates)
**V1 Dimension**: the read-out is the difference of the same quantity between two computations (mm, rad), and the question asks exactly "how much does the recomputation differ". The plan gives no unit for the threshold 1e-6; here we take it as an absolute value (mm, rad). The slip amounts used for verdicts are between 0.01 and 1 mm, so an absolute 1e-6 mm is stricter than or equal to a relative 1e-6.
**V2 Null non-degenerate**: the two default-setting pairs are known to differ (1.2e-4 mm, 0.003 mm), so this comparison is not "always identical".
**V3 Null shape**: this is not a statistical test. There is no distribution and no denominator.
**V4 Reachability**: reachable. During development, two runs of stick p062 (two pairs) and one pair of friction p014 (two runs, 244 increments, 1436 iterations) were bit-for-bit identical. The plan defines the threshold.
**V5 Comparability**: for each pair, the input file hash and the solver options must be the same (the read-out program checks this). Only "which run" or "which GPU" differs.
**V6 Composite score**: not applicable.
**V7 Scale contrast**: control as in plan section 2, item 4: moving one number of the second computation by 2e-6 (2 times the threshold) must be judged fail (不通過); moving it by 5e-7 (half the threshold) must not add a fail.

## Gates and criteria (if the control fails, the result is void: end early and do not look at the main result)
- Gate: if `regrun.sh` refuses to run, the run does not count as run. If the control does not behave as expected, that case is void (write "not decidable"). If a computation stops because the shared GPU has too little free memory, write "fail, cause: shared GPU" and do not rerun.
- T passes: both pairs, a against b and a against c, pass (all runs finished, same input and options, same increment times, maximum difference <= 1e-6), and the control behaves as expected. If the run on another GPU did not finish, write only "same GPU passes, other GPU not decidable".
- F passes: the pair a against b passes, and the control behaves as expected.
- Overall verdict (main question): write "pass" only if both T and F pass.
- Rule for the V7 status (fixed in advance): if this registration passes, V7 is recorded as "partial": reproducible with the option on, not reproducible with the default settings. Whether to make the option the default is pending item 52 (it affects the V22 speed verdict). Until the PI decides, it is not counted in the number of passed items. If this registration fails, V7 stays not passed.
- The threshold 1e-6 and the control quantities are frozen before the run.

## Background consistency (what this prediction must agree with)
- `docs/GPUFE_VERIFICATION_PLAN.md`: consistent. The wording of V7, "same input, same GPU twice, another GPU once, <= 1e-6", is used as written. The plan does not require it to hold with the default settings; this point is listed as pending.
- `results/gpufe_verify/v2/v07_repeat_dev_det.json`: consistent. Development result: stick p062, two runs with the option on, bit-for-bit identical.
- `results/gpufe_verify/v2/v07_repeat_dev_p014_det.json`: consistent. Development result: friction p014 full run, two runs with the option on, bit-for-bit identical.
- `results/gpufe_verify/v2/v07_repeat_dev_default.json`: consistent. One pair with default settings differs by 1.2e-4 mm and fails; the side record of this registration is expected to be the same.
- `results/gpufe_verify/v2/GPUFE_V19S_CONCLUSION_AUDIT.md`: consistent. The output code does not change the solver state, so the two V19 computations (output on / off) can be taken as "default settings computed twice".
- `results/gpufe_verify/v2/GPUFE_V22_CONCLUSION_AUDIT.md`: open. The V22 speed was measured with the default settings. With the option on, stick p062 takes 154 seconds against 103 seconds with defaults (development values). If the option becomes the default, V22 must be registered again. This registration does not change the V22 verdict.
- `human_study/DECISIONS.md`: consistent. Restriction R04 stays.

## Predictions in advance (record right and wrong)
- T: a against b bit-for-bit identical: 92 %.
- T: a against c (other GPU) passes: 80 %. The library only guarantees identical results for GPUs of the "same architecture"; all seven are the same model, so identical results are expected, but this has not been tried.
- F: a against b passes: 85 %. Most likely failure: not enough free memory on the shared GPU (this mode needs about 22 GB).
- Overall verdict pass: 68 %.
- Both default-setting pairs of the side record fail: 97 %.

## What cannot be claimed
- We cannot say that the gpufe default settings are reproducible: with the default settings the difference is of the order of 1e-4 to 1e-3 mm.
- We cannot say that the results are identical on a different GPU model or a different library version: only another card of the same model was tried, and only for the stick case.
- We cannot say that "reproducible" means "correct": two runs that give the same numbers do not show that the numbers agree with FEBio or with an analytic solution (that is V20, V21 and the various gates).
- We cannot use the wall-clock time of this registration to judge speed (V22).
- We cannot say that gpufe is verified or usable for ranking and verdicts: R04 stays.

## Output
`results/gpufe_verify/v2/v20_window_v07_{T_a,T_b,T_c,F_a,F_b}.json`, `v07_repeat_v07_{T,F,T_default,F_default}.json`, `logs/regrun_*`; audit `results/gpufe_verify/v2/GPUFE_V7_CONCLUSION_AUDIT.md`.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V7 的預先註冊

寫成時間：2026-12-14 05:44 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
驗證計畫第 V7 項（可重現）：同一份輸入在同一張 GPU 算兩次、換一張 GPU 算一次，結果要相同到 1e-6。
現況：預設設定下不成立。同一份輸入算兩次，黏死 p063 差到 1.2e-4 mm，摩擦 p038 後伸差到 0.003 mm（V19 第一次註冊的兩組計算）。原因已在開發時查到：GPU 把大量數字加總時每次順序不同，最後一位數不同；線性求解器也一樣；停止條件再把這個差放大成迭代次數不同。
比喻：同一疊發票請兩個人各加一次，先加哪一張不同，尾數就可能差一分錢；差一分錢再決定要不要多對一次帳，後面就越差越多。
本次問兩件事：
- 主要問題：打開新選項 `deterministic=true`（固定加總順序，線性求解器用可重現模式）之後，同一份輸入重算，結果相同到 1e-6 嗎？同一張 GPU 兩次、另一張同型號 GPU 一次。
- 附帶紀錄：預設設定（選項關）重算的差有多大？用已經註冊跑過的兩組計算讀，不新增計算。

## 資料與構築（事先寫死）
- 程式：commit `b162cbf` 的 `gpufe/`（`newton.py` 的選項 `deterministic`、`verify/v20_window.py`、`verify/v07_repeat.py`）。每個指令經 `gpufe/verify/regrun.sh` 跑一次，CPU 執行緒 2，環境變數 `CUBLAS_WORKSPACE_CONFIG=:4096:8`。不跑 FEBio。
- 兩個案例（開發只用黏死 p062 與摩擦 p014）：
  - T：`human_study/al_v2/physio_fix/p063_gpu3`（黏死，整段，六個方向）。
  - F：`human_study/al_v2/pilot_mu03rN/p038/w_extension`（摩擦，整段：插入、釋放、預載、後伸）。
- 計算（其他選項都是預設值，含 0.05 N 的絕對下限）：
  - `v20_window.py <T> 3000 v07_T_a deterministic=true`、`... v07_T_b deterministic=true`，GPU 0；
  - `... v07_T_c deterministic=true`，換一張 GPU：啟動當下 GPU 3、4、5、6 裡第一張使用率 ≤ 25 %、空閒顯存 ≥ 20 GB 的（同型號 A100 40 GB）。四張都不符合就不跑，那一格寫「無法判定」。
  - `v20_window.py <F> 6000 v07_F_a deterministic=true`、`... v07_F_b deterministic=true`，GPU 0。摩擦案例不換 GPU（每次約 20 分鐘、約 22 GB 顯存，不去佔別人的卡）。
- 讀數：`v07_repeat.py v07_T v07_T_a v07_T_b v07_T_c`、`v07_repeat.py v07_F v07_F_a v07_F_b`。
- 附帶紀錄：`v07_repeat.py v07_T_default v19c_T_plot v19c_T_noplot`、`v07_repeat.py v07_F_default v19c_F1_plot v19c_F1_noplot`（V19 第一次註冊的計算；V19 追加註冊已確認輸出程式不改動求解器狀態，所以這兩組就是「同輸入、預設設定算兩次」）。
- 新標籤 `v07_*`；V19、V21、V22 的已註冊計算不重跑。速度只記錄，不評定。

## 讀數（事先寫死）
- 每一對（第一次計算對其他每一次）：增量時刻相同；每個增量的 C3 位置（mm）與旋轉向量（rad）、cage 節點平均位移、C4 終板節點平均位移（mm）的最大絕對差。
- 另外記：每個增量的迭代次數是否相同、是否逐位元相同、C3 反力與反力矩的最大差（只記錄）。
- 門檻：最大絕對差 ≤ 1e-6（mm 或 rad），計畫 V7 所寫的數值。

## 尺規驗證（七關）
**V1 量綱**：讀數是兩次計算同一個量的差（mm、rad），問題問的就是「重算差多少」。門檻 1e-6 在計畫裡沒有寫單位；這裡取絕對值（mm、rad）。判定用的滑移量在 0.01 到 1 mm 之間，所以絕對 1e-6 mm 比相對 1e-6 更嚴或相當。
**V2 虛無非退化**：預設設定的兩組已知有差（1.2e-4 mm、0.003 mm），所以這個比較不是「永遠相同」。
**V3 虛無形狀**：不是統計檢定，沒有分布，沒有分母。
**V4 可達性**：可達。開發時黏死 p062 兩組（各兩次）與摩擦 p014 一組（兩次，244 個增量、1436 次迭代）都逐位元相同。門檻由計畫界定。
**V5 可比性**：每一對的輸入檔雜湊與求解器選項必須相同（讀數程式檢查）；只差「第幾次算」或「哪一張 GPU」。
**V6 複合分數**：不適用。
**V7 尺度對比**：對照照計畫第 2 節第 4 條：把第二次計算的一個數字移動 2e-6（門檻的 2 倍）必須被判不通過；移動 5e-7（門檻的一半）不可以多判一個不通過。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 閘門：`regrun.sh` 拒跑就不算跑過；對照不如預期，該案例作廢（寫「無法判定」）。計算因為共用 GPU 的顯存不足而停，寫「不通過，原因是共用 GPU」，不重跑。
- T 通過：a 對 b、a 對 c 兩對都通過（都跑完、輸入與選項相同、增量時刻相同、最大差 ≤ 1e-6），對照如預期。換 GPU 那一次沒跑成時，只能寫「同一張 GPU 通過，換 GPU 無法判定」。
- F 通過：a 對 b 通過，對照如預期。
- 總判定（主要問題）：T 與 F 都通過才寫「通過」。
- 對 V7 狀態的規則（事先寫死）：本次通過，V7 記為「部分」：打開選項時可重現，預設設定不可重現。要不要把選項改成預設是待決事項第 52 項（牽涉 V22 的速度判定），PI 決定之前不算進通過的項目數。本次不通過，V7 維持未通過。
- 門檻 1e-6 與對照量在跑之前凍結。

## 背景一致性（這個預測要對得上誰）
- `docs/GPUFE_VERIFICATION_PLAN.md`：相容。V7 的寫法「同輸入同 GPU 兩次、換 GPU 一次，≤ 1e-6」照用；計畫沒有規定要在預設設定下成立，這一點列為待決。
- `results/gpufe_verify/v2/v07_repeat_dev_det.json`：相容。開發結果：黏死 p062 打開選項兩次，逐位元相同。
- `results/gpufe_verify/v2/v07_repeat_dev_p014_det.json`：相容。開發結果：摩擦 p014 整段打開選項兩次，逐位元相同。
- `results/gpufe_verify/v2/v07_repeat_dev_default.json`：相容。預設設定的一組差 1.2e-4 mm，不通過；本次的附帶紀錄預期相同。
- `results/gpufe_verify/v2/GPUFE_V19S_CONCLUSION_AUDIT.md`：相容。輸出程式不改動求解器狀態，所以 V19 的開／不開兩次計算可以當作「預設設定算兩次」。
- `results/gpufe_verify/v2/GPUFE_V22_CONCLUSION_AUDIT.md`：待定。V22 的速度是預設設定量的。打開選項後黏死 p062 是 154 秒對預設 103 秒（開發值）；選項若成為預設，V22 要重新註冊。本次不改 V22 的判定。
- `human_study/DECISIONS.md`：相容。限制 R04 維持。

## 事先預測（對錯都記）
- T 的 a 對 b 逐位元相同：92 %。
- T 的 a 對 c（換 GPU）通過：80 %。函式庫只保證「相同架構」的 GPU 結果相同；七張都是同型號，預期相同，但沒有試過。
- F 的 a 對 b 通過：85 %。最可能出錯：共用 GPU 顯存不足（這個模式約需 22 GB）。
- 總判定通過：68 %。
- 附帶紀錄的兩組預設設定都不通過：97 %。

## 不可以用來說的話
- 不能說 gpufe 預設設定可重現：預設設定的差是 1e-4 到 1e-3 mm 量級。
- 不能說換到不同型號的 GPU 或不同版本的函式庫結果相同：只試同型號的另一張卡，而且只試黏死案例。
- 不能說「可重現」等於「正確」：兩次算出相同的數字，不代表數字與 FEBio 或解析解一致（那是 V20、V21 與各關卡）。
- 不能用本次的牆鐘時間評定速度（V22）。
- 不能說 gpufe 已驗證或可用於排名與判定：R04 維持。

## 輸出
`results/gpufe_verify/v2/v20_window_v07_{T_a,T_b,T_c,F_a,F_b}.json`、`v07_repeat_v07_{T,F,T_default,F_default}.json`、`logs/regrun_*`；稽核 `results/gpufe_verify/v2/GPUFE_V7_CONCLUSION_AUDIT.md`。
