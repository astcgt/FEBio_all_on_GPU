> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V8V9

Written: 2026-12-14 17:29 (+0800). **This file was finished and committed before any computation that produces a conclusion was run.**

## Question and why we ask
Plan items V8 (uniform pressure transfer, contact patch test) and V9 (curved contact, Hertz). The question: how accurate is the gpufe contact algorithm on problems that have an exact solution.
V2b only compared the resultant force of gpufe and FEBio (same state). That question cannot tell which one is right. The answer of this question is an analytic solution; it does not rely on FEBio.
The PI's pending item 61 (which contact algorithm to use) needs the numbers of these two items.

Where this differs from the plan (a deviation the PI must know about):
- The plan says "use the public model of Zimmerman & Ateshian 2018". That paper and model cannot be fetched today (the website blocks automated reading).
- The public FEBio test suite (github febiosoftware/TestSuite, `Verify/co32.feb`, `co34.feb` and others) was fetched, but its format is 4.0, and the gpufe file reader accepts only 2.5 (the format of this project).
- So we use our own decks (the same kind of problem: confined compression with a non-matching mesh; rigid cylinder pressed on an elastic block). Program `gpufe/verify/v0809_contact_bench.py` (commit 51c826c).
- The decks are static steps. The windows of the formal workflow are dynamic steps. The two have different default contact rounding widths (static 0.005 mm, dynamic 1e-5 mm), so the result is split into five legs (see below).

## Data and construction (fixed in advance)
Program `gpufe/verify/v0809_contact_bench.py`. The thresholds are written in the program (`TOL_PATCH=0.01, TOL_CTL=1e-3, TOL_PEAK=0.05, TOL_WIDTH=1.0, P_MIN=0.02`) and are not changed after registration.
For each deck, FEBio 4 and gpufe (NewtonSolver) run once each, from the same input file. Material neo-Hookean, E 400 MPa; no friction; one pass; the finer surface is the slave surface; automatic penalty.

V8 decks (two blocks of 4 x 4 x 2 mm stacked, all nodes fixed in x and y, bottom face fixed in z, top face pressed down by d; the exact solution is a uniform szz):
- `reg_patch_h1`: `nl=3 nu=5 d=0.03 pen=10 master=hex` (counts in the verdict)
- `reg_patch_h2`: `nl=5 nu=8 d=0.015 v=0.2 pen=10 master=hex` (counts in the verdict)
- `reg_patch_t1`: `nl=3 nu=5 d=0.03 pen=10 master=tet` (description only, does not count in the verdict; for the reason see the gates)
- Each deck also runs a "mesh-aligned" control (the upper block is changed to the same number of cells as the lower block).
- The penalty multiplier 10 is taken from the formal decks (setting of the cage face contacts `cage_C3`, `cage_C4`); `master=tet` imitates the combination of the formal decks (cage face is quadrilateral, bone face is triangular).

V9 decks (rigid cylinder of radius R pressed on a 20 x 10 mm elastic block, plane strain, pressed down by d; fine-zone element width h):
- `reg_hertz_1`: `R=30 d=0.012 h=0.05`
- `reg_hertz_2`: `R=80 d=0.01 h=0.0625`

The five gpufe legs (anything not written is the shipped default):
- `shipped`: all shipped defaults (node algorithm; static rounding 0.005 mm; absolute residual floor 0.05 N).
- `nodes_wide`: `res_abs='deck'` (use the FEBio residual floor; the 0.05 N floor belongs to plan item V6 and is not tested here).
- `nodes`: plus `contact_delta=1e-5` (the rounding width used by the dynamic steps of the formal workflow).
- `gauss_master`: plus `contact_points='gauss'`.
- `gauss_slave`: plus `contact_normal='slave'`.
- The slave surface is flat and its normal is along z, so the penalty rules `exact` (default) and `febio` give the same value.

