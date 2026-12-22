> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V5

Written: 2026-12-22 05:03 (+0800). **This file was written and committed before any computation that produces a conclusion was run.**

## Question and why we ask it
V5 of the plan: is the tangent matrix (the table of slopes that the Newton method uses to guess the next step) the derivative of the residual (the force imbalance)? Threshold of the plan: the convergence order of the Taylor remainder is 1.9–2.1; deliberate approximations must be stated.
Intuitive picture: the slope table is like the gradients marked on a map. Walk a small step e according to the map. The difference between the actual height and the height that the map predicts should shrink with the square of e (order 2). If the map left out one term, the difference shrinks only with the first power of e (order 1), and "difference ÷ step size ÷ slope" is the relative size of the term that was left out.
Known (from reading the program): the contact tangent has two deliberate approximations.
1. The master surface vertex normals are treated as constants (`contact.pair_forces*` takes nA, nB, nC as parameters).
2. When no friction is active and `matrix` is not `general`, the tangent of the frictionless contact takes the symmetric part (comment in `newton.py`: the interpolated-normal law is not conservative: symmetric part only).
So the order of the "as shipped" form is 1 when master surface nodes move, and this was already measured during development. What this registration asks is: **apart from these two stated approximations, does the tangent miss any other term**, and how large is each of the two approximations.
The use of this item: a term missing from the tangent does not affect the converged answer (the residual is correct). It affects only how much each step of the Newton method shrinks. But if the missing term is one that nobody knows about, it may be a program error.

