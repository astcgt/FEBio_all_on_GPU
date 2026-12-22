> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V2A

Written: 2026-12-23 04:00 (+0800). **This file was written and committed before any computation that produces a conclusion was run.**

## Question and why we ask it
Plan item V2a: **hand the same deformed state that FEBio has computed, untouched, to gpufe: are the element stresses computed by the two the same?**
Picture: two scales weigh the same bag of rice. We do not compare who solves the equations better, only whether "the internal forces that each computes for the same shape" are the same number. This is a direct comparison of the material laws and the kinematics, with no contact, no convergence and no time integration in between.
Why we ask it now: the earlier comparisons used the FEBio plot file (single precision, noise about 2e-3 MPa) and could not resolve a difference of 1e-4. The FEBio log file prints 12 significant digits (`DataRecord.cpp`), which is enough. Item 77 (a) of the project lead (2026-12-22): do V2a now, with a limit of 2 hours of FEBio CPU, 0.5 hours of GPU and one work session.
How the limit is read (the wording in the table that I wrote was not consistent; it is fixed here): "2 hours of FEBio CPU" is read as the run time of the FEBio program on the CPU; the core-hours are reported alongside. The development computations have used 0.19 hours (1.15 core-hours).

## Data and construction (fixed in advance)
**Designs**: `p066/case.feb` and `p146/case.feb` of the platform `human_study/al_v2/pilot_cyc8g56GNdt/` (build copies that have not been run). Selection: the only group of cases whose h24 launch preflight is still valid today is this one (7 designs); take two that the V2a development of gpufe did not use (the development used only `pilot_mu03rN/p014`, a static step). All four steps of this group are dynamic steps, and the cage material blocks are four mixes, 0.25/0.5/0.75/1.0 (the development design had three).
**Copy of the input file** (`v02a_state_forces.py deck`): only three records (node coordinates, six components of the element stress, node reaction forces) and `<output_stride>10</output_stride>` of each step are added. The program checks that "the copy with these two additions removed is byte-for-byte the same as the original file", and does not run if it differs.
**FEBio**: `third_party/FEBio/cbuild_fric/bin/febio4` (the build that the production windows use), `BIOCAGE_STICK_MEMORY=1`, CPU, default linear solver, 4 threads, started only after `wait_quota.sh 4` has waited for free cores, and a placeholder for this lane is registered in the shared scheduler (`hold_v02a_reg`). FEBio is stopped once it has computed up to "the first record after t 2"; at most 45 minutes for each design.
**States**: one record each, the one nearest to t = 1.0, 1.5 and 2.0 (must be within 0.06, and the three must be different).
**gpufe**: `v02a_state_forces.py compare <run> <tag> near=1.0,1.5,2.0 control=all`. The node coordinates printed by FEBio are put into the gpufe model, the first Piola stress is computed with the solver's own material kernel and converted to the Cauchy stress, and for each element the average over the integration points is taken (what the FEBio log file prints is also the average).
**Controls (sensitivity)**: one model is made for each material that owns element blocks, with only one stiffness parameter of that one material multiplied by 1.001; its own blocks must read > 1e-4 in the last state.
**Noise floor**: the change of the stress after the coordinates are perturbed in the 12th significant digit (3 seeds).
**Names** (`gpufe/verify/regrun.sh`, each is run only once): `v02a_reg_p066`, `v02a_reg_p146`, `v02a_reg_read`. Lane `gpufe/verify/v02a_lane.sh`, GPU 0, `OMP_NUM_THREADS=2`.
**Launch command** (tmux `v02a_reg`): `CUDA_VISIBLE_DEVICES=0 V02A_WAIT_FILE=<本工作線開發跑道的結束標記> bash gpufe/verify/v02a_lane.sh results/gpufe_verify/v2/GPUFE_V2A_PREREGISTRATION.md reg <標記資料夾> 4 <平台 repo> p066=<…>/pilot_cyc8g56GNdt/p066/case.feb p146=<…>/pilot_cyc8g56GNdt/p146/case.feb`. FEBio (CPU) can run first while the development lane of this work line is still on GPU 0; the comparison step on the GPU starts only after that development lane has ended (`V02A_WAIT_FILE`).

