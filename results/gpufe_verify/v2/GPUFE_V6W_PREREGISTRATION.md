> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V6W

Written: 2026-12-23 12:08 (+0800). **This file was written and committed before any computation that produces a conclusion was run.**

## Question and why we ask it
Plan item V6 (a stopping condition) is stuck in the load window: the tolerance ladder in the early hours of 2026-12-23 read 2.9 to 144 times the bound, but a repeat run of the same setting alone differs by 4.3 to 7.6 times, so the ladder cannot be read. Three possible causes are mixed together: the difference between repeat runs, the path of increments after a cut, and the stopping condition itself.
**Question: in the two dynamic steps of design p014 (t 3 to 4), starting from the same saved state, following the same list of increments, with deterministic switched on, does the tolerance ladder of rule E (÷10 against ÷100) converge to within the V6 bound?**
Picture: walk the same road, with the same paces, several times, and change only "how careful one must be to count as arrived". First confirm that the same way of walking, done twice, gives footprints that overlap completely (the gate), then look at how much two increasingly careful walks differ.
Basis: on 2026-12-23 11:3x the PI chose option A (甲) for pending item 83 (4 hours of GPU, wall-clock time, one work session); this is step 1 of it. This one only decides where step 2 goes and does not move the status of V6 (one design, and it is a design that was used in development).