## Data and construction (fixed in advance)
Program `gpufe/verify/v05c_taylor_normals.py` (commit 20e41dd; the rule constants are written in the program: step sizes from 3.2e-4 to 1e-9 mm, one level per 1/4 decade, `FLOOR_FACTOR=100`, `MIN_PAIRS=3`, `N_JUDGED=3`, `LO, HI = 1.9, 2.1`, `FAIL_BELOW=1.5`, `MIN_COVER=10`, control `CTL_SCALE=1.001` whose read-out must be 0.5e-3 to 2e-3, second control `CTL2_SCALE=1.0001`).
Each model state gets the same set of tests (direction v random, maximum node step size 1 mm):
- E: remove all contact (elements, springs, inertia), one test for node degrees of freedom and one for reduced degrees of freedom.
- A: all terms, nodal and reduced. FR: keep only the friction contact, move only the slave surface nodes / move the slave plus the master surface nodes. FL: keep only the frictionless contact, same as above.
- Each test is measured twice: `exact` (the residual that the solver actually computes) and `frozen` (when r(x + e v) is evaluated, the vertex normals are fixed at their values at x, which is equal to removing approximation 1).
- Control CTL: the tangent multiplied by 1.001 (a planted error of 0.1 %); CTL2: multiplied by 1.0001.
Avoiding switches of the contact state (required by the plan): between two neighbouring step sizes, the node test takes only the rows that are "not slave surface nodes or master surface nodes of a switching pair" (the force of one contact pair acts only on these four nodes); a switch = a change of open/stick/slip, a change of the master surface triangle, a change of whether the projection falls on the face/edge/corner of the triangle, or a change of the section of the rounded-corner penalty. The reduced test counts only the step sizes with "no switch at all".
The order of one test = the 3 pairs with the smallest step size among the countable step pairs (remainder ≥ 100 times the rounding noise floor R(1e-12)). Pass = all 3 orders are in [1.9, 2.1]; fail = not all inside and the order of the smallest pair is < 1.5 (a first-order term is visible); all others are recorded as "not resolved" (the asymptotic region lies below the noise floor); fewer than 3 countable pairs is recorded as "not computable (算不出)".
Seeds: 3 seeds per state (11, 12, 13), the worst seed decides. Development used only seeds 0 and 5.
Registered states (the input files existed before the registration, except the small examples of rows 5 and 6, which step 0 writes out):
| Name | Input | Probe t / iteration | Options | Group |
|---|---|---|---|---|
| `v05c_reg_deck` | `deck reg_fl 0 0.03 0.2` (the two-block example of gate 1c, μ = 0, press 0.03 mm, drag 0.2 mm) | — | — | writes the file |
| `v05c_reg_slip035` | `results/gpufe_verify/v2/runs/v15_reg_s035/case.feb` (slip example, μ 0.35) | 0.9/2 | default | A |
| `v05c_reg_slip02` | `runs/v15_reg_s02/case.feb` (μ 0.2) | 0.9/2 | default | A |
| `v05c_reg_stick650` | `runs/v15_reg_E650_r05/theta0/case.feb` (block, stick) | 0.75/1 | default | A |
| `v05c_reg_rot650` | `runs/v15_reg_E650_r09/theta10/case.feb` (the whole example rotated by 10 degrees, close to the slip limit) | 0.75/1 | default | A |
| `v05c_reg_fl` | `runs/v05c_reg_fl/case.feb` | 0.9/1 | `matrix="general"` | A |
| `v05c_reg_flsym` | same as above | 0.9/1 | default (symmetrized) | S |
| `v05c_reg_p038rel` | platform `human_study/al_v2/pilot_mu03rN/p038/w_flexion/case.feb` (production friction model, release step) | 2.6/3 | default | A |
| `v05c_reg_p079win` | platform `human_study/al_v2/pilot_mu03rN/p079/w_extension/case.feb` (production friction model, extension load window, dynamic step) | 3.8/2 | default | A |
| `v05c_reg_p005tied` | platform `human_study/al_v2/tied_cov_split/p005_gpu5/w_extension/case.feb` (tied model, extension window) | 3.8/2 | `matrix="general"` | A |
| `v05c_reg_p005sym` | same as above | 3.8/2 | default (symmetrized) | S |
Group A = the form that the solver actually uses when there is friction (non-symmetric), or `matrix="general"`. Group S = the default symmetrized form when no friction is active.
None of these states was probed during development: development used `v15_dev_s03` (μ 0.3), `v15_dev_E10_r05`, `v15_dev_E10_r09`, the μ = 0 small example (press 0.02, drag 0.3), and the production models p014 (t 2.35, t 3.9) and p121 (t 3.75). But the rules (the 3 pairs with the smallest steps, 1/4 decade, the "not resolved" category) were set only after I saw the development results of p014 (the first version used half a decade, and p014 read 1.76 and fell out of the band); so new states plus new seeds are the only data of this run that the rules have not seen.
Execution: `gpufe/verify/regrun.sh`, GPU 0, `OMP_NUM_THREADS=2`, each name in the table above is run once; at the end `v05c_reg_read` (`read v05c_reg` plus the 8 labels of group A) and `v05c_reg_readsym` (`read v05c_regsym reg_flsym reg_p005sym`).

## Read-out (fixed in advance)
Class of each state in group A (program `judge`): P1 (the two tests of E) and P2 (all computable frozen tests, among which `A nodal, frozen` must be computable) both pass, and control CTL responds (order of the smallest pair < 1.5, size of the first-order term 0.5e-3 to 2e-3) → pass; any frozen or E test "fails" → fail; the control does not respond, the probe point is not reached, or a necessary test is not computable → not computable; all others → not resolved.
Coverage: a contact state (stick, slip, frictionless) counts as tested only if some group A state with a pass keeps at least 10 slave surface nodes of that state in the all-terms test.
**Verdict of the whole registration (`v05c_reg_readout.json` of the 8 states of group A)**:
- Read-out `pass` (all pass, and stick, slip and frictionless are all tested) → "pass (通過)": no missing term is visible apart from the stated approximations.
- Any `fail` → "fail (不通過)".
- `not computable` → "not computable (算不出)"; `not resolved` or `not covered` → "cannot be judged (無法判定)".
Reported only, not judged: (a) the order and the first-order term size of the `exact` tests (the size of approximation 1); (b) the size of the frozen first-order term of the two states of group S (the size of approximation 2); (c) for each state with a pass, R ÷ (e |K v|) of the frozen test at the smallest countable step size, which is the upper bound of "there is no missing term larger than this"; (d) whether CTL2 responds (whether that state can see a missing term of 1e-4).
**Mapping to the status of plan item V5 (fixed now)**: the order of the as-shipped form is 1, so the literal threshold of the plan (1.9–2.1) is not met. So even if the whole verdict is "pass", the status of V5 is recorded only as "partly passed" (`FAILED_PART` in status.json), and "whether a stated deliberate approximation counts as a pass" is written as a pending item and handed to the project lead; until the project lead answers, V5 is not counted among the passed items. Whole verdict "fail" → `FAILED`; "not computable / cannot be judged" → stays `DEV`, with a note of which state was not resolved.