## Read-out (fixed in advance)
rel = the maximum of |gpufe stress component − FEBio stress component| in one element block ÷ the maximum absolute value of the FEBio stress components of that block.
A block is "judged" in a state = the FEBio stress scale > 0 and the noise floor ≤ 3e-5. The blocks of cortical bone and trabecular bone must be judged in all three states; in the last state every block must be judged.
**Verdict** (the read-out program `v02a_read.py` is the only judge):
- "cannot be computed (算不出)": a report or a state is missing; a required block is not judged; any control does not read > 1e-4 in its own blocks; the check of the input file copy does not pass; FEBio does not reach t 2 within 45 minutes.
- "failed (不通過)": a judged block has rel > 1e-4 in any state.
- "passed (通過)": all judged blocks of the two designs have rel ≤ 1e-4 in the three states.
Reported only, not part of the verdict: the resultant force and resultant moment on the driven rigid bodies against the FEBio records (this group has dynamic steps, the FEBio records contain the inertia terms, and the sum on the gpufe side does not; on the static development design the two differ by 6e-8 to 6e-7).
**Mapping to the status of plan item V2a**: "passed" → `PASSED`, with the proviso written out: "only the element stresses are compared; the assembly of the internal node forces has no independent comparison, and for the resultant force on the rigid bodies there are only the development numbers of one static design". "failed" → `FAILED`. "cannot be computed" → stays `DEV`.

## Checks of the measure (seven gates)
**V1 Dimension**: rel is stress ÷ stress, dimensionless; the same kind of quantity as the question (difference of stress in the same state).
**V2 Null non-degeneracy**: the read-out is not always 0: the development (p014) reads 2.8e-7 to 1.7e-5, the noise floor is 8e-9 to 1e-5; a planted material difference of 0.1 % reads 3.4e-4 to 1.0e-3.
**V3 Null shape**: not applicable (this is not a statistical test). Protection against a degenerate denominator: blocks with a stress scale of 0 or a noise floor > 3e-5 are not judged, and they are listed.
**V4 Reachability**: on the development design all blocks are ≤ 1.7e-5, so the threshold 1e-4 can be reached; the new group has one more cage material block and dynamic steps, and these have not been measured.
**V5 Comparability**: the same set of node coordinates and the same time (the ramp of the pre-strain is determined by the time); both sides are the average over the integration points within the element.
**V6 Composite score**: not applicable.
**V7 Scale contrast**: the controls (0.1 %) read 3.4e-4 to 1.0e-3 in the blocks of every material on the development design, which is 3.4 to 10 times the threshold; the read-outs of the blocks of the other materials do not change.

## Gates and criteria (if the control fails, the result is void, we end early and do not look at the main result)
- The controls are judged by the read-out program; if one cannot be read, it is "cannot be computed". All three verdicts of the read-out program have been produced in tests on modified copies of the development report (change one rel → fail; change one control → not computable; change the noise floor → not computable; one state fewer → not computable).
- `v02a_reg_p066`, `v02a_reg_p146` and `v02a_reg_read` must have exit code 0.
- `dirty_gpufe` in the provenance record will be true (`gpufe/verify/v17g_hold_restart.py` of another work line).
- During the registered computation no file in gpufe/ is changed, and none of my other work is put on GPU 0.
- Deviation in the launch preflight (recorded as it is): h24 checked the original case folder, and it is valid today (`valid()` is true); what I run is the copy with the added output requests, and the copy itself has no h24 record. The development computation (p014, 2026-12-23 02:51 to 03:02) used a case built on November 21; at that time h24 was not cited and no placeholder was registered; that run was development, and its numbers do not enter the verdict.

## Background consistency (whom this prediction must agree with)
- results/gpufe_verify/v2/v02a_dev_p014_all.json: consistent. Development design, three states, 8 blocks, rel 2.8e-7 to 1.7e-5; each of the 6 controls is read only in its own blocks.
- results/gpufe_verify/v2/GPUFE_V3_CONCLUSION_AUDIT.md: consistent. V3 verified the same set of material laws with a single element against the analytical solution; this one is the whole model, in the states of FEBio.
- docs/GPUFE_VERIFICATION_PLAN.md: consistent. The plan says "≤ 1e-4 or the noise floor"; this one uses 1e-4, and the noise floor is used only to decide whether a block is judged.

