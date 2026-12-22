> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V1D

Written: 2026-12-22 09:13 (+0800). **This file was written and committed before any computation that produces a conclusion was run.**

## Question and why we ask it
The part of plan item V1 (reading the file does not silently drop anything) that is not yet done: "stage switching test (lc16, lc17, ramp force, cage_hold release, tied+sliding active at the same time)", and "nodes against FEBio" (the echo has no node coordinates and element connectivity, so GPUFE_V1B did not compare them). This registration does three things in one go: stage switching, a formal record of the tag audit on all input files, and the mesh against the output file of FEBio. Stage switching first. One input file is divided into many steps (distraction, insertion, release, loading, rotation), and each step changes a set of supports, forces and contact settings. What is checked this time: when gpufe reaches each increment, are the settings that are actually switched on in its hands the settings that the input file requires at that moment.
Intuitive picture: a play has a cue sheet (the input file). This time we do not judge how well the play is acted (the equations are not solved); we only stand in the wings and look, at each cue point, whether the one who should be on stage is the one on stage: which supports are holding, which contact is switched on, how strong, what the friction coefficient is, how large the force on the rigid body is, and to what fraction the pre-strain is applied.
Why we ask: the two existing checks (tag audit, echo comparison) look at "was the value read correctly" and cannot see "was the value used at the right time". For example, the node set `cage_hold` that fixes the cage should be active only in the release step; if it stays into the later loading steps, the cage cannot slip out, and the slip-out verdict will be wrong.

