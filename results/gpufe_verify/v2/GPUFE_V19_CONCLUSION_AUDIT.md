> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_V19 conclusion audit

**Audit time**: 2026-12-14 02:29 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_V19_PREREGISTRATION.md
**Verdict**: fail (不通過)

## Conclusion sentence

V19 (writing the gpufe results as a FEBio plot file and giving them to the same verdict programs) has the overall verdict "fail" according to the registration. Of the three parts, A and B all pass, and the "can be read" part of C also passes. But the "two computations with output on and off must be identical" part of C failed in both cases (tied p063: largest difference 1.2e-4 mm; friction p038 extension: largest difference 0.003 mm, iteration count 2165 against 2116).
A (the criterion written in the plan): when FEBio's data goes through the file writer and is read back, all three cases are bit-for-bit identical, the outputs of the verdict programs (four for the tied case, three for the friction cases) are exactly the same, and all three kinds of controls were caught. B: for the stress and strain computed by the output program on the FEBio displacement field, the number of flagged verdict numbers is 0 in all three cases, and the worst one is 0.64 times its bound.
The reason why the on / off check failed can only be stated this far: this check cannot separate "the difference caused by the output" from "the difference that a rerun of the same input already has". It did not prove that the output does not affect the computation, and it did not prove that the output does affect the computation. The number of passed plan items does not change (3).

## 1. Method

- Physical quantity measured by the instrument: A and B are every number in the verdict program output (friction demand, force, moment, displacement, strain, interface stress), and the plot-file arrays themselves. C is whether the verdict programs can compute numbers, the cage displacement of e04 (mm), and the iteration counts of the two computations and the C3, cage and C4 displacements (mm, rad).
- Physical quantity of the truth / comparison target: for A and B, the same number obtained by the same verdict program reading the original FEBio file. The displacement control of C is the slip with the same definition in the computation report. The on / off output comparison is another computation of the same input.
- Same kind of physical quantity: yes
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: case by case, number by number, compared with the bounds fixed in advance. The bound of B is max(1 % × FEBio value, 3 × storage precision noise). When the value is near 0, the measured noise takes over, so there is no denominator that can degenerate. A and on / off output are "same or different" and have no denominator.

- Sample size: n = 3 FEBio cases (T tied p063, six directions, 261 states; F1 friction p038 extension, 47 states; F2 friction p093 flexion, 118 states). The 14 registered commands were each run once, all at commit 882ee0e, exit code 0. Number of verdict numbers (non-zero): T has e03 24, e04 116, e05 21, e07 3391; F1 has 35, 9, 328; F2 has 36, 9, 1532. gpufe computations: 4 (T and F1, each once with output on and once with output off).
- Coverage: one full tied run (moment control), two friction windows (extension, flexion), three different designs. The development cases p014 and p062 are not in the registration. e03 runs only on tied cases (it refuses friction cases). Tied cases with rotation control or driven by a joint are not covered.
- Shape of the denominator / null distribution: not applicable (see the non-statistical conclusion above). The stress and strain differences of B block by block are 0.78 to 1.43 times the measured noise (the domains of results/gpufe_verify/v2/v19_recompute_v19b_T.json, v19_recompute_v19b_F1.json, v19_recompute_v19b_F2.json).

## 3. Background

- This conclusion must be consistent with the following earlier results / literature:
  - docs/GPUFE_VERIFICATION_PLAN.md: consistent. The criterion that the plan writes for V19 (feeding FEBio data must give the same result as the original) is A, and all three of A pass. The overall verdict "fail" comes from C, which I added in the registration. The registration states that V19 is still recorded as "fail" when all of A pass and C fails, and this is written as stated.
  - results/gpufe_verify/v2/GPUFE_V19_PREREGISTRATION.md: contradicting. The prediction made in advance gave 85 % for C to pass, and both failed. The V4 reachability paragraph of the registration says "the difference of two runs of the same input is of order 1e-12". That holds only in the short development window (continuing 30 increments from t 3), and does not hold for the whole computation. Handling: the verdict is written as "fail" as registered, and the thresholds do not move; a new registration will be made that directly checks "the solver state is bit-for-bit identical before and after the output call".
  - results/gpufe_verify/v2/v19_onoff_dev_p014.json: consistent. The two computations of the short development window differ by 1.8e-12. This does not conflict with the result of the whole computation, because the range is different.
  - results/gpufe_verify/v2/GPUFE_V3_CONCLUSION_AUDIT.md: consistent. V3 verified the material stress on a single element. B is on the whole model, through the output program, and the differences all fall within the single-precision storage noise.
  - results/gpufe_verify/v2/GPUFE_V22_CONCLUSION_AUDIT.md: open. The p063 of V22 is the same input at the level of 940 iterations. This time the displacement differences of reruns of the same input are 2.5e-6 to 4.8e-4 mm (development diagnosis, four runs with output off plus one run with output on). This is far below the 5 % tolerance of V22, so the verdict of V22 is not affected. But "reproducible" (plan V7, proposed threshold 1e-6) must be handled separately.
  - human_study/DECISIONS.md: consistent. Restriction R04 stays. This time no restriction was lifted, and the number of passed items does not change.