## Ruler checks (seven gates)
**V1 Dimension**: order = log(R_i ÷ R_j) ÷ log(e_i ÷ e_j), dimensionless; first-order term size = R ÷ (e |K v|), force ÷ force, dimensionless. The question asks "is the tangent the derivative of the residual", and the order of the Taylor remainder is exactly the definition of this. The same kind of quantity.
**V2 Null non-degeneracy**: the read-out does not always pass. Control CTL (tangent multiplied by 1.001) read order 1.0 and size 1.0e-3 on the 7 development states with two seeds; the `exact` test reads order 1 when master surface nodes move; the frozen test of the group S small example reads order 1.0 and size 1.8e-3.
**V3 Null shape**: not applicable (this is not a statistical test, there is no null distribution; |K v| is the norm of the full-model tangent times the direction, and it does not come close to 0).
**V4 Reachability**: it can be reached. The frozen judged orders of the 7 development states of group A lie between 1.977 and 2.015. The narrowest is the load window of the production model (1.977–2.015): the stick range is only at the nanometre level, only about 1 decade of the asymptotic region is left, and a new state may fall into "not resolved". The threshold 1.9–2.1 was set by the plan; "the 3 pairs with the smallest steps" and "1/4 decade" were set by me after seeing the development results (see above).
**V5 Comparability**: exact and frozen use the same x, the same v and the same set of step sizes, and differ only in whether the normals are fixed. The small examples of group A and group S differ only in the `matrix` option. The tests that keep only one kind of contact (FR, FL) keep the symmetric / non-symmetric form of the full model (the program fixes `_nonsym`).
**V6 Composite score**: not applicable.
**V7 Scale contrast**: known detectable effect: a planted 1e-3 (CTL) must be seen, otherwise that state is not computable; a planted 1e-4 (CTL2) was seen in all 7 development states. When the same state with the same seed is run again, the judged order differs by at most 0.0024 (the default options are not bit-for-bit repeatable); the band width is ±0.1. On the production models the frozen upper bound is about 7e-5 to 8e-5: this test cannot see a missing term smaller than that, and the conclusion sentence can only be written up to this upper bound.

## Gates and criteria (if the control fails, the result is void, we end early and do not look at the main result)
- All 13 names (1 file writing, 10 states, 2 read-outs) must have exit code 0.
- The control CTL of the 3 seeds of each state must respond; if it does not respond, that state is recorded as not computable (already in the verdict).
- P1 (no contact) of each state must pass; if it does not, the verdict is "fail" (the tangent of the elements / springs / inertia is wrong), and contact is not interpreted separately.
- `dirty_gpufe` in the provenance record will be true: `gpufe/verify/v17g_hold_restart.py` has uncommitted changes from another work line, and this program does not read it; `regrun.sh` checks that the other files of gpufe/ are equal to HEAD.
- During the registered computation no file in gpufe/ is changed, and none of my other work is put on GPU 0.