## Data and construction (fixed in advance)
**Deck (input file)**: platform `human_study/al_v2/pilot_mu03rN/p014/w_extension/case.feb` (sha256 d37ebd14a5a5d833c3ce74f888080481631df8e9ce9e048ce8bfaa78b25f5f56).
**Starting state**: `results/gpufe_verify/v2/runs/dev_v6h_p014_a/snap_t3.pt` (sha256 2b5e4731f1536d401e555fbcbafcf203cacd6ca77f5e25883f1e628a94dc4a82; the state that the development computation `dev_v6h_p014_a` computed up to t 3 with rule E, the original tolerance and without deterministic). Every leg starts from this file.
**Rule E**: `res_abs=0 cycle_accept=3.1e-5 friction_anchor="return_map_law"`, the rest uses the solver defaults.
**List of increments** (the same for every leg): the first increment keeps the size of the deck (t 3 to 3.05), then every 0.0125 up to t 3.5, and every 0.025 from t 3.5 to 4, 56 increments in total. Reason (development launches before the registration, see below): when the first increment is reduced to 0.0125 or less it does not converge; with a list of 0.025 and the original tolerance, t 3.1 and 3.2 were cut.
**Every leg also gets** `max_newton=240` (default 60) and `balance=1`: the iteration limit is relaxed in order to have fewer cuts (the development launch `dev_v6w_probeC` used 120, and at the original tolerance one increment used up to 114 iterations), and the stopping check is unchanged; this is a setting for diagnosis and is not part of rule E.
**Legs** (name = `v6w_reg_<腿>`, through `gpufe/verify/regrun.sh`, each name is run only once):
- `d1`: rule E, original tolerance (dtol 1e-3, etol 1e-2), deterministic on.
- `g`: the settings are exactly the same as d1, and it stops once it has computed up to t 3.15 (`stop_at=3.15`). It is the gate: a repeat run of a deterministic computation must overlap. Only the first 9 increments are run, to save time (one complete leg is estimated at 19 to 32 minutes); this segment is where the swinging is largest and the iterations are most numerous.
- `t10`: same as d1, dtol 1e-4, etol 1e-3. `t100`: dtol 1e-5, etol 1e-4.
- `n1`, `n2`: same as d1, but without deterministic (the two are identical).
- `fn`: same as n1, but keeps the shipped floor of 0.05 N (`res_abs=0` is not given).
- `hn`: same as n1, with the list of increments halved after the first increment (every 0.00625 up to t 3.5, then every 0.0125).
- Read-out `v6w_reg_read` (`gpufe/verify/v06w_window_read.py v6w_reg`).
**Cards and threads**: the deterministic legs are on GPU 2 (measured by the development launches before the registration: this kind of computation needs 22.2 GB of GPU memory; on GPU 0 another account occupies 20 GB, only 20.8 GB is left, and it runs out of memory at launch; GPU 2 has 24 GB left). The four legs without deterministic (`n1`, `n2`, `fn`, `hn`) are on GPU 0 and run at the same time as the GPU 2 lane. Each lane has 2 threads and registers its own placeholder in the shared scheduler (`hold_gpufe_v6`, `hold_gpufe_v6b`; while both run at the same time, all 32 threads of the account are registered). On GPU 2 there is a service of another account (occupying 16.9 GB): a separate guard program is started, and as soon as the GPU memory of that service exceeds 17,400 MiB it stops my computation.
**Lanes**: `gpufe/verify/v06_block_lane.sh w <本檔> v6w_reg <標記資料夾> <期限> 2400 <輸入檔> <起始狀態> d1 g t10 t100` (GPU 2, the read-out waits for the other lane to end) and `… 1800 … n1 n2 fn hn` (GPU 0, `V06_NO_READ=1`). Each computation is wrapped in `timeout` (40 minutes for the GPU 2 legs, 30 minutes for the GPU 0 legs). Deadline: no new leg is started after 2026-12-23 13:15.
**Change of the time allocation (recorded as it is, before any registered computation)**: before the run started I wrote in the resume checkpoint of the platform that "no new leg is opened after 1 hour 15 minutes from the start of the work session (13:02)". The development launches measured that one deterministic leg takes 19 to 32 minutes, and four of them do not fit before 13:02, so I shortened the gate to `g` and changed the deadline to 13:15; the rule that step 3 starts at 13:47 at the latest is unchanged.
**Development launches before the registration** (none of them is a verdict, and their numbers do not enter the conclusion of this one): `dev_v6w_smoke` (GPU 0, out of memory at launch); `dev_v6w_smoke2` (GPU 2, deterministic, first increment of the list 0.0125: still not converged after 6 cuts, residual 0.34 N); `dev_v6w_probeA` (the same list, without deterministic: did not converge either, so deterministic is not the cause); `dev_v6w_probeB` (first increment 0.05, then 0.025, original tolerance: t 3.1 and 3.2 were each cut once, 8 to 42 iterations per increment); `dev_v6w_probeC` (the list of increments of this one plus `max_newton=120`, without deterministic, computed up to t 3.34 and stopped by me: no cut, 4 to 114 iterations per increment).
**Things already seen before the registration** (from the development launches above and the development report of the early hours of today; they are not conclusions of this one): in the step from t 3 to 3.5 the upper vertebra (C3) swings back and forth, and FEBio's own records have this swing too; the amplitude of the swing in gpufe and the slip of this step clearly change with the increment size (slip at t 3.25: 0.0335 mm with increment 0.05, 0.0361 mm with 0.025, 0.0572 mm with 0.0125). So `hn` against `n1` is expected to be far above 1.

