> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V15

Written: 2026-12-14 19:55 (+0800). **This file was finished and committed before any computation that produces a conclusion was run.**

## Question and why we ask
Plan item V15: the answer of a frictional contact must not depend on how the coordinate axes are placed (rotating the whole contact pair by 10 degrees must not make it slide), and the energy account must balance (dissipation must not be negative; work done by external force = strain energy + dissipation).
Intuitive picture: tilt the whole table together with the book on it by 10 degrees and take a photo; the position of the book relative to the table must not change. The effort of pushing the book can only turn into deformation of the book and the table, or into frictional heat; it cannot appear from nothing.
This item bears on "is the slip amount trustworthy": if the algorithm secretly depends on the coordinate axes, or friction creates energy from nothing, the slip amount cannot be trusted.

## Data and construction (fixed in advance)
Program `gpufe/verify/v15_frame_energy.py` (thresholds are written in the program: `TOL_SLIP=1e-3` mm, `TOL_E=0.01`, `TOL_OBJ=1e-9`, `THETA=10` degrees, `T_SLIDE=0.85`).
Two kinds of deck (both in FEBio 2.5 format, static step):
- `block`: the block deck of V12 (the upper block E_up is pressed on a fixed lower block, mu 0.3, automatic penalty; the rigid plate on top is force-controlled, with normal force Fn and tangential force T = ratio x mu x Fn). From the same deck, another version is written "rotated as a whole by 10 degrees about the y axis" (node coordinates and force vectors rotated together).
- `slide`: the sliding deck of gate 1c (the top face is pressed down by displacement and then dragged 0.3 mm).
Six reports:
- `reg_E10_r05`: `block E=10 ratio=0.5 Fn=8 n=160`
- `reg_E10_r09`: `block E=10 ratio=0.9 Fn=8 n=160`
- `reg_E650_r05`: `block E=650 ratio=0.5 Fn=8 n=160`
- `reg_E650_r09`: `block E=650 ratio=0.9 Fn=8 n=160`
- `reg_s035`: `slide mu=0.35 press=0.04`
- `reg_s02`: `slide mu=0.2 press=0.01`
Development used Fn 6, mu 0.3 (press 0.04) and mu 0.5 (press 0.01); gpufe has not run any of the six registered parameter sets.
The increment count 160 was chosen after seeing development results: the energy account is accumulated with the trapezoid rule, and at 20, 80 and 160 increments the account error is 3.1 %, 0.8 % and 0.4 % of the external work (`v15_dev_E650_r09.json`, `v15_dev_E650_r09_n80.json`, `v15_dev_E650_r09_n160.json`), roughly inversely proportional to the increment count.
Two gpufe legs: `shipped` (all shipped defaults); `rmap` (shipped defaults plus `friction_anchor='return_map'`).
Execution: `gpufe/verify/regrun.sh`, GPU 0, `OMP_NUM_THREADS=2`; names `v15_reg_E10_r05`, `v15_reg_E10_r09`, `v15_reg_E650_r05`, `v15_reg_E650_r09`, `v15_reg_s035`, `v15_reg_s02` (each runs once), and finally `v15_read` (`v15_frame_energy.py read reg` plus the six report names).

