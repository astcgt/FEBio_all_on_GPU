> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_V21D conclusion audit

**Audit time**: 2026-12-13 17:41 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_V21D_PREREGISTRATION.md
**Verdict**: fail (不通過)

## Conclusion sentence

V21D (the second attempt of V21a: gpufe steps on the FEBio time points in the dynamic steps, three new held-out windows) fails.
All three reached t 4.0. p105 extension is met: the end difference is 0.005 mm (0.6 % of the FEBio end slip), the largest difference inside the window is 0.008 mm, and the tolerance is 0.041 mm. p093 flexion is not met: the end difference is 0.128 mm (10.5 %), and the tolerance is 0.061 mm. p110 flexion is on the threshold: the end difference is 0.0235 mm, the tolerance is 0.0204 mm, and it exceeds it by only 0.003 mm.
The difference of p093 does not accumulate slowly: up to t 3.95 the largest difference is 0.053 mm (within the tolerance); at t 3.976 (moment about 2700 N·mm, already above the target moment of 1500 N·mm) gpufe computes a sudden rebound (within one increment the cage slip goes back by 0.034 mm, and the contact normal force falls from 207 to 172 N), and FEBio does not have this rebound.

## 1. Method

- Physical quantity measured by the instrument: the slip vector s(t) computed by gpufe (mean displacement of all cage nodes minus mean displacement of the C4 endplate nodes, mm), linearly interpolated to the FEBio output times.
- Physical quantity of the truth / comparison target: the same slip vector computed from the displacements of the same set of nodes written by FEBio for the same input file (mm). FEBio is the comparison target, not the truth.
- Same kind of physical quantity: yes
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: there are only three held-out inputs, and for each the displacement difference (mm) is compared with the tolerance fixed in advance; the denominators of the percentages are the FEBio end slips 1.223, 0.829 and 0.408 mm, all larger than 0.4 mm, so they are not degenerate (the 0.408 mm of p110 is just on the line, so it is also reported in mm).

- Sample size: n = 3 held-out inputs (p093 flexion, p105 extension, p110 flexion), with 112, 26 and 377 FEBio output times.
- Coverage: three designs, two load directions, one friction coefficient (0.3). Together with the three of V21a, six windows and five designs.

## 3. Background

- This conclusion must be consistent with the following earlier results / literature:
  - `results/gpufe_verify/v2/GPUFE_V21A_CONCLUSION_AUDIT.md`: consistent. V21a failed the first time; this run has a different condition (stepping on the FEBio time points), and the result is still fail. The ones that failed both times are flexion windows; of the extension windows, two of three are met and one is on the threshold.
  - `results/gpufe_verify/v2/GPUFE_V21C_CONCLUSION_AUDIT.md`: consistent. V21C is void; this run used the halving rule written in advance after it, the extra intermediate points are 6, 3, 0, and no FEBio time point was missed.
  - `results/gpufe_verify/v2/v20_window_dev_p014_mp.json`: consistent. The development result of the tuning file (extension) is very good (0.0028 / 0.0135 mm); in this run the extension one is also good, and flexion is not. Tuning was done only on an extension window, and this is the direction to expect.
  - `docs/GPUFE_VERIFICATION_PLAN.md` V21 and section 5: consistent. V21 stays not passed. V20 / V21 of the plan write about comparing the "verdict metric" (the read-out at the moment of the target moment), and the read-out registered this time is the whole window up to t 4.0, which is stricter than the plan; the exploratory read-out is in step 6 of the logic and does not change the verdict.
  - `human_study/DECISIONS.md` 2026-11-06 item 3 and restriction R04: consistent. The result of this run does not lift R04.
  - `results/gpufe_verify/gate1c/gate1c_report.json`: open. The normal force of the block test is 3 % higher than FEBio, the cause is not quantified; its relation to the difference of the flexion windows was not checked.

## 4. Logic

