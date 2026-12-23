> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V6R

Written: 2026-12-23 12:08 (+0800). **This file was written and committed before any computation that produces a conclusion was run.**

## Question and why we ask it
Plan item V6 (a stopping condition) has been stuck in the static release step: the old anchor rule made every increment start with a residual that does not shrink with the increment. On 2026-12-23, on design p014 (development), rule E (rule C plus `friction_anchor="return_map_law"`) brought all three effects of the release step within 0.03 times the bound. But that is only one development design.
**Question: on designs that gpufe has never computed, are the three effects (repeat run, increment size, tolerance) of the release step (t 2 to 3) with rule E all within the V6 bound, and can the computations be completed?**
Picture: a newly built brake works well on one car on the test track; now take three cars that have never been driven, drive the same road four times with each (twice as it is, once with the pace halved, once with the pace halved and more careful as well), and see how much the stopping positions differ.
Basis: on 2026-12-23 11:3x the PI chose option A (甲) for pending item 83; this is step 3 of it (the registration of the release step). Additional condition (05:30 supplement to item 83): this registration must switch deterministic on.

## Data and construction (fixed in advance)
**Rule for the list of designs** (fixed before any candidate design was solved by gpufe): the group `human_study/al_v2/pilot_mu03r/` of the platform (its parameters are the same as those of the group `pilot_mu03rN` of the development design p014, and differ only in `window_max_ups`, a FEBio window setting; the steps, increments, tolerances and the friction coefficient 0.3 are all the same). Candidates = those in this group whose deck (input file) content (sha256) is not equal to the deck of any design that gpufe has computed (compared against both groups, `pilot_mu03r` and `pilot_mu03rN`; "computed" = the design id appears in any report, log file, lane or registration of gpufe). There are 19 different decks in total. In ascending order of design id, the first three are taken as official designs, and the next two as alternates.
- Official: p051 (sha256 39d981c5…b9c4; the same deck as p075), p060 (f571b2a9…4e1c; the same deck as p072), p065 (39670aa4…894a).
- Alternates (in order, started only if there is still time before the lane deadline): p067 (a5e00177…b3d7), p076 (42c4909d…4623).
- Only checks without solving were done beforehand: the FEBio window computations of the five designs all ended normally (last line of `case.log`); the parameters were compared item by item. There was no gpufe solve at all.
**Deck (input file)**: `<那一組>/<設計>/w_extension/case.feb` (the complete deck that starts from t 0).
**Rule E**: `res_abs=0 cycle_accept=3.1e-5 friction_anchor="return_map_law"`, the rest uses the solver defaults; every computation has `deterministic=true`.
**Five computations for each design** (name = `v6r_reg_<設計>_<腿>`, through `gpufe/verify/regrun.sh`, each name is run only once):
- `base`: computes from t 0 to t 2 (end of insertion), saves the state `snap_t2.pt`, then stops (`stop_at=2`).
- `c1`, `c2`: compute from that state up to t 3, with the increment (0.01) and tolerance of the deck. The settings of the two are exactly the same.
- `fine`: as above, with a list of increments of 0.005 (`time_points`, 199 points).
- `tight`: same as fine, tolerance ÷10 (dtol 1e-4, etol 1e-3).
- At the end, the read-out `v6r_reg_read` (`gpufe/verify/v06r_release_read.py v6r_reg <設計…>`).
**Cards and threads**: GPU 2 (a deterministic computation needs about 22 GB of GPU memory, which does not fit on GPU 0; see the registration of GPUFE_V6W); 2 threads; placeholder `hold_gpufe_v6` in the shared scheduler; the guard program is the same as for V6W.
**Lane**: `gpufe/verify/v06_block_lane.sh r <本檔> v6r_reg <標記資料夾> <期限> 1500 <那一組的路徑> p051 p060 p065 p067 p076`. Each computation is wrapped in `timeout 1500` (25 minutes). Deadline: no new design is started after 3 hours 20 minutes from the start of the work session of item 83 (2026-12-23 15:07); the work session ends at 15:47, a computation still running then is stopped by me, and that design is not counted (不計).
**How an unfinished computation is counted**: stopped by the solver (still not converged after 6 cuts) → the design is "fail (不通過)". Cut off by the time limit, or another error (for example not enough GPU memory) → the design is "not counted".

