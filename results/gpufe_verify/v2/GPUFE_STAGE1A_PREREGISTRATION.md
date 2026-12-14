> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_STAGE1A

Written: 2026-12-13 17:53 (+0800). **This file was written and committed before any computation that produces a conclusion was run.**

## Question and why we ask it
Two formulation-level items in stage 1 of the verification plan were both run during development. Now, as the rules require, we do each one formally once:
- **V4 Objectivity**: rotate a deformed model as a rigid body as a whole and translate it. The internal force should rotate with it and produce no extra force. A wrong answer means the element or material formulation treats "rotation" as "deformation".
- **V5b Normal force continuous at the stick-slip switch**: at the same contact point and the same penetration, the normal force of the stick state and of the sliding state should be the same. The formulation before 2026-12-13 differed by 99 % between the two at small penetration (listed in the plan as a known defect).
Both questions ask "does the equality hold to machine precision". They are not comparisons with FEBio.

## Data and construction (fixed in advance)
- gpufe: `gpufe/` at commit `9cfb721`. GPU 0, 2 CPU threads. Each read-out is run only once.
- V4: program `gpufe/verify/v04_objectivity.py`. Two input files, neither used during development:
  1. Production friction file `human_study/al_v2/pilot_mu03rN/p131/w_extension/case.feb` (label `stage1a_prod`): four element groups (including the pre-strained cage) and springs.
  2. Full segment file `snapshot/reference/fsu_intact/ar_pos_z/fsu.feb` (label `stage1a_fsu`): contains the fibre material.
  The deformation field and the rotation are fixed by the program (random seed 3; an affine deformation of ±5 % in each component plus a 2 % quadratic term; a rotation of 37 degrees about a skew axis, then a translation).
- V5b: program `gpufe/verify/v05b_stick_slip_normal.py` (label `stage1a`): one slave node pressed on a flat master face; the penetration is swept from separation to 0.02 mm (including 5.4e-5 mm); the tangential offset is swept from 0 (stick) to 100 times the Coulomb limit (sliding); the rounding width is swept once each for 0.005, 1e-4 and 1e-5 mm.

## Read-out (fixed in advance)
- V4: for each element group and the springs, |f(Qx+c) − Q f(x)| / |f(x)|; the net internal force and net moment of the whole model (relative to the sum of the absolute values of the node forces). Threshold: each one ≤ 1e-8 (the "Prop" threshold of the plan, already adopted).
- V5b: at the same penetration, the largest relative difference of the normal force between the stick and sliding states. Threshold: ≤ 1 % (plan). Two auxiliary checks: the jump of the tangential force on the two sides of the Coulomb limit ≤ 2e-6; the difference between F_t / F_n and μ during sliding ≤ 1e-9.

## Ruler checks (seven gates)
**V1 Dimension**: the read-outs of both questions are relative force differences (dimensionless). The question asks whether the forces are equal, so it is the same kind of quantity.
**V2 Null non-degeneracy**: the control of V4 is "compare directly without rotating the reference force", and this difference should be of order 1. The control of V5b is the old formulation before 12-13, which should differ a lot at a wide rounding width. Both controls are computed in the same run of the same program.
**V3 Null shape**: this is not a statistical test, and there is no distribution. Denominators: V4 uses the internal force norm of each group (development results 0.26 to 3.8e4, none zero); V5b uses the largest normal force, and rows with zero normal force are not given a relative difference.
**V4 Reachability**: in development the worst V4 was 9.2e-13 and V5b differed by 0, so the threshold is reachable in principle. The threshold comes from the plan and is not set by results.
**V5 Comparability**: the two states of V4 differ only by one rigid motion; the states of V5b differ only by the tangential offset.
**V6 Composite score**: not applicable (there is no weighted sum).
**V7 Scale contrast**: known detectable effects: the control row of V4 (0.45 in development) and the old formulation of V5b (0.92 in development). If a read-out this time exceeds the threshold, it is a fail (不通過). There is no middle zone of "amplitude not large enough".

