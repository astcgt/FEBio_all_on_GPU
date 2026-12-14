> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_CTL2X

Written: 2026-12-13 18:41 (+0800). **This file was written and committed before any computation that produces a conclusion was run.**

## Question and why we ask it
The three items of stage 1 that already passed registration (V3 material stress, V4 objectivity, V5b normal force continuous at the stick-slip switch) each carry a "deliberately wrong control". The independent audit (`human_study/qa/audits/QA_AUDIT_2026-12-13_gpufe.md`, point 5) pointed out that these three controls do not follow item 4 of section 2 of the verification plan: the error injected by the control should be 2 times the threshold, and the read-out must catch it. The errors injected by the original controls were 20 times to tens of millions of times the threshold (the control of V4 is always very large whenever there is a rotation; the control of V5b does not pass through the function under test; the control of V3 moves only one stiffness).
This registration asks only one thing: **can these three read-outs tell apart an error of "2 times the threshold"? And at the same time, do they avoid reporting an error of "half the threshold" as exceeding?** The original pass verdicts of the three items are not judged again.

## Data and construction (fixed in advance)
- Program: `gpufe/verify/v_ctl2x.py` and `gpufe/` at commit `6a10f6d`. GPU 0, 2 CPU threads. Each command is run only once.
- The injected amounts are computed in advance from the thresholds (c = 2 and c = 0.5), not backed out from read-outs. The error is placed on the output of the program under test, and the read-out formula is the same as the program of the original registration.
- V4 (threshold 1e-8): `v_ctl2x.py v4 <input file> <original registered label> <new label>`, with the same two input files as STAGE1A:
  1. `human_study/al_v2/pilot_mu03rN/p131/w_extension/case.feb`, original label `stage1a_prod`, new label `ctl2x_prod`.
  2. `snapshot/reference/fsu_intact/ar_pos_z/fsu.feb`, original label `stage1a_fsu`, new label `ctl2x_fsu`.
  Defect (a): the x component of the node force of each element group (and of the springs) is multiplied by 1 + ε (a gain error in the fixed coordinate system, present in both evaluations); ε = c × 1e-8 ÷ geometry factor, where the geometry factor |f Qᵀ M − f M Qᵀ| / |f| is computed from the force of the unrotated state. Defect (b): ε |f_node| e_x is added to each node force, to test the net force read-out. Defect (c): defect (a) is applied to the whole model, to test the net moment read-out.
- V5b (threshold 1 %): `v_ctl2x.py v5b ctl2x stage1a`. Defect: the normal force returned by `contact.sliding_fn` is multiplied by 1 + ε when the node is not in the stick state, with ε = c × 0.01 ÷ (1 − c × 0.01). Three rounding widths (0.005, 1e-4, 1e-5 mm), ten penetrations. Rows with no contact force, or in which stick and sliding do not both occur, cannot be injected and are counted separately.
- V3 (threshold 1e-6): `v_ctl2x.py v3 v3_p105_ext ctl2x_p105_ext` and `v_ctl2x.py v3 v3_p093_flex ctl2x_p093_flex`. They use the single-element models left by the original registered run (`results/gpufe_verify/v2/runs/v03_<label>/mat*/case.feb`) and the same FEBio stress file (`stress.txt`). **FEBio is not run.** Defect: every modulus of that material (E, E1, E2, E3, G12, G23, G31, G, k) is multiplied by 1 + c × 1e-6 (the stress of these materials is linear in the whole set of moduli).

## Read-out (fixed in advance)
Each case has three kinds of read-out, with the same formula as the original registered program:
- Without injection: it must reproduce the original registered value (V4: the worst value ≤ 1e-8, and it differs from the original value by no more than half of the original value, because both are of the order of rounding error; V5b: the same as the original value, that is 0; V3: the worst value of each material differs from the original value by no more than one thousandth).
- Injected at 2 times the threshold: the read-out must be larger than the threshold (caught).
- Injected at 0.5 times the threshold: the read-out must not be larger than the threshold (no false alarm).