## Read-out (fixed in advance)
Slip = mean displacement of the record nodes of the cage − mean displacement of the record nodes of the C4 endplate (a vector, in millimetres).
Ratio = |difference of the slip of two computations| ÷ (0.1 % × max(|slip of the reference one|, 0.031 mm)), taking the maximum over the common times within (2, 3].
- Repeat run = c2 against c1. Increment effect = fine against c1. Tolerance effect = fine against tight.
A design "passes (通過)" = all five computations reach the stop time, and all three ratios are ≤ 1.
**Verdict** (the read-out program is the only judge):
- "fail": any counted design has a ratio > 1, or has a computation stopped by the solver.
- "pass": there is no failing design, and the number of passing designs is ≥ 3.
- "cannot be judged (無法判定)": all other cases (fewer than 3 counted designs).
**Mapping to the status of the plan item**: "pass" → the release step of V6 has registered evidence, and V6 stays `OPEN` (there is no rule for the load window yet; and apart from the five gates rule E has not yet run a whole deck on these designs). "fail" → V6 stays `OPEN`, and rule E does not hold in the release step. "cannot be judged" → unchanged.

## Checks of the measure (seven gates)
**V1 Dimension**: the ratio is millimetre ÷ millimetre, dimensionless; the same kind of quantity as the question.
**V2 Null non-degeneracy**: the ratio is not always 0: the old rule read 0.2, 11.2, 1.4 on p014; rule E read 0.03, 0.03, 0.01. All three outcomes of the read-out program have been produced in tests on modified copies of the development report (as it is → the design passes; one leg changed to "not converged" → fail; one leg without an end record → not counted).
**V3 Null shape**: not applicable. The denominator has a lower limit of 0.031 mm.
**V4 Reachability**: on p014 the three ratios are 0.01 to 0.03, so the threshold 1 can be reached.
**V5 Comparability**: the four legs of the same design start from the same t 2 state file; fine and tight use the same list of increments; c1 and fine are compared at times that are integer multiples of 0.01.
**V6 Composite score**: not applicable.
**V7 Scale contrast**: an effect known to be detectable: the increment effect of the old rule, 11.2 times the bound, is 11 times the threshold; rule E on p014 is 0.03 times the threshold.

## Gates and criteria (if the control fails, the result is void, we end early and do not look at the main result)
- c2 against c1 (identical settings, deterministic on) is expected to be 0; it is itself one of the three ratios, and if it is > 1, that design fails.
- The exit code of every name is recorded in the lane log.
- `dirty_gpufe` in the provenance record will be true (`gpufe/verify/v17g_hold_restart.py` of another work line).
- During the registered computation no file in gpufe/ is changed.
- Difference from development (recorded as it is): the development numbers of p014 came from four computations that each started from t 0, without deterministic; in this one the four legs share one t 2 state, with deterministic on. So the "repeat run" of this one does not include the repeat-run difference of the insertion step.

## Background consistency (whom this prediction must agree with)
- results/gpufe_verify/v2/v06d_release_separation_dev_E_p014.json: consistent. The three ratios on p014 are 0.03, 0.03, 0.01; this one asks the same thing with different designs.
- results/gpufe_verify/v2/v06d_release_separation_dev_p014.json: consistent. The old rule gave 0.2, 11.2, 1.4 in the release step and got stuck with fine increments; if this one reads a large increment effect, it means that the new option did not remove that artefact on the new designs.
- results/gpufe_verify/VERIFICATION.md: consistent. The V6 row states that rule E "has not yet been verified on designs that have not been seen".

## Predictions made in advance (right or wrong, both recorded)
1. All five computations of the three official designs can be completed (confidence seven in ten; the risk is in the insertion step, as among other designs rule E has been computed only on p026, p038, p079).
2. c2 against c1 is 0 (deterministic).
3. The increment effect and the tolerance effect are both < 0.2; verdict "pass" (confidence six in ten).
4. Where it may go wrong: the "interleave" kind of cage material arrangement (p051, p060) has not been touched in development; if the leg with fine increments gets stuck at the tail of the release step (the flaw of the old rule), the design will fail.

## What must not be said
- Do not say that V6 passes: this one covers only the release step.
- Do not extend to the load window, flexion, friction coefficients other than 0.3, or decks outside this group.
- Do not turn "pass" into "rule E can be used as the default": the default is not changed, that is a decision of the PI (item 63).
- Do not say gpufe is verified or can be used for ranking and verdicts; restriction R04 and the capability labels do not change.

## Output
- `results/gpufe_verify/v2/v20_window_v6r_reg_<設計>_{base,c1,c2,fine,tight}.json`, `results/gpufe_verify/v2/v06r_release_read_v6r_reg.json`
- Run folders `results/gpufe_verify/v2/runs/v6r_reg_*/`; log files `results/gpufe_verify/v2/logs/v6r_reg_*`
- Conclusion audit `results/gpufe_verify/v2/GPUFE_V6R_CONCLUSION_AUDIT.md`

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V6R 的預先註冊