## Data and construction (fixed in advance)
Program `gpufe/verify/v01d_stage_switch.py` (the version of commit fc1e889; `v01f_mesh_plot.py` is in the same commit, `v01_reader_audit.py` is the version at HEAD). GPU 0 is used to build the model and do the contact search; no equations are solved.
Method: the real driver `NewtonSolver.run` goes through all steps and all increments; each increment is intercepted at the first place where the residual is computed (at that time the step settings, boundary values, friction update, rigid body prescription and contact search of the solver itself are all done), the state is recorded, and then this increment is ended as "converged". The expected values are built by the test program itself from the XML (using only ElementTree and numpy, not the file reader of gpufe).
Because no equations are solved, the rigid bodies never leave the prescribed path, and it cannot be seen whether the start point of a "relative prescription" and "a newly fixed degree of freedom stays where it is" are right or wrong. So in the last increment of each step the test **places one known movement**: the translations that are not fixed or prescribed in this step are set to (0.11, −0.07, 0.05) mm; when none of the three rotations of this step is fixed or prescribed, the orientation is set to the rotation vector (0.02, −0.03, 0.04) rad (not placed for rigid bodies with joints). The expected-value side places the same movement.
14 categories are compared at each increment: increment time, dynamic or static, convergence tolerances, the types of the six degrees of freedom of the rigid bodies, the mask of fixed nodes, prescribed node displacement, prescribed rigid body position and orientation, the target value of rigid body forces (ramp type forces: the test places a known "reaction force" in the last increment of each step, and the ramp is expected to go linearly from this value to the value of the input file), rigid body joints, the penalty scale that each contact surface **actually receives** inside the force program (a tied contact must not be called before its activation time), friction coefficient, whether the tied contact has tied, pre-strain gradient, surface loads.
Input: the 27 input files of `results/gpufe_verify/v2/GPUFE_V1D_decks.list`:
- 16 files: lines 4, 11, 18, …, 109 of the GPUFE_V1B list (110 folders) (1 line out of every 7, the rule was set in advance, nothing was picked): 6 friction, 8 tied (tied and sliding contact on the same pair of surfaces), 1 insertion file of the 8-cycle set, 1 `physio_fix`.
- 6 files: load windows of the hold-out designs of `pilot_mu03rN` (p086 extension, p093 flexion, p105 extension, p110 flexion, p125 flexion, p131 extension).
- 3 files: windows in which rigid body joints drive the rotation (`pilot_rel49G/p014` extension and flexion, `pilot_rel49Gd/p014` flexion). Only 4 input files of design p014 have joints; the 4th one (`pilot_rel49Gd/p014` extension) was used in development. These 3 files and the development one are the same design with different input files; they are not independent hold-out designs.
- 2 files: 8-cycle load windows (flexion of `pilot_cyc8g56GNdt/p066_gpu5` and `p110_gpu5`, about 3420 increments each).
Used in development and not in the list: `pilot_mu03rN/p014` extension, `tied_cov_split/p005`, `pilot_g56G/p002`, `pilot_rel49Gd/p014` extension, the insertion file and flexion window of `pilot_cyc8g56GNdt/p036`, the two-block file of gate 1c. Development result: these 7 files all have 0 differences, and all applicable controls are reported (the version without the placed movement `v01d_stage_switch_dev1…dev5.json`; the version with the placed movement `dev6`, `dev7`).
Controls (the same recorded state against a deliberately wrong expectation; each one must report a difference, and only in its own category): penalty scale multiplied by 1.001; friction curve late by one increment; node fixing of one step late by one step; ramp starts from 0; tied late by one increment; the first loaded rigid body degree of freedom written as "prescribed"; relative prescription taken as absolute prescription. A control for which the input file has no corresponding content (for example no tied contact) is recorded as not applicable.
Execution: `gpufe/verify/regrun.sh`, registered name `v01d_reg_switch`, run only once: `v01d_stage_switch.py reg @../../results/gpufe_verify/v2/GPUFE_V1D_decks.list`.
The same registration also runs the tag audit (`gpufe/verify/v01_reader_audit.py`, CPU only) once on all input files, because up to now it has only records from development and individual gates: registered name `v01d_reg_tags`, run only once, on the 110 files of `GPUFE_V1B_decks.list` plus the 11 window files of lines 17–27 of this list, 121 files in total (`v01_reader_audit.py --tag v1d_reg <121 paths>`). The tag audit divides every tag and attribute of the input files into USED, IGNORED (with a reason), DEFECT, UNKNOWN. This program also does the check "the restart file of the window is consistent with the original input file" (`restart` in the report): it checks files left by the FEBio reference computation, not the file reading of gpufe; if there is a false, it is listed in the audit record as it is and **does not enter this verdict**.
Third item: the mesh against FEBio. Program `gpufe/verify/v01f_mesh_plot.py` (CPU only): the mesh that FEBio wrote into the output file `case.xplt` (the model that it built itself), against the mesh that gpufe obtains from reading `case.feb`. Compared are the number of nodes, the node numbers, every coordinate (the output file is single precision, so the double-precision values of gpufe are converted to single precision and must then be bit-for-bit identical), the material number of each element block, the element numbers and the nodes of each element, and the node pairs of each spring set. Controls (the gpufe side is changed on the first folder): one coordinate changed by 1e-5, two nodes of one element swapped, the material number of one block increased by 1, one end of one spring replaced; all four must be reported. Registered name `v01d_reg_mesh`, run only once, on the 110 folders of `GPUFE_V1B_decks.list` (`v01f_mesh_plot.py reg @../../results/gpufe_verify/v2/GPUFE_V1B_decks.list`). Development: 4 folders (the 4 used in the development of V1B) with 0 differences, all four controls reported (`v01f_mesh_plot_dev.json`).