## Gates and criteria (if the control fails, the result is void, we end early and do not look at the main result)
- Control 1 (V4): for each element group, the difference of "reference force not rotated" is > 1e-3. Otherwise V4 is void (the read-out cannot see a rotation error).
- Control 2 (V5b): the relative normal force difference of the old formulation at rounding 0.005 mm and penetration 5.4e-5 mm is > 1 %. Otherwise V5b is void.
- V4 passes: every read-out of both input files ≤ 1e-8.
- V5b passes: in every row of the three rounding widths the relative normal force difference ≤ 1 %, both auxiliary checks also pass, and at least one row really goes from stick to sliding.
- Overall verdict: write "pass (通過)" only if both questions pass. If any question fails, write "fail" and say which one.

## Background consistency (whom this prediction must agree with)
- `docs/GPUFE_VERIFICATION_PLAN.md` V4, V5b: consistent. The thresholds follow the plan. The "DELTA sweep" of V5b in the plan is covered by the three widths.
- `results/gpufe_verify/v2/v04_objectivity_dev_fsu_intact.json`: consistent. The development result is 9.2e-13 (a full segment file of another direction).
- `results/gpufe_verify/v2/v05b_stick_slip_normal_dev2.json`: consistent. The development result differs by 0, and the old-formulation control is 0.92.
- `results/gpufe_verify/gate1c/gate1c_report.json`: consistent. The wide-rounding control row of gate 1c measures something else (at wide rounding the normal force differs from FEBio by 209 %). V5b asks only whether stick and sliding agree with each other. It does not ask whether they agree with FEBio.
- `human_study/DECISIONS.md` 2026-11-06 item 3 and restriction R04: consistent. The result of this one does not lift R04.

## Predictions made in advance (right or wrong, both recorded)
- Probability that both files pass V4: 97 %.
- Probability that V5b passes: 97 %.

## What must not be said
- Do not say the contact force is objective: V4 covers only the element internal forces and the springs. Coordinate invariance of contact and friction is V15 of the plan.
- Do not say V5b covers all geometries: only one node on a plane was tested, not edges or vertices.
- Do not say the normal force at wide rounding (0.005 mm) is right: V5b says only that stick and sliding use the same normal force.
- Do not say gpufe is "verified": R04 stays.

## Output
`results/gpufe_verify/v2/v04_objectivity_stage1a_prod.json`, `v04_objectivity_stage1a_fsu.json`, `v05b_stick_slip_normal_stage1a.json`, `GPUFE_STAGE1A_CONCLUSION_AUDIT.md`.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_STAGE1A 的預先註冊

寫成時間：2026-12-13 17:53 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
驗證計畫階段 1 裡兩個公式層級的項目，開發時都跑過，現在照規矩各做一次正式的：
- **V4 客觀性**：把一個已變形的模型整個剛體旋轉再平移，內力應該跟著轉，而且不產生多餘的力。答錯表示元素或材料公式把「轉動」當成「變形」。
- **V5b 黏滑切換時法向力連續**：同一個接觸點、同一個穿透量，黏著狀態與滑動狀態的法向力應該相同。2026-12-13 之前的寫法在小穿透量時兩者差到 99 %（計畫列為已知缺陷）。
兩題都是「等式成立到機器精度嗎」的問題，不是與 FEBio 比。

## 資料與構築（事先寫死）
- gpufe：commit `9cfb721` 的 `gpufe/`。GPU 0，CPU 執行緒 2。每個讀數只跑一次。
- V4：程式 `gpufe/verify/v04_objectivity.py`。兩份輸入檔，開發時都沒有用過：
  1. 生產摩擦檔 `human_study/al_v2/pilot_mu03rN/p131/w_extension/case.feb`（標籤 `stage1a_prod`）：四個元素群（含預應變 cage）與彈簧。
  2. 完整節段檔 `snapshot/reference/fsu_intact/ar_pos_z/fsu.feb`（標籤 `stage1a_fsu`）：含纖維材料。
  變形場與旋轉由程式固定（亂數種子 3；每個分量 ±5 % 的仿射變形加 2 % 的二次項；繞斜軸轉 37 度再平移）。
- V5b：程式 `gpufe/verify/v05b_stick_slip_normal.py`（標籤 `stage1a`）：一個從節點壓在平的主面上；穿透量從分離掃到 0.02 mm（含 5.4e-5 mm）；切向偏移從 0（黏著）掃到庫倫極限的 100 倍（滑動）；圓角寬度 0.005、1e-4、1e-5 mm 各掃一次。