寫成時間：2026-12-23 12:08 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
計畫項目 V6（一條停止條件）在靜態的放開段卡住過：舊的錨點規則讓每個增量開頭帶一個不隨增量縮小的殘差。2026-12-23 在設計 p014（開發）上，規則 E（規則 C 加 `friction_anchor="return_map_law"`）讓放開段三種效應都在界限的 0.03 倍以內。但那只是一個開發設計。
**問題：在 gpufe 從來沒有算過的設計上，規則 E 的放開段（t 2 到 3）三種效應（重跑、增量大小、容差）是不是都在 V6 的界限內，而且算得完？**
直覺圖像：新做的煞車在試車場的一台車上很好用；現在換三台沒開過的車，同樣的路各走四趟（照原樣走兩次、步伐減半、步伐減半又更仔細），看停下來的位置差多少。
依據：負責人 2026-12-23 11:3x 對待決第 83 題選甲；這是其中第 3 步（放開段的註冊）。補充條件（第 83 題 05:30 補充）：這個註冊要打開 deterministic。

## 資料與構築（事先寫死）
**設計名單的規則**（在任何一個候選設計被 gpufe 求解之前寫死）：平台 `human_study/al_v2/pilot_mu03r/` 這一組（與開發設計 p014 的那一組 `pilot_mu03rN` 參數相同，只差 `window_max_ups` 這個 FEBio 窗口設定；步驟、增量、容差、摩擦係數 0.3 都相同）。候選 = 這一組裡輸入檔內容（sha256）不等於任何一個 gpufe 算過的設計的輸入檔者（比對了 `pilot_mu03r` 與 `pilot_mu03rN` 兩組；「算過」= 設計編號出現在 gpufe 的任何報告、紀錄檔、跑道或註冊裡）。共 19 個不同的輸入檔。照設計編號由小到大取前三個當正式設計，接著兩個當候補。
- 正式：p051（sha256 39d981c5…b9c4；與 p075 同一個輸入檔）、p060（f571b2a9…4e1c；與 p072 同一個輸入檔）、p065（39670aa4…894a）。
- 候補（照順序，只有在跑道期限之前還有時間才開始）：p067（a5e00177…b3d7）、p076（42c4909d…4623）。
- 事前只做過不求解的檢查：五個設計的 FEBio 窗口運算都是正常結束（`case.log` 最後一行）；參數逐項比對。沒有任何 gpufe 求解。
**輸入檔**：`<那一組>/<設計>/w_extension/case.feb`（從 t 0 開始的完整輸入檔）。
**規則 E**：`res_abs=0 cycle_accept=3.1e-5 friction_anchor="return_map_law"`，其餘用求解器預設；每個運算 `deterministic=true`。
**每個設計五個運算**（名字 = `v6r_reg_<設計>_<腿>`，經 `gpufe/verify/regrun.sh`，每個名字只跑一次）：
- `base`：從 t 0 算到 t 2（置入結束），存下狀態 `snap_t2.pt`，然後停（`stop_at=2`）。
- `c1`、`c2`：從那個狀態算到 t 3，輸入檔的增量（0.01）與容差。兩條設定完全相同。
- `fine`：同上，增量表 0.005（`time_points`，199 個點）。
- `tight`：同 fine，容差 ÷10（dtol 1e-4、etol 1e-3）。
- 最後讀出 `v6r_reg_read`（`gpufe/verify/v06r_release_read.py v6r_reg <設計…>`）。
**卡與執行緒**：GPU 2（deterministic 的運算要約 22 GB 顯存，GPU 0 放不下；見 GPUFE_V6W 的註冊）；2 個執行緒；共用排程器佔位 `hold_gpufe_v6`；看守程式同 V6W。
**跑道**：`gpufe/verify/v06_block_lane.sh r <本檔> v6r_reg <標記資料夾> <期限> 1500 <那一組的路徑> p051 p060 p065 p067 p076`。每個運算外面包 `timeout 1500`（25 分鐘）。期限：第 83 題工作段開始後 3 小時 20 分（2026-12-23 15:07）之後不開始新的設計；工作段在 15:47 結束，那時還在跑的運算由我停掉，該設計不計。
**沒算完的運算怎麼算**：被求解器停下（切 6 次仍不收斂）→ 該設計「不通過」。被時間上限砍掉、或其他錯誤（例如顯存不足）→ 該設計「不計」。