## 4. Logic

1. A: file_same is true in all three cases, the output of every program is identical, every program has numbers, the controls that move the stress, the strain and the displacement by one single-precision step are all caught, and every program reacts to at least one control → all three of A pass (evidence: results/gpufe_verify/v2/v19_roundtrip_v19a_T.json)
2. The two friction cases of A are the same as above → pass (evidence: results/gpufe_verify/v2/v19_roundtrip_v19a_F1.json)
3. The third case of A is the same as above → pass (evidence: results/gpufe_verify/v2/v19_roundtrip_v19a_F2.json)
4. B: T has 0 flagged and 0 structural differences; the worst number is 0.64 times its bound (an interface stress percentile of e07, with the bound set by noise); the stress × 1.02 control flags 1854 extra (e04, e07), and × 1.005 flags 0 extra; the strain × 1.02 flags 8 extra (e05), and × 1.005 flags 0 extra → pass (evidence: results/gpufe_verify/v2/v19_recompute_v19b_T.json)
5. B: F1 has 0 flagged, worst 0.16 times, the four controls as expected → pass (evidence: results/gpufe_verify/v2/v19_recompute_v19b_F1.json)
6. B: F2 has 0 flagged, worst 0.12 times, the four controls as expected → pass (evidence: results/gpufe_verify/v2/v19_recompute_v19b_F2.json)
7. C can be read: the gpufe computation folder of T, all four programs compute numbers (38, 174, 21, 4431), and the cage displacement of e04 and the slip of the computation report differ by at most 1.1e-14 mm (six directions) → pass (evidence: results/gpufe_verify/v2/v19_gpufe_v19c_T.json)
8. C can be read: F1, three programs compute numbers (35, 9, 1686), displacement difference 2.3e-13 mm → pass (evidence: results/gpufe_verify/v2/v19_gpufe_v19c_F1.json)
9. C output on / off: T has 340 increments and 940 iterations in both runs, but the iteration counts of the two increments t 1.98 and 1.99 are 3, 8 against 4, 7, and the largest difference is 1.2e-4 mm, above 1e-9 → fail (evidence: results/gpufe_verify/v2/v19_onoff_v19c_T.json)
10. C output on / off: F1 has 240 increments in both runs, iteration counts 2165 against 2116, largest difference 0.003 mm → fail (evidence: results/gpufe_verify/v2/v19_onoff_v19c_F1.json)
11. Registered overall verdict: pass only if A, B and C all pass; C has a fail → V19 is "fail", and the problem is in the path of the real computation (C), not in the file writing (A) or the stress and strain of the output program (B) (evidence: results/gpufe_verify/v2/GPUFE_V19_PREREGISTRATION.md)
12. Diagnosis after the run (a development run, does not change the verdict): T was run twice more with output off. They differ from the registered output-off run by 4.8e-4 mm, and from each other by 2.5e-6 mm. So the differences among computations with output off are not smaller than the difference between on and off → this check cannot separate the two sources (evidence: results/gpufe_verify/v2/v20_window_dev_v19_T_noplot2.json)
13. The first branch point is at t 1.98–1.99: both computations were accepted only by the absolute floor of 0.05 N, but stopped at different iterations (residual 0.022 against 0.042 N); this difference was fixed when the contact stuck at t 2.0 (evidence: results/gpufe_verify/v2/v20_window_v19c_T_noplot.json)

## 5. Scale