## Read-out (fixed in advance)
Slip = mean displacement of the record nodes of the cage − mean displacement of the record nodes of the C4 endplate (a vector, in millimetres).
Ratio = |difference of the slip of two computations| ÷ (0.1 % × max(|slip of the reference one|, 0.031 mm)), taking the maximum over the times common to both on the list. This is the V6 bound.
Range: "whole" = all times on the list; "window" = from the start of the first load window (t 3.5) onwards.
"Clean range": a pair of computations is read only up to the last time on the list before "the first cut in either of the two"; before that, both use the same increments.
**Verdict** (the read-out program is the only judge):
- "cannot be judged (無法判定)": any of d1, g, t10, t100 has no report or did not finish; the gate does not pass (the ratio of g against d1 up to t 3.15 is > 0.01, or one of them was cut before that); t10 against t100 is ≤ 1 in the readable range but was not read up to t 4 (truncated by a cut).
- "fail (不通過)": the gate passes, and the ratio of t10 against t100 in the clean range is > 1 (whole or window).
- "pass (通過)": the gate passes, t10 against t100 is read over the whole segment up to t 4, and the ratio is ≤ 1.
Reported only, not part of the verdict: d1 against t10 (is the original tolerance enough), n1 against n2 and n1 against d1 (difference between repeat runs without deterministic), fn against n1 (the effect of the 0.05 N floor, with n1 against n2 as the noise floor), hn against n1 (the effect of the increment size, with the same noise floor), and for every leg the cuts, the number of iterations, the largest accepted residual and the overall force balance.
**Meaning for step 2** (already written into the resume checkpoint of the platform before the run started): fail → the stopping condition of the dynamic steps is one of the causes, and step 2 is "an option that adds a residual check to the dynamic steps (off by default)"; pass and d1 against t10 > 1 → the tolerance of the deck is too loose in the dynamic steps, and the candidate is the dynamic-step tolerance ÷10; pass and d1 against t10 ≤ 1 → the stopping condition is not the cause of the earlier 2.9 to 144, the cause lies in the path of increments after a cut or in the difference between repeat runs (told apart by n1 against n2 and hn against n1), and the problem of increments belongs to V8.
**Mapping to the status of the plan item**: whatever the verdict is, V6 stays `OPEN`.

## Checks of the measure (seven gates)
**V1 Dimension**: the ratio is millimetre ÷ millimetre, dimensionless; the same kind of quantity as the question (slip difference at the same time against the V6 bound).
**V2 Null non-degeneracy**: the ratio is not always 0: the development ladder read 2.9 to 144, and the repeat runs read 4.3 to 7.6; all three verdicts of the read-out program have been produced in tests on modified copies (two identical ones → gate passes, pass; a planted difference of 2e-4 mm → fail; a planted cut → cannot be judged; g with 1e-6 mm added → gate does not pass; g without an end record → cannot be judged).
**V3 Null shape**: not applicable (this is not a statistical test). The denominator has a lower limit of 0.031 mm and will not degenerate.
**V4 Reachability**: the gate 0.01 can be reached: repeated deterministic computations were identical bit for bit in V7 and in today's anchor check. Whether "pass" can be reached is not known, and that is exactly what is being asked.
**V5 Comparability**: the same starting state file, the same list of increments, the same deck; a pair is compared only within the clean range.
**V6 Composite score**: not applicable.
**V7 Scale contrast**: a difference known to be detectable: the development ladder of 2.9 to 144 times the bound is 3 to 144 times the threshold 1; the gate 0.01 is more than two orders of magnitude smaller than the difference between repeat runs measured in development (4.3 and above).

## Gates and criteria (if the control fails, the result is void, we end early and do not look at the main result)
- Gate: the ratio of g against d1 up to t 3.15 is ≤ 0.01, and neither of the two has a cut before that. If it does not pass, it is "cannot be judged", and the other numbers are only listed and not interpreted. The gate covers only the first 9 increments: the repeatability after that relies on the property that "a deterministic computation is determined bit for bit" (the registration of V7), and this one does not measure it separately.
- The exit code of every name is recorded in the lane log; a leg cut off by `timeout` counts as not finished.
- `dirty_gpufe` in the provenance record will be true (`gpufe/verify/v17g_hold_restart.py` of another work line).
- During the registered computation no file in gpufe/ is changed.
- The launch preflight (`preflight`) is run by `regrun.sh` on every program, and if it does not pass, the program is not run.

## Background consistency (whom this prediction must agree with)
- results/gpufe_verify/v2/v20_window_dev_v6h_w_t1_p014.json: consistent. The same starting state, original tolerance, without deterministic, automatic increments: 30 increments, 1 cut, accepted residual up to 0.97 N; this one switches to a fixed list.
- results/gpufe_verify/v2/v20_window_dev_v6h_w_t100_p014.json: consistent. That ÷100 run was cut at t 3.075; the list of this one is finer than that, it may still be cut, so there is the "clean range" rule.
- results/gpufe_verify/VERIFICATION.md: consistent. The V6 row states that the ladder of the window cannot tell the cause; this one only answers "whether the ladder converges under fixed increments and repeatable computations".

