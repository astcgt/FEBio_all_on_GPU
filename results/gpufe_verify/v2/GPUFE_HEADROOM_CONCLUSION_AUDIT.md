> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_HEADROOM conclusion audit

**Audit time**: 2026-12-23 14:28 (+0800)
**Revision**: corrected the same day at 14:4x after an outside review (the verdict did not change): the saving of `exact` is not an upper limit (conclusion sentence, steps 3 and 7 of section 4, section 6); step 10 added (a cause found by reading the code).
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_HEADROOM_PREREGISTRATION.md
**Verdict**: not passed (不通過)

## Conclusion sentence

By the rule written in the registration, the verdict is **not passed**: in the first dynamic step of design p014 (t 3 to 3.5, rule E), with the first iterate of every increment replaced by "the accepted answer of the baseline", the savings of the two computations are 1.236 and 1.592, both below the threshold 2.
But this number is **not the upper limit of "how much a perfect starting point can save"**; this assumption of the registration was wrong: in the same data a starting point that is only nine tenths right does better (dynamic step 1.331 against 1.236; release step 1.769 against 1.211). A reading of the code finds one cause: the ratio checks of the stop rule take the update of the first step of the same solve as the denominator; the closer the starting point is to the answer, the smaller the first step and the harder the check is to pass. So the true upper limit was **not measured** this time.
No real predictor was tested, and no model was trained.

## 1. Method

- Physical quantity measured by the instrument: for the same increment, the same starting point and the same stop rule, the total Newton iterations of the baseline ÷ the total counted iterations after the first iterate is replaced (dimensionless)
- Physical quantity of the truth / comparison object: the threshold of 2 times fixed in advance (dimensionless)
- Same kind of physical quantity: yes (ratio of iteration counts against ratio of iteration counts)
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: each saving is the quotient of the iteration totals of 10 increments in one computation, against a threshold fixed in advance; the denominator (counted iterations) is at least equal to the number of increments and will not degenerate; the two repeats are used only to see whether they fall on the same side of the threshold, not as an error estimate.

- Sample size: n = 2 computations of the dynamic step (the same design p014, the same starting state, the same settings, without deterministic), 10 increments each, both finished, the baseline had no cut; in addition 1 computation of the release step (p065, 10 increments), reported only.
- Coverage: only the first dynamic step of p014 (t 3 to 3.5, the increment of the deck 0.05, `max_newton=240`) and the first 10 increments of the release step of p065; rule E. The second computation (wb) does only `exact`.
- Shape of the distribution of the denominator / null: not applicable (see the non-statistical conclusion above; results/gpufe_verify/v2/v06i_headroom_read_headroom_reg.json).

## 3. Background

- This conclusion must be consistent with these earlier results / literature:
  - results/gpufe_verify/v2/GPUFE_V6W_CONCLUSION_AUDIT.md: consistent. That one measured that in the first dynamic step the accepted residual reaches 0.49 to 1.03 N and that the repeat difference without deterministic exceeds the bound; the baseline iteration counts of the two computations of this one are 241 and 207, the largest accepted residuals are 0.596 and 0.883 N, and starting from the accepted state it is often not accepted, which is the other side of the same thing.
  - results/gpufe_verify/v2/v06d_release_separation_dev_E_p014.json: consistent. The release step of rule E takes about 4 iterations per increment; in this one the first increment of the release step takes 10 and the others 4, the `exact` saving is 1.211, which does not save two times, in line with the expectation made in advance.
  - results/gpufe_verify/VERIFICATION.md: consistent. The V6 row states that the stop rule of the dynamic step has not been decided yet; this one did not change it.

## 4. Logic