- This effect: the largest difference of the verdict numbers in B, in units of the bound of that number: T 0.64, F1 0.16, F2 0.12. The difference of C output on / off: T 1.2e-4 mm, F1 0.003 mm, which is more than a hundred thousand times the threshold 1e-9.
- Known detectable effect in the same data: the control of B injects 2 % (2 times the threshold 1 %), and it is flagged in all three cases; injecting 0.5 % flags no extra number in any of the three cases. For output on / off there is no known detectable effect to compare with: the difference of reruns of the same input with output off (2.5e-6 to 4.8e-4 mm) already exceeds the threshold.
- Ratio: 0.64 (the worst number of B ÷ its bound, case T). It means that the differences caused by the output program are all within the bound, and the one closest to the bound is an interface stress percentile under the noise bound. This ratio describes only B. The overall verdict "fail" is decided by C output on / off; the difference and the threshold of that check are not of the same order of magnitude, so it is not described by a ratio.

## 6. What cannot be claimed

- Do not say V19 passes, and do not count it in the number of passed items: the overall verdict according to the registration is "fail".
- Do not say "the output does not affect the computation": the on / off check cannot separate the sources, and it did not prove this. Wait for the directly checking new registration (the solver state is bit-for-bit identical before and after the output call, plus a control that does not restore the state).
- Do not say "the difference is caused by the scatter of reruns" as a proven cause: the five computations of T fall into two groups (differences within a group 2.5e-6 and 1.2e-4 mm, difference between groups 4.8e-4 mm), and F1 has no rerun with output off.
- Do not say that the gpufe verdict numbers agree with FEBio: C only proves that the files can be read. The numbers side by side in the report (for example the friction demand mu_scaled of T differs by −4.3 % to +1.5 %) are only a record, and that is the question of V20 and V21.
- Do not say gpufe is reproducible: reruns of the same input differ by up to 0.003 mm (friction window), and plan V7 has not been done.
- Do not say the output covers all content of the FEBio plot file, and do not say e03 works for tied cases with rotation control (gpufe has no joint and does not write drive.txt).
- Do not say gpufe is "verified": R04 stays.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V19 結論稽核

**稽核時間**：2026-12-14 02:29 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_V19_PREREGISTRATION.md
**判定**：不通過

## 結論句

V19（gpufe 的結果寫成 FEBio 繪圖檔、交給同一批判定程式）依註冊的總判定是「不通過」：三部分裡 A、B 全過，C 的「讀得進去」也過，但 C 的「開與不開輸出的兩次計算要相同」兩個案例都沒過（黏死 p063 最大差 1.2e-4 mm；摩擦 p038 後伸最大差 0.003 mm、迭代數 2165 對 2116）。
A（計畫寫的判準）：FEBio 的資料經過寫檔程式再讀回，三個案例都逐位元相同，判定程式（黏死四支、摩擦三支）的輸出完全相同，三種對照都被抓到。B：輸出程式在 FEBio 位移場上算的應力與應變，三個案例被標出的判定數字都是 0 個，最差是界限的 0.64 倍。
開／不開這一關沒過的原因，資料只能說到這裡：這個檢查分不出「輸出造成的差」與「同一輸入重跑本來就有的差」；它沒有證明輸出不影響計算，也沒有證明輸出影響計算。通過的計畫項目數不變（3 個）。

## 一、方法

- 器材量的物理量：A、B 是判定程式輸出裡的每一個數字（摩擦需求、力、力矩、位移、應變、界面應力），以及繪圖檔陣列本身；C 是判定程式能否算出數字、e04 的 cage 位移（mm），以及兩次計算的迭代數與 C3、cage、C4 位移（mm、rad）。
- 真值／比較對象的物理量：A、B 是同一支判定程式讀 FEBio 原檔得到的同一個數字；C 的位移對照是計算報告裡同一定義的滑移量；開／不開輸出是同一輸入的另一次計算。
- 同一種物理量嗎：是
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：逐案例、逐數字與事先寫死的界限比較。B 的界限是 max(1 % × FEBio 值, 3 × 儲存精度雜訊)，值接近 0 時由實測雜訊接手，沒有會退化的分母；A 與開／不開輸出是「相同或不同」，沒有分母。