## Predictions made in advance (right or wrong, both recorded)
1. The gate passes: the ratio of g against d1 is 0 (identical bit for bit). Confidence eight in ten; if it does not pass, the most likely reason is that one of them was cut.
2. At least one of t10 and t100 is cut between t 3.05 and 3.5 (confidence five in ten), in which case t10 against t100 is not read up to t 4.
3. In the readable range, the chance that t10 against t100 is ≤ 1 is about six in ten: in the development computations, at the few time points where the increments were the same, the original tolerance against ÷10 differed by only 0.3 to 1 times the bound. d1 against t10 is around 1.
4. n1 against n2 > 1 (the difference between two runs without deterministic exceeds the bound): confidence seven in ten.
5. fn against n1 is of the same order of magnitude as n1 against n2 (the effect of the floor cannot be told apart).
6. hn against n1 is far above 1 (tens to hundreds of times).

## What must not be said
- Do not say that V6 passes or fails: one design, used in development; this one only decides the next step.
- Do not extend to other designs, the flexion window or other starting states.
- Do not turn "pass" into "the answer of the window converges with respect to the increment size": for the increment size there is only one leg that does not enter the verdict (hn).
- Do not say gpufe is verified or can be used for ranking and verdicts; restriction R04 and the capability labels do not change.
- `max_newton=240` and the fixed list are not shipped settings: the numbers of this one must not be taken as the behaviour of the shipped settings.

## Output
- `results/gpufe_verify/v2/v20_window_v6w_reg_{d1,g,t10,t100,n1,n2,fn,hn}.json`, `results/gpufe_verify/v2/v06w_window_read_v6w_reg.json`
- Run folders `results/gpufe_verify/v2/runs/v6w_reg_*/`; log files `results/gpufe_verify/v2/logs/v6w_reg_*`
- Conclusion audit `results/gpufe_verify/v2/GPUFE_V6W_CONCLUSION_AUDIT.md`

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V6W 的預先註冊

寫成時間：2026-12-23 12:08 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
計畫項目 V6（一條停止條件）在負載窗口卡住：2026-12-23 凌晨的容差階梯讀到 2.9 到 144 倍界限，但同一個設定重跑就差 4.3 到 7.6 倍，所以階梯讀不出來。三個可能原因混在一起：重跑差異、切步之後的增量路徑、停止條件本身。
**問題：在設計 p014 的兩個動態步（t 3 到 4），從同一個存檔狀態出發、照同一張增量表、打開 deterministic，規則 E 的容差階梯（÷10 對 ÷100）收不收斂到 V6 的界限內？**
直覺圖像：同一條路、同樣的步伐走幾次，只換「多仔細才算走到」。先確認同樣的走法走兩次腳印完全重疊（閘門），再看越來越仔細的兩次差多少。
依據：負責人 2026-12-23 11:3x 對待決第 83 題選甲（GPU 4 小時、牆上時間、一個工作段）；這是其中第 1 步。這一份只決定第 2 步往哪裡走，不移動 V6 的狀態（一個設計，而且是開發用過的設計）。