## Read-out (fixed in advance)
Number of differences = the total number of difference rows of all categories of the 27 input files, plus the number of input files whose "sets of pre-strain curve numbers differ".
Verdict: differences 0, the applicable controls of each input file are all reported only in their own category, at least one input file has increments with "tied and sliding switched on at the same time", the joint category of the 3 files with joints has non-empty comparisons (`joint_increments` of the report > 0), DEFECT and UNKNOWN of the tag audit of the 121 files are both 0, and the mesh comparison of the 110 folders has 0 differences, no folder that cannot be read, and all four controls reported → "pass (通過)". Stage switching differences ≥ 1, or the tag audit has DEFECT/UNKNOWN, or mesh differences ≥ 1 → "fail (不通過)". A program error, a folder that cannot be read, or a control that is not reported → "not computable (算不出)". The results of the three items are listed separately in the audit record.
On a fail, the rules of the expected values are not changed afterwards to make it pass; the differences are listed category by category, and whether each is a defect of gpufe or a wrongly written test expectation is written separately as an exploratory note, without changing the verdict.
**Mapping to the status of plan item V1 (fixed now)**: whatever the result of this registration, V1 stays `DEV`. A "pass" of this registration means that the parts of V1 that **can be tested** are all done (tag audit, echo comparison GPUFE_V1B, automatic penalty raising an error, stage switching, mesh against FEBio). The remaining gaps: the plan says "curves against FEBio", but no FEBio output lists the points of the load curves, and the node sets and surfaces were not compared either; in addition, the two "raise an error if not supported" added today (automatic penalty cannot find an element, surface load inside a step) are solver changes outside the plan. These two matters are written as pending items for the PI to decide: accept the gaps (V1 is raised to pass) or not. This registration "fails" or is "not computable" → V1 stays `DEV`, and the note is written as it is.

## Ruler checks (seven gates)
**V1 Dimension**: two values of the same quantity are compared (same unit): scale against scale, newton against newton, millimetre against millimetre; a relative difference within 1e-9 counts as the same (both sides compute the same linear interpolation in double precision). Mesh: coordinate against coordinate (mm, bit for bit in single precision), number against number.
**V2 Null non-degeneracy**: the read-out is not always 0: the six controls all reported differences in development (for example friction curve late by one increment: 60 rows; node fixing late by one step: 150 rows).
**V3 Null shape**: not applicable (this is not a statistical test).
**V4 Reachability**: it can be reached: the 7 development files all have 0 differences.
**V5 Comparability**: the expected values and the state of gpufe come from the same moment of the same input file; the expected-value side does not pass through the file reader of gpufe. The only thing the two sides share is the understanding of the FEBio rule "conditions of a step are active only in that step, global ones are always active"; if this understanding is wrong, both sides are wrong together and this test cannot see it (written into "What must not be said").
**V6 Composite score**: not applicable.
**V7 Scale contrast**: known detectable effect: a penalty scale difference of 0.1 %, a switch late by one increment (0.01 time units).

## Gates and criteria (if the control fails, the result is void, we end early and do not look at the main result)
- The exit codes of the three registered names are all 0.
- The applicable controls of each input file must all be reported, and only in their own category; if one does not do so, the whole registration is void (verdict "not computable").
- `dirty_gpufe` in the provenance record will be true: `gpufe/verify/v17g_hold_restart.py` has uncommitted changes from another work line, and this program does not read it.
- During the registered computation no file in `gpufe/` is changed. During the stage switching computation (which uses the GPU), none of my other work runs on GPU 0; the tag audit and the mesh comparison use only the CPU, their results are deterministic, and they may run while my development computation is on GPU 0. The three names are not run at the same time.

## Background consistency (whom this prediction must agree with)
- docs/GPUFE_VERIFICATION_PLAN.md: consistent. V1 says "stage switching test (lc16, lc17, ramp force, cage_hold release, tied+sliding active at the same time)"; each of the five maps to one category: penalty scale (lc16), friction coefficient (lc17), rigid body force (ramp), node fixing (cage_hold), tied and sliding switched on at the same time.
- results/gpufe_verify/v2/v01d_stage_switch_dev2.json: consistent. The development tied file has 111 increments with both contacts switched on at the same time, 0 differences.
- results/gpufe_verify/v2/v01d_stage_switch_dev5.json: consistent. The 8-cycle window has 3420 increments with 0 differences.
- results/gpufe_verify/v2/v01b_echo_reg.json: consistent. The echo comparison confirmed that the values are read correctly; this registration confirms that the values are used at the right time. No overlap.
- results/gpufe_verify/v2/v01f_mesh_plot_dev.json: consistent. In the 4 development folders the coordinates are bit-for-bit identical and the connectivity is the same.
- results/gpufe_verify/v2/v01e_step_load_error.json: consistent. A surface load inside a step now raises an error; no input file of the list has surface loads (0 comparisons are expected for the surface load category).