## Background consistency (whom this prediction must agree with)
- docs/GPUFE_VERIFICATION_PLAN.md: consistent. V5 says "convergence order 1.9–2.1; deliberate approximations must be stated" and "avoid stick/slip switching points"; this registration measures the two approximations separately, the verdict is only about "is there any other missing term", and the mapping to the V5 status is fixed separately (it is not taken as a pass on my own).
- results/gpufe_verify/v2/v05_tangent_w_extension.json: consistent. The element tangent differs from automatic differentiation by 5e-15; this time order 2.0 is expected for the E tests.
- results/gpufe_verify/v2/v05_taylor_dev_prod_t2.35.json: consistent. The old program (switches not excluded, normals not fixed) read 1.1–1.5 on p014 t 2.35; after this program removed the switching pairs and fixed the normals, development read 1.99–2.00.
- results/gpufe_verify/v2/v05c_devF_readout.json: consistent. It is the read-out of the final program version (commit 080b1a2; after it, 20e41dd changed only the key names of the state record) on the development states, and the predictions come directly from it.
- results/gpufe_verify/v2/v05c_devFsym_readout.json: consistent. The frozen order of the symmetrized small example is 1.0, size 1.8e-3; the order of the same example with `matrix="general"` is 2.0.
- results/gpufe_verify/v2/GPUFE_V15_CONCLUSION_AUDIT.md: consistent. The contact law is objective (rotation invariant); the tangent test of the example rotated by 10 degrees should be at the same level as the one not rotated.

## Predictions made in advance (right or wrong, both recorded)
1. Whole verdict: pass (all 8 states of group A pass; stick, slip and frictionless are all tested). The least certain is `v05c_reg_p079win` (load window): there is a 30 % chance that one seed falls into "not resolved", and then the whole verdict is "cannot be judged".
2. Frozen judged order of the group A small examples 1.99–2.01; production models 1.95–2.03.
3. The `exact` tests that move master surface nodes read order 1; first-order term size: small examples slip 1e-3 to 2e-3, stick 5e-5 to 1e-4, frictionless (general) about 1e-3; production models 3e-5 to 3e-3.
4. Group S: P2 of `v05c_reg_flsym` fails, frozen first-order term 1e-3 to 3e-3; `v05c_reg_p005sym`: if the facet joints are in contact in extension, P2 fails; if there is no contact (p121 in development had 0), it passes like `v05c_reg_p005tied`. I do not know in advance whether the facet joints are in contact.
5. For the tests that move only the slave surface nodes (FR / FL slave), exact and frozen are the same (the normals depend only on the master surface nodes).
6. All CTL controls respond (size 1.0e-3); all CTL2 controls respond.
7. The reduced tests of the production models (A reduced) are not computable (there are node switches at every step size), and this does not affect the verdict.

## What must not be said
- Do not say "V5 passes": the order of the as-shipped form is 1; the status of V5 is at most partly passed, pending the decision of the project lead.
- Do not say "the normals and the symmetrization are the only missing terms": say only "on the tested states, no other missing term larger than <upper bound> is visible", and write the upper bound as the number in the read-out file.
- Do not extend to things not tested: integration point contact (`contact_points="gauss"`, off by default) is not in this test; the switching points themselves (the plan requires avoiding them) are not; the nodes not kept in the tests (switching pairs) are not.
- Do not infer the convergence speed or the accuracy of the answer from the size of the approximations: the residual is computed exactly, the approximations affect only how much each step shrinks, and the iteration count was not measured here.
- Do not say gpufe is verified or can be used for ranking and verdicts; do not change the defaults and do not move the thresholds. Restriction R04 and the capability labels do not change.

## Output
- `results/gpufe_verify/v2/v05c_reg_*.json` (10 states), `v05c_reg_readout.json`, `v05c_regsym_readout.json`, example `results/gpufe_verify/v2/runs/v05c_reg_fl/case.feb`
- Log files `results/gpufe_verify/v2/logs/v05c_reg_*`
- Conclusion audit `results/gpufe_verify/v2/GPUFE_V5_CONCLUSION_AUDIT.md`

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V5 的預先註冊