## 資料與構築（事先寫死）
**輸入檔**：平台 `human_study/al_v2/pilot_mu03rN/p014/w_extension/case.feb`（sha256 d37ebd14a5a5d833c3ce74f888080481631df8e9ce9e048ce8bfaa78b25f5f56）。
**起始狀態**：`results/gpufe_verify/v2/runs/dev_v6h_p014_a/snap_t3.pt`（sha256 2b5e4731f1536d401e555fbcbafcf203cacd6ca77f5e25883f1e628a94dc4a82；開發運算 `dev_v6h_p014_a` 用規則 E、原始容差、沒開 deterministic 算到 t 3 的狀態）。每一條腿都從這個檔出發。
**規則 E**：`res_abs=0 cycle_accept=3.1e-5 friction_anchor="return_map_law"`，其餘用求解器預設。
**增量表**（每條腿相同）：第一個增量維持輸入檔的大小（t 3 到 3.05），之後到 t 3.5 每 0.0125，t 3.5 到 4 每 0.025，共 56 個增量。原因（註冊前的開發啟動，見下）：第一個增量縮到 0.0125 以下就不收斂；0.025 的表在原始容差下 t 3.1 與 3.2 被切步。
**每條腿另加** `max_newton=240`（預設 60）與 `balance=1`：迭代上限放寬是為了少切步（開發啟動 `dev_v6w_probeC` 用 120，在原始容差下一個增量用到 114 次），停止檢查不變；這是診斷用的設定，不是規則 E 的一部分。
**腿**（名字 = `v6w_reg_<腿>`，經 `gpufe/verify/regrun.sh`，每個名字只跑一次）：
- `d1`：規則 E、原始容差（dtol 1e-3、etol 1e-2）、deterministic 開。
- `g`：設定與 d1 完全相同，算到 t 3.15 就停（`stop_at=3.15`）。它是閘門：deterministic 的運算重跑要重疊。只跑前 9 個增量是為了省時間（一條完整的腿估 19 到 32 分鐘）；這一段是擺動最大、迭代最多的地方。
- `t10`：同 d1，dtol 1e-4、etol 1e-3。`t100`：dtol 1e-5、etol 1e-4。
- `n1`、`n2`：同 d1，但不開 deterministic（兩條相同）。
- `fn`：同 n1，但保留出廠的 0.05 N 下限（不給 `res_abs=0`）。
- `hn`：同 n1，增量表在第一個增量之後減半（到 t 3.5 每 0.00625，之後每 0.0125）。
- 讀出 `v6w_reg_read`（`gpufe/verify/v06w_window_read.py v6w_reg`）。
**卡與執行緒**：deterministic 的腿在 GPU 2（註冊前的開發啟動量到：這種運算要 22.2 GB 顯存；GPU 0 被別的帳號占 20 GB，只剩 20.8 GB，啟動即記憶體不足；GPU 2 剩 24 GB）。不開 deterministic 的四條腿（`n1`、`n2`、`fn`、`hn`）在 GPU 0，與 GPU 2 的跑道同時跑。每條跑道 2 個執行緒，各在共用排程器登記佔位（`hold_gpufe_v6`、`hold_gpufe_v6b`；兩條同時跑的時候帳號的 32 個執行緒全部被登記）。GPU 2 上有別的帳號的服務（占 16.9 GB）：另開一個看守程式，那個服務的顯存一旦超過 17,400 MiB 就停掉我的運算。
**跑道**：`gpufe/verify/v06_block_lane.sh w <本檔> v6w_reg <標記資料夾> <期限> 2400 <輸入檔> <起始狀態> d1 g t10 t100`（GPU 2，等另一條跑道結束才讀出）與 `… 1800 … n1 n2 fn hn`（GPU 0，`V06_NO_READ=1`）。每個運算外面包 `timeout`（GPU 2 的腿 40 分鐘，GPU 0 的腿 30 分鐘）。期限：2026-12-23 13:15 之後不再開始新的腿。
**時間分配的更動（照實記，在任何註冊運算之前）**：開跑前我在平台的接續檢查點寫的是「工作段開始 1 小時 15 分（13:02）之後不開新的腿」。開發啟動量到一條 deterministic 的腿要 19 到 32 分鐘，四條排不進 13:02，所以把閘門縮短成 `g`，並把期限改成 13:15；第 3 步最晚 13:47 開始的規定不變。
**註冊前的開發啟動**（都不是判定，數字不進本份的結論）：`dev_v6w_smoke`（GPU 0，啟動即記憶體不足）；`dev_v6w_smoke2`（GPU 2，deterministic，表的第一個增量 0.0125：切 6 次仍不收斂，殘差 0.34 N）；`dev_v6w_probeA`（同一張表、不開 deterministic：一樣不收斂，所以不是 deterministic 造成的）；`dev_v6w_probeB`（第一個增量 0.05、之後 0.025，原始容差：t 3.1 與 3.2 各切一次，每個增量 8 到 42 次迭代）；`dev_v6w_probeC`（本份的增量表加 `max_newton=120`，不開 deterministic，算到 t 3.34 由我停掉：沒有切步，每個增量 4 到 114 次迭代）。
**註冊前已經看到的事**（來自上面的開發啟動與今天凌晨的開發報告，不是本份的結論）：t 3 到 3.5 這一步裡上方椎體（C3）會來回擺動，FEBio 自己的紀錄也有這個擺動；gpufe 的擺動幅度與這一步的滑移明顯隨增量大小改變（t 3.25 的滑移：增量 0.05 是 0.0335 mm、0.025 是 0.0361 mm、0.0125 是 0.0572 mm）。所以 `hn` 對 `n1` 預期遠大於 1。