## Predictions made in advance (right or wrong, both recorded)
1. Verdict: pass (85 %). The 27 files have 0 differences.
2. Possible sources of a fail (15 %): (a) `physio_fix` is an older input format, development did not run it, and it may have a way of writing that the expected-value program does not handle (that would be a program error → "not computable", not a difference); (b) a hold-out input file has a rigid body degree of freedom that is "fixed after it has moved": gpufe pulls a fixed degree of freedom back to 0, while FEBio leaves it where it is (this is a potential defect seen by reading the program of gpufe); after the known movement is placed, such an input file will report differences in the prescribed rigid body position. The 7 development files do not have this way of writing.
3. Each of the 8 tied files has increments with both contacts switched on at the same time (111 in the development one).
4. All applicable controls are reported.
5. Tag audit of the 121 files: DEFECT 0, UNKNOWN 0 (90 %); possible exception: the old way of writing of `physio_fix` and `pilot_rel49G` has tags that are not in the table.
6. Mesh comparison of the 110 folders: 0 differences (90 %); possible exception: the input file of some folder was rebuilt after the computation (different mesh), or the order of the spring sets differs from the output file.

## What must not be said
- Do not say the start point of the ramp force is the right reaction force: the test places a known fake reaction force and confirms only that the ramp goes linearly from "the stored value" to the value of the input file; whether the stored value is the converged reaction force and whether its sign is right belong to the equation-solving side.
- Do not say "the start point of a relative prescription" was tested on a really solved movement: the start point uses the known movement placed by the test, and what is confirmed is "gpufe takes the position at the moment of activation as the start point".
- Do not say the F0, scale and curve number of the pre-strain were compared after being read independently from the input file: these three of this category are taken from the gpufe side, and only the value of the curve over time and the set of curve numbers come from the input file (F0 is not in the echo either, see GPUFE_V1B).
- Do not say the points of the load curves, the node sets or the surfaces were compared against FEBio: the FEBio output has no curves; the surface section of the output file was not read here.
- Do not say the switching of the tangent matrix is right too: the tangent program has the same switching conditions, which was seen by reading the program and not tested here.
- Do not say the smooth type load curves (used by the ligament springs) were compared: they do not switch with the steps, and only linear curves are computed here.
- Do not say the contact settings inside a step were compared: the file reader reads only the global contact block (the tag audit covers this).
- Do not say the FEBio rule "conditions of a step are active only in that step" is itself verified: both sides use the same understanding; it is checked indirectly by the overall comparisons against FEBio (V2, V20).
- Do not say prescribed node displacement and surface loads were tested on production input files: the input files of the list have neither (prescribed node displacement was compared only for 80 rows on the development gate 1c file).
- Do not say gpufe is verified or can be used for ranking and verdicts. Restriction R04 and the capability labels do not change.

## Output
- `results/gpufe_verify/v2/v01d_stage_switch_reg.json`, `v01_reader_audit_v1d_reg.json`, `v01f_mesh_plot_reg.json`
- Log files `results/gpufe_verify/v2/logs/v01d_reg_switch.*`, `logs/v01d_reg_tags.*`, `logs/v01d_reg_mesh.*`
- Conclusion audit `results/gpufe_verify/v2/GPUFE_V1D_CONCLUSION_AUDIT.md`

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V1D 的預先註冊

