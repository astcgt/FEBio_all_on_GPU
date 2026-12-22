> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_V2A conclusion audit

**Audit time**: 2026-12-23 05:15 (+0800)
**Revision**: revised the same day at 06:0x after the second independent audit (wording narrowed, proviso as written in the registration, step 11 added); at 07:4x the re-pinning of cores by the operations agent was added to step 10. The verdict did not change.
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_V2A_PREREGISTRATION.md
**Verdict**: passed (通過)

## Conclusion sentence

The verdict of GPUFE_V2A (the same deformed state, element stress computed by each side) is "passed (通過)": for two designs that were not used in the development of V2a, p066 and p146 (p066 was used in the development of the V1d stage-switch check, and both were read by the V1 reader checks; those checks do not touch stress), the FEBio states at t 1.0, 1.5 and 1.995 were taken, and the node positions that FEBio printed were put into gpufe; of the 51 judged "element block × state" entries, the largest relative difference between the element stress of gpufe and of FEBio is 1.41e-5 (p066) and 1.25e-5 (p146), against the threshold 1e-4. The control of each material (one stiffness number changed by 0.1 %) reads 3.5e-4 to 1.0e-3 in its own block at the last state (the registered control gate), so the instrument can tell such a difference.
This verdict covers only the element stress (material law plus kinematics). The assembly of the nodal internal forces was not compared independently; the resultant on the driven rigid bodies is only listed and does not enter the verdict. 3 cage blocks of p146 at t 1.5 were not judged because the noise floor is above the rule.

## 1. Method

- Physical quantity measured by the instrument: rel = the largest |Cauchy stress component of gpufe − Cauchy stress component of FEBio| in one element block ÷ the largest absolute FEBio stress component of that block; stress ÷ stress, dimensionless. Both sides are the mean over the integration points of an element.
- Physical quantity of the truth / comparison object: the element stress that the FEBio log file prints (12 significant digits), for the same set of node positions and the same time; if the two sides have the same material law and the same kinematics, the theoretical value of rel is 0. Threshold 1e-4.
- Same kind of physical quantity: yes
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: deterministic computations against a threshold fixed in advance, with no sampling distribution; the denominator is the FEBio stress scale of each block, and the rule already keeps blocks with a scale of 0 or a noise floor above 3e-5 out of the verdict and lists them.

- Sample size: n = 2 designs × 3 states × 9 element blocks = 54 rows; 51 rows judged (all 27 rows of p066, 24 rows of p146). Controls: 2 designs × 7 materials (3, 4, 5, 29, 30, 31, 32), with only one parameter changed per material: E1 of the cortical bone, E of the trabecular bone and of material 5, G of the four cage mixtures. Noise floor: 3 seeds per row.
- Coverage: materials: cortical bone, trabecular bone, material 5 (the block of the disc or the facet joints), the four mixture ratios of the cage (0.25, 0.5, 0.75, 1.0). Time: only up to t 2 (end of the insertion stage), without the release stage and the load windows. The three states are not three independent load states: the stress scale of the C3 cortical bone is 4.09 MPa in all three states (p066); the stress of the cage blocks at t 1.0 and 1.5 is only 1.4e-4 to 0.15 MPa, and only the last state is loaded (0.98 to 3.05 MPa). So for the cage material there is only one "really loaded" state per design.
- The 3 rows not judged (allowed by the rule; not required blocks): cage_mix_0.25, 0.5, 0.75 of p146 at t 1.5, rel 5.8e-5, 4.9e-5, 3.9e-5, noise floor 4.3e-5, 3.2e-5, 3.2e-5, stress scale 1.4e-4 to 2.2e-3 MPa. The readings are 1.2 to 1.5 times the noise floor, and also below the threshold.
- Shape of the distribution of the denominator / null: not applicable (results/gpufe_verify/v2/v02a_reg_readout.json lists the stress scale and the noise floor row by row).

## 3. Background