寫成時間：2026-12-22 05:03 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
計畫的 V5：切線矩陣（Newton 法用來猜下一步的斜率表）與殘差（力的不平衡）是不是同一件事的導數。計畫的門檻：Taylor 餘項的收斂階 1.9–2.1；刻意的近似必須明說。
直覺圖像：斜率表像地圖上標的坡度。照地圖走一小步 e，實際高度與地圖預測的差應該隨 e 的平方縮小（階 2）。如果地圖少畫了一項，差只會隨 e 的一次方縮小（階 1），而「差 ÷ 步長 ÷ 坡度」就是少畫那一項的相對大小。
已知（讀程式）：接觸切線有兩個刻意的近似。
1. 主面頂點法向當常數（`contact.pair_forces*` 把 nA、nB、nC 當參數）。
2. 沒有摩擦作用、且 `matrix` 不是 `general` 時，無摩擦接觸的切線取對稱部分（`newton.py` 註解：the interpolated-normal law is not conservative: symmetric part only）。
所以「出廠原樣」的階在主面節點移動時是 1，這在開發時已量到。本註冊要問的是：**除了這兩個明說的近似之外，切線還有沒有少別的項**，以及這兩個近似各有多大。
這一項的用處：切線少一項不影響收斂後的答案（殘差是對的），只影響 Newton 法每一步縮小多少；但如果少的是沒人知道的一項，就可能是程式錯誤。