## Read-outs (fixed in advance)
- A (coordinate invariance, whole solver): the rigid plate displacement computed on the deck rotated by 10 degrees, rotated back, minus the rigid plate displacement of the unrotated deck; the largest length over all increments (mm).
- B (coordinate invariance, contact force formula): on the finished state x, replace all node coordinates by Q x + b (Q is a rotation of 10 degrees about the axis (1, 2, 3), b is a translation) and compute the contact force again. Read "the largest difference between the rotated-back force and the original force / the largest force", whether the stick-slip flags are all the same, and the largest difference of the gap.
- C1 (energy balance, block): the maximum over all increments of |external work + work done by the contact force on the two blocks - strain energy| / the maximum of the external work. The strain energy is computed independently by this program from the node coordinates with the neo-Hookean formula.
- C2 (dissipation not negative): D = work absorbed by the interface - energy stored in the penalty springs. Read the lower of "the largest drop of D between two adjacent increments" and "the lowest value of D", divided by the maximum external work (block) or the final value of D (slide).
- C3 (sliding dissipation, slide): the increase of D in the sliding window (t >= 0.85) against mu x normal force x top-face travel, as a relative difference.
A leg "passes" on a report = all computations converge to t = 1, A <= 0.001 mm, the B force difference <= 1e-9, the flags are all the same, the gap difference <= 1e-9 mm (tested once for the original deck and once for the rotated deck), C1 <= 1 %, C2 >= −1 %, C3 <= 1 % (block has no C3; slide has no A and no C1).
Leg verdict = pass only if all six reports pass; if one is not computable (算不出), the result is not computable. Verdict of the whole registration = the `shipped` leg. `rmap` is listed separately.
The thresholds given by the plan are "slip <= 0.001 mm, energy difference <= 1 %". The 1e-9 of B and the −1 % of C2 (tolerance for account error) were set by me: the plan only says "dissipation >= 0".

## Yardstick check (seven gates)
**V1 Dimension**: A is length against a length threshold; B is the relative difference of force against force; C1, C2, C3 are relative differences of energy against energy. In each item numerator and denominator are the same kind of quantity.
**V2 Null non-degenerate**: there is no null distribution. A read-out does not always pass: each read-out has a "deliberately wrong" control (see the gates), and during development the controls all fired (`v15_dev_ctl.json`, `v15_dev_ctl_s.json`).
**V3 Null shape**: the denominator of C1 and C2 is the maximum external work; the external work of the hard block (650 MPa) is only 0.02 to 0.03 N·mm, so the denominator is small and the relative account error is largest. This is a known weak point and is written in the predictions.
**V4 Reachability**: reachable. In development (Fn 6, 160 increments) the C1 of the four block reports is 0.008 % to 0.51 % and the C2 is −0.01 % to −0.63 %; the C3 of slide is 0.11 % and 0.20 %.
**V5 Comparability**: the comparison object is the exact answer (unchanged under rotation, energy conserved, Coulomb dissipation), not FEBio. The FEBio A is only listed.
**V6 Composite score**: not applicable (each read-out is against its own threshold; no single score is built).
**V7 Scale contrast**: effects known to be detectable: the A of the control "not rotated back" is 0.0011 mm or more, the C1 of "strain energy 10 % too large" is 7 %, and the C3 of "mu 5 % too large" is 4.6 %. Differences with A below 1e-6 mm or energy difference below 0.1 % are not interpreted.

## Gates and criteria (if the control fails, the result is void: end early and do not look at the main result)
- All seven names must have exit code 0.
- Read-out controls (written in the program; a report in which a control does not fire is recorded as "not computable"): A without rotating back must be > 0.001 mm; B without rotating back must be > 1e-6; C1 with the strain energy multiplied by 1.1 must be > 1 %; C2 with the sign of the contact work reversed must be < −1 %; C3 with mu multiplied by 1.05 must be > 1 %.
- FEBio is not used as the gate: the shipped FEBio 4 itself does not satisfy A on this block deck (fact table `v15_facts_*.json`: the difference between rotated and unrotated is 0.001 to 0.067 mm; it takes new stick points at every increment and drifts).
- The `dirty_gpufe` of the source record will be true: `gpufe/verify/v17g_hold_restart.py` has uncommitted changes from another line of work, and this program does not read it; `regrun.sh` confirms that, apart from it, `gpufe/` is the same as HEAD.

## Background consistency (what this prediction must agree with)
- docs/GPUFE_VERIFICATION_PLAN.md: consistent. V15 is a new test listed by the plan, and the thresholds follow the plan.
- results/gpufe_verify/v2/GPUFE_V12_CONCLUSION_AUDIT.md: consistent. V12 measures drift; the default algorithm drifts on the soft block at 0.9 times, which is a positive dissipation in energy and does not violate C2.
- results/gpufe_verify/v2/GPUFE_V11_CONCLUSION_AUDIT.md: consistent. V11 confirmed that during sliding tangential force / normal force = mu (within 2 %); C3 measures energy on the same kind of deck.
- results/gpufe_verify/v2/v15_dev160_E650_r05.json: open. On the fully stuck hard block the final value of D is −0.5 % of the external work (threshold −1 %); when stuck the law is elastic and D should be 0, so this quantity is account and convergence error (inferred, not tested separately). The registered normal force is different, so it may or may not pass.