- This conclusion must be consistent with these earlier results / literature:
  - results/gpufe_verify/v2/v02a_dev_p014_all.json: consistent. The development design (p014, static steps, three kinds of cage block) has rel 2.8e-7 to 1.7e-5 and controls 3.4e-4 to 1.0e-3; this one (dynamic steps, four kinds of cage block) has rel 3.0e-8 to 1.4e-5 in the judged rows and controls 3.5e-4 to 1.0e-3. The same order of magnitude.
  - results/gpufe_verify/v2/GPUFE_V3_CONCLUSION_AUDIT.md: consistent. V3 checked the same material laws on a single element against the analytical solution (difference 1.5e-8); this one is the whole model against FEBio, the difference is three orders of magnitude larger, but still below the threshold. The source of the difference was not investigated.
  - docs/GPUFE_VERIFICATION_PLAN.md: pending. The plan row says "compare element stress and internal force", and this one judges only the element stress; by the mapping fixed in the registration the status is recorded as PASSED with a proviso, and the internal-force part was not done.

## 4. Logic

1. Registration commit 4295325 (template time 04:00, commit 04:01:16), and the runs came only after it (FEBio from 04:21, read-out at 05:12); the three registered names `v02a_reg_p066`, `v02a_reg_p146`, `v02a_reg_read` all have exit code 0; before and after each run only `gpufe/verify/v17g_hold_restart.py` of another work line differs from HEAD inside `gpufe/`, which is why `dirty_gpufe` is true in the reports (evidence: results/gpufe_verify/v2/logs/v02a_reg_p066.before.txt)
2. The copy of the input file, with the added output requests removed, is byte-identical to the source file, true for both designs → FEBio computed the original model (evidence: results/gpufe_verify/v2/runs/v02a_reg_p066/v2a_deck.json)
3. The read-out program does not check "reaches t 2 within 45 minutes", so I checked by hand: p066 04:21:08 to 04:45:52 (1484 s), p146 04:47:32 to 05:10:35 (1383 s), both less than 2700 s; the last records are at t 2.1345 and 2.2374, both past t 2 → this condition for "cannot be computed" does not hold (evidence: results/gpufe_verify/v2/runs/v02a_reg_p146/stopped_at)
4. The read-out program does not check for non-finite numbers, so I checked by hand: rel and the noise floor of all 54 rows are finite numbers (evidence: results/gpufe_verify/v2/v02a_reg_readout.json)
5. All required blocks are judged (cortical and trabecular bone in three states; all 9 blocks in the last state); the controls of the 7 materials all read > 1e-4 in their own block at the last state (smallest 3.53e-4, C4 cortical bone of p146; over all three states it is 2.78e-4 to 1.00e-3) → it is not "cannot be computed" (evidence: results/gpufe_verify/v2/v02a_reg_readout.json)
6. rel of all 51 judged rows is ≤ 1e-4 (largest 1.41e-5, cage_mix_0.25 of p066 at t 1.0) → by the registered rule this is "passed"; the read-out program also prints VERDICT pass (evidence: results/gpufe_verify/v2/v02a_reg_readout.json)
7. The few largest rel values all fall in cage blocks with very small stress at t 1.0 and 1.5, at 1.2 to 1.6 times the noise floor, so it cannot be told whether they are real differences. The blocks of bone and of material 5 have rel 4.3e-7 to 6.0e-6, which is 1.8 to 11 times the noise floor; the loaded cage blocks of the last state have rel 3.0e-8 to 6.8e-7, which is 1.8 to 13 times the noise floor. This means there is a small repeatable difference between the two sides (at most 6e-6), and its cause was not investigated (evidence: results/gpufe_verify/v2/v02a_reg_p066.json)
8. Only listed, not in the verdict: the relative difference of the resultant force and the resultant moment on the driven rigid bodies is 4.5e-8 to 5.9e-7 and 1.4e-7 to 4.9e-7 (evidence: results/gpufe_verify/v2/v02a_reg_p146.json)
9. Predictions right or wrong: 1 is right (24.7 and 23.1 minutes). 2 is right. 3 is half right: bone ≤ 6.0e-6, judged cage blocks ≤ 1.4e-5, verdict passed; but the not-judged cage_mix_0.25 of p146 reads 5.8e-5 at t 1.5, above the 5e-5 that I wrote. 4 did not happen: the new mixture ratios and the dynamic steps did not make the judged cage blocks read a large rel. 5 is right (≤ 6e-7) (evidence: results/gpufe_verify/v2/GPUFE_V2A_PREREGISTRATION.md)
10. Deviations and usage, recorded as they are: what I ran is the copy with the added output requests, and the copy itself has no h24 record (the source case is valid today); the placeholder `hold_v02a_reg` in the shared scheduler was admitted only at 04:31:33 while FEBio started at 04:21:08, so for about 10 minutes the ledger was short by 4 threads. Usage: FEBio run time 0.80 hours registered plus 0.19 hours development, 0.99 hours in total (bound 2 hours; about 4.3 when converted to core-hours); the two registered GPU comparisons took about 101 seconds in total (bound 0.5 hours; the development comparisons were not timed one by one). One more thing, not done by me: the operations agent of the evolution repository, which makes a round every hour, re-pinned the 4 threads of this FEBio process to cores 32 to 35 at 05:10 (about 20 seconds before the lane stopped the FEBio run of p146) (its record: the line of 2026-12-23 05:07 in work/ops/foreman_actions.log). A registered run was touched from outside while it ran, and this is recorded as it is; the reason why the verdict is not affected: gpufe is compared on the very state that FEBio itself printed, the choice of cores does not change the comparison "the same state, stress computed once by each side", and the three states used (t ≤ 1.995) were all printed before the run was stopped (evidence: results/gpufe_verify/v2/logs/v02a_reg_p146.before.txt)
11. Deviation in the wording of the proviso (words added only after the results, recorded as they are): the third clause of the proviso fixed in the registration is "the rigid resultant has only a development number of one static design". The registered runs also printed the rigid-body resultant of these two dynamic designs (step 8; only listed, and it contains an inertia term that was not checked). Each record writes the registered clause as it is, and then marks this set of numbers separately as "also listed by the registered runs"; it does not change the verdict, and it is not the registered proviso (evidence: results/gpufe_verify/v2/GPUFE_V2A_PREREGISTRATION.md)