When the decks were chosen, only FEBio's own results were seen (`febio_only=1`, gpufe was not run): `results/gpufe_verify/v2/v0809_facts_*.json`.
The decks that gpufe ran during development are three other sizes (`v0809_dev_patch_a_*`, `v0809_dev_patch_b_*`, `v0809_dev_hertz_a`).

Execution (each name runs once, `gpufe/verify/regrun.sh`, GPU 0, `OMP_NUM_THREADS=2`):
`v0809_patch_h1`, `v0809_patch_h2`, `v0809_patch_t1`, `v0809_hertz_1`, `v0809_hertz_2`, and finally `v0809_read`
(`v0809_contact_bench.py read reg reg_patch_h1 reg_patch_h2 reg_hertz_1 reg_hertz_2 desc=reg_patch_t1`).

## Read-outs (fixed in advance)
V8: `dev` = the maximum over all elements of |szz_e - mean| / |mean|. Mean = top-face reaction force / 16 mm^2. The element szz is the element-average Cauchy stress.
V9 (last load step; each solver uses its own load P' to compute the Hertz solution):
- `peak` = (maximum sampled pressure / p0) - 1, with p0 = 2P' / (pi a), a = sqrt(4 P' R / (pi E*)), E* = E / (1 - v^2).
- `width_in_h` = (pressed length / 2 - a) / h. Pressed = pressure greater than 0.02 p0.
- Sampling: FEBio uses the 'contact pressure' of each slave facet from the output file; gpufe uses the contact force of the surface nodes / the area share of each node. P' is the reaction force of the cylinder nodes.
Verdict of each leg (the `verdict` of the program):
- V8: `max(dev test, dev control) <= 0.01` is a pass (the aligned mesh must also pass).
- V9: `|peak| <= 0.05` and `|width_in_h| <= 1` is a pass.
- The leg verdict of an item = pass only if both decks that count for it pass; if one is not computable (算不出), the result is not computable.
Verdict of the whole registration (the line of the audit record) = the `shipped` leg: "pass (通過)" only if V8 and V9 both pass; if one fails, "fail (不通過)"; if one is not computable and the rest do not fail, "not computable (算不出)".
The other four legs each list their verdict, stating "which options are switched on"; they are not recorded as an item pass.

## Yardstick check (seven gates)
**V1 Dimension**: V8 is stress against stress (dimensionless ratio). V9 is pressure against pressure and length against element width. Each is the same kind of quantity the question asks about.
**V2 Null non-degenerate**: there is no null distribution. The control is the "mesh-aligned deck": FEBio's dev on the two counted decks is 2e-16 and 9e-13 (fact table), so this read-out returns 0 for a uniform solution; it is not always non-zero.
**V3 Null shape**: not applicable (no distribution). Denominator: the mean stress of V8 is 1.6 to 3.9 MPa and the p0 of V9 is about 2 to 3 MPa; neither is near zero.
**V4 Reachability**: reachable. V8: FEBio gets 0.27 % on `reg_patch_h1` (pass) and 1.2 % on `reg_patch_h2` (fail); so 1 % is marginally reachable for this kind of algorithm. V9: FEBio's peak is +2.6 % and +3.2 %, and its width is 0.34 and −0.01. The thresholds are those written in the plan (1 %; 5 % and 1 element); they were not set after seeing the gpufe results.
**V5 Comparability**: the two solvers use the same input file. The V9 sampling positions differ (facet centre against node); each is compared with the analytic solution, not with the other.
**V6 Composite score**: not applicable.
**V7 Scale contrast**: effects known to be detectable: on the development decks the dev of the node algorithm is 12 % to 13 % (12 times the threshold); on the deck with a triangular master face, FEBio itself gets 30 % to 41 %. V9: the wide-rounding leg has a width of 1.3 elements. Differences smaller than one tenth of the threshold (0.1 %; 0.5 %; 0.1 element) are not interpreted.

