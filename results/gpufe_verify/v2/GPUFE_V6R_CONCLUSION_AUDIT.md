> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_V6R conclusion audit

**Audit time**: 2026-12-23 14:17 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_V6R_PREREGISTRATION.md
**Verdict**: not passed (不通過)

## Conclusion sentence

On three designs that gpufe had not computed before (p065, p067, p076), the release step of rule E is **not passed**: the repeat difference is 0 and the tolerance effect is at most 4e-4 times the bound, but halving the increment changes the slip by 22 to 58 times the bound (0.0007 to 0.0018 mm; the threshold is 1 times).
All of this difference arises in the **first increment** of the release step (t 2 to 2.01 taken in one step, against two steps), and from then to t 3 the difference between the two computations stays unchanged. The cause was not measured.
p051 and p060 of the listed roster are not counted: both were lost through my own operations (launched before the GPU memory had been freed, stopped by mistake). This is not a result of the solver.

## 1. Method

- Physical quantity measured by the instrument: the slip difference of two gpufe computations at the same time (mean displacement of the cage nodes − mean displacement of the C4 endplate nodes, a vector, in millimetres)
- Physical quantity of the truth / comparison object: the V6 bound = 0.1 % × max(|slip|, 0.031 mm) (millimetres)
- Same kind of physical quantity: yes (millimetre against millimetre, the same design, the same t 2 state file, the same time)
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: each computation is one deterministic computation (deterministic on) against a threshold fixed in advance; there is no sampling distribution; the denominator of the ratio has a lower limit of 0.031 mm × 0.1 % and will not degenerate.

- Sample size: n = 3 counted designs (p065 listed, p067 and p076 reserve), 5 computations each, all 15 reached the stop time with no cut; in addition 2 designs are not counted (p051, p060, each with only one unfinished base). The read-out has exit code 0.
- Coverage: the platform set `pilot_mu03r`, the deck of the extension window, friction coefficient 0.3, only the release step (2, 3]; c1 against fine compares 100 common times, fine against tight compares 200. The release-step slip of all three designs is very small (0.003 to 0.006 mm at t 3), so the bound is the lower-limit value 3.1e-5 mm over the whole range.
- Shape of the distribution of the denominator / null: not applicable (see the non-statistical conclusion above; results/gpufe_verify/v2/v06r_release_read_v6r_reg.json).

## 3. Background

- This conclusion must be consistent with these earlier results / literature:
  - results/gpufe_verify/v2/v06d_release_separation_dev_E_p014.json: to be determined. The development read-out of p014 gave an increment effect of 0.03; the three designs of this one read 22 to 58. The fine list of increments of that development run starts at t 2.01 (time_points of results/gpufe_verify/v2/v20_window_dev_v6h_fine_p014.json), that is, the first increment was not halved; the difference in this one comes exactly and entirely from the first increment. So the 0.03 of development did not test this. Whether halving the first increment of p014 would also give the same difference was not measured.
  - results/gpufe_verify/v2/v06d_release_separation_dev_p014.json: consistent. The defect of the old rule was that the fine increments got stuck at the tail of the release step and the residual did not shrink with the increment; in this one both fine and tight finished, the largest accepted residual is 6e-4 N, and nothing got stuck. The increment effect of this one is a different matter (the first increment).
  - results/gpufe_verify/VERIFICATION.md: consistent. The V6 row states that rule E "has not yet been verified on designs it has not seen"; this one is that verification, and the result is not passed.

## 4. Logic