## Predictions made in advance (right or wrong, both recorded)
1. FEBio of both designs passes t 2 within 45 minutes (the development design took 11.5 minutes with 6 threads; this group has dynamic steps, which have not been measured, and I estimate eight in ten).
2. All controls read > 1e-4 (3e-4 to 1e-3).
3. rel of the bone blocks is below 1e-5; that of the cage blocks is below 5e-5; verdict "passed".
4. Where it may go wrong: the blocks of the new mixing ratios (0.25, 0.75), or a mismatch in the time of the pre-strain ramp in the dynamic steps, would make the cage blocks read a large rel at t 1.0 and 1.5.
5. Resultant force on the rigid bodies (reported only): the relative difference is below 1e-3; if it is larger than 1e-4, I will attribute it to the inertia terms, but this one does not test that attribution.

## What must not be said
- Do not say "the internal forces are the same": only the element stresses were compared; the assembly of the internal node forces and the resultant force on the rigid bodies are not part of the verdict.
- Do not extend to contact force, friction, convergence or time integration: this one does not touch them at all.
- Do not extend to material parameter ranges beyond these two designs, and do not extend to states after t 2 (the release segment and the load window).
- Do not say gpufe is verified or can be used for ranking and verdicts; restriction R04 and the capability labels do not change.

## Output
- `results/gpufe_verify/v2/v02a_reg_p066.json`, `v02a_reg_p146.json`, `v02a_reg_readout.json`
- Run folders `results/gpufe_verify/v2/runs/v02a_reg_p066/`, `v02a_reg_p146/`; log files `results/gpufe_verify/v2/logs/v02a_reg_*`
- Conclusion audit `results/gpufe_verify/v2/GPUFE_V2A_CONCLUSION_AUDIT.md`

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V2A 的預先註冊

寫成時間：2026-12-23 04:00 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
計畫項目 V2a：**把 FEBio 算好的同一個變形狀態原封不動交給 gpufe，兩邊算出的元素應力一樣嗎？**
直覺圖像：兩台磅秤秤同一袋米。不比誰解方程式解得好，只比「同一個形狀，各自算出的內部受力」是不是同一個數。這是材料律與運動學的直接比對，中間沒有接觸、沒有收斂、沒有時間積分。
為什麼現在問：先前的比對用 FEBio 的繪圖檔（單精度，噪音約 2e-3 MPa），分不出 1e-4 的差。FEBio 的紀錄檔印 12 位有效數字（`DataRecord.cpp`），夠用。負責人第 77 題甲（2026-12-22）：現在做 V2a，上限 FEBio CPU 2 小時、GPU 0.5 小時、一個工作段。
上限的讀法（我寫的表格用詞不一致，這裡寫死）：「FEBio CPU 2 小時」讀成 FEBio 程式在 CPU 上的執行時間；核小時另外並列回報。開發運算已用 0.19 小時（1.15 核小時）。