1. The registered read-out number: saving = total iterations of the baseline ÷ total counted iterations; a first iterate that does not converge within the limit is counted with the iterations of the baseline → the `exact` of wa is 1.236 (10 increments, 5 did not converge), that of wb is 1.592 (10 increments, 5 did not converge) (evidence: window_a.saving, window_b.saving and not_converged in results/gpufe_verify/v2/v06i_headroom_read_headroom_reg.json)
2. The registered verdict: both < 2 → "not passed"; the read-out program gives `fail`, and there is no reason for "cannot be judged" (both finished, each counts 10 increments, and they fall on the same side) (evidence: verdict and why in results/gpufe_verify/v2/v06i_headroom_read_headroom_reg.json)
3. The way of computing of the read-out is on the high side for every kind of first iterate (one that did not converge is counted only with the iterations of the baseline; the actual cost is higher) → for this one kind of starting point, `exact`, 1.236 and 1.592 are not underestimated, and the registered verdict will not be overturned by this way of computing. But this is not the same as "no starting point saves two times": see steps 4, 5 and 10 (evidence: gpufe/verify/v06i_headroom_read.py)
4. Only listed: the `a09` of wa (nine tenths of the guess right) is 1.331, higher than the `exact` of the same computation (1.236), with 7 of 10 increments not converged within the limit; `extrap` (extrapolation from the previous two steps, which does not need to know the answer) is 1.078, with 6 of 8 increments not converged (evidence: window_a in results/gpufe_verify/v2/v06i_headroom_read_headroom_reg.json)
5. Only listed: in the release step (p065, t 2 to 2.1) `exact` is 1.211, `a099` 1.533, `a09` 1.769, `a05` 1.394, `extrap` 1.28; the baseline takes 46 iterations (10 in the first increment, 4 in each of the others). `exact` did not converge within the limit in the first two increments; in the other increments `exact` uses 3 iterations, and `a099` and `a09` use 2 (evidence: release in results/gpufe_verify/v2/v06i_headroom_read_headroom_reg.json)
6. Only listed: the two baselines of the dynamic step have the same settings but different iteration counts (241 and 207), and from the 2nd increment on the iteration count of every increment differs (for example t 3.2: 61 against 28); the largest difference between the state that `exact` converges to and the accepted state of the baseline is 2.1e-4 and 3.0e-4 mm (evidence: results/gpufe_verify/v2/stall_probe_headroom_reg_wa.json, results/gpufe_verify/v2/stall_probe_headroom_reg_wb.json)
7. Two possible causes, not separated, neither measured by a computation: (a) the denominator of the stop rule in step 10; (b) the baseline of this step is mostly accepted by the ratio check at a residual of 0.1 to 0.9 N, the accepted point is not a fixed point of the iteration, and starting from it the contact and stick-slip states flip again (evidence: results/gpufe_verify/v2/stall_probe_headroom_reg_wa.json)
8. Deviations and usage (recorded as they are): (a) the stand-in pass before the registration took 38 seconds; the three registered computations took 354, 187 and 103 seconds; 682 seconds in total (about 11 minutes), with a limit of 1800 seconds. (b) Commit in the provenance records: all three computations started after 3a31668; during that time I committed the result files of GPUFE_V6R (9c159ad, which contains no file of gpufe/). (c) The plan originally said the dynamic step once and 30 increments of the release step; before the registration, following an external review, this was changed to the dynamic step twice and 10 increments of the release step, and the option `variants` was added (written in the registration file) (evidence: results/gpufe_verify/v2/logs/headroom_reg_lane_gpu0.log)
9. Predictions made in advance, right or wrong: 1 (both between 1.5 and 3) is half wrong: wa is 1.236, below the range; the two fall on the same side, right. 2 (`a09` below 1.5) is right: 1.331. 3 (`extrap` does not converge in more than half and is below 1.2) is right: 6 of 8, 1.078. 4 (release-step `exact` 1.5 to 4) is wrong: 1.211; the baseline takes 3 to 5 iterations per increment, except the first increment (10). 5 (the dynamic-step baseline is cut at least once) is wrong: neither of the two had a cut (evidence: results/gpufe_verify/v2/GPUFE_HEADROOM_PREREGISTRATION.md)
10. Reading of the code (no computation was run): the ratio checks are "the update of this step ÷ the update accumulated in this solve ≤ dtol" and "the energy of this step ÷ the energy of the first step of this solve ≤ etol"; the accumulated quantity starts from zero, and the reference energy is taken from the first step. Rule E switches the absolute floor off (`res_abs=0`), so only these two ratios and the cycle rule are left. When the starting point is the answer, the update and the energy of the first step are small to begin with, and later steps must be a thousand times and a hundred times smaller again before they are accepted → this stop rule is unfavourable to "a good starting point"; that `exact` is slower than `a09` agrees with this reading. Whether it is the whole cause was not measured (evidence: gpufe/newton.py)