## Gates and criteria (if the control fails, the result is void: end early and do not look at the main result)
- All five computations must have exit code 0; for each deck FEBio must end normally and the gpufe legs must converge to t = 1. A leg that does not converge is recorded as "not computable".
- V8: the dev of FEBio on the "mesh-aligned" control must be <= 1e-3 (the deck and the read-out are valid). If it fails, the whole deck is "not computable".
  - It is already known that `reg_patch_t1` (triangular master face) cannot pass this gate: the FEBio control is 37 %. So it is listed in advance as "description only". The reason is that a quadrilateral force distributed onto a triangular mesh is inherently not consistent; it is not that the deck is broken.
- V9: FEBio itself must pass (peak and width both inside the thresholds). If it fails, the whole deck is "not computable" (the deck has not been shown to reproduce the Hertz solution).
- Check after reading: the `reports` of `v0809_reg_readout.json` must be exactly the four counted names above, with the same parameters as this file.

## Background consistency (what this prediction must agree with)
- docs/GPUFE_VERIFICATION_PLAN.md: consistent. V10 says "formula differences are quantified by V2b, V8, V9"; this time V8 and V9 are added.
- results/gpufe_verify/v2/GPUFE_V2B2_CONCLUSION_AUDIT.md: consistent. There the resultant force of the node algorithm differs from FEBio; here we predict that it cannot transfer a uniform pressure on a non-matching mesh.
- results/gpufe_verify/gate1c/gate1c_report.json: consistent. The normal force of the block-on-block case has a fixed difference of 3.06 % from FEBio, recorded as the difference of two discretisations.
- results/gpufe_verify/v2/v0809_dev_patch_b_tet.json: consistent. With a triangular master face, the dev of the integration-point algorithm and that of FEBio agree to 5 digits (0.32486); we predict the same for `reg_patch_t1`.
- Zimmerman & Ateshian 2018 (J Biomech Eng 140:081013): open. The paper was not read; its numbers are not quoted here.

## Predictions in advance (record right and wrong)
These predictions come from the development decks (the same kind of problem at different sizes); they are not independent. What the registration adds is only "fixed decks, fixed program state".
1. Whole-registration verdict: fail.
2. V8: all five legs fail on the two counted decks. The dev of the three node legs is 8 % to 16 %; the two integration-point legs are 3 % to 9 %, and they also fail on the "mesh-aligned" control (4 % to 9 %). The control of the node legs is <= 1e-3.
3. `reg_patch_t1`: the dev of the two integration-point legs agrees with FEBio to within 1e-3 (FEBio is 0.406); the node legs are 0.4 to 0.55.
4. V9: `nodes`, `gauss_master`, `gauss_slave` pass, with |peak| <= 2 % and |width_in_h| <= 0.5. `shipped` and `nodes_wide` fail (width > 1), and their load is 10 % to 30 % higher than FEBio.
5. The P' of the two integration-point legs agrees with FEBio to within 0.1 %.

## What cannot be claimed
- We cannot say "the gpufe contact is wrong by X % on the formal decks": these are small blocks two elements thick, and the read-out is the maximum deviation of a single element.
- We cannot record the "pass" of the other legs as an item pass: the item verdict looks only at `shipped`. Whether a pass that needs options switched on counts is the PI's decision (pending item 61).
- We cannot state "FEBio fails the patch test" as a conclusion about the platform: here there are only numbers on these few small decks, listed as they are and handed to the PI.
- We cannot say this is an independent verification: the decks were written by ourselves, and similar decks were seen during development.
- We cannot change the solver defaults or the thresholds. Restriction R04 and the capability labels do not change.

## Output
- `results/gpufe_verify/v2/v0809_reg_patch_h1.json`, `v0809_reg_patch_h2.json`, `v0809_reg_patch_t1.json`, `v0809_reg_hertz_1.json`, `v0809_reg_hertz_2.json`
- `results/gpufe_verify/v2/v0809_reg_readout.json`
- Log files `results/gpufe_verify/v2/logs/v0809_*`
- Conclusion audit `results/gpufe_verify/v2/GPUFE_V8V9_CONCLUSION_AUDIT.md`

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V8V9 的預先註冊