## Predictions in advance (record right and wrong)
The predictions come from the development decks (Fn 6); they are not independent.
1. Whole-registration verdict: pass (all six reports of `shipped` pass). Low confidence: the C2 of the two hard-block reports is predicted between −0.3 % and −0.9 %, less than 3 times from the threshold.
2. A: all leg x deck combinations <= 1e-9 mm.
3. B: all <= 1e-11, flags all the same.
4. C1: <= 0.6 %. C3: <= 0.3 %.
5. `rmap` and `shipped` give the same verdict.
6. All computations converge to t = 1, and all controls fire.

## What cannot be claimed
- We cannot say "the contact is objective during any rotation": A rotates the whole deck statically by one angle; B rotates at one state. The case "the whole contact pair follows a large rigid-body rotation during the computation" was not tested (the stick point stores barycentric coordinates on the master triangle, which should be objective by structure; this is said from the program, not measured).
- We cannot say the source of the energy error has been found: that the account error falls with the increment count is a trend seen in development and was not made into a verdict.
- We cannot record the result of the `rmap` leg as an item verdict. We cannot change the defaults or the thresholds. Restriction R04 and the capability labels do not change.
- We cannot extend this to the formal decks: these are small blocks, static steps, hexahedra; the formal decks are dynamic steps with tetrahedral bone.

## Output
- `results/gpufe_verify/v2/v15_reg_E10_r05.json`, `v15_reg_E10_r09.json`, `v15_reg_E650_r05.json`, `v15_reg_E650_r09.json`, `v15_reg_s035.json`, `v15_reg_s02.json`, `v15_reg_readout.json`
- Log files `results/gpufe_verify/v2/logs/v15_*`
- Conclusion audit `results/gpufe_verify/v2/GPUFE_V15_CONCLUSION_AUDIT.md`

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V15 的預先註冊

寫成時間：2026-12-14 19:55 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
計畫的 V15：摩擦接觸的答案不該跟座標軸怎麼擺有關（整對接觸轉 10 度，不該因此滑動），而且能量帳要對得起來（耗散不能是負的；外力做的功 = 應變能 + 耗散）。
直覺圖像：把整張桌子連同桌上的書一起斜放 10 度再照相，書相對桌子的位置不該變；推書花的力氣，只能變成書和桌子的變形，或是摩擦生熱，不能憑空多出來。
這一項關係「滑出量可不可信」：如果算法偷偷依賴座標軸，或是摩擦會憑空生出能量，滑移量就不能信。

## 資料與構築（事先寫死）
程式 `gpufe/verify/v15_frame_energy.py`（門檻寫在程式裡：`TOL_SLIP=1e-3` mm、`TOL_E=0.01`、`TOL_OBJ=1e-9`、`THETA=10` 度、`T_SLIDE=0.85`）。
兩種算例（都是 FEBio 2.5 格式、靜態步）：
- `block`：V12 的方塊算例（上塊 E_up 壓在固定的下塊上，μ 0.3，自動懲罰係數；頂上剛性板用力控制，正向力 Fn，切向力 T = ratio × μ × Fn）。同一份算例另外寫一份「整個繞 y 軸轉 10 度」的版本（節點座標與力向量一起轉）。
- `slide`：gate 1c 的滑動算例（頂面用位移壓下再拖 0.3 mm）。
六份報告：
- `reg_E10_r05`：`block E=10 ratio=0.5 Fn=8 n=160`
- `reg_E10_r09`：`block E=10 ratio=0.9 Fn=8 n=160`
- `reg_E650_r05`：`block E=650 ratio=0.5 Fn=8 n=160`
- `reg_E650_r09`：`block E=650 ratio=0.9 Fn=8 n=160`
- `reg_s035`：`slide mu=0.35 press=0.04`
- `reg_s02`：`slide mu=0.2 press=0.01`
開發用的是 Fn 6、μ 0.3（press 0.04）與 μ 0.5（press 0.01）；註冊的六組參數 gpufe 都沒有算過。
增量數 160 是看開發結果定的：能量帳用梯形法累加，增量 20、80、160 時帳面誤差是外功的 3.1 %、0.8 %、0.4 %（`v15_dev_E650_r09.json`、`v15_dev_E650_r09_n80.json`、`v15_dev_E650_r09_n160.json`），大致與增量數成反比。
gpufe 的兩個支線：`shipped`（全部出廠預設）；`rmap`（出廠預設加 `friction_anchor='return_map'`）。
執行：`gpufe/verify/regrun.sh`，GPU 0，`OMP_NUM_THREADS=2`；名字 `v15_reg_E10_r05`、`v15_reg_E10_r09`、`v15_reg_E650_r05`、`v15_reg_E650_r09`、`v15_reg_s035`、`v15_reg_s02`（各跑一次），最後 `v15_read`（`v15_frame_energy.py read reg` 加六個報告名）。

