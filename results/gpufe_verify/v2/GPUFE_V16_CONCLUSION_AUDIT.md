> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_V16 conclusion audit

**Audit time**: 2026-12-14 20:05 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_V16_PREREGISTRATION.md
**Verdict**: fail (不通過)

## Conclusion sentence

V16 (can the friction difference between gpufe and FEBio be explained by the stick point rule) is registered as "fail": of the three decks, only the third has a difference that can be explained. On the first two decks, the difference from FEBio is the same 0.32 % and 0.31 % for the shipped default, the swapped rule and the unswapped rule (the rule has no effect there, so they are not evidence of a "successful explanation"). On the third deck, after gpufe is changed to the rule of FEBio (including one more reset after the first line search of each increment), it still differs by 1.05 % (threshold 1 %).
On this one deck most of the difference was explained: the shipped-default gpufe differs from FEBio by 7.4 %, changing only "reset at each increment" gives 10.4 %, and adding "reset after the line search" brings it down to 1.05 %; the ratio in the two increments before sliding starts agrees to within 0.001. The remaining 1 % lies on the sliding plateau, and its cause was not investigated.

## 1. Method

- Physical quantity measured by the instrument: the tangential reaction force / normal reaction force of the top face (dimensionless), taken at the 20 increments of the dragging segment, the gpufe value minus the FEBio value, the largest difference divided by mu.
- Physical quantity of the truth / comparison object: the same ratio (dimensionless) of FEBio 4 on the same input file and the same increments.
- Same kind of physical quantity: yes
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: each cell is the largest of 20 definite differences against a line fixed in advance (1 % of mu); there is no sampling distribution; the denominator mu is an input value (0.2 or 0.3).

- Sample size: n = 3 reports x 4 gpufe legs = 12 gpufe computations, plus 3 x 2 FEBio computations; the 4 registered names each ran once, all exit codes are 0.
- Coverage: all 12 gpufe computations converged to t = 1. Shipped FEBio ended normally on all three reports, with 20 dragging increments each. FEBio with stick memory ended on `reg_a` and `reg_b` and did not finish on `reg_f`. The three reports have the same parameters as the development computations and are not independent data.
- Denominator / null distribution shape: not applicable (see the non-statistical conclusion above; results/gpufe_verify/v2/v16_reg_readout.json).

## 3. Background

- This conclusion must be consistent with the following earlier results / literature:
  - docs/GPUFE_VERIFICATION_PLAN.md: consistent. Plan section 5 says "FEBio resets once more at the first line search (derived from reading the code, not measured)"; this time it was measured: with this step added, the difference in the onset-of-sliding segment falls from 10.4 % to 0.3 %.
  - results/gpufe_verify/v2/GPUFE_V11_CONCLUSION_AUDIT.md: consistent. V11 recorded that the ratio of shipped FEBio is low on 6 decks, with the cause written as "inferred". The three decks here are the three where FEBio did not cut the increments smaller by itself; on these three the plateau ratio of FEBio is only 0.5 % to 2 % low; the 15 % low of V11 appears on the decks where it cut the increments smaller, and these were not tested this time.
  - results/gpufe_verify/v2/v17h_block_slip_onset.json: consistent. That the friction plateau of shipped FEBio changes with the increment count while the version with stick memory does not has been recorded before.
  - results/gpufe_verify/v2/GPUFE_V12_CONCLUSION_AUDIT.md: consistent. The drift of shipped FEBio in the holding segment is proportional to the increment count, consistent with "a new stick point at every increment".

## 4. Logic

1. The 4 registered names each ran once with exit code 0; the program and the registration are in the same commit (d1e7684); the `dirty_gpufe` of the source record is true, because of `gpufe/verify/v17g_hold_restart.py` from another line of work (evidence: results/gpufe_verify/v2/v16_reg_readout.json, results/gpufe_verify/v2/GPUFE_V16_PREREGISTRATION.md)
2. The gate passes: on `reg_f` the ratio of the first two increments of the dragging segment of shipped FEBio is 0.1269 and 0.2334, with 20 dragging increments in all, the same as the fact table (evidence: results/gpufe_verify/v2/v16_reg_f.json, results/gpufe_verify/v2/v16_facts_f.json)
3. The detection control passes: the `reset` leg (without the step after the line search) differs by 10.4 % on `reg_f`, which is larger than 5 %; the largest difference is at the 2nd dragging increment (0.2645 against 0.2334) (evidence: results/gpufe_verify/v2/v16_reg_f.json)
4. `reset2` leg (the verdict line): `reg_a` 0.32 %, `reg_b` 0.31 % -> pass (on these two cells the numbers of the three legs are the same, the rule has no effect); `reg_f` 1.05 % -> fail. On `reg_f` the first two increments differ from FEBio by −0.0003 and −0.0008; the largest difference is at the 11th dragging increment (0.2970 against 0.2939), on the sliding plateau (evidence: results/gpufe_verify/v2/v16_reg_f.json, results/gpufe_verify/v2/v16_reg_readout.json)
5. `rmap` leg (against FEBio with stick memory): `reg_a` 0.39 % -> pass; `reg_b` 19.2 % -> fail, because in the last 7 increments the ratio of that FEBio falls from 0.2985 to 0.2417 and then returns to about 0.293, while gpufe stays at 0.299; on `reg_f` that FEBio did not finish -> not computable (算不出). The leg is recorded as "not computable" (evidence: results/gpufe_verify/v2/v16_reg_b.json, results/gpufe_verify/v2/v16_reg_readout.json)
6. `shipped` (shipped default, only listed): the difference from shipped FEBio is 0.32 %, 0.31 %, 7.4 % (evidence: results/gpufe_verify/v2/v16_reg_readout.json)
7. Predictions right and wrong: all five are right (verdict fail; `reg_f` 1.05 %; first two increments within 0.001; `reset` 10 %; `rmap` three cells; all converge). The predictions came directly from development computations with the same parameters (evidence: results/gpufe_verify/v2/GPUFE_V16_PREREGISTRATION.md, results/gpufe_verify/v2/v16_dev_f2.json)