## 5. Scale

- This effect: largest relative difference of the judged rows 1.41e-5 (p066), 1.25e-5 (p146); in the loaded state (the last one) at most 3.7e-6 and 6.0e-6.
- Known detectable effect in the same batch of data: the controls (one stiffness number of one material multiplied by 1.001) read 3.53e-4 to 1.00e-3 in their own block at the last state.
- Ratio: 3.5 (smallest control reading 3.53e-4 ÷ threshold 1e-4). This means: a change of 0.1 % in the one tested parameter of each material (E1, E or G) reads at least 3.5 times the threshold at the last state and would be judged not passed; no control was made for the other parameters (E2, E3 and the shear moduli of the cortical bone, the Poisson ratios). This ratio is "control ÷ threshold" (following the precedent of the V7 audit); "this effect ÷ smallest control" is 0.04. the largest reading of this run is 0.14 times the threshold and 0.04 times the smallest control, and it sits close to the noise floor (1.2 to 1.6 times).

## 6. What cannot be claimed

- Do not say "the internal forces are the same": only the element stress was compared; the assembly of the nodal internal forces and the rigid-body resultant are not in the verdict. The status of plan item V2a is PASSED with a proviso, not a row that is done in full.
- Do not extend this to contact force, friction, convergence or time integration: this one does not touch them at all. Plan item V2 as a whole is still partly not passed (the node algorithm of V2b did not pass against FEBio).
- Do not extend this to states after t 2 (release stage and load windows), nor to material parameter ranges outside these two designs (the development design p014 is only a development observation, without a verdict).
- Do not say these two designs are designs that gpufe "has never seen": they were only not used in the development of V2a; p066 was used in the development of V1d, and both were read by the V1 reader checks.
- Do not say "the cage material was checked in all three states": the cage blocks are really loaded only in the last state; the three cage blocks of p146 at t 1.5 were not judged.
- Do not say that the stress of gpufe and of FEBio is "exactly the same": the bone blocks have a small difference above the noise floor (at most 6e-6), and its cause was not investigated.
- Do not say gpufe is verified or can be used for ranking and verdicts; restriction R04 and the capability labels do not change, and neither the defaults nor the thresholds were changed.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V2A 結論稽核