## 5. Scale

- This effect: `exact` savings of 1.236 and 1.592 (threshold 2).
- Known detectable effect in the same batch of data: between the two computations with identical settings, the saving differs by 0.36 (1.592 − 1.236) and the baseline iteration count by 34 (241 against 207); this is the repeatability of this quantity in this step. The distances of the two from the threshold are 0.76 and 0.41, both larger than this difference.
- Ratio: 0.62 and 0.80 (saving ÷ threshold 2).

## 6. What cannot be claimed

- Do not say "even when the starting point is the answer, less than half is saved" as a physical or algorithmic upper limit: `exact` is not an upper limit (`a09` does better), and the denominator of the stop rule changes with the starting point. All that can be said: by the registered reading, this one kind of starting point, `exact`, gives 1.236 and 1.592 times in this step.
- Do not say "a good first iterate is of no use" or "a learned model is of no use": the true upper limit was not measured; this one measured only one step of one design and one stop rule.
- Do not say "a learned model can save 1.2 to 1.8 times": no real predictor was tested.
- Do not say the cause is settled: the two causes of step 7 were not separated; step 10 is a reading of the code, not a measurement.
- Do not take the numbers of the release step as a verdict; "guessing nine tenths is better than guessing all right" was seen only in 10 increments of each of these two steps.
- Do not extend to other designs, the load window (after t 3.5), costs other than the number of iterations (the time of each iteration, the cost of the predictor itself), or other stop rules (for example the shipped settings, which have an absolute floor).
- The difference between the two computations is not an error range, only one sample of the repeatability of this step.
- Do not say gpufe is verified or can be used for ranking and verdicts; restriction R04 and the capability labels do not change; this is not one of the 23 verification items.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_HEADROOM 結論稽核

**稽核時間**：2026-12-23 14:28 (+0800)
**修訂**：同一天 14:4x 依外部覆核更正（判定不變）：`exact` 的倍數不是上限（結論句、第四段第 3、7 步、第六段）；加了第 10 步（讀程式找到的原因）。
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_HEADROOM_PREREGISTRATION.md
**判定**：不通過

## 結論句

照註冊寫死的規則，判定**不通過**：設計 p014 的第一個動態步（t 3 到 3.5，規則 E），把每個增量的第一個猜測換成「基準被接受的答案」，兩次運算的倍數是 1.236 與 1.592，都低於門檻 2。
但這個數字**不是「完美的起點能省多少」的上限**，註冊時的這個假設是錯的：同一批資料裡，只猜對九成的起點反而比它好（動態步 1.331 對 1.236；放開段 1.769 對 1.211）。讀程式找到一個原因：停止條件的比值檢查，拿這一次求解自己第一步的更新量當分母；起點越接近答案，第一步越小，檢查越難過。所以真正的上限這一次**沒有量到**。
沒有測任何實際的預測器，也沒有訓練任何模型。

## 一、方法

- 器材量的物理量：同一個增量、同一個起點、同一條停止條件下，基準的牛頓迭代數總和 ÷ 換了第一個猜測之後計入的迭代數總和（無因次）
- 真值／比較對象的物理量：事先寫死的門檻 2 倍（無因次）
- 同一種物理量嗎：是（迭代數的比值對迭代數的比值）
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：每個倍數是一次運算裡 10 個增量的迭代數總和相除，對事先寫死的門檻；分母（計入的迭代數）至少等於增量數，不會退化；兩次重複只用來看是否落在門檻同一側，不是誤差估計。