1. The registered design rule: a design "passes" = all five computations reach the stop time, and the repeat, increment and tolerance ratios are all ≤ 1 → the increment effect is 50.16 for p065, 22.07 for p067 and 58.11 for p076, and none of the three designs passes (evidence: designs.*.increment_effect in results/gpufe_verify/v2/v06r_release_read_v6r_reg.json)
2. The registered verdict rule: any counted design with a ratio > 1 → "not passed"; the read-out program gives `fail`, with 3 counted (evidence: verdict and counted in results/gpufe_verify/v2/v06r_release_read_v6r_reg.json)
3. The repeat (c2 against c1) is 0 in all three designs (100 times); the tolerance effect (fine against tight) is 8e-6, 4.2e-4 and 1.7e-5 times the bound (at most 1.3e-8 mm) → in the release step of these three designs, neither the tightness of the stop rule nor the repeat is the source of the change in the answer (evidence: designs.*.noise and designs.*.tolerance_effect in results/gpufe_verify/v2/v06r_release_read_v6r_reg.json)
4. Only listed (I computed these directly from the two reports as an addition; they are not numbers of the read-out program): the slip difference of c1 and fine at t 2.01 is already the value of the whole range and does not change afterwards: p065 is 1.55e-3 mm at t 2.01 and 1.55e-3 mm at t 3; p067 is 6.84e-4 and 6.83e-4 mm; p076 is 1.80e-3 and 1.80e-3 mm. The first increment of c1 uses 10, 10 and 11 iterations, and each later increment 3 to 5 (evidence: results/gpufe_verify/v2/v20_window_v6r_reg_p065_c1.json, results/gpufe_verify/v2/v20_window_v6r_reg_p065_fine.json, results/gpufe_verify/v2/v20_window_v6r_reg_p067_c1.json, results/gpufe_verify/v2/v20_window_v6r_reg_p067_fine.json, results/gpufe_verify/v2/v20_window_v6r_reg_p076_c1.json, results/gpufe_verify/v2/v20_window_v6r_reg_p076_fine.json)
5. Inference (not measured): the difference arises from whether the first increment, "switching from insertion to release", is taken in one step or in two; friction depends on the path, and the size of the first step may change which nodes slip first. This is only an inference; whether the answer of FEBio itself would change with the first increment in the same way was not measured either (evidence: results/gpufe_verify/v2/v06r_release_read_v6r_reg.json)
6. Deviations (recorded as they are): (a) `v6r_reg_p051_base` ran out of GPU memory as soon as it was launched: the previous computation, which I had just stopped, had not yet freed the GPU memory of GPU 2 when the lane started. (b) `v6r_reg_p060_base` was stopped by me 53 seconds after it started (exit code 143): I wrongly thought that I had to stop the lane; the lane then went on to p065. By the registration rule "other error → not counted", both designs are not counted, and the names are used up. (c) So the three counted designs are 1 listed + 2 reserve; the two designs of the "interleave" layout (p051, p060) were not measured. (d) The commit in the provenance records of the computations differs (c28ab10, fcb09c5, 6c43199, 31844c7, 8f83550): during the computation there were commits by other work lines and commits of my own result files; `git diff c28ab10 8f83550 -- gpufe` is empty, and the solver program did not change. (e) GPU 2 was shared with a service of another account (16.9 GB for theirs, about 22 GB for my computation); the guard program did not trigger (evidence: results/gpufe_verify/v2/logs/v6r_reg_lane_gpu2.log)
7. Predictions made in advance, right or wrong: 1 (all three listed designs can be computed to the end) cannot be scored: p051 and p060 were lost by me; all 15 release-step computations and 3 insertion computations that the solver received finished. 2 (c2 against c1 is 0) is right. 3 (both effects < 0.2, passed) is wrong: the tolerance effect is right (at most 4e-4), the increment effect is wrong (22 to 58). The two risks listed in 4 either did not occur or were not measured: the fine increments did not get stuck; interleave was not measured (evidence: results/gpufe_verify/v2/GPUFE_V6R_PREREGISTRATION.md)

## 5. Scale

- This effect: increment effect 22.07, 50.16 and 58.11 times the bound (slip difference 6.8e-4, 1.55e-3 and 1.80e-3 mm).
- Known detectable effect in the same batch of data: in the same batch of computations the repeat difference is 0 and the tolerance effect is at most 4.2e-4 times the bound; so 22 to 58 is not noise of the measuring method.
- Ratio: 58.11 (the largest increment effect ÷ the threshold of 1 times the bound; p076, t 3.0).
- **Reference verified**: the reference is the V6 bound fixed in advance (0.1 % × max(|slip|, 0.031 mm); 3.1e-5 mm over the whole range for these three designs), not a measured effect, so it will not degenerate; the noise of the measuring method itself is confirmed to be zero by the deterministic repeat (c2 against c1, 0 in all three designs).
- Seen in absolute quantities: the difference is 0.7 to 1.8 micrometres, while the slip itself of these three designs in the release step is only 3 to 6 micrometres. The bound uses one thousandth of the lower limit 0.031 mm (31 nanometres). This bound is written in the plan; whether it is loose or tight is not commented on here.

## 6. What cannot be claimed

- Do not say that rule E holds in the release step; nor that V6 passes or is closer to passing. The status of V6 does not change (`OPEN`).
- Do not say "rule E makes the answer worse": this one did not compare against the old rule or the shipped settings on the same designs. The tolerance and repeat items are clean; the item that does not pass is the increment size.
- Do not say that the cause is the handling of the step change in the first increment: that was inferred from "the difference appears at t 2.01 and does not change afterwards", and was not measured.
- Do not say that FEBio does not have this problem, nor that it has: the increment dependence of FEBio was not measured.
- Do not say that this difference will (or will not) change the verdict numbers of the designs: the slip of the release step is not a verdict metric, the verdict is read in the load window; how large this difference becomes after it is carried into the window was not measured.
- Do not extend to the load window, flexion, friction coefficients other than 0.3, decks outside this set, or designs of the interleave layout.
- The default is not changed; restriction R04 and the capability labels do not change.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V6R 結論稽核