寫成時間：2026-12-22 09:13 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
計畫項目 V1（讀檔沒有默默丟東西）還沒做的部分：「階段切換測試（lc16、lc17、ramp 力、cage_hold 釋放、tied＋sliding 同時有效）」，以及「節點對 FEBio」（回顯沒有節點座標與元素連接，GPUFE_V1B 沒有對到）。本註冊一次做三件事：階段切換、標籤稽核在全部輸入檔上的正式紀錄、網格對 FEBio 的輸出檔。先講階段切換。一份輸入檔分成好幾步（撐開、放入、放手、加載、轉動），每一步換一批支撐、力與接觸設定。這次檢查：gpufe 走到每一個增量時，手上實際打開的設定，是不是輸入檔在那個時刻要求的設定。
直覺圖像：一齣戲有一張提示表（輸入檔）。這次不評演得好不好（不解方程式），只站在側台，在每一個提示點看台上站的是不是該上場的人：哪些支撐在撐、哪個接觸打開、多強、摩擦係數多少、剛體上的力多少、預應變放到幾成。
為什麼要問：已有的兩個檢查（標籤稽核、回顯比對）看的是「值有沒有讀對」，看不到「值在對的時間被用上」。例如固定 cage 的節點組 `cage_hold` 只應該在放手那一步有效；如果它留到後面的加載步，cage 就滑不出去，滑出的判定會錯。