## 資料與構築（事先寫死）
**設計**：平台 `human_study/al_v2/pilot_cyc8g56GNdt/` 的 `p066/case.feb` 與 `p146/case.feb`（沒有跑過的建置副本）。挑法：今天 h24 啟動前檢查仍然有效的案例只有這一組（7 個設計）；取 gpufe 的 V2a 開發沒有用過的兩個（開發只用 `pilot_mu03rN/p014`，靜態步）。這一組四個步驟全部是動態步，籠子材料塊是 0.25／0.5／0.75／1.0 四種混合（開發的設計是三種）。
**輸入檔副本**（`v02a_state_forces.py deck`）：只加三筆紀錄（節點座標、元素應力六個分量、節點反力）與每個步驟的 `<output_stride>10</output_stride>`。程式檢查「副本拿掉這兩處增加之後與原檔逐位元組相同」，不同就不跑。
**FEBio**：`third_party/FEBio/cbuild_fric/bin/febio4`（正式窗口用的那一個建置），`BIOCAGE_STICK_MEMORY=1`，CPU、預設線性求解器、4 個執行緒，經 `wait_quota.sh 4` 等到有空核心才啟動，並在共用排程器登記這條跑道的佔位（`hold_v02a_reg`）。算到「t 2 之後的第一筆紀錄」就停掉 FEBio；每個設計最多 45 分鐘。
**狀態**：離 t = 1.0、1.5、2.0 最近的紀錄各一個（必須在 0.06 之內，三個要不同）。
**gpufe**：`v02a_state_forces.py compare <run> <tag> near=1.0,1.5,2.0 control=all`。把 FEBio 印的節點座標放進 gpufe 的模型，用求解器自己的材料核心算第一 Piola 應力，換成 Cauchy 應力，每個元素取積分點的平均（FEBio 紀錄檔印的也是平均）。
**對照（靈敏度）**：每一種擁有元素塊的材料各做一個模型，只把那一種材料的一個剛度參數乘上 1.001；它自己的塊在最後一個狀態必須讀到 > 1e-4。
**噪音底**：座標在第 12 位有效數字擾動（3 個種子）後應力的變化。
**名字**（`gpufe/verify/regrun.sh`，每個只跑一次）：`v02a_reg_p066`、`v02a_reg_p146`、`v02a_reg_read`。跑道 `gpufe/verify/v02a_lane.sh`，GPU 0，`OMP_NUM_THREADS=2`。
**啟動指令**（tmux `v02a_reg`）：`CUDA_VISIBLE_DEVICES=0 V02A_WAIT_FILE=<本工作線開發跑道的結束標記> bash gpufe/verify/v02a_lane.sh results/gpufe_verify/v2/GPUFE_V2A_PREREGISTRATION.md reg <標記資料夾> 4 <平台 repo> p066=<…>/pilot_cyc8g56GNdt/p066/case.feb p146=<…>/pilot_cyc8g56GNdt/p146/case.feb`。FEBio（CPU）可以在本工作線的開發跑道還在 GPU 0 上時先跑；GPU 上的比對步驟要等那條開發跑道結束才開始（`V02A_WAIT_FILE`）。

## 讀數（事先寫死）
rel = 一個元素塊裡 |gpufe 應力分量 − FEBio 應力分量| 的最大值 ÷ 該塊 FEBio 應力分量絕對值的最大值。
一個塊在一個狀態「有判」= FEBio 應力尺度 > 0 而且噪音底 ≤ 3e-5。皮質骨與鬆質骨的塊三個狀態都必須有判；最後一個狀態每一個塊都必須有判。
**判定**（讀出程式 `v02a_read.py` 是唯一的裁判）：
- 「算不出」：缺報告或缺狀態；必要的塊沒判；任何一個對照在自己的塊讀不到 > 1e-4；輸入檔副本檢查不過；FEBio 45 分鐘內沒到 t 2。
- 「不通過」：有判的塊在任何一個狀態 rel > 1e-4。
- 「通過」：兩個設計全部有判的塊、三個狀態 rel ≤ 1e-4。
只報告、不進判定：受驅動剛體上的合力與合力矩對 FEBio 的紀錄（這一組是動態步，FEBio 的紀錄含慣性項，gpufe 這邊的加總不含；開發的靜態設計上兩者差 6e-8 到 6e-7）。
**計畫項目 V2a 狀態的對應**：「通過」→ `PASSED`，但書寫明「只比元素應力；節點內力的組裝沒有獨立比對，剛體合力只有一個靜態設計的開發數字」。「不通過」→ `FAILED`。「算不出」→ 維持 `DEV`。