## Ruler checks (seven gates)
**V1 Dimension**: the read-out is a relative difference of force or stress (dimensionless), the same kind of quantity as the threshold. The question asks about "the discriminating power of the read-out relative to the threshold", the same kind of quantity.
**V2 Null non-degeneracy**: the read-out without injection (of order 1e-12 to 1e-8) is the null. The two read-outs with 2 times and 0.5 times injection must fall on the two sides of the threshold, and the three are not the same constant. Development results (tuning file p014): 2.0e-8 / 5.0e-9 against threshold 1e-8; 2.0e-6 / 5.0e-7 against threshold 1e-6; 2.0 % / 0.5 % against threshold 1 %.
**V3 Null shape**: this is not a statistical test, and there is no distribution. The denominators are the same as in the original registration (V4: the internal force norm of each group; V5b: the largest normal force; V3: the largest stress of that time step, with a floor of 1e-6 times the largest stress of that material).
**V4 Reachability**: the threshold comes from the plan and is not set by results. The double-precision rounding (of order 1e-12) is far smaller than the differences to be told apart (half the threshold to 2 times), so it is reachable in principle. The largest error of V3 without injection is 1.5e-8, and added to 5e-7 it is still below 1e-6.
**V5 Comparability**: the three read-outs differ only in the injected amount. The state, the input and the formula are all the same.
**V6 Composite score**: not applicable (there is no weighted sum).
**V7 Scale contrast**: the known detectable effect is the injected amount itself (2 times the threshold). There is no middle zone of "amplitude not large enough": if the 2 times is not caught or the 0.5 times raises a false alarm, it is a fail (不通過).

## Gates and criteria (if the control fails, the result is void, we end early and do not look at the main result)
- Gate: the read-out without injection must reproduce the original registered value (with the tolerances above). If it cannot be reproduced, the program or the input differs from the original registration, and that case is void (write "cannot be judged"). We do not look at the injected rows.
- Each case passes (通過) when all 2-times rows are caught and all 0.5-times rows raise no false alarm.
- Overall verdict: write "pass" only when all five commands (V4 two, V5b one, V3 two) pass. If any one fails, write "fail", and mark the original pass verdict of the corresponding item (V3, V4 or V5b) in `VERIFICATION.md` as "discriminating power of the read-out not proven".
- A pass this time **does not** add to the count of passed plan items.

## Background consistency (whom this prediction must agree with)
- `docs/GPUFE_VERIFICATION_PLAN.md`: consistent. Item 4 of section 2 requires the injected amount to be 2 times the threshold; this one does so. The thresholds are unchanged.
- `results/gpufe_verify/v2/GPUFE_STAGE1A_CONCLUSION_AUDIT.md`: consistent. The erratum has already withdrawn the statement "the control proves discrimination". This one fills that gap, and the original verdict is not judged again.
- `results/gpufe_verify/v2/GPUFE_V3_CONCLUSION_AUDIT.md`: consistent. Same as above. The original control moved only the first stiffness, and was 20 to 200 times the threshold.
- `results/gpufe_verify/v2/v_ctl2x_v4_dev_p014.json`: consistent. Development result (tuning file): every row caught at 2.0e-8, no false alarm at 5.0e-9.
- `results/gpufe_verify/v2/v_ctl2x_v3_dev_p014.json`: consistent. Development result: caught at 2.000e-6 to 2.003e-6, no false alarm at 5.000e-7 to 5.03e-7.
- `results/gpufe_verify/v2/v_ctl2x_v5b_dev.json`: consistent. Development result: caught at 0.0200, no false alarm at 0.0050. V5b has no input file, so the registered run and the development run are the same computation. It can count only as a record, not as a blind test.
- `human_study/DECISIONS.md`: consistent. Restriction R04 stays. The result of this one does not lift R04.

## Predictions made in advance (right or wrong, both recorded)
- Probability that all five commands pass: 95 %. The most likely places to go wrong: the fibre material group of the full segment file (this defect was not run during development), and the cortical bone, which has the largest error without injection in the two V3 states (1.5e-8).

## What must not be said
- Do not say V3, V4 and V5b are therefore "more right": this one says only that the read-outs can tell apart errors on the two sides of the threshold. It does not say the programs under test have no errors.
- Do not say the read-outs catch all kinds of errors: only one kind of defect was injected (V4: a gain error in the fixed coordinate system; V5b: a proportional error of the normal force of the sliding branch; V3: a proportional error of the whole set of moduli). The statement that the original control of V4 "cannot fail" does not change.
- Do not say the main read-out of V5b therefore has testing power: the normal force of the new formulation is computed before the stick-slip branch, so by its construction the main read-out is always 0, and V5b is still a regression check.
- Do not count this as a new passed item. The pass count is unchanged (3 of 23 numbered items pass in full, plus the sub-item V5b).
- Do not say gpufe is "verified": R04 stays.

## Output
`results/gpufe_verify/v2/v_ctl2x_v4_ctl2x_prod.json`, `v_ctl2x_v4_ctl2x_fsu.json`, `v_ctl2x_v5b_ctl2x.json`, `v_ctl2x_v3_ctl2x_p105_ext.json`, `v_ctl2x_v3_ctl2x_p093_flex.json`, `GPUFE_CTL2X_CONCLUSION_AUDIT.md`.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_CTL2X 的預先註冊