**稽核時間**：2026-12-23 05:15 (+0800)
**修訂**：同日 06:0x 依第二次獨立稽核修訂（用詞收窄、但書照註冊原文、加第 11 步）；07:4x 補記第 10 步的維運代理改綁核心。判定沒有變。
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_V2A_PREREGISTRATION.md
**判定**：通過

## 結論句

GPUFE_V2A（同一個變形狀態，兩邊各算元素應力）判「通過」：兩個沒有用在 V2a 開發的設計 p066、p146（p066 用過在 V1d 階段切換的開發，兩個都被 V1 的讀檔檢查讀過；這些檢查不碰應力），各取 FEBio 在 t 1.0、1.5、1.995 的狀態，把 FEBio 印的節點座標放進 gpufe；有判的 51 個「元素塊 × 狀態」裡，gpufe 與 FEBio 的元素應力最大相對差是 1.41e-5（p066）與 1.25e-5（p146），門檻 1e-4。每一種材料的對照（一個剛度參數改 0.1 %）在最後一個狀態（註冊的對照關）於自己的塊讀到 3.5e-4 到 1.0e-3，量具分得出來。
這個判定只涵蓋元素應力（材料律加運動學）。節點內力的組裝沒有獨立比對；受驅動剛體的合力只列出、不進判定。p146 有 3 個籠子塊在 t 1.5 因為噪音底超過規則而沒有判。

## 一、方法

- 器材量的物理量：rel = 一個元素塊裡 |gpufe 的 Cauchy 應力分量 − FEBio 的 Cauchy 應力分量| 的最大值 ÷ 該塊 FEBio 應力分量絕對值的最大值；應力 ÷ 應力，無因次。兩邊都是元素內積分點的平均。
- 真值／比較對象的物理量：FEBio 紀錄檔印的元素應力（12 位有效數字），同一組節點座標、同一個時間；兩邊若是同一個材料律與同一套運動學，rel 的理論值是 0。門檻 1e-4。
- 同一種物理量嗎：是
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：確定性的計算對事先寫死的門檻，沒有抽樣分布；分母是每個塊的 FEBio 應力尺度，規則已經把尺度為 0 或噪音底超過 3e-5 的塊排除在判定之外並列出。

- 樣本數：n = 2 個設計 × 3 個狀態 × 9 個元素塊 = 54 列；有判 51 列（p066 27 列全判，p146 24 列）。對照 2 個設計 × 7 種材料（3、4、5、29、30、31、32），每種材料只改一個參數：皮質骨的 E1、鬆質骨與材料 5 的 E、籠子四種混合的 G。噪音底每列 3 個種子。
- 覆蓋度：材料：皮質骨、鬆質骨、材料 5（椎間盤或小面關節的塊）、籠子四種混合比例（0.25、0.5、0.75、1.0）。時間：只到 t 2（植入段結束），沒有放開段與負載窗口。三個狀態不是三個獨立的受力狀態：C3 皮質骨的應力尺度三個狀態都是 4.09 MPa（p066）；籠子的塊在 t 1.0、1.5 的應力只有 1.4e-4 到 0.15 MPa，只有最後一個狀態是受力的（0.98 到 3.05 MPa）。所以籠子材料在「真的受力」的狀態，每個設計只有一個。
- 沒有判的 3 列（規則允許，不是必要的塊）：p146 的 cage_mix_0.25、0.5、0.75 在 t 1.5，rel 5.8e-5、4.9e-5、3.9e-5，噪音底 4.3e-5、3.2e-5、3.2e-5，應力尺度 1.4e-4 到 2.2e-3 MPa。讀數是噪音底的 1.2 到 1.5 倍，也在門檻之下。
- 分母／虛無的分布形狀：不適用（results/gpufe_verify/v2/v02a_reg_readout.json 逐列列出應力尺度與噪音底）。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - results/gpufe_verify/v2/v02a_dev_p014_all.json：相容。開發設計（p014，靜態步，三種籠子塊）rel 2.8e-7 到 1.7e-5、對照 3.4e-4 到 1.0e-3；這一份（動態步，四種籠子塊）有判的列 rel 3.0e-8 到 1.4e-5、對照 3.5e-4 到 1.0e-3。同一個量級。
  - results/gpufe_verify/v2/GPUFE_V3_CONCLUSION_AUDIT.md：相容。V3 用單一元素對解析解驗過同一批材料律（差 1.5e-8）；這一份是整個模型對 FEBio，差大三個數量級，但仍在門檻之下。差的來源沒有查。
  - docs/GPUFE_VERIFICATION_PLAN.md：待定。計畫列寫「比元素應力與內力」，這一份只判元素應力；照註冊寫死的對應，狀態記 PASSED 並帶但書，內力的部分沒有做。