## 讀數（事先寫死）
滑移 = 籠子紀錄節點的平均位移 − C4 終板紀錄節點的平均位移（向量，毫米）。
比值 = |兩次運算的滑移差| ÷（0.1 % × max(|參考那一次的滑移|, 0.031 mm)），取表上共有時間的最大值。這是 V6 的界限。
範圍：「whole」= 表上所有時間；「window」= 第一個負載窗口開始（t 3.5）之後。
「乾淨範圍」：一對運算只讀到「兩者之中第一次切步」之前的最後一個表上時間；在那之前兩者用的增量相同。
**判定**（讀出程式是唯一的裁判）：
- 「無法判定」：d1、g、t10、t100 任何一條沒有報告或沒有算完；閘門不過（g 對 d1 到 t 3.15 的比值 > 0.01，或其中一條在那之前被切步）；t10 對 t100 在讀得到的範圍內 ≤ 1 但沒有讀到 t 4（被切步截短）。
- 「不通過」：閘門過，而且 t10 對 t100 在乾淨範圍內的比值 > 1（whole 或 window）。
- 「通過」：閘門過、t10 對 t100 整段讀到 t 4、比值 ≤ 1。
只報告、不進判定：d1 對 t10（原始容差夠不夠）、n1 對 n2 與 n1 對 d1（不開 deterministic 的重跑差）、fn 對 n1（0.05 N 下限的效應，噪音底是 n1 對 n2）、hn 對 n1（增量大小的效應，噪音底同上）、每條腿的切步、迭代數、被接受的最大殘差、整體力平衡。
**對第 2 步的意義**（已在開跑前寫進平台的接續檢查點）：不通過 → 動態步的停止條件是原因之一，第 2 步是「動態步加殘差檢查的選項（預設關）」；通過而 d1 對 t10 > 1 → 輸入檔的容差在動態步太鬆，候選是動態步容差 ÷10；通過而 d1 對 t10 ≤ 1 → 停止條件不是先前 2.9 到 144 的原因，原因在切步之後的增量路徑或重跑差（n1 對 n2、hn 對 n1 分辨），增量的問題歸 V8。
**計畫項目狀態的對應**：不論判定是什麼，V6 維持 `OPEN`。