1. All three reached t 4.0 (1008, 379, 2046 s, all within the time limit of 3000 s); all of the FEBio time points 189, 69, 415 were stepped on, and because of halving there were 6, 3, 0 extra intermediate points → no "not computable" (evidence: complete, missed_febio_points, extra_points in results/gpufe_verify/v2/v21d_readout.json)
2. Tolerance L = max(5 % × FEBio end slip, 0.02 mm) = 0.0611, 0.0414, 0.0204 mm; R1-end 0.1283, 0.0050, 0.0235 mm; R1-whole 0.1283, 0.0079, 0.0235 mm → p093 and p110 are not met → by the registered overall verdict it is "fail" (evidence: r1_end_mm, r1_max_mm, L_mm, verdict in results/gpufe_verify/v2/v21d_readout.json)
3. R2: the largest difference of the C3 x position is 8.7 %, 3.9 %, 7.6 %, and of the z position 18.2 %, 0.2 %, 1.5 % → only p105 is within 5 % (evidence: r2_x, r2_z in results/gpufe_verify/v2/v21d_readout.json)
4. Where the difference of p093 arises: at the start of the window the difference is 0.012 mm; up to t 3.95 the largest is 0.053 mm (t 3.711); the largest difference is at t 4.0. In the increment at t 3.976 gpufe used 43 iterations, and the slip went back by 0.034 mm in one step; the largest single-step backward move of FEBio in the whole window is only 0.0004 mm. The vertical reaction force of C3 left −100 N on both sides (FEBio up to −71.7 N, gpufe up to −83.0 N), which means that both sides have dynamic events in this part, but they go different ways (evidence: results/gpufe_verify/v2/v21d_history_explore.json)
5. The difference of p110 accumulates slowly: 0.008 mm at the start of the window, 0.023 mm at t 3.90, 0.0235 mm at the end; it exceeds the tolerance by 0.003 mm, smaller than the known detectable 0.01 mm → this is "on the threshold", and this one alone cannot tell pass from fail (evidence: results/gpufe_verify/v2/v21d_history_explore.json)
6. Exploratory read-out (computed after the results were out, not a verdict): the formal verdict program reads the state "at the moment the reaction moment reaches the target moment of 1500 N·mm". The difference of the slip vector of the two sides at that moment: p093 0.0217 mm (2.4 % of the FEBio 0.886 mm), p110 0.0099 mm (FEBio 0.158 mm, smaller than 0.4 mm, so no percentage); the moment of the two extension windows never reaches 1500 N·mm (p105 maximum 592 N·mm), and the verdict program uses the window end (evidence: results/gpufe_verify/v2/v21_target_moment_explore.json)
7. Gate 1 (file-reader audit with 0 defects) and gate 2 (the low-load control row of gate 1c, the negative controls of gate 1e, the p062 regression with 961 iterations) all hold → this run is valid (evidence: results/gpufe_verify/v2/v01_reader_audit_dev_holdout2.json, results/gpufe_verify/gate1c/gate1c_report.json, results/gpufe_verify/gate1e/gate1e_report.json, results/gpufe_verify/v2/v22_speed_regress2_p062_tied.json)
8. Code version: the commit recorded in the three result files is 777d853 (the commit of the registration); the `gpufe/` folder has no difference from a27e693 to 777d853; after the run there is one more untracked read-out program `gpufe/verify/v21_holdout_readout.py` (written during the run, not loaded by the solver). The reason for the dirty flag being true is the same as listed in the registration (evidence: results/gpufe_verify/v2/logs/v21d_git_before.txt, results/gpufe_verify/v2/logs/v21d_git_after.txt)
9. The file-reader audit did not print the column "FEBio static friction memory on" for the p093 window (the other two have it); the FEBio log file of the p093 window has the two lines of the static friction memory, so it is on. This is only a display gap of the audit program, and does not affect gate 1 (evidence: results/gpufe_verify/v2/v01_reader_audit_dev_holdout2.json)

Right or wrong of the predictions made in advance: all three finish (predicted 65 %) → right. R1 met for each (predicted 75 %) → only one of the three. At least one x of R2 exceeds 5 % (predicted 60 %) → right, two. Predicted overall verdict "grey zone" → actual "fail", worse than predicted. Together with V21a, I overestimated the degree of agreement of the flexion windows both times.

## 5. Scale

- This effect: R1-whole 0.128, 0.008, 0.0235 mm (10.5 %, 1.0 %, 5.8 % of the FEBio end slip).
- Known detectable effect in the same data: 0.01 mm (registration V7); the R1-whole of V21a with default increments is 0.036–0.092 mm.
- Ratio: 2.10 (the largest one, p093 flexion: 0.1283 mm ÷ tolerance 0.0611 mm; the other two are 0.19 and 1.15). p093 exceeds the tolerance by 0.067 mm, which is 6.7 times the known detectable effect, so the excess is real. p110 exceeds it by only 0.003 mm, on the threshold. The overall verdict "fail" is decided by p093.

## 6. What cannot be claimed