## 讀數（事先寫死）
- A（座標不變，整個解算器）：轉 10 度的算例算出的剛性板位移，轉回來，減掉沒轉的算例的剛性板位移；所有增量裡最大的長度（mm）。
- B（座標不變，接觸力公式）：在算完的狀態 x 上，把所有節點座標換成 Q x + b（Q 是繞 (1, 2, 3) 軸轉 10 度，b 是平移）再算一次接觸力。讀「轉回來的力與原來的力最大差 ÷ 最大的力」、黏滑旗標是否全同、間隙最大差。
- C1（能量平衡，block）：|外功 + 接觸力對兩塊做的功 − 應變能| 在所有增量裡的最大值 ÷ 外功的最大值。應變能由本程式用 neo-Hookean 公式從節點座標獨立算。
- C2（耗散不為負）：D = 介面吸收的功 − 懲罰彈簧存的能量。讀「D 相鄰兩個增量的最大下降」與「D 的最低值」兩者較低的那個，除以外功最大值（block）或 D 的終值（slide）。
- C3（滑動耗散，slide）：滑動窗口（t ≥ 0.85）裡 D 的增加量，對 μ × 正向力 × 頂面行程，相對差。
一個支線在一份報告上「過」= 所有運算收斂到 t = 1，A ≤ 0.001 mm，B 的力差 ≤ 1e-9、旗標全同、間隙差 ≤ 1e-9 mm（原算例與轉過的算例各考一次），C1 ≤ 1 %，C2 ≥ −1 %，C3 ≤ 1 %（block 沒有 C3，slide 沒有 A 與 C1）。
支線判定 = 六份報告都過才是過；有一份算不出就是算不出。整份註冊的判定 = `shipped` 支線。`rmap` 另外列出。
計畫給的門檻是「滑移 ≤ 0.001 mm、能量差 ≤ 1 %」。B 的 1e-9 與 C2 的 −1 %（容許帳面誤差）是我定的：計畫只寫「耗散 ≥ 0」。