## 四、邏輯

1. 註冊 commit 4295325（範本時間 04:00，commit 04:01:16），之後才跑（FEBio 04:21 起，讀出 05:12）；三個註冊名稱 `v02a_reg_p066`、`v02a_reg_p146`、`v02a_reg_read` 結束碼都是 0；每次執行前後 `gpufe/` 只有別條工作線的 `gpufe/verify/v17g_hold_restart.py` 與 HEAD 不同，所以報告裡 `dirty_gpufe` 是 true（證據：results/gpufe_verify/v2/logs/v02a_reg_p066.before.txt）
2. 輸入檔副本拿掉增加的輸出要求之後與原檔逐位元組相同，兩個設計都是 true → FEBio 算的是原來的模型（證據：results/gpufe_verify/v2/runs/v02a_reg_p066/v2a_deck.json）
3. 讀出程式沒有檢查「45 分鐘內到 t 2」，我用手查：p066 04:21:08 到 04:45:52（1484 秒），p146 04:47:32 到 05:10:35（1383 秒），都小於 2700 秒；最後一筆紀錄在 t 2.1345 與 2.2374，都過了 t 2 → 「算不出」的這一條不成立（證據：results/gpufe_verify/v2/runs/v02a_reg_p146/stopped_at）
4. 讀出程式沒有檢查非有限數，我用手查：54 列的 rel 與噪音底全部是有限數（證據：results/gpufe_verify/v2/v02a_reg_readout.json）
5. 必要的塊都有判（皮質骨與鬆質骨三個狀態；最後一個狀態 9 個塊全判）；7 種材料的對照在最後一個狀態於自己的塊都讀到 > 1e-4（最小 3.53e-4，p146 的 C4 皮質骨；三個狀態全部看是 2.78e-4 到 1.00e-3）→ 不是「算不出」（證據：results/gpufe_verify/v2/v02a_reg_readout.json）
6. 有判的 51 列 rel 都 ≤ 1e-4（最大 1.41e-5，p066 的 cage_mix_0.25 在 t 1.0）→ 照註冊的規則是「通過」；讀出程式印的也是 VERDICT pass（證據：results/gpufe_verify/v2/v02a_reg_readout.json）
7. 最大的幾個 rel 都落在 t 1.0、1.5 應力很小的籠子塊，是噪音底的 1.2 到 1.6 倍，分不出是不是真的差。骨頭與材料 5 的塊 rel 4.3e-7 到 6.0e-6，是噪音底的 1.8 到 11 倍；最後一個狀態受力的籠子塊 rel 3.0e-8 到 6.8e-7，是噪音底的 1.8 到 13 倍。這表示兩邊有一個重複得出來的小差（最大 6e-6），原因沒有查（證據：results/gpufe_verify/v2/v02a_reg_p066.json）
8. 只列出、不進判定：受驅動剛體的合力與合力矩相對差 4.5e-8 到 5.9e-7 與 1.4e-7 到 4.9e-7（證據：results/gpufe_verify/v2/v02a_reg_p146.json）
9. 預測對錯：1 對（24.7 與 23.1 分鐘）。2 對。3 對一半：骨頭 ≤ 6.0e-6、有判的籠子塊 ≤ 1.4e-5、判定通過；但沒有判的 p146 cage_mix_0.25 在 t 1.5 讀到 5.8e-5，超過我寫的 5e-5。4 沒有發生：新的混合比例與動態步沒有讓有判的籠子塊讀到大的 rel。5 對（≤ 6e-7）（證據：results/gpufe_verify/v2/GPUFE_V2A_PREREGISTRATION.md）
10. 偏離與用量照實記：我跑的是加了輸出要求的副本，副本本身沒有 h24 紀錄（原案例今天有效）；共用排程器的佔位 `hold_v02a_reg` 到 04:31:33 才被接受，FEBio 04:21:08 就啟動，帳面有約 10 分鐘少記 4 個執行緒。用量：FEBio 執行時間註冊 0.80 小時加開發 0.19 小時，共 0.99 小時（上限 2 小時；換成核小時約 4.3）；註冊的 GPU 比對兩次共約 101 秒（上限 0.5 小時；開發的比對沒有逐次計時）。另有一件不是我做的事：evo 每小時巡一次的維運代理在 05:10（p146 的 FEBio 被跑道停掉前約 20 秒）把這個 FEBio 程序的 4 個執行緒改綁到核心 32 到 35（它的紀錄：work/ops/foreman_actions.log 的 2026-12-23 05:07 那一行）。註冊運算進行中被外部動過，照實記；判定不受影響的理由：gpufe 比的是 FEBio 自己印出來的那個狀態，綁哪幾顆核心不改變「同一個狀態兩邊各算一次應力」這個比較，而且用到的三個狀態（t ≤ 1.995）都在運算被停之前印出（證據：results/gpufe_verify/v2/logs/v02a_reg_p146.before.txt）
11. 但書文字的偏離（結果之後才加的字，照實記）：註冊寫死的但書第三句是「剛體合力只有一個靜態設計的開發數字」。註冊運算也印了這兩個動態設計的剛體合力（第 8 步；只列出，裡面含沒有檢驗的慣性項）。各紀錄把註冊的原句照寫，再另外標明「註冊運算另外列出」這組數字；它不改變判定，也不是註冊的但書（證據：results/gpufe_verify/v2/GPUFE_V2A_PREREGISTRATION.md）