**稽核時間**：2026-12-23 14:17 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_V6R_PREREGISTRATION.md
**判定**：不通過

## 結論句

在三個 gpufe 沒算過的設計（p065、p067、p076）上，規則 E 的放開段**不通過**：重跑差是 0，容差效應最大 4e-4 倍界限，但增量減半讓滑移改變 22 到 58 倍界限（0.0007 到 0.0018 mm；門檻 1 倍）。
這個差全部在放開段的**第一個增量**裡產生（t 2 到 2.01 走一步，對上走兩步），之後到 t 3 兩次運算的差維持不變。原因沒有測。
正式名單的 p051、p060 沒有計入：兩個都是被我自己的操作弄掉的（顯存還沒釋放就啟動、誤停），不是求解器的結果。

## 一、方法

- 器材量的物理量：兩次 gpufe 運算在同一個時間的滑移差（籠子節點平均位移 − C4 終板節點平均位移，向量，毫米）
- 真值／比較對象的物理量：V6 的界限 = 0.1 % × max(|滑移|, 0.031 mm)（毫米）
- 同一種物理量嗎：是（毫米對毫米，同一個設計、同一個 t 2 狀態檔、同一個時間）
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：每個運算是一次確定的計算（deterministic 開），對事先寫死的門檻；沒有抽樣分布；比值的分母有下限 0.031 mm × 0.1 %，不會退化。

- 樣本數：n = 3 個計入的設計（p065 正式，p067、p076 候補），每個 5 個運算，15 個都到停止時間、沒有切步；另有 2 個設計不計（p051、p060，各只有一個沒算完的 base）。讀出結束碼 0。
- 覆蓋度：平台 `pilot_mu03r` 這一組、後伸窗口的輸入檔、摩擦係數 0.3、只有放開段 (2, 3]；c1 對 fine 比 100 個共有時間，fine 對 tight 比 200 個。三個設計的放開段滑移都很小（t 3 時 0.003 到 0.006 mm），所以界限全程是下限值 3.1e-5 mm。
- 分母／虛無的分布形狀：不適用（見上面的非統計結論；results/gpufe_verify/v2/v06r_release_read_v6r_reg.json）。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - results/gpufe_verify/v2/v06d_release_separation_dev_E_p014.json：待定。p014 的開發讀到增量效應 0.03，本份三個設計讀到 22 到 58。開發那一次的細增量表從 t 2.01 開始（results/gpufe_verify/v2/v20_window_dev_v6h_fine_p014.json 的 time_points），也就是第一個增量沒有減半；本份的差正好全部出在第一個增量。所以開發的 0.03 沒有考到這件事。p014 把第一個增量減半會不會也出現同樣的差，沒有測。
  - results/gpufe_verify/v2/v06d_release_separation_dev_p014.json：相容。舊規則的毛病是細增量在放開段尾端卡住、殘差不隨增量縮小；本份 fine 與 tight 都算完，被接受的殘差最大 6e-4 N，沒有卡住。本份的增量效應是另一件事（第一個增量）。
  - results/gpufe_verify/VERIFICATION.md：相容。V6 列寫明規則 E「還沒有在沒看過的設計上驗證」；本份就是那個驗證，結果不通過。

## 四、邏輯