寫成時間：2026-12-14 17:29 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
計畫的 V8（均勻壓力傳遞，接觸 patch test）與 V9（曲面接觸，Hertz）。問題是：gpufe 的接觸算法對著「有精確解的題目」準不準。
V2b 只比了 gpufe 和 FEBio 的合力（同一個狀態）。那一題不知道誰對。這一題的答案是解析解，不靠 FEBio。
負責人的待決第 61 題（用哪一種接觸算法）需要這兩項的數字。

與計畫不同的地方（偏離，要負責人知道）：
- 計畫寫「用 Zimmerman & Ateshian 2018 的公開模型」。那篇論文與模型今天抓不到（網站擋自動讀取）。
- FEBio 公開測試集（github febiosoftware/TestSuite 的 `Verify/co32.feb`、`co34.feb` 等）抓到了，但格式是 4.0，gpufe 的讀檔器只收 2.5（本專案的格式）。
- 所以用自己寫的算例（同一類題目：不對齊網格的受限壓縮；剛性圓柱壓彈性塊）。程式 `gpufe/verify/v0809_contact_bench.py`（commit 51c826c）。
- 算例是靜態步。正式流程的窗口是動態步。兩者的接觸圓角寬度預設不同（靜態 0.005 mm、動態 1e-5 mm），所以分成五個支線量（見下）。

## 資料與構築（事先寫死）
程式 `gpufe/verify/v0809_contact_bench.py`，門檻寫在程式裡（`TOL_PATCH=0.01, TOL_CTL=1e-3, TOL_PEAK=0.05, TOL_WIDTH=1.0, P_MIN=0.02`），註冊之後不改。
每個算例 FEBio 4 與 gpufe（NewtonSolver）各算一次，同一份輸入檔。材料 neo-Hookean，E 400 MPa；無摩擦；一次 pass；細的面當從面；自動懲罰係數。

V8 的算例（兩塊 4 × 4 × 2 mm 的方塊上下疊，全部節點鎖住 x、y，底面鎖 z，頂面往下壓 d；精確解是均勻的 szz）：
- `reg_patch_h1`：`nl=3 nu=5 d=0.03 pen=10 master=hex`（計入判定）
- `reg_patch_h2`：`nl=5 nu=8 d=0.015 v=0.2 pen=10 master=hex`（計入判定）
- `reg_patch_t1`：`nl=3 nu=5 d=0.03 pen=10 master=tet`（只描述，不計入判定；理由見閘門）
- 每個算例同時算一個「網格對齊」的對照（上塊改成和下塊一樣的格數）。
- 懲罰倍數 10 取自正式算例（籠面接觸 `cage_C3`、`cage_C4` 的設定）；`master=tet` 仿正式算例的組合（籠面是四邊形、骨面是三角形）。

V9 的算例（剛性圓柱半徑 R 壓在 20 × 10 mm 的彈性塊上，平面應變，往下壓 d；細區元素寬 h）：
- `reg_hertz_1`：`R=30 d=0.012 h=0.05`
- `reg_hertz_2`：`R=80 d=0.01 h=0.0625`

gpufe 的五個支線（沒寫的都是出廠預設）：
- `shipped`：全部出廠預設（節點算法；靜態圓角 0.005 mm；絕對殘差下限 0.05 N）。
- `nodes_wide`：`res_abs='deck'`（改用 FEBio 的殘差下限；0.05 N 那個下限是計畫 V6 的事，這裡不考）。
- `nodes`：再加 `contact_delta=1e-5`（正式流程動態步用的圓角寬度）。
- `gauss_master`：再加 `contact_points='gauss'`。
- `gauss_slave`：再加 `contact_normal='slave'`。
- 從面是平的、法線沿 z，所以懲罰係數規則 `exact`（預設）與 `febio` 給同一個值。