- Do not say gpufe is "verified" or can be used for ranking or verdicts: R04 stays, and V21 has not passed.
- Do not say "stepping on the FEBio time points gives agreement": this is so for the extension window, and not for the flexion windows.
- Do not say "at the moment of the target moment the difference is only 2.4 %, so it actually passed": that is a read-out chosen after the results were out, and it can only be the design basis of the next registration.
- Do not say that the rebound of p093 at t 3.976 is an error of gpufe or an error of FEBio: we know only that both sides have dynamic events in that part and go different ways, and the cause is not quantified.
- Do not say gpufe also agrees with FEBio with its own increments: V21a already measured a disagreement.
- Do not say the result has converged with respect to the time increment, and do not say which side is more accurate.
- Do not report a speed ratio: the time of FEBio is only the window, and the time of gpufe is the whole process.
- These three held-out inputs are used up; if the code is changed and compared again later, other held-out inputs must be chosen.

## Erratum (2026-12-13 18:26, after the independent audit `human_study/qa/audits/QA_AUDIT_2026-12-13_gpufe.md`; verdict unchanged)

- Extra intermediate points: p093 has 8, not 6. The read-out program originally counted only the rows after the first FEBio time point, and missed the two points produced by a halving at the start of the follower-load step (t 3.0125, 3.025). The program was changed to count from the start of the step, and `v21d_readout.json` was regenerated; the three are 8 (p093), 3 (p105), 0 (p110). All FEBio time points are still stepped on.
- "The ones that failed both times are flexion windows" is not accurate: by the registered rule (met only if ≤ L), the p038 extension of V21A is also not met (it exceeds by 0.0016 mm). "On the threshold" is a description added afterwards, and there is no threshold band in the registration; by the rule, p110 and p038 extension are both "not met".
- Step 4 of the logic mentions that the FEBio reaction force left −100 N. Source and range added: the force-residual read-out of the verdict program (rb_fres_max in `results/method/fric/pilot_mu03rN__*.e04.json`) is 34.1 N for p093 flexion; the other five of the six compared windows are 0.35–4.78 N. Windows in the same batch that were not compared also have large ones: p117 flexion 39.7, p086 flexion 29.5, p079 extension 20.1, p125 flexion 11.2 N. So p093 is not the only window with this situation; when choosing held-out windows later, look at this read-out first.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V21D 結論稽核

**稽核時間**：2026-12-13 17:41 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_V21D_PREREGISTRATION.md
**判定**：不通過

## 結論句

V21D（V21a 第二次：gpufe 在動態步驟踩 FEBio 的時間點，三份新的保留窗口）不通過。
三份都算到 t 4.0。p105 伸展符合：終點差 0.005 mm（FEBio 終點滑動量的 0.6 %），窗口內最大差 0.008 mm，容許值 0.041 mm。p093 屈曲不符合：終點差 0.128 mm（10.5 %），容許值 0.061 mm。p110 屈曲在門檻上：終點差 0.0235 mm，容許值 0.0204 mm，只超出 0.003 mm。
p093 的差不是慢慢累積的：到 t 3.95 為止最大差 0.053 mm（在容許值內）；在 t 3.976（力矩約 2700 N·mm，已超過目標力矩 1500 N·mm）gpufe 算出一次突然的回彈（一個增量內 cage 滑動量倒退 0.034 mm、接觸法向力由 207 降到 172 N），FEBio 沒有這個回彈。

## 一、方法

- 器材量的物理量：gpufe 算出的滑動向量 s(t)（cage 全部節點位移的平均減 C4 終板節點位移的平均，mm），線性內插到 FEBio 的輸出時間。
- 真值／比較對象的物理量：FEBio 對同一份輸入檔寫出的同一組節點的位移，算出的同一個滑動向量（mm）。FEBio 是比較對象，不是真值。
- 同一種物理量嗎：是
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：只有三份保留輸入，逐份比位移差（mm）與事先寫死的容許值；百分比的分母是 FEBio 的終點滑動量 1.223、0.829、0.408 mm，都大於 0.4 mm，沒有退化（p110 的 0.408 mm 剛好在界線上，所以它同時報 mm）。