## 五、尺度

- 本效應：有判的列最大相對差 1.41e-5（p066）、1.25e-5（p146）；受力的狀態（最後一個）最大 3.7e-6 與 6.0e-6。
- 同批資料裡已知可偵測的效應：對照（一種材料的一個剛度參數乘 1.001）在最後一個狀態於自己的塊讀到 3.53e-4 到 1.00e-3。
- 比值：3.5（最小的對照讀數 3.53e-4 ÷ 門檻 1e-4）。意思是：每種材料被測的那一個參數（E1、E 或 G）改 0.1 %，在最後一個狀態讀到門檻的 3.5 倍以上，會被判不通過；其他參數（皮質骨的 E2、E3 與剪力模數、蒲松比）沒有做對照。這個比值是「對照 ÷ 門檻」（依 V7 稽核的前例）；「本效應 ÷ 最小對照」是 0.04。本次最大的讀數是門檻的 0.14 倍、最小對照的 0.04 倍，而且貼著噪音底（1.2 到 1.6 倍）。

## 六、不能宣稱

- 不能說「內力相同」：只比了元素應力；節點內力的組裝與剛體合力不在判定裡。計畫項目 V2a 的狀態是帶但書的 PASSED，不是整列做完。
- 不能推到接觸力、摩擦、收斂、時間積分：這一份完全不碰。計畫項目 V2 整體仍是部分不通過（V2b 的節點演算法對 FEBio 沒有通過）。
- 不能推到 t 2 之後（放開段與負載窗口）的狀態，也不能推到這兩個設計以外的材料參數範圍（開發設計 p014 只是開發觀察，沒有判定）。
- 不能說這兩個設計是 gpufe「完全沒看過」的設計：它們只是沒有用在 V2a 的開發；p066 用過在 V1d 的開發，兩個都被 V1 的讀檔檢查讀過。
- 不能說「三個狀態都驗過籠子材料」：籠子的塊只有最後一個狀態真的受力；p146 在 t 1.5 的三個籠子塊沒有判。
- 不能說 gpufe 與 FEBio 的應力「完全一樣」：骨頭的塊有一個高於噪音底的小差（最大 6e-6），原因沒有查。
- 不能說 gpufe 已驗證或可用於排名與判定；限制 R04 與能力標籤不變，預設與門檻都沒有動。