寫成時間：2026-12-13 18:41 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
階段 1 已註冊通過的三項（V3 材料應力、V4 客觀性、V5b 黏滑切換時法向力連續）各帶一個「故意做錯的對照」。獨立稽核（`human_study/qa/audits/QA_AUDIT_2026-12-13_gpufe.md` 第 5 條）指出這三個對照不符合驗證計畫第 2 節第 4 條：對照注入的錯應該是門檻的 2 倍，讀數必須抓到。原來的對照注入的錯是門檻的 20 倍到幾千萬倍（V4 的對照只要有旋轉就一定很大；V5b 的對照沒有經過被測的函式；V3 的對照只動一個勁度）。
本次只問一件事：**這三個讀數分辨得出「門檻的 2 倍」的錯嗎？同時不會把「門檻的一半」的錯誤報成超標嗎？** 三項原來的通過判定不重判。

## 資料與構築（事先寫死）
- 程式：commit `6a10f6d` 的 `gpufe/verify/v_ctl2x.py` 與 `gpufe/`。GPU 0，CPU 執行緒 2。每個指令只跑一次。
- 注入量由門檻事先算好（c = 2 與 c = 0.5），不是由讀數回推。錯誤放在被測程式的輸出上，讀數公式與原註冊的程式相同。
- V4（門檻 1e-8）：`v_ctl2x.py v4 <輸入檔> <原註冊標籤> <新標籤>`，兩份輸入檔與 STAGE1A 相同：
  1. `human_study/al_v2/pilot_mu03rN/p131/w_extension/case.feb`，原標籤 `stage1a_prod`，新標籤 `ctl2x_prod`。
  2. `snapshot/reference/fsu_intact/ar_pos_z/fsu.feb`，原標籤 `stage1a_fsu`，新標籤 `ctl2x_fsu`。
  缺陷 (a)：每個元素群（與彈簧）的節點力 x 分量乘上 1 + ε（固定座標系裡的增益誤差，兩次求值都有）；ε = c × 1e-8 ÷ 幾何因子，幾何因子 |f Qᵀ M − f M Qᵀ| / |f| 由未旋轉狀態的力算出。缺陷 (b)：每個節點力加上 ε |f_node| e_x，考淨力讀數。缺陷 (c)：整個模型套缺陷 (a)，考淨力矩讀數。
- V5b（門檻 1 %）：`v_ctl2x.py v5b ctl2x stage1a`。缺陷：`contact.sliding_fn` 回傳的法向力，在節點不是黏著狀態時乘上 1 + ε，ε = c × 0.01 ÷ (1 − c × 0.01)。三個圓角寬度（0.005、1e-4、1e-5 mm）、十個穿透量。沒有接觸力、或沒有同時出現黏著與滑動的列無從注入，另外計數。
- V3（門檻 1e-6）：`v_ctl2x.py v3 v3_p105_ext ctl2x_p105_ext` 與 `v_ctl2x.py v3 v3_p093_flex ctl2x_p093_flex`。用原註冊執行留下的單元素模型（`results/gpufe_verify/v2/runs/v03_<標籤>/mat*/case.feb`）與同一份 FEBio 應力檔（`stress.txt`）。**不跑 FEBio。** 缺陷：該材料的每一個模數（E、E1、E2、E3、G12、G23、G31、G、k）乘上 1 + c × 1e-6（這幾種材料的應力對整組模數是線性的）。

## 讀數（事先寫死）
每個案例三種讀數，公式與原註冊程式相同：
- 不注入：必須重現原註冊的值（V4：最差值 ≤ 1e-8，而且與原值相差不超過原值的一半，因為兩者都在捨入誤差的量級；V5b：與原值相同，也就是 0；V3：每個材料的最差值與原值相差不超過千分之一）。
- 注入 2 倍門檻：讀數必須大於門檻（抓到）。
- 注入 0.5 倍門檻：讀數必須不大於門檻（不誤報）。