## 讀數（事先寫死）
- V4：每個元素群與彈簧的 |f(Qx+c) − Q f(x)| / |f(x)|；整個模型的淨內力與淨力矩（相對於節點力絕對值總和）。門檻：每一個 ≤ 1e-8（計畫的「提」門檻，已採用）。
- V5b：同一個穿透量下，黏著與滑動各狀態法向力的最大相對差。門檻：≤ 1 %（計畫）。兩個輔助檢查：庫倫極限兩側切向力的跳動 ≤ 2e-6；滑動時 F_t / F_n 與 μ 的差 ≤ 1e-9。

## 尺規驗證（七關）
**V1 量綱**：兩題的讀數都是力的相對差（無量綱），問題問的就是力是否相等，同一種量。
**V2 虛無非退化**：V4 的對照是「參考力不旋轉就直接比」，這個差應該是 1 的量級；V5b 的對照是 12-13 之前的舊寫法，在寬圓角下應該差很多。兩個對照都由同一支程式同一次執行算出。
**V3 虛無形狀**：不是統計檢定，沒有分布。分母：V4 用各群自己的內力範數（開發結果 0.26 到 3.8e4，都不是零）；V5b 用法向力最大值，法向力為零的列不算相對差。
**V4 可達性**：開發結果 V4 最差 9.2e-13、V5b 差 0，門檻在原理上可達。門檻來自計畫，不是由結果定的。
**V5 可比性**：V4 的兩個狀態只差一個剛體運動；V5b 的各狀態只差切向偏移。
**V6 複合分數**：不適用（沒有加權和）。
**V7 尺度對比**：已知可偵測的效應：V4 的對照列（開發時 0.45），V5b 的舊寫法（開發時 0.92）。本次讀數若超過門檻就是不通過，沒有「幅度不足」的中間地帶。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 對照 1（V4）：每個元素群「參考力不旋轉」的差 > 1e-3。否則 V4 作廢（讀數看不出旋轉錯誤）。
- 對照 2（V5b）：舊寫法在圓角 0.005 mm、穿透 5.4e-5 mm 的法向力相對差 > 1 %。否則 V5b 作廢。
- V4 通過：兩份輸入檔的每一個讀數 ≤ 1e-8。
- V5b 通過：三個圓角寬度的每一列法向力相對差 ≤ 1 %，兩個輔助檢查也過，而且至少有一列真的從黏著走到滑動。
- 總判定：兩題都通過才寫「通過」；任何一題不過，寫「不通過」並指出是哪一題。

## 背景一致性（這個預測要對得上誰）
- `docs/GPUFE_VERIFICATION_PLAN.md` V4、V5b：相容。門檻照計畫。計畫 V5b 的「DELTA 掃描」由三個寬度涵蓋。
- `results/gpufe_verify/v2/v04_objectivity_dev_fsu_intact.json`：相容。開發結果 9.2e-13（另一個方向的完整節段檔）。
- `results/gpufe_verify/v2/v05b_stick_slip_normal_dev2.json`：相容。開發結果差 0，舊寫法對照 0.92。
- `results/gpufe_verify/gate1c/gate1c_report.json`：相容。gate 1c 的寬圓角對照列量的是另一件事（寬圓角下法向力與 FEBio 差 209 %）；V5b 只問黏著與滑動之間是否一致，不問與 FEBio 是否一致。
- `human_study/DECISIONS.md` 2026-11-06 第 3 項與限制 R04：相容。本次結果不解除 R04。

## 事先預測（對錯都記）
- V4 兩份都通過的機率 97 %。
- V5b 通過的機率 97 %。

## 不可以用來說的話
- 不能說接觸力是客觀的：V4 只涵蓋元素內力與彈簧，接觸與摩擦的座標不變性是計畫的 V15。
- 不能說 V5b 涵蓋所有幾何：只測了平面上一個節點，沒有測邊與頂點。
- 不能說寬圓角（0.005 mm）下的法向力是對的：V5b 只說黏著與滑動用同一個法向力。
- 不能說 gpufe「已驗證」：R04 維持。

## 輸出
`results/gpufe_verify/v2/v04_objectivity_stage1a_prod.json`、`v04_objectivity_stage1a_fsu.json`、`v05b_stick_slip_normal_stage1a.json`、`GPUFE_STAGE1A_CONCLUSION_AUDIT.md`。