## 資料與構築（事先寫死）
程式 `gpufe/verify/v05c_taylor_normals.py`（commit 20e41dd；規則常數寫在程式裡：步長 3.2e-4 到 1e-9 mm 每 1/4 個十進位一階、`FLOOR_FACTOR=100`、`MIN_PAIRS=3`、`N_JUDGED=3`、`LO, HI = 1.9, 2.1`、`FAIL_BELOW=1.5`、`MIN_COVER=10`、對照 `CTL_SCALE=1.001` 讀數須在 0.5e-3 到 2e-3、第二對照 `CTL2_SCALE=1.0001`）。
每個模型狀態做同一組測試（方向 v 隨機、最大節點步長 1 mm）：
- E：拿掉全部接觸（元素、彈簧、慣性），節點自由度與縮減自由度各一。
- A：全部項，節點與縮減。FR：只留摩擦接觸，只動從面節點／動從面加主面節點。FL：只留無摩擦接觸，同上。
- 每個測試量兩次：`exact`（解算器實際算的殘差）與 `frozen`（評估 r(x + e v) 時把頂點法向固定在 x 的值，等於把近似 1 拿掉）。
- 對照 CTL：切線乘 1.001（植入 0.1 % 的錯）；CTL2：乘 1.0001。
避開接觸狀態切換（計畫要求）：節點測試在相鄰兩個步長之間，只取「不是切換對的從面節點或主面節點」的那些列（一對接觸的力只作用在這四個節點）；切換 = 開／黏／滑改變、主面三角形改變、投影落在三角形的面／邊／角改變、圓角懲罰的區段改變。縮減測試只計「完全沒有切換」的步長。
一個測試的階 = 可計入的步長對裡最小的 3 對（餘項 ≥ 100 倍捨入底噪 R(1e-12)）。過 = 3 個階都在 [1.9, 2.1]；不過 = 不在而且最小一對的階 < 1.5（看得到一次項）；其餘記「未解析」（漸近區低於底噪）；可計入不到 3 對記「算不出」。
種子：每個狀態 3 個種子（11、12、13），最差的種子決定。開發只用過種子 0 與 5。
註冊的狀態（輸入檔在註冊前就存在，除了 5、6 的小算例由第 0 步寫出）：
| 名字 | 輸入 | 探測 t／迭代 | 選項 | 組 |
|---|---|---|---|---|
| `v05c_reg_deck` | `deck reg_fl 0 0.03 0.2`（gate 1c 的兩塊算例，μ = 0，壓 0.03 mm、拖 0.2 mm） | — | — | 寫檔 |
| `v05c_reg_slip035` | `results/gpufe_verify/v2/runs/v15_reg_s035/case.feb`（滑動算例 μ 0.35） | 0.9／2 | 預設 | A |
| `v05c_reg_slip02` | `runs/v15_reg_s02/case.feb`（μ 0.2） | 0.9／2 | 預設 | A |
| `v05c_reg_stick650` | `runs/v15_reg_E650_r05/theta0/case.feb`（方塊，黏著） | 0.75／1 | 預設 | A |
| `v05c_reg_rot650` | `runs/v15_reg_E650_r09/theta10/case.feb`（整個算例轉 10 度，接近滑動極限） | 0.75／1 | 預設 | A |
| `v05c_reg_fl` | `runs/v05c_reg_fl/case.feb` | 0.9／1 | `matrix="general"` | A |
| `v05c_reg_flsym` | 同上 | 0.9／1 | 預設（對稱化） | S |
| `v05c_reg_p038rel` | 平台 `human_study/al_v2/pilot_mu03rN/p038/w_flexion/case.feb`（正式摩擦模型，釋放步） | 2.6／3 | 預設 | A |
| `v05c_reg_p079win` | 平台 `human_study/al_v2/pilot_mu03rN/p079/w_extension/case.feb`（正式摩擦模型，後伸負載窗口，動態步） | 3.8／2 | 預設 | A |
| `v05c_reg_p005tied` | 平台 `human_study/al_v2/tied_cov_split/p005_gpu5/w_extension/case.feb`（綁定模型，後伸窗口） | 3.8／2 | `matrix="general"` | A |
| `v05c_reg_p005sym` | 同上 | 3.8／2 | 預設（對稱化） | S |
A 組 = 解算器在有摩擦時實際用的形式（非對稱），或 `matrix="general"`。S 組 = 沒有摩擦作用時預設的對稱化形式。
這些狀態開發時都沒有探測過：開發用的是 `v15_dev_s03`（μ 0.3）、`v15_dev_E10_r05`、`v15_dev_E10_r09`、μ = 0 的小算例（壓 0.02、拖 0.3）、正式模型 p014（t 2.35、t 3.9）與 p121（t 3.75）。但規則（最小 3 對、1/4 十進位、「未解析」這一類）是看了 p014 的開發結果之後才定的（第一版用半個十進位，p014 讀到 1.76 掉出帶外）；所以新狀態加新種子是這次唯一沒被規則看過的資料。
執行：`gpufe/verify/regrun.sh`，GPU 0，`OMP_NUM_THREADS=2`，上表每個名字各跑一次；最後 `v05c_reg_read`（`read v05c_reg` 加 A 組 8 個標籤）與 `v05c_reg_readsym`（`read v05c_regsym reg_flsym reg_p005sym`）。

## 讀數（事先寫死）
A 組每個狀態的類別（程式 `judge`）：P1（E 的兩個測試）與 P2（所有可計算的 frozen 測試，其中 `A nodal, frozen` 必須可計算）都過、對照 CTL 有反應（最小一對的階 < 1.5，一次項大小在 0.5e-3 到 2e-3）→ pass；任何一個 frozen 或 E 測試「不過」→ fail；對照沒反應、探測點沒到、或必要測試算不出 → not computable；其餘 → not resolved。
涵蓋：一個接觸狀態（黏、滑、無摩擦）要在某個 pass 的 A 組狀態裡，全部項測試中留下至少 10 個該狀態的從面節點，才算有考到。
**整份註冊的判定（A 組 8 個狀態的 `v05c_reg_readout.json`）**：
- 讀數 `pass`（全部 pass 且黏、滑、無摩擦都有考到）→ 「通過」：除了明說的近似之外看不到少的項。
- 有任何 `fail` → 「不通過」。
- `not computable` → 「算不出」；`not resolved` 或 `not covered` → 「無法判定」。
只報告、不判定：(a) `exact` 測試的階與一次項大小（近似 1 的大小）；(b) S 組兩個狀態的 frozen 一次項大小（近似 2 的大小）；(c) 每個 pass 狀態 frozen 測試在最小可計步長的 R ÷ (e |K v|)，這是「沒有比這更大的漏項」的上界；(d) CTL2 有沒有反應（該狀態看不看得到 1e-4 的漏項）。
**計畫項目 V5 狀態的對應（現在就寫死）**：出廠原樣的階是 1，計畫字面上的門檻（1.9–2.1）沒有達到。所以即使整份判定「通過」，V5 的狀態也只記「部分通過」（status.json 的 `FAILED_PART`），並把「明說的刻意近似算不算過」寫成待決題交給負責人；負責人回答之前 V5 不計入通過的項數。整份判定「不通過」→ `FAILED`；「算不出／無法判定」→ 維持 `DEV`，寫明哪個狀態沒解析。