選算例時只看過 FEBio 自己的結果（`febio_only=1`，gpufe 沒有算）：`results/gpufe_verify/v2/v0809_facts_*.json`。
開發時 gpufe 算過的是另外三組尺寸（`v0809_dev_patch_a_*`、`v0809_dev_patch_b_*`、`v0809_dev_hertz_a`）。

執行（每個名字只跑一次，`gpufe/verify/regrun.sh`，GPU 0，`OMP_NUM_THREADS=2`）：
`v0809_patch_h1`、`v0809_patch_h2`、`v0809_patch_t1`、`v0809_hertz_1`、`v0809_hertz_2`，最後 `v0809_read`
（`v0809_contact_bench.py read reg reg_patch_h1 reg_patch_h2 reg_hertz_1 reg_hertz_2 desc=reg_patch_t1`）。

## 讀數（事先寫死）
V8：`dev` = 所有元素裡 |szz_e − 平均| ÷ |平均| 的最大值。平均 = 頂面反力 ÷ 16 mm²。元素的 szz 是元素平均的 Cauchy 應力。
V9（最後一個載重步；每個解算器用自己的載重 P′ 算 Hertz 解）：
- `peak` = 取樣到的最大壓力 ÷ p0 − 1，p0 = 2P′ ÷ (π a)，a = sqrt(4 P′ R ÷ (π E*))，E* = E ÷ (1 − v²)。
- `width_in_h` =（受壓長度 ÷ 2 − a）÷ h。受壓 = 壓力大於 0.02 p0。
- 取樣：FEBio 用輸出檔每個從面小面的 'contact pressure'；gpufe 用表面節點的接觸力 ÷ 節點分攤面積。P′ 取圓柱節點的反力。
每個支線的判定（程式的 `verdict`）：
- V8：`max(dev 測試, dev 對照) ≤ 0.01` 為過（對齊的網格也要過）。
- V9：`|peak| ≤ 0.05` 且 `|width_in_h| ≤ 1` 為過。
- 一個項目的支線判定 = 它計入的兩個算例都過才是過；有一個算不出就是算不出。
整份註冊的判定（稽核紀錄的那一行）= `shipped` 支線：V8、V9 都過才是「通過」；有一個不過就是「不通過」；有一個算不出、其餘沒有不過，就是「算不出」。
其他四個支線各自列出判定，寫明是「打開哪些選項」，不記成項目通過。

## 尺規驗證（七關）
**V1 量綱**：V8 是應力對應力（無因次比）。V9 是壓力對壓力、長度對元素寬。和問題問的是同一種量。
**V2 虛無非退化**：沒有虛無分布。對照是「網格對齊的算例」：FEBio 在兩個計入的算例上 dev 是 2e-16 與 9e-13（事實表），所以這個讀數對均勻解會回 0，不是永遠有值。
**V3 虛無形狀**：不適用（沒有分布）。分母：V8 的平均應力 1.6 到 3.9 MPa，V9 的 p0 約 2 到 3 MPa，都不接近零。
**V4 可達性**：可達。V8：FEBio 在 `reg_patch_h1` 是 0.27 %（過），在 `reg_patch_h2` 是 1.2 %（不過）；所以 1 % 對這一類算法是邊緣可達。V9：FEBio 的 peak 是 +2.6 % 與 +3.2 %，width 是 0.34 與 −0.01。門檻是計畫寫的（1 %；5 % 與 1 個元素），不是看了 gpufe 的結果才定的。
**V5 可比性**：兩個解算器用同一份輸入檔。V9 的取樣位置不同（小面中心對節點），各自對解析解比，不互比。
**V6 複合分數**：不適用。
**V7 尺度對比**：已知可偵測的效應：開發算例上節點算法的 dev 是 12 % 到 13 %（門檻的 12 倍）；三角形主面的算例上 FEBio 自己是 30 % 到 41 %。V9：寬圓角支線的 width 是 1.3 個元素。差距小於門檻的十分之一（0.1 %；0.5 %；0.1 個元素）不解讀。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 五個運算都要結束碼 0；每個算例 FEBio 要正常結束、gpufe 的支線要收斂到 t = 1。沒收斂的支線記「算不出」。
- V8：FEBio 在「網格對齊」對照上的 dev 要 ≤ 1e-3（算例與讀數有效）。不過就整個算例「算不出」。
  - 已知 `reg_patch_t1`（三角形主面）過不了這一關：FEBio 的對照是 37 %。所以它事先列為「只描述」。原因是四邊形的力分到三角形網格上本來就不一致，不是算例壞掉。