## 5. Scale

- This effect: the failing cell on the verdict line is 1.05 % of mu (`reg_f`, `reset2`).
- Effect known to be detectable in the same data: threshold 1 %; the difference of one step fewer on the same report is 10.4 %.
- Ratio: 1.05 (1.05 % / 1 %). This is a marginal fail: it exceeds the threshold by 0.05 percentage point.

## 6. What cannot be claimed

- We cannot say "V16 passes" or "the difference has been fully explained": the verdict line exceeds the threshold on one deck; the source of the remaining 1 % was not investigated (the normal force of gpufe is about 2 % higher than FEBio, and whether this leaks into the ratio was not measured separately).
- We cannot say "almost passes, so it counts as a pass": the threshold was written by the plan and was not changed. Whether to accept these 0.05 percentage points is the PI's decision.
- We cannot say "the reset after the line search in FEBio is a program error": here we only measured that "with this step added, gpufe agrees with the onset-of-sliding segment of FEBio".
- We cannot extend the result of `rmap` against FEBio with stick memory to the formal windows: that FEBio did not finish on some of these small static decks, and on others its ratio jumps around; the formal windows are dynamic steps whose convergence is recorded separately.
- We cannot say this is an independent verification: the three decks have the same parameters as development; only the three with fixed increments were used (the plan has no such restriction; the deviation is listed as pending item 65). "Difference divided by mu" was set by me.
- We cannot lift restriction R04 or change the capability labels; neither the defaults nor the thresholds were changed.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V16 結論稽核

**稽核時間**：2026-12-14 20:05 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_V16_PREREGISTRATION.md
**判定**：不通過

## 結論句

V16（gpufe 與 FEBio 的摩擦差異能不能用黏著點規則解釋）註冊判「不通過」：三個算例裡只有第三個有差異可以解釋：前兩個算例上，出廠預設、換規則、不換規則，和 FEBio 的差都是同一個 0.32 % 與 0.31 %（規則在那裡沒有作用，所以它們不是「解釋成功」的證據）。在第三個算例上，gpufe 換成 FEBio 的規則（含每個增量第一次線搜尋後再重設一次）之後還差 1.05 %（門檻 1 %）。
這一個算例上大部分的差被解釋了：出廠預設的 gpufe 與 FEBio 差 7.4 %，只換「每個增量重設」差 10.4 %，再加「線搜尋後重設」降到 1.05 %；起滑前兩個增量的比值對到 0.001 以內。剩下的 1 % 落在滑動平台上，原因沒有查。

## 一、方法

- 器材量的物理量：頂面的切向反力 ÷ 正向反力（無因次），取拖動段 20 個增量，gpufe 的值減 FEBio 的值，最大差除以 μ。
- 真值／比較對象的物理量：FEBio 4 在同一份輸入檔、同樣增量上的同一個比值（無因次）。
- 同一種物理量嗎：是
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：每一格是 20 個確定的差裡最大的一個，對一條事先寫死的線（1 % 的 μ），沒有抽樣分布；分母 μ 是輸入值（0.2 或 0.3）。