## 尺規驗證（七關）
**V1 量綱**：階 = log(R_i ÷ R_j) ÷ log(e_i ÷ e_j)，無因次；一次項大小 = R ÷ (e |K v|)，力 ÷ 力，無因次。問題問的是「切線是不是殘差的導數」，Taylor 餘項的階正是這件事的定義。同一種量。
**V2 虛無非退化**：讀數不會恆過。對照 CTL（切線乘 1.001）在開發的 7 個狀態、兩個種子上都讀到階 1.0、大小 1.0e-3；`exact` 測試在主面節點移動時讀到階 1；S 組的小算例 frozen 讀到階 1.0、大小 1.8e-3。
**V3 虛無形狀**：不適用（不是統計檢定，沒有虛無分布；|K v| 是全模型切線乘方向的範數，不會接近 0）。
**V4 可達性**：達得到。開發的 7 個 A 組狀態 frozen 判定階落在 1.977 到 2.015。最窄的是正式模型的負載窗口（1.977–2.015）：黏著範圍只有奈米等級，漸近區只剩約 1 個十進位，新狀態有可能落到「未解析」。門檻 1.9–2.1 是計畫定的；「最小 3 對」「1/4 十進位」是我看開發結果定的（見上）。
**V5 可比性**：exact 與 frozen 用同一個 x、同一個 v、同一組步長，只差法向是否固定。A 組與 S 組的小算例只差 `matrix` 選項。只留某類接觸的測試（FR、FL）沿用全模型的對稱／非對稱形式（程式固定 `_nonsym`）。
**V6 複合分數**：不適用。
**V7 尺度對比**：已知可偵測的效應：植入 1e-3（CTL）一定要看得到，否則該狀態算不出；植入 1e-4（CTL2）在開發的 7 個狀態都看得到。同一狀態同一種子重跑一次，判定階最多差 0.0024（預設選項不是逐位元可重複）；帶寬是 ±0.1。正式模型上 frozen 的上界約 7e-5 到 8e-5：比這更小的漏項本測試看不到，結論句只能寫到這個上界。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 13 個名字（1 個寫檔、10 個狀態、2 個讀出）都要結束碼 0。
- 每個狀態 3 個種子的對照 CTL 都要有反應；沒有反應該狀態記 not computable（已在判定裡）。
- 每個狀態的 P1（沒有接觸）要過；不過就是「不通過」（元素／彈簧／慣性的切線有錯），不另外解讀接觸。
- 來源紀錄的 `dirty_gpufe` 會是 true：`gpufe/verify/v17g_hold_restart.py` 有別條工作線未 commit 的修改，本程式不讀它；`regrun.sh` 檢查 gpufe/ 其餘檔案等於 HEAD。
- 註冊運算期間不改 gpufe/ 任何檔案，GPU 0 上不放我自己的其他工作。