## 尺規驗證（七關）
**V1 量綱**：A 是長度對長度門檻；B 是力對力的相對差；C1、C2、C3 是能量對能量的相對差。每一項分子分母同一種量。
**V2 虛無非退化**：沒有虛無分布。讀數不會恆過：每個讀數都有一個「故意弄錯」的對照（見閘門），開發時對照都跳出來（`v15_dev_ctl.json`、`v15_dev_ctl_s.json`）。
**V3 虛無形狀**：C1、C2 的分母是外功最大值；硬塊（650 MPa）的外功只有 0.02 到 0.03 N·mm，分母小，帳面誤差的相對值最大。這是已知的弱點，寫在預測裡。
**V4 可達性**：可達。開發（Fn 6、增量 160）四份 block 的 C1 是 0.008 % 到 0.51 %，C2 是 −0.01 % 到 −0.63 %；slide 的 C3 是 0.11 % 與 0.20 %。
**V5 可比性**：比較對象是精確答案（轉了不變、能量守恆、庫倫耗散），不是 FEBio。FEBio 的 A 只列出。
**V6 複合分數**：不適用（每個讀數各自對門檻，沒有合成一個分數）。
**V7 尺度對比**：已知可偵測的效應：對照「沒轉回來」的 A 是 0.0011 mm 以上，「應變能多 10 %」的 C1 是 7 %，「μ 多 5 %」的 C3 是 4.6 %。A 小於 1e-6 mm、能量差小於 0.1 % 的差別不解讀。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 七個名字都要結束碼 0。
- 讀數對照（寫在程式裡，不跳出來的報告記「算不出」）：A 不轉回來要 > 0.001 mm；B 不轉回來要 > 1e-6；C1 把應變能乘 1.1 要 > 1 %；C2 把接觸功的正負號弄反要 < −1 %；C3 把 μ 乘 1.05 要 > 1 %。
- FEBio 不當閘門：出廠的 FEBio 4 在這個方塊算例上自己就不滿足 A（事實表 `v15_facts_*.json`：轉與不轉差 0.001 到 0.067 mm；它每個增量重取黏著點，會漂）。
- 來源紀錄的 `dirty_gpufe` 會是 true：`gpufe/verify/v17g_hold_restart.py` 有別條工作線未 commit 的修改，本程式不讀它；`regrun.sh` 會確認除了它以外 `gpufe/` 與 HEAD 相同。

## 背景一致性（這個預測要對得上誰）
- docs/GPUFE_VERIFICATION_PLAN.md：相容。V15 是計畫列的新測試，門檻照計畫。
- results/gpufe_verify/v2/GPUFE_V12_CONCLUSION_AUDIT.md：相容。V12 量的是漂移；預設算法在軟塊 0.9 倍時會漂，這在能量上是正的耗散，不違反 C2。
- results/gpufe_verify/v2/GPUFE_V11_CONCLUSION_AUDIT.md：相容。V11 已確認滑動時切向力 ÷ 正向力 = μ（2 % 內）；C3 用同一類算例量能量。
- results/gpufe_verify/v2/v15_dev160_E650_r05.json：待定。全黏著的硬塊上 D 的終值是外功的 −0.5 %（門檻 −1 %）；黏著時定律是彈性的，D 應該是 0，這個量是帳面與收斂誤差（推測，沒有單獨測）。註冊的正向力不同，可能過也可能不過。

## 事先預測（對錯都記）
預測來自開發算例（Fn 6），不是獨立的。
1. 整份判定：通過（`shipped` 六份都過）。把握不高：硬塊兩份的 C2 預測在 −0.3 % 到 −0.9 % 之間，離門檻不到 3 倍。
2. A：六個支線×算例都 ≤ 1e-9 mm。
3. B：全部 ≤ 1e-11，旗標全同。
4. C1：≤ 0.6 %。C3：≤ 0.3 %。
5. `rmap` 與 `shipped` 同一個判定。
6. 所有運算收斂到 t = 1，對照全部跳出來。

## 不可以用來說的話
- 不能說「接觸在任何旋轉過程中都客觀」：A 是把整份算例靜態地轉一個角度；B 是在一個狀態上轉。沒有考「計算過程中整對接觸跟著剛體大轉動」的情形（黏著點存的是主面三角形上的重心座標，依結構應該客觀；這是依程式說的，不是量的）。
- 不能說能量誤差的來源已經查明：帳面誤差隨增量數下降是開發看到的趨勢，沒有做成判定。
- 不能把 `rmap` 支線的結果記成項目判定。不能改預設、不能動門檻。限制 R04 與能力標籤不變。
- 不能推到正式算例：這是小方塊、靜態步、六面體；正式算例是動態步、四面體骨頭。

## 輸出
- `results/gpufe_verify/v2/v15_reg_E10_r05.json`、`v15_reg_E10_r09.json`、`v15_reg_E650_r05.json`、`v15_reg_E650_r09.json`、`v15_reg_s035.json`、`v15_reg_s02.json`、`v15_reg_readout.json`
- 紀錄檔 `results/gpufe_verify/v2/logs/v15_*`
- 結論稽核 `results/gpufe_verify/v2/GPUFE_V15_CONCLUSION_AUDIT.md`