1. 註冊的設計規則：一個設計「通過」= 五個運算都到停止時間，而且重跑、增量、容差三個比值都 ≤ 1 → p065 的增量效應 50.16、p067 是 22.07、p076 是 58.11，三個設計都不通過（證據：results/gpufe_verify/v2/v06r_release_read_v6r_reg.json 的 designs.*.increment_effect）
2. 註冊的判定規則：任何一個計入的設計有比值 > 1 → 「不通過」；讀出程式給 `fail`，計入 3 個（證據：results/gpufe_verify/v2/v06r_release_read_v6r_reg.json 的 verdict、counted）
3. 重跑（c2 對 c1）在三個設計都是 0（100 個時間）；容差效應（fine 對 tight）是 8e-6、4.2e-4、1.7e-5 倍界限（最大 1.3e-8 mm）→ 在這三個設計的放開段，停止條件鬆緊與重跑都不是答案改變的來源（證據：results/gpufe_verify/v2/v06r_release_read_v6r_reg.json 的 designs.*.noise、designs.*.tolerance_effect）
4. 只列出（我另外從兩份報告直接算的，不是讀出程式的數字）：c1 與 fine 的滑移差在 t 2.01 就已經是全程的值，之後不變：p065 在 t 2.01 是 1.55e-3 mm、t 3 是 1.55e-3 mm；p067 是 6.84e-4 與 6.83e-4 mm；p076 是 1.80e-3 與 1.80e-3 mm。c1 的第一個增量用 10、10、11 次迭代，之後每個增量 3 到 5 次（證據：results/gpufe_verify/v2/v20_window_v6r_reg_p065_c1.json、results/gpufe_verify/v2/v20_window_v6r_reg_p065_fine.json、results/gpufe_verify/v2/v20_window_v6r_reg_p067_c1.json、results/gpufe_verify/v2/v20_window_v6r_reg_p067_fine.json、results/gpufe_verify/v2/v20_window_v6r_reg_p076_c1.json、results/gpufe_verify/v2/v20_window_v6r_reg_p076_fine.json）
5. 推論（沒有測）：差出在「從置入換到放開」的第一個增量走一步還是兩步；摩擦是看路徑的，第一步的大小可能改變哪些節點先滑。這只是推論；FEBio 自己的答案會不會同樣隨第一個增量改變，也沒有測（證據：results/gpufe_verify/v2/v06r_release_read_v6r_reg.json）
6. 偏離（照實記）：(a) `v6r_reg_p051_base` 一啟動就顯存不足：我剛停掉的上一個運算還沒把 GPU 2 的顯存放掉，跑道就開始了。(b) `v6r_reg_p060_base` 開始 53 秒後被我停掉（結束碼 143）：我誤以為要停跑道；跑道接著做 p065。兩個設計依註冊「其他錯誤 → 不計」，名字已用掉。(c) 因此計入的三個設計是 1 個正式 + 2 個候補；「interleave」排法的兩個設計（p051、p060）沒有量到。(d) 各運算的來源紀錄裡 commit 不同（c28ab10、fcb09c5、6c43199、31844c7、8f83550）：運算期間別的工作線與我自己的結果檔有 commit；`git diff c28ab10 8f83550 -- gpufe` 是空的，求解器程式沒有變。(e) GPU 2 與別的帳號的服務共用（對方 16.9 GB，我的運算約 22 GB）；看守程式沒有觸發（證據：results/gpufe_verify/v2/logs/v6r_reg_lane_gpu2.log）
7. 事先預測的對錯：1（正式三個設計都算得完）無法評分：p051、p060 被我弄掉；求解器拿到的 15 個放開段運算與 3 個置入運算全部算完。2（c2 對 c1 是 0）對。3（兩種效應都 < 0.2、通過）錯：容差效應對（最大 4e-4），增量效應錯（22 到 58）。4 列的兩個風險都沒有發生或沒有量到：細增量沒有卡住；interleave 沒有量（證據：results/gpufe_verify/v2/GPUFE_V6R_PREREGISTRATION.md）

## 五、尺度

- 本效應：增量效應 22.07、50.16、58.11 倍界限（滑移差 6.8e-4、1.55e-3、1.80e-3 mm）。
- 同批資料裡已知可偵測的效應：同一批運算裡，重跑差是 0，容差效應最大 4.2e-4 倍界限；所以 22 到 58 不是量法的噪音。
- 比值：58.11（最大的增量效應 ÷ 門檻 1 倍界限；p076，t 3.0）。
- **參照已驗證**：參照是 V6 事先寫死的界限（0.1 % × max(|滑移|, 0.031 mm)；這三個設計全程是 3.1e-5 mm），不是量出來的效應，所以不會退化；量法本身的噪音由 deterministic 的重複（c2 對 c1，三個設計都是 0）確認為零。
- 換成絕對量看：差是 0.7 到 1.8 微米，而這三個設計在放開段的滑移本身只有 3 到 6 微米。界限用的是下限 0.031 mm 的千分之一（31 奈米）。這個界限是計畫寫的，這裡不評論它鬆或緊。

## 六、不能宣稱

- 不能說規則 E 在放開段成立；也不能說 V6 通過或更接近通過。V6 的狀態不變（`OPEN`）。
- 不能說「規則 E 讓答案變差」：這一份沒有拿舊規則或出廠設定在同樣的設計上比。容差與重跑兩項是乾淨的；不通過的是增量大小這一項。
- 不能說原因是第一個增量的換步處理：那是從「差在 t 2.01 出現、之後不變」推的，沒有測。
- 不能說 FEBio 沒有這個問題，也不能說有：FEBio 的增量相依性沒有量。
- 不能說這個差會（或不會）改變設計的判定數字：放開段的滑移不是判定指標，判定在負載窗口裡讀；這個差帶進窗口之後變成多少，沒有量。
- 不能推到負載窗口、屈曲、摩擦係數 0.3 以外、這一組以外的輸入檔、interleave 排法的設計。
- 預設不改；限制 R04 與能力標籤不變。