## 背景一致性（這個預測要對得上誰）
- docs/GPUFE_VERIFICATION_PLAN.md：相容。V5 寫「收斂階 1.9–2.1；刻意近似須明說」「避開黏滑切換點」；本註冊把兩個近似分開量，判定只針對「有沒有別的漏項」，V5 狀態的對應另外寫死（不自行當成通過）。
- results/gpufe_verify/v2/v05_tangent_w_extension.json：相容。元素切線對自動微分的差 5e-15；本次 E 測試預期階 2.0。
- results/gpufe_verify/v2/v05_taylor_dev_prod_t2.35.json：相容。舊程式（不排除切換、不固定法向）在 p014 t 2.35 讀到 1.1–1.5；本程式把切換對拿掉、固定法向之後開發讀到 1.99–2.00。
- results/gpufe_verify/v2/v05c_devF_readout.json：相容。最終版程式（commit 080b1a2；之後 20e41dd 只改狀態紀錄的鍵名）在開發狀態上的讀出，預測直接來自它。
- results/gpufe_verify/v2/v05c_devFsym_readout.json：相容。對稱化的小算例 frozen 階 1.0、大小 1.8e-3；同一算例 `matrix="general"` 階 2.0。
- results/gpufe_verify/v2/GPUFE_V15_CONCLUSION_AUDIT.md：相容。接觸律是客觀的（轉動不變）；轉 10 度的算例切線測試應與不轉的同級。

## 事先預測（對錯都記）
1. 整份判定：通過（A 組 8 個狀態都 pass；黏、滑、無摩擦都有考到）。最沒把握的是 `v05c_reg_p079win`（負載窗口）：有 3 成機會某個種子落到「未解析」，那樣整份就是「無法判定」。
2. A 組小算例 frozen 判定階 1.99–2.01；正式模型 1.95–2.03。
3. `exact` 在主面節點移動的測試讀到階 1；一次項大小：小算例滑動 1e-3 到 2e-3、黏著 5e-5 到 1e-4、無摩擦（general）約 1e-3；正式模型 3e-5 到 3e-3。
4. S 組：`v05c_reg_flsym` 的 P2 不過，frozen 一次項 1e-3 到 3e-3；`v05c_reg_p005sym`：如果後伸時小面關節有接觸，P2 不過；如果沒有接觸（開發的 p121 是 0 個），就與 `v05c_reg_p005tied` 一樣過。小面關節有沒有接觸我事先不知道。
5. 只動從面節點的測試（FR／FL slave）exact 與 frozen 相同（法向只跟主面節點有關）。
6. 對照 CTL 全部有反應（大小 1.0e-3）；CTL2 全部有反應。
7. 正式模型的縮減測試（A reduced）算不出（每個步長都有節點切換），不影響判定。

## 不可以用來說的話
- 不能說「V5 通過」：出廠原樣的階是 1；V5 的狀態最多是部分通過，等負責人決定。
- 不能說「法向與對稱化是僅有的漏項」：只能說「在考到的狀態上，看不到比 <上界> 更大的其他漏項」，上界照讀出檔的數字寫。
- 不能推到沒考的東西：積分點接觸（`contact_points="gauss"`，預設關）不在本測試；切換點本身（計畫要求避開）不在；沒有留在測試裡的節點（切換對）不在。
- 不能從近似的大小推論收斂速度或答案的準確度：殘差是精確算的，近似只影響每一步縮小多少，這裡沒有量迭代次數。
- 不能說 gpufe 已驗證或可用於排名與判定；不能改預設、不能動門檻。限制 R04 與能力標籤不變。

## 輸出
- `results/gpufe_verify/v2/v05c_reg_*.json`（10 個狀態）、`v05c_reg_readout.json`、`v05c_regsym_readout.json`、算例 `results/gpufe_verify/v2/runs/v05c_reg_fl/case.feb`
- 紀錄檔 `results/gpufe_verify/v2/logs/v05c_reg_*`
- 結論稽核 `results/gpufe_verify/v2/GPUFE_V5_CONCLUSION_AUDIT.md`