## 尺規驗證（七關）
**V1 量綱**：rel 是應力 ÷ 應力，無因次；與問題同一種量（同一狀態的應力差）。
**V2 虛無非退化**：讀數不恆為 0：開發（p014）讀到 2.8e-7 到 1.7e-5，噪音底 8e-9 到 1e-5；植入 0.1 % 的材料差讀到 3.4e-4 到 1.0e-3。
**V3 虛無形狀**：不適用（不是統計檢定）。分母退化的保護：應力尺度為 0 或噪音底 > 3e-5 的塊不判，並列出。
**V4 可達性**：開發設計上全部塊 ≤ 1.7e-5，門檻 1e-4 達得到；新的一組多一種籠子材料塊、動態步，沒有量過。
**V5 可比性**：同一組節點座標、同一個時間（預應變的坡度由時間決定）；兩邊都是元素內積分點的平均。
**V6 複合分數**：不適用。
**V7 尺度對比**：對照（0.1 %）在開發設計每一種材料的塊讀到 3.4e-4 到 1.0e-3，是門檻的 3.4 到 10 倍；其他材料的塊讀數不變。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 對照由讀出程式判；讀不到就是「算不出」。讀出程式的三種判定在開發報告的改造副本上都試出來過（改一個 rel → fail；改一個對照 → not computable；改噪音底 → not computable；少一個狀態 → not computable）。
- `v02a_reg_p066`、`v02a_reg_p146`、`v02a_reg_read` 要結束碼 0。
- 來源紀錄的 `dirty_gpufe` 會是 true（別條工作線的 `gpufe/verify/v17g_hold_restart.py`）。
- 註冊運算期間不改 gpufe/ 任何檔案，GPU 0 上不放我自己的其他工作。
- 啟動前檢查的偏離（照實記）：h24 檢查的是原案例資料夾，今天有效（`valid()` 為真）；我跑的是加了輸出要求的副本，副本本身沒有 h24 紀錄。開發運算（p014，2026-12-23 02:51 到 03:02）用的是 11 月 21 日建置的案例，當時沒有引用 h24，也沒有登記佔位；那一次是開發，數字不進判定。

## 背景一致性（這個預測要對得上誰）
- results/gpufe_verify/v2/v02a_dev_p014_all.json：相容。開發設計三個狀態、8 個塊 rel 2.8e-7 到 1.7e-5；6 個對照各自只在自己的塊讀到。
- results/gpufe_verify/v2/GPUFE_V3_CONCLUSION_AUDIT.md：相容。V3 用單一元素對解析解驗過同一批材料律；本份是整個模型、FEBio 的狀態。
- docs/GPUFE_VERIFICATION_PLAN.md：相容。計畫寫「≤ 1e-4 或噪音底」；本份用 1e-4，噪音底只用來決定一個塊判不判。

## 事先預測（對錯都記）
1. 兩個設計的 FEBio 都在 45 分鐘內過 t 2（開發設計 6 個執行緒用了 11.5 分鐘；這一組是動態步，沒有量過，我估八成）。
2. 所有對照都讀到 > 1e-4（3e-4 到 1e-3）。
3. 骨頭的塊 rel 在 1e-5 以下；籠子的塊在 5e-5 以下；判定「通過」。
4. 可能出錯的地方：新的混合比例塊（0.25、0.75）或動態步裡預應變坡度的時間對不上，會讓籠子的塊在 t 1.0、1.5 讀到大的 rel。
5. 剛體合力（只報告）：相對差在 1e-3 以下；若大於 1e-4，我會歸因於慣性項，但這一份不檢驗這個歸因。

## 不可以用來說的話
- 不能說「內力相同」：只比了元素應力；節點內力的組裝與剛體合力不在判定裡。
- 不能推到接觸力、摩擦、收斂、時間積分：這一份完全不碰。
- 不能推到這兩個設計以外的材料參數範圍，也不能推到 t 2 之後（放開段與負載窗口）的狀態。
- 不能說 gpufe 已驗證或可用於排名與判定；限制 R04 與能力標籤不變。

## 輸出
- `results/gpufe_verify/v2/v02a_reg_p066.json`、`v02a_reg_p146.json`、`v02a_reg_readout.json`
- 執行資料夾 `results/gpufe_verify/v2/runs/v02a_reg_p066/`、`v02a_reg_p146/`；紀錄檔 `results/gpufe_verify/v2/logs/v02a_reg_*`
- 結論稽核 `results/gpufe_verify/v2/GPUFE_V2A_CONCLUSION_AUDIT.md`