- 樣本數：n = 3 份保留輸入（p093 屈曲、p105 伸展、p110 屈曲），各 112、26、377 個 FEBio 輸出時間。
- 覆蓋度：三個設計、兩個載荷方向、一個摩擦係數（0.3）。與 V21a 的三份合計六份窗口、五個設計。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - `results/gpufe_verify/v2/GPUFE_V21A_CONCLUSION_AUDIT.md`：相容。V21a 第一次不通過；本次條件不同（踩 FEBio 時間點），結果仍是不通過。兩次不過的都是屈曲窗口，伸展窗口三份裡兩份符合、一份在門檻上。
  - `results/gpufe_verify/v2/GPUFE_V21C_CONCLUSION_AUDIT.md`：相容。V21C 作廢；本次用了它之後事先寫好的切半規則，多踩的中間點是 6、3、0 個，FEBio 的時間點沒有漏踩。
  - `results/gpufe_verify/v2/v20_window_dev_p014_mp.json`：相容。調參檔（伸展）的開發結果很好（0.0028／0.0135 mm）；本次伸展那一份也很好，屈曲不好。調參只在伸展窗口上做過，這是預期得到的方向。
  - `docs/GPUFE_VERIFICATION_PLAN.md` V21 與第 5 節：相容。V21 維持未過。計畫 V20／V21 寫的是比「判定指標」（目標力矩那一刻的讀數），本次註冊的讀數是整個窗口到 t 4.0，比計畫嚴；探索性讀數見邏輯第 6 步，不改判定。
  - `human_study/DECISIONS.md` 2026-11-06 第 3 項與限制 R04：相容。本次結果不解除 R04。
  - `results/gpufe_verify/gate1c/gate1c_report.json`：待定。方塊測試法向力比 FEBio 高 3 %，成因未量化；它與屈曲窗口差異的關係沒有查。

## 四、邏輯

1. 三份都算到 t 4.0（1008、379、2046 s，都在時間上限 3000 s 內）；FEBio 的時間點 189、69、415 個全部踩到，另外因切半多踩 6、3、0 個中間點 → 沒有「算不出」（證據：results/gpufe_verify/v2/v21d_readout.json 的 complete、missed_febio_points、extra_points）
2. 容許值 L = max(5 % × FEBio 終點滑動量，0.02 mm) = 0.0611、0.0414、0.0204 mm；R1-終點 0.1283、0.0050、0.0235 mm；R1-全程 0.1283、0.0079、0.0235 mm → p093 與 p110 不符合 → 依註冊的總判定為「不通過」（證據：results/gpufe_verify/v2/v21d_readout.json 的 r1_end_mm、r1_max_mm、L_mm、verdict）
3. R2：C3 的 x 位置最大差 8.7 %、3.9 %、7.6 %，z 位置 18.2 %、0.2 %、1.5 % → 只有 p105 在 5 % 內（證據：results/gpufe_verify/v2/v21d_readout.json 的 r2_x、r2_z）
4. p093 的差在哪裡產生：窗口開頭差 0.012 mm；到 t 3.95 最大 0.053 mm（t 3.711）；最大差在 t 4.0。gpufe 在 t 3.976 那個增量用了 43 次迭代，滑動量一步倒退 0.034 mm；FEBio 整個窗口單步最大倒退只有 0.0004 mm。兩邊的 C3 垂直反力都離開了 −100 N（FEBio 最高到 −71.7 N，gpufe 到 −83.0 N），表示兩邊在這一段都有動態事件，但走向不同（證據：results/gpufe_verify/v2/v21d_history_explore.json）
5. p110 的差是慢慢累積的：窗口開頭 0.008 mm，t 3.90 時 0.023 mm，終點 0.0235 mm；超出容許值 0.003 mm，小於已知可偵測的 0.01 mm → 屬於「在門檻上」，單看這一份不能分辨過或不過（證據：results/gpufe_verify/v2/v21d_history_explore.json）
6. 探索性讀數（結果出來之後才算的，不是判定）：正式判定程式讀的是「反力矩到達目標力矩 1500 N·mm 那一刻」的狀態。那一刻兩邊滑動向量的差：p093 0.0217 mm（FEBio 0.886 mm 的 2.4 %），p110 0.0099 mm（FEBio 0.158 mm，小於 0.4 mm 不報百分比）；兩份伸展窗口的力矩到不了 1500 N·mm（p105 最大 592 N·mm），判定程式用的是窗口終點（證據：results/gpufe_verify/v2/v21_target_moment_explore.json）
7. 閘門 1（讀檔稽核 0 缺陷）與閘門 2（gate 1c 低載荷對照列、gate 1e 負對照、p062 回歸 961 次迭代）都成立 → 本次有效（證據：results/gpufe_verify/v2/v01_reader_audit_dev_holdout2.json、results/gpufe_verify/gate1c/gate1c_report.json、results/gpufe_verify/gate1e/gate1e_report.json、results/gpufe_verify/v2/v22_speed_regress2_p062_tied.json）
8. 程式版本：三個結果檔記的 commit 是 777d853（註冊的 commit）；`gpufe/` 目錄從 a27e693 到 777d853 沒有差異；跑後多了一個未追蹤的讀出程式 `gpufe/verify/v21_holdout_readout.py`（執行期間寫的，不被求解器載入）。dirty 標記為真的原因與註冊所列相同（證據：results/gpufe_verify/v2/logs/v21d_git_before.txt、results/gpufe_verify/v2/logs/v21d_git_after.txt）
9. 讀檔稽核對 p093 窗口沒有印出「FEBio 靜摩擦記憶開啟」那一欄（另兩份有）；p093 窗口的 FEBio 紀錄檔裡有靜摩擦記憶那兩行，所以它是開的。這只是稽核程式的顯示缺口，不影響閘門 1（證據：results/gpufe_verify/v2/v01_reader_audit_dev_holdout2.json）