- 樣本數：n = 2 次動態步的運算（同一個設計 p014、同一個起始狀態、同樣的設定，不開 deterministic），各 10 個增量，都算完、基準沒有切步；另有放開段 1 次（p065，10 個增量），只報告。
- 覆蓋度：只有 p014 的第一個動態步（t 3 到 3.5，輸入檔的增量 0.05，`max_newton=240`）與 p065 放開段的前 10 個增量；規則 E。第二次運算（wb）只做 `exact`。
- 分母／虛無的分布形狀：不適用（見上面的非統計結論；results/gpufe_verify/v2/v06i_headroom_read_headroom_reg.json）。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - results/gpufe_verify/v2/GPUFE_V6W_CONCLUSION_AUDIT.md：相容。那一份量到第一個動態步被接受的殘差到 0.49 至 1.03 N、不開 deterministic 的重跑差超過界限；本份兩次基準的迭代數是 241 與 207，被接受的殘差最大 0.596 與 0.883 N，而且從被接受的狀態出發常常不被接受，是同一件事的另一面。
  - results/gpufe_verify/v2/v06d_release_separation_dev_E_p014.json：相容。規則 E 的放開段每個增量約 4 次迭代；本份放開段第一個增量 10 次、其餘 4 次，`exact` 的倍數 1.211，省不到兩倍，與事先的預期一致。
  - results/gpufe_verify/VERIFICATION.md：相容。V6 列寫明動態步的停止條件還沒有定；本份沒有改變它。

## 四、邏輯

1. 註冊的讀數：倍數 = 基準迭代數總和 ÷ 計入的迭代數總和；猜測在上限內沒收斂的，計入基準的迭代數 → wa 的 `exact` 是 1.236（10 個增量，5 個沒收斂），wb 是 1.592（10 個增量，5 個沒收斂）（證據：results/gpufe_verify/v2/v06i_headroom_read_headroom_reg.json 的 window_a.saving、window_b.saving、not_converged）
2. 註冊的判定：兩次都 < 2 → 「不通過」；讀出程式給 `fail`，沒有「無法判定」的理由（兩次都算完、各計入 10 個增量、落在同一側）（證據：results/gpufe_verify/v2/v06i_headroom_read_headroom_reg.json 的 verdict、why）
3. 讀出的算法對每一種猜測都偏高（沒收斂的只計入基準的迭代數，實際成本更高）→ 就 `exact` 這一種起點而言，1.236、1.592 不會被低估，註冊的判定不會因為這個算法翻過來。但這不等於「任何起點都省不到兩倍」：見第 4、5、10 步（證據：gpufe/verify/v06i_headroom_read.py）
4. 只列出：wa 的 `a09`（猜對九成）1.331，比同一次運算的 `exact`（1.236）高；10 個增量 7 個在上限內沒收斂；`extrap`（前兩步外插，不需要知道答案）1.078，8 個增量 6 個沒收斂（證據：results/gpufe_verify/v2/v06i_headroom_read_headroom_reg.json 的 window_a）
5. 只列出：放開段（p065，t 2 到 2.1）`exact` 1.211、`a099` 1.533、`a09` 1.769、`a05` 1.394、`extrap` 1.28；基準 46 次迭代（第一個增量 10 次，其餘各 4 次）。`exact` 在前兩個增量沒有在上限內收斂；其餘增量 `exact` 用 3 次、`a099` 與 `a09` 用 2 次（證據：results/gpufe_verify/v2/v06i_headroom_read_headroom_reg.json 的 release）
6. 只列出：兩次動態步的基準，設定相同，迭代數不同（241 與 207），第 2 個增量起每個增量的迭代數就不一樣（例如 t 3.2：61 對 28）；`exact` 收斂到的狀態與基準被接受的狀態最大差 2.1e-4 與 3.0e-4 mm（證據：results/gpufe_verify/v2/stall_probe_headroom_reg_wa.json、results/gpufe_verify/v2/stall_probe_headroom_reg_wb.json）
7. 兩個可能的原因，沒有分開、都沒有用運算測過：(a) 第 10 步的停止條件分母；(b) 這一步的基準多半是在殘差 0.1 到 0.9 N 時被比值檢查接受的，被接受的點不是迭代的不動點，從它出發接觸與黏滑狀態還會再翻（證據：results/gpufe_verify/v2/stall_probe_headroom_reg_wa.json）
8. 偏離與用量（照實記）：(a) 註冊前的替身試跑 38 秒；三個註冊運算 354、187、103 秒；合計 682 秒（約 11 分鐘），上限 1800 秒。(b) 來源紀錄的 commit：三個運算都在 3a31668 之後開始；期間我 commit 了 GPUFE_V6R 的結果檔（9c159ad，不含 gpufe/ 的檔）。(c) 計畫原本寫動態步一次、放開段 30 個增量；註冊前依外部覆核改成動態步兩次、放開段 10 個增量，並加了選項 `variants`（寫在註冊檔）（證據：results/gpufe_verify/v2/logs/headroom_reg_lane_gpu0.log）
9. 事先預測的對錯：1（兩次都在 1.5 到 3 之間）一半錯：wa 是 1.236，低於範圍；兩次落在同一側，對。2（`a09` 低於 1.5）對：1.331。3（`extrap` 一半以上不收斂、低於 1.2）對：6 of 8、1.078。4（放開段 `exact` 1.5 到 4）錯：1.211；基準每個增量 3 到 5 次，第一個增量除外（10 次）。5（動態步基準至少切步一次）錯：兩次都沒有切步（證據：results/gpufe_verify/v2/GPUFE_HEADROOM_PREREGISTRATION.md）
10. 讀程式（沒有跑運算）：比值檢查是「這一步的更新量 ÷ 這一次求解累計的更新量 ≤ dtol」與「這一步的能量 ÷ 這一次求解第一步的能量 ≤ etol」；累計量從零開始、參考能量取第一步。規則 E 把絕對下限關掉（`res_abs=0`），只剩這兩個比值與循環規則。起點就是答案時，第一步的更新量與能量本來就很小，之後的步要再小一千倍、一百倍才會被接受 → 這條停止條件對「好的起點」不利；`exact` 比 `a09` 慢與這個讀法一致。它是不是全部的原因，沒有測（證據：gpufe/newton.py）