## 尺規驗證（七關）
**V1 量綱**：比值是毫米 ÷ 毫米，無因次；與問題同一種量（同一個時間的滑移差對 V6 的界限）。
**V2 虛無非退化**：比值不恆為 0：開發的階梯讀到 2.9 到 144，重跑讀到 4.3 到 7.6；讀出程式在改造的副本上三種判定都試出來過（兩次相同 → 閘門過、通過；植入 2e-4 mm 的差 → 不通過；植入切步 → 無法判定；g 加 1e-6 mm → 閘門不過；g 沒有結束紀錄 → 無法判定）。
**V3 虛無形狀**：不適用（不是統計檢定）。分母有下限 0.031 mm，不會退化。
**V4 可達性**：閘門 0.01 達得到：deterministic 的重複運算在 V7 與今天的錨點檢查上逐位元相同。「通過」達不達得到不知道，這正是要問的。
**V5 可比性**：同一個起始狀態檔、同一張增量表、同一個輸入檔；一對只在乾淨範圍內比。
**V6 複合分數**：不適用。
**V7 尺度對比**：已知會被偵測的差：開發的階梯 2.9 到 144 倍界限，是門檻 1 的 3 到 144 倍；閘門 0.01 比開發量到的重跑差（4.3 以上）小兩個數量級以上。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 閘門：g 對 d1 到 t 3.15 的比值 ≤ 0.01，而且兩條在那之前都沒有切步。不過就是「無法判定」，其他數字只列出、不解讀。閘門只涵蓋前 9 個增量：之後的重複性靠「deterministic 的運算是逐位元決定的」這個性質（V7 的註冊），本份沒有另外量。
- 每個名字的結束碼記在跑道紀錄；被 `timeout` 砍掉的腿算沒有算完。
- 來源紀錄的 `dirty_gpufe` 會是 true（別條工作線的 `gpufe/verify/v17g_hold_restart.py`）。
- 註冊運算期間不改 gpufe/ 任何檔案。
- 啟動前檢查（`preflight`）由 `regrun.sh` 對每支程式執行，不過就不跑。

## 背景一致性（這個預測要對得上誰）
- results/gpufe_verify/v2/v20_window_dev_v6h_w_t1_p014.json：相容。同一個起始狀態、原始容差、不開 deterministic、自動增量：30 個增量、切 1 次、被接受的殘差到 0.97 N；本份換成固定的表。
- results/gpufe_verify/v2/v20_window_dev_v6h_w_t100_p014.json：相容。÷100 的那一次在 t 3.075 被切步；本份的表比它細，仍可能被切，所以有「乾淨範圍」的規則。
- results/gpufe_verify/VERIFICATION.md：相容。V6 列寫明窗口的階梯讀不出原因；本份只回答「固定增量、可重複的運算下階梯收不收斂」。

## 事先預測（對錯都記）
1. 閘門過：g 對 d1 的比值是 0（逐位元相同）。把握八成；不過的話最可能是其中一條被切步。
2. t10、t100 至少有一條在 t 3.05 到 3.5 之間被切步（把握五成），那樣 t10 對 t100 讀不到 t 4。
3. 在讀得到的範圍內，t10 對 t100 ≤ 1 的機會約六成：開發運算在增量相同的那幾個時間上，原始容差對 ÷10 只差 0.3 到 1 倍界限。d1 對 t10 在 1 上下。
4. n1 對 n2 > 1（不開 deterministic 的兩次差超過界限）：把握七成。
5. fn 對 n1 與 n1 對 n2 同一個量級（分不出下限的效應）。
6. hn 對 n1 遠大於 1（幾十到幾百倍）。

## 不可以用來說的話
- 不能說 V6 通過或不通過：一個設計、開發用過，這一份只決定下一步。
- 不能推到其他設計、屈曲窗口、其他起始狀態。
- 「通過」不能說成「窗口的答案對增量大小收斂」：增量大小只有一條不進判定的腿（hn）。
- 不能說 gpufe 已驗證或可用於排名與判定；限制 R04 與能力標籤不變。
- `max_newton=240` 與固定的表不是出廠設定：這一份的數字不能當成出廠設定的行為。

## 輸出
- `results/gpufe_verify/v2/v20_window_v6w_reg_{d1,g,t10,t100,n1,n2,fn,hn}.json`、`results/gpufe_verify/v2/v06w_window_read_v6w_reg.json`
- 執行資料夾 `results/gpufe_verify/v2/runs/v6w_reg_*/`；紀錄檔 `results/gpufe_verify/v2/logs/v6w_reg_*`
- 結論稽核 `results/gpufe_verify/v2/GPUFE_V6W_CONCLUSION_AUDIT.md`