## 資料與構築（事先寫死）
程式 `gpufe/verify/v01d_stage_switch.py`（commit fc1e889 的版本；`v01f_mesh_plot.py` 同一個 commit，`v01_reader_audit.py` 是 HEAD 的版本）。用 GPU 0 建模型與做接觸搜尋，不解方程式。
做法：真的驅動程式 `NewtonSolver.run` 走完所有步與所有增量；每個增量在第一次算殘值的地方攔下來（這時解算器自己的步設定、邊界值、摩擦更新、剛體指定、接觸搜尋都做完了），記下狀態，然後把這個增量當作「已收斂」結束。期望值由測試程式自己從 XML 建（只用 ElementTree 與 numpy，不用 gpufe 的讀檔程式）。
因為不解方程式，剛體永遠不會離開指定的路徑，「相對（relative）指定」的起點與「剛固定的自由度留在原地」就看不出對錯。所以測試在每一步最後一個增量**放一個已知的移動**：這一步沒有被固定或指定的平移設成 (0.11, −0.07, 0.05) mm；這一步三個轉動都沒被固定或指定時，方向設成轉動向量 (0.02, −0.03, 0.04) rad（有接頭的剛體不放）。期望值那一側放同樣的移動。
每個增量比 14 類：增量時間、動態或靜態、收斂容差、剛體六個自由度的型式、節點固定的遮罩、節點指定位移、剛體指定位置與方向、剛體力的目標值（ramp 型的力：測試在每一步最後一個增量放一個已知的「反力」，期望 ramp 從這個值線性走到輸入檔的值）、剛體接頭、每個接觸面在力的程式裡**實際收到**的懲罰倍率（黏死接觸在啟動時間之前不可以被呼叫）、摩擦係數、黏死接觸有沒有黏上、預應變梯度、表面載荷。
輸入：`results/gpufe_verify/v2/GPUFE_V1D_decks.list` 的 27 份輸入檔：
- 16 份：GPUFE_V1B 清單（110 個資料夾）的第 4、11、18、…、109 行（每 7 行取 1 行，規則事先定，沒有挑）：摩擦 6、黏死 8（黏死與滑動接觸在同一對面上）、8 圈集合的放入檔 1、`physio_fix` 1。
- 6 份：`pilot_mu03rN` 保留設計的載荷窗口（p086 後伸、p093 前屈、p105 後伸、p110 前屈、p125 前屈、p131 後伸）。
- 3 份：用剛體接頭驅動轉動的窗口（`pilot_rel49G/p014` 後伸與前屈、`pilot_rel49Gd/p014` 前屈）。有接頭的輸入檔只有設計 p014 的 4 份；第 4 份（`pilot_rel49Gd/p014` 後伸）開發時用過。這 3 份和開發那份是同一個設計、不同的輸入檔，不是獨立的保留設計。
- 2 份：8 圈的載荷窗口（`pilot_cyc8g56GNdt/p066_gpu5`、`p110_gpu5` 的前屈，各約 3420 個增量）。
開發用過、不在清單裡：`pilot_mu03rN/p014` 後伸、`tied_cov_split/p005`、`pilot_g56G/p002`、`pilot_rel49Gd/p014` 後伸、`pilot_cyc8g56GNdt/p036` 的放入檔與前屈窗口、gate 1c 的兩方塊檔。開發結果：這 7 份都是 0 差異，適用的對照都報出（沒有放移動的版本 `v01d_stage_switch_dev1…dev5.json`；放了移動的版本 `dev6`、`dev7`）。
對照（同一份記下的狀態，對一份故意寫錯的期望；每一個都要報出差異，而且只在它自己那一類）：懲罰倍率乘 1.001；摩擦曲線晚一個增量；一步的節點固定晚一步；ramp 從 0 開始；黏死晚一個增量；第一個受力的剛體自由度寫成「指定」；相對指定當成絕對指定。輸入檔沒有對應內容的對照（例如沒有黏死接觸）記為不適用。
執行：`gpufe/verify/regrun.sh`，註冊名稱 `v01d_reg_switch`，只跑一次：`v01d_stage_switch.py reg @../../results/gpufe_verify/v2/GPUFE_V1D_decks.list`。
同一次註冊也把標籤稽核（`gpufe/verify/v01_reader_audit.py`，只用 CPU）在全部輸入檔上跑一次，因為它到現在只有開發與個別關卡的紀錄：註冊名稱 `v01d_reg_tags`，只跑一次，對 `GPUFE_V1B_decks.list` 的 110 份加上本清單第 17–27 行的 11 份窗口檔，共 121 份（`v01_reader_audit.py --tag v1d_reg <121 個路徑>`）。標籤稽核把輸入檔的每個標籤與屬性分成 USED、IGNORED（有理由）、DEFECT、UNKNOWN。這支程式另外會做「窗口的重啟檔與原輸入檔一致」的檢查（報告的 `restart`）：它查的是 FEBio 參考運算留下的檔案，不是 gpufe 的讀檔；有 false 時照列在稽核紀錄，**不進本判定**。
第三件：網格對 FEBio。程式 `gpufe/verify/v01f_mesh_plot.py`（只用 CPU）：FEBio 寫進輸出檔 `case.xplt` 的網格（它自己建好的模型），對 gpufe 讀 `case.feb` 得到的網格。比節點數、節點編號、每個座標（輸出檔是單精度，所以把 gpufe 的雙精度值轉成單精度後要逐位元相同）、每個元素區塊的材料編號、元素編號與每個元素的節點、每組彈簧的節點對。對照（在第一個資料夾上改 gpufe 那一側）：一個座標改 1e-5、一個元素兩個節點對調、一個區塊材料編號加 1、一條彈簧換一個端點；四個都要報出。註冊名稱 `v01d_reg_mesh`，只跑一次，對 `GPUFE_V1B_decks.list` 的 110 個資料夾（`v01f_mesh_plot.py reg @../../results/gpufe_verify/v2/GPUFE_V1B_decks.list`）。開發：4 個資料夾（V1B 開發用的那 4 個）0 差異、四個對照都報出（`v01f_mesh_plot_dev.json`）。