- 樣本數：n = 3 個 FEBio 案例（T 黏死 p063 六方向 261 個狀態；F1 摩擦 p038 後伸 47 個狀態；F2 摩擦 p093 前屈 118 個狀態），14 個註冊指令各跑一次，全部在 commit 882ee0e、結束碼 0。判定數字個數（非零）：T 為 e03 24、e04 116、e05 21、e07 3391；F1 為 35、9、328；F2 為 36、9、1532。gpufe 計算 4 次（T、F1 各開、不開輸出一次）。
- 覆蓋度：一個黏死整段（力矩控制）、兩個摩擦窗口（後伸、前屈），三個不同設計；開發用的 p014、p062 沒有進註冊。e03 只在黏死案例跑（它拒絕摩擦案例）。旋轉控制、用關節驅動的黏死案例沒有涵蓋。
- 分母／虛無的分布形狀：不適用（見上面的非統計結論）。B 的逐區塊應力、應變差是實測雜訊的 0.78 到 1.43 倍（results/gpufe_verify/v2/v19_recompute_v19b_T.json、v19_recompute_v19b_F1.json、v19_recompute_v19b_F2.json 的 domains）。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - docs/GPUFE_VERIFICATION_PLAN.md：相容。計畫對 V19 寫的判準（餵 FEBio 資料必須與原結果相同）就是 A，A 三個都過；總判定「不通過」來自我在註冊裡多加的 C，註冊寫明 A 全過而 C 不過時 V19 仍記「不通過」，照寫。
  - results/gpufe_verify/v2/GPUFE_V19_PREREGISTRATION.md：矛盾。事先預測 C 通過的機率 85 %，結果兩個都沒過；註冊的 V4 可達性一段說「同一輸入連跑兩次的差是 1e-12 量級」，那只在開發用的短窗口（從 t 3 續算 30 個增量）成立，整段計算不成立。處理：判定照註冊寫「不通過」，門檻不動；另立新註冊，改成直接檢查「輸出呼叫前後求解器狀態逐位元相同」。
  - results/gpufe_verify/v2/v19_onoff_dev_p014.json：相容。開發時的短窗口兩次計算差 1.8e-12；與整段計算的結果不衝突，是範圍不同。
  - results/gpufe_verify/v2/GPUFE_V3_CONCLUSION_AUDIT.md：相容。V3 在單元素上驗過材料應力；B 在整個模型上、經過輸出程式，差都落在單精度儲存雜訊內。
  - results/gpufe_verify/v2/GPUFE_V22_CONCLUSION_AUDIT.md：待定。V22 的 p063 是 940 次迭代等級的同一份輸入；這次看到同一輸入重跑的位移差 2.5e-6 到 4.8e-4 mm（開發診斷，四次不開輸出加一次開輸出），遠小於 V22 的 5 % 容差，V22 的判定不受影響，但「可重現」（計畫 V7，門檻提案 1e-6）要另外處理。
  - human_study/DECISIONS.md：相容。限制 R04 維持；本次沒有解除任何限制，通過項目數不變。

## 四、邏輯