- 樣本數：n = 3 份報告 × 4 個 gpufe 支線 = 12 個 gpufe 運算，加 3 × 2 個 FEBio 運算；4 個註冊名稱各跑一次，結束碼都是 0。
- 覆蓋度：12 個 gpufe 運算全部收斂到 t = 1。出廠 FEBio 三份都正常結束、都是 20 個拖動增量。有黏著記憶的 FEBio 在 `reg_a`、`reg_b` 結束，在 `reg_f` 沒有算完。三份報告與開發運算同參數，不是獨立資料。
- 分母／虛無的分布形狀：不適用（見上面的非統計結論；results/gpufe_verify/v2/v16_reg_readout.json）。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - docs/GPUFE_VERIFICATION_PLAN.md：相容。計畫第 5 節寫「FEBio 在第一次線搜尋還會再重設一次（讀程式得出，未實測）」；這一次量到：加上這一步，起滑段的差從 10.4 % 降到 0.3 %。
  - results/gpufe_verify/v2/GPUFE_V11_CONCLUSION_AUDIT.md：相容。V11 記了出廠 FEBio 的比值在 6 個算例上偏低，原因寫「推測」。這裡的三個算例是 FEBio 沒有自己切小增量的那三個，在這三個上 FEBio 的平台比值只低 0.5 % 到 2 %；V11 那 15 % 的偏低出現在它切小增量的算例上，這一次沒有考到。
  - results/gpufe_verify/v2/v17h_block_slip_onset.json：相容。出廠 FEBio 的摩擦平台隨增量數變、有黏著記憶的版本不變，已經記錄過。
  - results/gpufe_verify/v2/GPUFE_V12_CONCLUSION_AUDIT.md：相容。出廠 FEBio 保持段的漂移與增量數成正比，與「每個增量重取黏著點」一致。

## 四、邏輯

1. 4 個註冊名稱各跑一次、結束碼 0；程式與註冊在同一個 commit（d1e7684）；來源紀錄的 `dirty_gpufe` 是 true，原因是別條工作線的 `gpufe/verify/v17g_hold_restart.py`（證據：results/gpufe_verify/v2/v16_reg_readout.json、results/gpufe_verify/v2/GPUFE_V16_PREREGISTRATION.md）
2. 閘門過：`reg_f` 上出廠 FEBio 拖動段前兩個增量的比值是 0.1269、0.2334，共 20 個拖動增量，與事實表相同（證據：results/gpufe_verify/v2/v16_reg_f.json、results/gpufe_verify/v2/v16_facts_f.json）
3. 偵測對照過：`reset` 支線（少了線搜尋後那一步）在 `reg_f` 差 10.4 %，大於 5 %；最大差在第 2 個拖動增量（0.2645 對 0.2334）（證據：results/gpufe_verify/v2/v16_reg_f.json）
4. `reset2` 支線（判定線）：`reg_a` 0.32 %、`reg_b` 0.31 % → 過（這兩格三個支線的數字相同，規則沒有作用）；`reg_f` 1.05 % → 不過。`reg_f` 前兩個增量與 FEBio 差 −0.0003、−0.0008；最大差在第 11 個拖動增量（0.2970 對 0.2939），在滑動平台上（證據：results/gpufe_verify/v2/v16_reg_f.json、results/gpufe_verify/v2/v16_reg_readout.json）
5. `rmap` 支線（對有黏著記憶的 FEBio）：`reg_a` 0.39 % → 過；`reg_b` 19.2 % → 不過，那個 FEBio 在最後 7 個增量的比值從 0.2985 掉到 0.2417 再回到 0.293 附近，gpufe 一直是 0.299；`reg_f` 那個 FEBio 沒算完 → 算不出。支線記「算不出」（證據：results/gpufe_verify/v2/v16_reg_b.json、results/gpufe_verify/v2/v16_reg_readout.json）
6. `shipped`（出廠預設，只列出）：對出廠 FEBio 差 0.32 %、0.31 %、7.4 %（證據：results/gpufe_verify/v2/v16_reg_readout.json）
7. 預測對錯：五項都對（判定不通過；`reg_f` 1.05 %；前兩個增量 0.001 以內；`reset` 10 %；`rmap` 三格；全部收斂）。預測直接來自同參數的開發運算（證據：results/gpufe_verify/v2/GPUFE_V16_PREREGISTRATION.md、results/gpufe_verify/v2/v16_dev_f2.json）

## 五、尺度

- 本效應：判定線上不過的一格是 1.05 % 的 μ（`reg_f`，`reset2`）。
- 同批資料裡已知可偵測的效應：門檻 1 %；同一份報告上少一個步驟的差是 10.4 %。
- 比值：1.05（1.05 % ÷ 1 %）。這是邊緣不過：超出門檻 0.05 個百分點。

## 六、不能宣稱

- 不能說「V16 通過」或「差異已經完全解釋」：判定線在一個算例上超出門檻；剩下 1 % 的來源沒有查（gpufe 的正向力比 FEBio 高約 2 %，會不會漏進比值沒有單獨量）。
- 不能說「幾乎通過所以算通過」：門檻是計畫寫的，沒有動。要不要接受這 0.05 個百分點由負責人決定。
- 不能說「FEBio 線搜尋後的重設是程式錯誤」：這裡只量到「gpufe 加了這一步就對得上 FEBio 的起滑段」。
- 不能從 `rmap` 對有黏著記憶 FEBio 的結果推到正式窗口：那個 FEBio 在這批靜態小算例上有算不完的、有比值亂跳的；正式窗口是動態步，收斂情形另外有紀錄。
- 不能說這是獨立驗證：三個算例與開發同參數；只用了增量固定的三個（計畫沒有這個限制，偏離列在待決第 65 題）。「差除以 μ」是我定的。
- 不能解除限制 R04 或改能力標籤；預設與門檻都沒有動。