## 五、尺度

- 本效應：`exact` 的倍數 1.236 與 1.592（門檻 2）。
- 同批資料裡已知可偵測的效應：兩次相同設定的運算之間，倍數差 0.36（1.592 − 1.236），基準迭代數差 34 次（241 對 207）；這就是這個量在這一步的重複性。兩次離門檻分別是 0.76 與 0.41，都大於這個差。
- 比值：0.62 與 0.80（倍數 ÷ 門檻 2）。

## 六、不能宣稱

- 不能說「就算起點是答案也省不到一半」當成物理上或演算法上的上限：`exact` 不是上限（`a09` 比它好），而且停止條件的分母跟著起點變。能說的只有：照註冊的讀法，`exact` 這一種起點在這一步是 1.236 與 1.592 倍。
- 不能說「好的初始猜測沒有用」或「學習模型沒有用」：真正的上限沒有量到；這一份只量了一個設計的一個步驟、一條停止條件。
- 不能說「學習模型可以省 1.2 到 1.8 倍」：沒有任何實際的預測器被測。
- 不能說原因已經確定：第 7 步的兩個原因沒有分開；第 10 步是讀程式，不是量測。
- 不能把放開段的數字當判定；「猜九成比猜全對好」只在這兩個步驟各 10 個增量上看到。
- 不能推到其他設計、負載窗口（t 3.5 之後）、迭代數以外的成本（每次迭代的時間、預測器本身的成本）、別的停止條件（例如有絕對下限的出廠設定）。
- 兩次運算的差不是誤差範圍，只是這一步重複性的一個樣本。
- 不能說 gpufe 已驗證或可用於排名與判定；限制 R04 與能力標籤不變；這不是 23 個驗證項目之一。