1. A：三個案例的 file_same 都是 true，每支程式的輸出相同，每支都有數字，應力、應變、位移各移一個單精度刻度的對照都被抓到，每支程式至少對一個對照有反應 → A 三個都通過（證據：results/gpufe_verify/v2/v19_roundtrip_v19a_T.json）
2. A 的兩個摩擦案例同上 → 通過（證據：results/gpufe_verify/v2/v19_roundtrip_v19a_F1.json）
3. A 的第三個案例同上 → 通過（證據：results/gpufe_verify/v2/v19_roundtrip_v19a_F2.json）
4. B：T 被標出 0 個、結構差異 0 個；最差的數字是界限的 0.64 倍（e07 的一個界面應力百分位數，界限由雜訊決定）；應力乘 1.02 多標出 1854 個（e04、e07），乘 1.005 多標 0 個；應變乘 1.02 多標 8 個（e05），乘 1.005 多標 0 個 → 通過（證據：results/gpufe_verify/v2/v19_recompute_v19b_T.json）
5. B：F1 被標出 0 個，最差 0.16 倍，對照四個如預期 → 通過（證據：results/gpufe_verify/v2/v19_recompute_v19b_F1.json）
6. B：F2 被標出 0 個，最差 0.12 倍，對照四個如預期 → 通過（證據：results/gpufe_verify/v2/v19_recompute_v19b_F2.json）
7. C 讀得進去：T 的 gpufe 計算目錄，四支程式都算出數字（38、174、21、4431 個），e04 的 cage 位移與計算報告的滑移量最大差 1.1e-14 mm（六個方向）→ 通過（證據：results/gpufe_verify/v2/v19_gpufe_v19c_T.json）
8. C 讀得進去：F1 三支程式都算出數字（35、9、1686 個），位移差 2.3e-13 mm → 通過（證據：results/gpufe_verify/v2/v19_gpufe_v19c_F1.json）
9. C 開／不開輸出：T 兩次都是 340 個增量、940 次迭代，但 t 1.98、1.99 兩個增量的迭代數是 3、8 對 4、7，最大差 1.2e-4 mm，超過 1e-9 → 不通過（證據：results/gpufe_verify/v2/v19_onoff_v19c_T.json）
10. C 開／不開輸出：F1 兩次都是 240 個增量，迭代數 2165 對 2116，最大差 0.003 mm → 不通過（證據：results/gpufe_verify/v2/v19_onoff_v19c_F1.json）
11. 註冊的總判定：A、B、C 全過才通過；C 有不通過 → V19「不通過」，問題在真實計算的路徑（C），不在寫檔（A）或輸出程式的應力應變（B）（證據：results/gpufe_verify/v2/GPUFE_V19_PREREGISTRATION.md）
12. 跑完之後的診斷（開發執行，不改判定）：T 不開輸出再跑兩次，與註冊的不開輸出那次差 4.8e-4 mm，彼此差 2.5e-6 mm；所以不開輸出的計算彼此之間的差，不比開／不開之間的差小 → 這個檢查分不出兩種來源（證據：results/gpufe_verify/v2/v20_window_dev_v19_T_noplot2.json）
13. 第一個分歧點在 t 1.98–1.99：兩次計算都只靠 0.05 N 的絕對下限被接受，但停在不同的迭代（殘差 0.022 對 0.042 N）；t 2.0 黏合時這個差被固定下來（證據：results/gpufe_verify/v2/v20_window_v19c_T_noplot.json）

## 五、尺度

- 本效應：B 裡判定數字的最大差，以該數字的界限為單位：T 0.64、F1 0.16、F2 0.12。C 開／不開輸出的差：T 1.2e-4 mm、F1 0.003 mm，是門檻 1e-9 的十萬倍以上。
- 同批資料裡已知可偵測的效應：B 的對照注入 2 %（門檻 1 % 的 2 倍），三個案例都被標出；注入 0.5 % 三個案例都沒有多標。開／不開輸出沒有已知可偵測的效應可比：同一輸入不開輸出重跑的差（2.5e-6 到 4.8e-4 mm）就已經超過門檻。
- 比值：0.64（B 最差的數字 ÷ 它的界限，T 案例）。意思是輸出程式造成的差都在界限內，最接近界限的一個是雜訊界限下的界面應力百分位數。這個比值只描述 B；總判定「不通過」由 C 的開／不開輸出決定，那一關的差與門檻不在同一個量級，不用比值描述。

## 六、不能宣稱

- 不能說 V19 通過，也不能把它算進通過數：依註冊的總判定是「不通過」。
- 不能說「輸出不影響計算」：開／不開輸出的檢查分不出來源，沒有證明這件事；要等新註冊的直接檢查（輸出呼叫前後求解器狀態逐位元相同，外加一個不還原狀態的對照）。
- 不能說「差是重跑的散佈造成的」當成已證明的原因：T 的五次計算分成兩群（群內差 2.5e-6 與 1.2e-4 mm，群間差 4.8e-4 mm），F1 沒有不開輸出的重跑。
- 不能說 gpufe 的判定數字與 FEBio 一致：C 只證明讀得進去；報告裡並列的數字（例如 T 的摩擦需求 mu_scaled 差 −4.3 % 到 +1.5 %）只是紀錄，那是 V20、V21 的題目。
- 不能說 gpufe 可重現：同一輸入重跑差到 0.003 mm（摩擦窗口），計畫 V7 還沒做。
- 不能說輸出涵蓋 FEBio 繪圖檔的全部內容，也不能說 e03 對旋轉控制的黏死案例可用（gpufe 沒有關節，不寫 drive.txt）。
- 不能說 gpufe「已驗證」：R04 維持。