## 讀數（事先寫死）
滑移 = 籠子紀錄節點的平均位移 − C4 終板紀錄節點的平均位移（向量，毫米）。
比值 = |兩次運算的滑移差| ÷（0.1 % × max(|參考那一次的滑移|, 0.031 mm)），取 (2, 3] 內共有時間的最大值。
- 重跑 = c2 對 c1。增量效應 = fine 對 c1。容差效應 = fine 對 tight。
一個設計「通過」= 五個運算都到停止時間，而且三個比值都 ≤ 1。
**判定**（讀出程式是唯一的裁判）：
- 「不通過」：任何一個計入的設計有比值 > 1，或有運算被求解器停下。
- 「通過」：沒有不通過的設計，而且通過的設計 ≥ 3 個。
- 「無法判定」：其他情形（計入的設計不到 3 個）。
**計畫項目狀態的對應**：「通過」→ V6 的放開段有註冊的證據，V6 仍然 `OPEN`（負載窗口還沒有規則；規則 E 也還沒有在這些設計上過五個關卡以外的整段運算）。「不通過」→ V6 維持 `OPEN`，規則 E 在放開段不成立。「無法判定」→ 不變。

## 尺規驗證（七關）
**V1 量綱**：比值是毫米 ÷ 毫米，無因次；與問題同一種量。
**V2 虛無非退化**：比值不恆為 0：舊規則在 p014 讀到 0.2、11.2、1.4；規則 E 讀到 0.03、0.03、0.01。讀出程式在開發報告的改造副本上三種結果都試出來過（照原樣 → 設計通過；一條腿改成「不收斂」→ 不通過；一條腿沒有結束紀錄 → 不計）。
**V3 虛無形狀**：不適用。分母有下限 0.031 mm。
**V4 可達性**：p014 上三個比值 0.01 到 0.03，門檻 1 達得到。
**V5 可比性**：同一個設計的四條腿從同一個 t 2 狀態檔出發；fine 與 tight 用同一張增量表；c1 與 fine 在 0.01 的整數倍時間上比。
**V6 複合分數**：不適用。
**V7 尺度對比**：已知會被偵測的效應：舊規則的增量效應 11.2 倍界限，是門檻的 11 倍；規則 E 在 p014 是門檻的 0.03 倍。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- c2 對 c1（設定相同、deterministic 開）預期是 0；它本身就是三個比值之一，> 1 就是該設計不通過。
- 每個名字的結束碼記在跑道紀錄。
- 來源紀錄的 `dirty_gpufe` 會是 true（別條工作線的 `gpufe/verify/v17g_hold_restart.py`）。
- 註冊運算期間不改 gpufe/ 任何檔案。
- 與開發的差別（照實記）：p014 的開發數字來自四次各自從 t 0 起跑、沒開 deterministic 的運算；本份四條腿共用一個 t 2 狀態、deterministic 開。所以本份的「重跑」不含置入段的重跑差。

## 背景一致性（這個預測要對得上誰）
- results/gpufe_verify/v2/v06d_release_separation_dev_E_p014.json：相容。p014 上三個比值 0.03、0.03、0.01；本份問同一件事、換設計。
- results/gpufe_verify/v2/v06d_release_separation_dev_p014.json：相容。舊規則在放開段 0.2、11.2、1.4 而且細增量卡住；本份如果讀到大的增量效應，表示新選項沒有在新設計上消除那個假象。
- results/gpufe_verify/VERIFICATION.md：相容。V6 列寫明規則 E「還沒有在沒看過的設計上驗證」。

## 事先預測（對錯都記）
1. 三個正式設計的五個運算都算得完（把握七成；風險在置入段，規則 E 在別的設計上只算過 p026、p038、p079）。
2. c2 對 c1 是 0（deterministic）。
3. 增量效應與容差效應都 < 0.2；判定「通過」（把握六成）。
4. 可能出錯的地方：「interleave」這種籠子材料排法（p051、p060）開發沒有碰過；細增量那一條在放開段尾端卡住（舊規則的毛病）會讓設計不通過。

## 不可以用來說的話
- 不能說 V6 通過：這一份只管放開段。
- 不能推到負載窗口、屈曲、摩擦係數 0.3 以外、這一組以外的輸入檔。
- 「通過」不能說成「規則 E 可以當預設」：預設不改，那是負責人的決定（第 63 題）。
- 不能說 gpufe 已驗證或可用於排名與判定；限制 R04 與能力標籤不變。

## 輸出
- `results/gpufe_verify/v2/v20_window_v6r_reg_<設計>_{base,c1,c2,fine,tight}.json`、`results/gpufe_verify/v2/v06r_release_read_v6r_reg.json`
- 執行資料夾 `results/gpufe_verify/v2/runs/v6r_reg_*/`；紀錄檔 `results/gpufe_verify/v2/logs/v6r_reg_*`
- 結論稽核 `results/gpufe_verify/v2/GPUFE_V6R_CONCLUSION_AUDIT.md`