## 讀數（事先寫死）
差異數 = 27 份輸入檔所有類別的差異列數總和，加上「預應變曲線編號集合不同」的輸入檔數。
判定：差異 0、每份輸入檔適用的對照都只在自己那一類報出、至少一份輸入檔有「黏死與滑動同時打開」的增量、有接頭的 3 份接頭類有非空的比較（報告的 `joint_increments` > 0），標籤稽核 121 份的 DEFECT 與 UNKNOWN 都是 0，而且網格比對 110 個資料夾差異 0、沒有讀不了的資料夾、四個對照都報出 →「通過」。階段切換差異 ≥ 1、或標籤稽核有 DEFECT／UNKNOWN、或網格差異 ≥ 1 →「不通過」。程式出錯、有資料夾讀不了、或有對照沒報出 →「算不出」。三件事各自的結果在稽核紀錄分開列。
不通過時不事後改期望值的規則來讓它過；差異逐類列出，是 gpufe 的缺陷還是測試期望寫錯，另外寫成探索性的說明，不改判定。
**計畫項目 V1 狀態的對應（現在就寫死）**：不論本註冊結果如何，V1 維持 `DEV`。本註冊「通過」代表 V1 裡**能考的**部分都做完（標籤稽核、回顯比對 GPUFE_V1B、自動懲罰報錯、階段切換、網格對 FEBio）。剩下的缺口：計畫寫「曲線對 FEBio」，但 FEBio 沒有任何輸出列出載荷曲線的點，節點組與表面也沒有比；另外今天加的兩個「不支援就報錯」（自動懲罰找不到元素、步裡的表面載荷）是計畫外的解算器改動。這兩件寫成待決事項請 PI 決定：接受缺口（V1 升為通過）或不接受。本註冊「不通過」或「算不出」→ V1 維持 `DEV`，註記照實寫。

## 尺規驗證（七關）
**V1 量綱**：比的是同一個量的兩個值（同單位）：倍率對倍率、牛頓對牛頓、毫米對毫米；相對差 1e-9 以內算相同（兩邊都是雙精度算同一條線性內插）。網格：座標對座標（mm，單精度逐位元）、編號對編號。
**V2 虛無非退化**：讀數不會恆為 0：六個對照在開發時都報出差異（例如摩擦曲線晚一個增量：60 筆；節點固定晚一步：150 筆）。
**V3 虛無形狀**：不適用（不是統計檢定）。
**V4 可達性**：達得到：開發的 7 份都是 0 差異。
**V5 可比性**：期望值與 gpufe 的狀態來自同一份輸入檔的同一個時刻；期望值那一側不經過 gpufe 的讀檔程式。兩側共用的只有「步的條件只在那一步有效、全域的一直有效」這條 FEBio 規則的理解；這條理解錯了，兩側會一起錯，本測試看不到（寫進「不可以用來說的話」）。
**V6 複合分數**：不適用。
**V7 尺度對比**：已知可偵測的效應：0.1 % 的懲罰倍率差、晚一個增量（0.01 時間單位）的切換。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 三個註冊名稱結束碼都是 0。
- 每份輸入檔適用的對照都要報出，且只在自己那一類；有一個沒做到，整份作廢（判定「算不出」）。
- 來源紀錄的 `dirty_gpufe` 會是 true：`gpufe/verify/v17g_hold_restart.py` 有別條工作線未 commit 的修改，本程式不讀它。
- 註冊運算期間不改 `gpufe/` 的檔案。階段切換（用 GPU）運算期間，GPU 0 上不跑我的其他工作；標籤稽核與網格比對只用 CPU、結果是確定性的，可以在 GPU 0 有我的開發運算時跑。三個名稱不同時跑。

## 背景一致性（這個預測要對得上誰）
- docs/GPUFE_VERIFICATION_PLAN.md：相容。V1 寫「階段切換測試（lc16、lc17、ramp 力、cage_hold 釋放、tied＋sliding 同時有效）」；五樣各對到一類：懲罰倍率（lc16）、摩擦係數（lc17）、剛體力（ramp）、節點固定（cage_hold）、黏死與滑動同時打開。
- results/gpufe_verify/v2/v01d_stage_switch_dev2.json：相容。開發的黏死檔有 111 個增量兩種接觸同時打開，0 差異。
- results/gpufe_verify/v2/v01d_stage_switch_dev5.json：相容。8 圈窗口 3420 個增量 0 差異。
- results/gpufe_verify/v2/v01b_echo_reg.json：相容。回顯比對確認值讀對；本註冊確認值在對的時間用上。無重疊。
- results/gpufe_verify/v2/v01f_mesh_plot_dev.json：相容。開發 4 個資料夾座標逐位元相同、連接相同。
- results/gpufe_verify/v2/v01e_step_load_error.json：相容。步裡的表面載荷現在會報錯；清單裡沒有輸入檔有表面載荷（表面載荷這一類預期 0 筆比較）。