- V9：FEBio 自己要過（peak 與 width 都在門檻內）。不過就整個算例「算不出」（算例沒有被證明能重現 Hertz 解）。
- 讀檔之後核對：`v0809_reg_readout.json` 的 `reports` 正好是上面四個計入的名字，參數與本檔相同。

## 背景一致性（這個預測要對得上誰）
- docs/GPUFE_VERIFICATION_PLAN.md：相容。V10 寫「公式差異由 V2b、V8、V9 定量」；這一次補上 V8、V9。
- results/gpufe_verify/v2/GPUFE_V2B2_CONCLUSION_AUDIT.md：相容。那裡量到節點算法的合力與 FEBio 不同；這裡預測它在不對齊的網格上傳不了均勻壓力。
- results/gpufe_verify/gate1c/gate1c_report.json：相容。方塊壓方塊的法向力與 FEBio 有 3.06 % 的固定差，被記為兩種離散方式的差。
- results/gpufe_verify/v2/v0809_dev_patch_b_tet.json：相容。三角形主面時積分點算法與 FEBio 的 dev 相同到 5 位數（0.32486）；預測 `reg_patch_t1` 也一樣。
- Zimmerman & Ateshian 2018（J Biomech Eng 140:081013）：待定。論文沒有讀到，這裡不引用它的數字。

## 事先預測（對錯都記）
這些預測來自開發算例（同一類題目、不同尺寸），不是獨立的；註冊多出來的只有「固定的算例、固定的程式狀態」。
1. 整份判定：不通過。
2. V8：五個支線在兩個計入的算例上都不過。節點三支線的 dev 在 8 % 到 16 %；積分點兩支線在 3 % 到 9 %，而且在「網格對齊」的對照上也不過（4 % 到 9 %）。節點支線的對照 ≤ 1e-3。
3. `reg_patch_t1`：積分點兩支線的 dev 與 FEBio 相同到 1e-3 以內（FEBio 是 0.406）；節點支線 0.4 到 0.55。
4. V9：`nodes`、`gauss_master`、`gauss_slave` 過，|peak| ≤ 2 %，|width_in_h| ≤ 0.5。`shipped` 與 `nodes_wide` 不過（width > 1），載重比 FEBio 高 10 % 到 30 %。
5. 積分點兩支線的 P′ 與 FEBio 相同到 0.1 % 以內。

## 不可以用來說的話
- 不能說「gpufe 的接觸在正式算例上錯了 X %」：這是兩層元素厚的小方塊，讀數是單一元素的最大偏差。
- 不能把其他支線的「過」記成項目通過：項目判定只看 `shipped`。打開選項才過，算不算數是負責人的決定（待決第 61 題）。
- 不能說「FEBio 過不了 patch test」當成平台的結論：這裡只有這幾個小算例上的數字，照實列出，交給負責人。
- 不能說這是獨立驗證：算例是自己寫的，開發時看過同類算例。
- 不能改求解器預設，不能動門檻。限制 R04 與能力標籤不變。

## 輸出
- `results/gpufe_verify/v2/v0809_reg_patch_h1.json`、`v0809_reg_patch_h2.json`、`v0809_reg_patch_t1.json`、`v0809_reg_hertz_1.json`、`v0809_reg_hertz_2.json`
- `results/gpufe_verify/v2/v0809_reg_readout.json`
- 紀錄檔 `results/gpufe_verify/v2/logs/v0809_*`
- 結論稽核 `results/gpufe_verify/v2/GPUFE_V8V9_CONCLUSION_AUDIT.md`