事先預測的對錯：三份都算完（預測 65 %）→ 對。每份 R1 符合（預測 75 %）→ 三份裡只有一份。至少一份 R2 的 x 超過 5 %（預測 60 %）→ 對，兩份。預測的總判定「灰區」→ 實際「不通過」，比預測差。連同 V21a，我兩次都高估了屈曲窗口的一致程度。

## 五、尺度

- 本效應：R1-全程 0.128、0.008、0.0235 mm（FEBio 終點滑動量的 10.5 %、1.0 %、5.8 %）。
- 同批資料裡已知可偵測的效應：0.01 mm（註冊 V7）；V21a 用預設增量時的 R1-全程是 0.036–0.092 mm。
- 比值：2.10（最大的一份，p093 屈曲：0.1283 mm ÷ 容許值 0.0611 mm；另兩份是 0.19 與 1.15）。p093 超出容許值 0.067 mm，是已知可偵測效應的 6.7 倍，超出是真的。p110 只超出 0.003 mm，在門檻上。總判定「不通過」由 p093 決定。

## 六、不能宣稱

- 不能說 gpufe「已驗證」或可用來排名、判定：R04 維持，V21 未過。
- 不能說「踩 FEBio 的時間點就會一致」：伸展窗口是這樣，屈曲窗口不是。
- 不能說「在目標力矩那一刻差只有 2.4 %，所以其實過了」：那是結果出來之後才選的讀數，只能當下一次註冊的設計依據。
- 不能說 p093 在 t 3.976 的回彈是 gpufe 的錯或 FEBio 的錯：只知道兩邊在那一段都有動態事件而走向不同，成因沒有量化。
- 不能說 gpufe 用自己的增量也會和 FEBio 一致：V21a 已量到不一致。
- 不能說結果對時間增量已收斂，也不能說哪一邊比較準。
- 不能報速度比：FEBio 的時間只有窗口，gpufe 的時間是整個流程。
- 這三份保留輸入已經用掉；之後改程式再比，要另選保留輸入。

## 勘誤（2026-12-13 18:26，獨立稽核 `human_study/qa/audits/QA_AUDIT_2026-12-13_gpufe.md` 之後；判定不變）

- 多踩的中間點：p093 是 8 個，不是 6 個。讀出程式原本只數 FEBio 第一個時間點之後的列，漏了隨動載荷步驟開頭切半產生的兩個點（t 3.0125、3.025）。程式已改成從步驟起點數，`v21d_readout.json` 已重新產生；三份是 8（p093）、3（p105）、0（p110）。FEBio 的時間點仍然全部踩到。
- 「兩次不過的都是屈曲窗口」不準確：照註冊的規則（≤ L 才符合），V21A 的 p038 後伸也不符合（超出 0.0016 mm）。「在門檻上」是事後加的描述，註冊裡沒有門檻帶；照規則 p110 與 p038 後伸都是「不符合」。
- 邏輯第 4 步提到 FEBio 的反力離開 −100 N。補充出處與範圍：判定程式的力殘差讀數（`results/method/fric/pilot_mu03rN__*.e04.json` 的 rb_fres_max）在 p093 前屈是 34.1 N；六個比對過的窗口裡其餘五個是 0.35–4.78 N。同一批裡沒有比對過的窗口也有大的：p117 前屈 39.7、p086 前屈 29.5、p079 後伸 20.1、p125 前屈 11.2 N。所以 p093 不是唯一有這種情況的窗口；之後選保留窗口要先看這個讀數。