## 事先預測（對錯都記）
1. 判定：通過（八成五）。27 份 0 差異。
2. 不通過的可能來源（一成五）：(a) `physio_fix` 是比較舊的輸入格式，開發沒有跑過，可能有期望值程式沒處理的寫法（那會是程式出錯 →「算不出」，不是差異）；(b) 保留的輸入檔裡有剛體自由度「動過之後才固定」：gpufe 把固定的自由度拉回 0，FEBio 是留在原地（這是讀 gpufe 程式看到的潛在缺陷）；放了已知的移動之後，這種輸入檔會報出剛體指定位置的差異。開發的 7 份沒有這種寫法。
3. 8 個黏死檔每個都有兩種接觸同時打開的增量（開發那份是 111 個）。
4. 適用的對照全部報出。
5. 標籤稽核 121 份 DEFECT 0、UNKNOWN 0（九成）；可能的例外：`physio_fix` 與 `pilot_rel49G` 的舊寫法有表裡沒有的標籤。
6. 網格比對 110 個資料夾差異 0（九成）；可能的例外：有資料夾的輸入檔在運算後重建過（網格不同），或彈簧組的順序和輸出檔不同。

## 不可以用來說的話
- 不能說 ramp 力的起點是對的反力：測試放的是已知的假反力，只確認 ramp 從「存著的那個值」線性走到輸入檔的值；存著的值是不是收斂的反力、正負號對不對，是解方程式那一側的事。
- 不能說「相對指定的起點」在真的解出來的移動上考過：起點用的是測試放的已知移動，確認的是「gpufe 在啟動那一刻取當時的位置當起點」。
- 不能說預應變的 F0、倍率、曲線編號是從輸入檔獨立讀來比的：這一類的這三樣取自 gpufe 那一側，只有曲線在時間上的值與曲線編號的集合來自輸入檔（F0 也不在回顯裡，見 GPUFE_V1B）。
- 不能說載荷曲線的點、節點組、表面對過 FEBio：FEBio 的輸出沒有曲線；輸出檔的表面區段這裡沒有讀。
- 不能說切線矩陣的開關也對：切線程式有同樣的開關條件，是讀程式看的，這裡沒有測。
- 不能說平滑型的載荷曲線（韌帶彈簧用）對過：它們不隨步切換，這裡只算線性曲線。
- 不能說步裡的接觸設定對過：讀檔程式只讀全域的接觸區塊（標籤稽核管這個）。
- 不能說「步的條件只在那一步有效」這條 FEBio 規則本身被驗證：兩側用的是同一個理解；它由對 FEBio 的整體比較（V2、V20）間接檢查。
- 不能說節點指定位移與表面載荷在正式輸入檔上考過：清單裡的輸入檔沒有這兩樣（節點指定位移只在開發的 gate 1c 檔上比過 80 筆）。
- 不能說 gpufe 已驗證或可用於排名與判定。限制 R04 與能力標籤不變。

## 輸出
- `results/gpufe_verify/v2/v01d_stage_switch_reg.json`、`v01_reader_audit_v1d_reg.json`、`v01f_mesh_plot_reg.json`
- 紀錄檔 `results/gpufe_verify/v2/logs/v01d_reg_switch.*`、`logs/v01d_reg_tags.*`、`logs/v01d_reg_mesh.*`
- 結論稽核 `results/gpufe_verify/v2/GPUFE_V1D_CONCLUSION_AUDIT.md`