## 尺規驗證（七關）
**V1 量綱**：讀數是力或應力的相對差（無量綱），與門檻同一種量；問題問的就是「讀數相對於門檻的分辨力」，同一種量。
**V2 虛無非退化**：不注入的讀數（1e-12 到 1e-8 的量級）就是虛無；注入 2 倍與 0.5 倍兩個讀數必須落在門檻兩側，三者不是同一個常數。開發結果（調參檔 p014）：2.0e-8 / 5.0e-9 對門檻 1e-8；2.0e-6 / 5.0e-7 對門檻 1e-6；2.0 % / 0.5 % 對門檻 1 %。
**V3 虛無形狀**：不是統計檢定，沒有分布。分母與原註冊相同（V4 各群內力範數；V5b 法向力最大值；V3 該時間步的最大應力，下限是該材料最大應力的 1e-6 倍）。
**V4 可達性**：門檻來自計畫，不是由結果定的。雙精度的捨入（1e-12 量級）遠小於要分辨的差（門檻的一半到 2 倍），所以原理上可達；V3 的不注入誤差最大 1.5e-8，加在 5e-7 上仍低於 1e-6。
**V5 可比性**：三種讀數只差注入量，狀態、輸入、公式都相同。
**V6 複合分數**：不適用（沒有加權和）。
**V7 尺度對比**：已知可偵測的效應就是注入量本身（門檻的 2 倍）。沒有「幅度不足」的中間地帶：2 倍沒抓到或 0.5 倍誤報，就是不通過。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 閘門：不注入的讀數必須重現原註冊的值（上面的容許差）。重現不了表示程式或輸入與原註冊不同，該案例作廢（寫「無法判定」），不看注入列。
- 每個案例通過：所有 2 倍列都抓到，而且所有 0.5 倍列都沒有誤報。
- 總判定：五個指令（V4 兩個、V5b 一個、V3 兩個）都通過才寫「通過」。任何一個不通過，寫「不通過」，並把對應那一項（V3、V4 或 V5b）的原通過判定在 `VERIFICATION.md` 標成「讀數的分辨力未證明」。
- 本次通過**不會**新增任何一項計畫項目的通過數。

## 背景一致性（這個預測要對得上誰）
- `docs/GPUFE_VERIFICATION_PLAN.md`：相容。第 2 節第 4 條要求注入量是門檻的 2 倍；本次照做。門檻不變。
- `results/gpufe_verify/v2/GPUFE_STAGE1A_CONCLUSION_AUDIT.md`：相容。更正段已撤回「對照證明有鑑別力」的說法；本次補的是那個缺口，原判定不重判。
- `results/gpufe_verify/v2/GPUFE_V3_CONCLUSION_AUDIT.md`：相容。同上；原對照只動第一個勁度、是門檻的 20 到 200 倍。
- `results/gpufe_verify/v2/v_ctl2x_v4_dev_p014.json`：相容。開發結果（調參檔）：每列 2.0e-8 抓到、5.0e-9 沒誤報。
- `results/gpufe_verify/v2/v_ctl2x_v3_dev_p014.json`：相容。開發結果：2.000e-6 到 2.003e-6 抓到，5.000e-7 到 5.03e-7 沒誤報。
- `results/gpufe_verify/v2/v_ctl2x_v5b_dev.json`：相容。開發結果：0.0200 抓到，0.0050 沒誤報；V5b 沒有輸入檔，註冊執行與開發執行是同一個計算，只能算紀錄，不是盲測。
- `human_study/DECISIONS.md`：相容。限制 R04 維持；本次結果不解除 R04。

## 事先預測（對錯都記）
- 五個指令都通過的機率 95 %。最可能出錯的地方：完整節段檔的纖維材料群（開發時沒有跑過這個缺陷），以及 V3 兩個狀態裡不注入誤差最大的皮質骨（1.5e-8）。

## 不可以用來說的話
- 不能說 V3、V4、V5b 因此「更對」：本次只說讀數分辨得出門檻兩側的錯，不說被測的程式沒有錯。
- 不能說讀數抓得到所有種類的錯：只注入了一種缺陷（V4：固定座標系的增益誤差；V5b：滑動分支法向力的比例誤差；V3：整組模數的比例誤差）。V4 的原對照「不可能失敗」這一點不變。
- 不能說 V5b 的主讀數因此有檢定力：新公式的法向力在黏滑分支之前就算好，主讀數依寫法恆為 0，V5b 仍是回歸檢查。
- 不能把這次算成新的通過項目；通過數不變（23 個編號裡 3 個全過，另加子項 V5b）。
- 不能說 gpufe「已驗證」：R04 維持。

## 輸出
`results/gpufe_verify/v2/v_ctl2x_v4_ctl2x_prod.json`、`v_ctl2x_v4_ctl2x_fsu.json`、`v_ctl2x_v5b_ctl2x.json`、`v_ctl2x_v3_ctl2x_p105_ext.json`、`v_ctl2x_v3_ctl2x_p093_flex.json`、`GPUFE_CTL2X_CONCLUSION_AUDIT.md`。
