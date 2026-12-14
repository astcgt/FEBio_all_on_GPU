> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_V19S conclusion audit

**Audit time**: 2026-12-14 03:38 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_V19S_PREREGISTRATION.md
**Verdict**: pass (通過)

## Conclusion sentence

After every call of the plot-file output program, the solver state is bit-for-bit identical to the state before the call: 240 increments of the friction case p038 extension and 340 increments of the tied case p063 with six directions, 580 checks in total, all identical, and both sets of controls in each of the two cases were caught and restored. When the output content is computed for the first time in the whole process, only a few "with stress" keys in the kernel-function table were added.
By the rule fixed in the registration, the state of V19 changes to pass. The "one computation with output on and one with output off must be identical" item of the first registration of V19 is still recorded as fail (that method cannot separate the output from the difference between computations of the solver). This upgrade was decided by me under the registered rule, and the PI can change it back to "partial pass".

## 1. Method

- Physical quantity measured by the instrument: before and after the call of `plot.add()`, how many pieces differ in the fingerprint of the whole solver state (piece = one array, number or string; each piece has one bit-for-bit checksum).
- Physical quantity of the truth / comparison target: the fingerprint of the same solver object before the call.
- Same kind of physical quantity: yes
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: one entry "same or different" per increment, the threshold is 0 pieces different, and there is no distribution and no denominator.

- Sample size: n = 2 cases (F1 friction p038 full extension run, 240 increments, 2102 iterations; T tied p063 with six directions, 340 increments, 942 iterations), 580 check entries in total; the 4 registered commands were each run once, all with exit code 0, and the code is `gpufe/` at commit 9379668. The fingerprint has about 34 thousand pieces each time, and of the state quantities that must be covered, F1 has 106 and T has 128, all found.
- Coverage: one full friction run (insertion, release, preload, extension) and one full tied run (including sticking and six dynamic steps). Only the default way of calling is verified (current state, current time). The only types that the fingerprint cannot walk into are the two allowed by the registration (Python functions, the factorization object of the linear solver); the internal state of GPU libraries is not in the fingerprint.
- Shape of the denominator / null distribution: not applicable (see the non-statistical conclusion above; results/gpufe_verify/v2/v19_state_v19s_F1.json, results/gpufe_verify/v2/v19_state_v19s_T.json).

## 3. Background

- This conclusion must be consistent with the following earlier results / literature:
  - results/gpufe_verify/v2/GPUFE_V19S_PREREGISTRATION.md: consistent. The predictions made in advance were: T passes 85 %, F1 passes 88 %, both pass 78 %. Both passed. The object types or caches that might appear extra did not appear.
  - results/gpufe_verify/v2/GPUFE_V19_CONCLUSION_AUDIT.md: consistent. The "on / off comparison" fail of that file stays as recorded and is not rewritten. Its audit states that the method cannot separate the two sources, and this run measures the state itself.
  - results/gpufe_verify/v2/v19_onoff_v19c_T.json: consistent. The two computations with output on and off differ by 1.2e-4 mm. This run shows that the output program did not change the state covered by the fingerprint, so this difference is attributed to the difference between computations of the solver (the question of V7, not passed) and not to the output. This statement holds "within the coverage of the fingerprint".
  - results/gpufe_verify/v2/v19_state_dev_p014.json: consistent. The development result, all 20 entries identical, agrees with this run.
  - docs/GPUFE_VERIFICATION_PLAN.md: consistent. The criterion of V19 (feeding FEBio data must give the same result as the original) passed 3 cases in the first registration; this run is an extra check, it did not relax it, and it did not move the threshold.
  - human_study/DECISIONS.md: consistent. Restriction R04 stays, and the capability labels stay suspended.

## 4. Logic

1. F1: the computation finished; each of the 240 increments has one check entry, and the 240 entries are identical; `missing` is empty; `skipped` has only the two allowed types; the first call changed only `s._cfun.keys`; both sets of controls (t 0.1 and t 4.0), 10 items each, were caught and restored → F1 passes (evidence: results/gpufe_verify/v2/v19_state_v19s_F1.json)
2. T: the computation finished; all 340 entries are identical; `missing` is empty; `skipped` has only the two allowed types; the first call changed only `s._cfun.keys`; both sets of controls (10 items at t 0.1, 11 items at t 9.5, the extra item being the sticking offset) were caught and restored → T passes (evidence: results/gpufe_verify/v2/v19_state_v19s_T.json)
3. The raw record of every entry is in `plot_state` of the computation report, and the read-out program only summarizes → the summary can be traced back (evidence: results/gpufe_verify/v2/v20_window_v19s_F1.json)
4. The raw record of the tied case is the same as above (evidence: results/gpufe_verify/v2/v20_window_v19s_T.json)
5. Registered overall verdict: write pass only if both cases pass → pass; rule fixed in the registration: if this run passes, the state of V19 changes to pass, and the same row states that the on / off comparison of the first registration failed and why (evidence: results/gpufe_verify/v2/GPUFE_V19S_PREREGISTRATION.md)

## 5. Scale

- This effect: the number of pieces that differ in the 580 checks is 0.
- Known detectable effect in the same data: the controls move one value by one smallest floating-point step (one among several million values), or keep the changes that the output program makes temporarily and do not put them back; there are 41 control items in the four sets, every item made the fingerprint change, and what changed was the piece that was touched.
- Ratio: 1.0 (the size of the change injected by the control ÷ the smallest change that the gauge can resolve; both are one smallest floating-point step). It means that the resolution of the gauge is the smallest possible change, so "0 pieces different" is not caused by a gauge that is too blunt.

## 6. What cannot be claimed

- Do not say "the results of the two computations with output on and output off are the same": the two computations differ anyway (V7 not passed).
- Do not say the solver is reproducible.
- Do not say the output has "absolutely" no influence on the computation: the fingerprint does not contain the internal state of GPU libraries (memory allocation, the inside of the factorization object, compile caches).
- Do not say that the gpufe verdict numbers agree with FEBio (V20, V21), and do not say gpufe is verified or can be used for ranking and verdicts: R04 stays.
- Calls that pass in another position field were not verified.
- The upgrade of V19 to pass was decided by me under the registered rule, and it is not accepted by the PI; the PI can change it back.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V19S 結論稽核

**稽核時間**：2026-12-14 03:38 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_V19S_PREREGISTRATION.md
**判定**：通過

## 結論句

每一次呼叫繪圖檔輸出程式之後，求解器的狀態與呼叫之前逐位元相同：摩擦案例 p038 後伸 240 個增量、黏死案例 p063 六方向 340 個增量，580 次檢查全部相同，兩個案例各兩組對照都被抓到並復原。整個程序第一次算輸出內容時，只多了核函式表裡「帶應力」的幾個鍵。
依註冊寫死的規則，V19 的狀態改為通過；V19 第一次註冊的「開與不開輸出各算一次要相同」仍記為不通過（那個方法分不出輸出與求解器每次計算的差）。這次升級是我依註冊規則自行決定的，PI 可以改回「部分通過」。

## 一、方法

- 器材量的物理量：呼叫 `plot.add()` 前後，求解器整個狀態的指紋裡有幾片不同（片 = 一個陣列、數字或字串；每片一個逐位元檢查碼）。
- 真值／比較對象的物理量：同一個求解器物件在呼叫之前的指紋。
- 同一種物理量嗎：是
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：每個增量一筆「相同或不同」，門檻是 0 片不同，沒有分布，也沒有分母。

- 樣本數：n = 2 個案例（F1 摩擦 p038 後伸整段 240 個增量、2102 次迭代；T 黏死 p063 六方向 340 個增量、942 次迭代），共 580 筆檢查；4 個註冊指令各跑一次，結束碼都是 0，程式是 commit 9379668 的 `gpufe/`。指紋每次約 3.4 萬片，其中必須涵蓋的狀態量 F1 106 個、T 128 個，全部找得到。
- 覆蓋度：一個摩擦整段（插入、釋放、預載、後伸）與一個黏死整段（含黏合與六個動態步驟）。只驗預設的呼叫方式（目前狀態、目前時間）。指紋走不進去的型別只有註冊允許的兩種（Python 函式、線性求解器的分解物件）；GPU 函式庫內部的狀態不在指紋裡。
- 分母／虛無的分布形狀：不適用（見上面的非統計結論；results/gpufe_verify/v2/v19_state_v19s_F1.json、results/gpufe_verify/v2/v19_state_v19s_T.json）。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - results/gpufe_verify/v2/GPUFE_V19S_PREREGISTRATION.md：相容。事先預測 T 通過 85 %、F1 通過 88 %、兩個都過 78 %；結果兩個都過。預期可能多出來的物件型別或快取沒有出現。
  - results/gpufe_verify/v2/GPUFE_V19_CONCLUSION_AUDIT.md：相容。那份的「開／不開比較」不通過照記，不改寫；它的稽核寫明該方法分不出兩種來源，本次改量狀態本身。
  - results/gpufe_verify/v2/v19_onoff_v19c_T.json：相容。開與不開兩次計算差 1.2e-4 mm。本次顯示輸出程式沒有改動指紋涵蓋的狀態，所以這個差歸到求解器每次計算的差（V7 的題目，未通過），不歸到輸出。這是「指紋涵蓋範圍內」的說法。
  - results/gpufe_verify/v2/v19_state_dev_p014.json：相容。開發結果 20 筆全部相同，與本次一致。
  - docs/GPUFE_VERIFICATION_PLAN.md：相容。V19 的判準（餵 FEBio 資料必須與原結果相同）在第一次註冊通過 3 個案例；本次是多加的檢查，沒有放寬它，也沒有移動門檻。
  - human_study/DECISIONS.md：相容。限制 R04 維持，能力標籤維持暫停。

## 四、邏輯

1. F1：計算跑完；240 個增量各有一筆檢查，240 筆相同；`missing` 空；`skipped` 只有允許的兩種；第一次呼叫只改 `s._cfun.keys`；兩組對照（t 0.1 與 t 4.0）各 10 項都被抓到並復原 → F1 通過（證據：results/gpufe_verify/v2/v19_state_v19s_F1.json）
2. T：計算跑完；340 筆全部相同；`missing` 空；`skipped` 只有允許的兩種；第一次呼叫只改 `s._cfun.keys`；兩組對照（t 0.1 有 10 項、t 9.5 有 11 項，多一項是黏合偏移量）都被抓到並復原 → T 通過（證據：results/gpufe_verify/v2/v19_state_v19s_T.json）
3. 每一筆的原始紀錄在計算報告的 `plot_state` 裡，讀數程式只做彙總 → 彙總可回查（證據：results/gpufe_verify/v2/v20_window_v19s_F1.json）
4. 黏死案例的原始紀錄同上（證據：results/gpufe_verify/v2/v20_window_v19s_T.json）
5. 註冊的總判定：兩個案例都通過才寫通過 → 通過；註冊寫死的規則：本次通過則 V19 的狀態改為通過，並寫明第一次註冊的開／不開比較不通過與原因（證據：results/gpufe_verify/v2/GPUFE_V19S_PREREGISTRATION.md）

## 五、尺度

- 本效應：580 筆檢查裡不同的片數是 0。
- 同批資料裡已知可偵測的效應：對照把一個值移動一個最小浮點刻度（幾百萬個值裡的一個），或把輸出程式暫時做的更動留著不放回去；四組對照共 41 項，每一項都讓指紋改變，而且改變的是被動到的那一片。
- 比值：1.0（對照注入的更動大小 ÷ 量具能分辨的最小更動，兩者都是一個最小浮點刻度）。意思是量具的解析度就是可能的最小更動，所以「0 片不同」不是量具太鈍造成的。

## 六、不能宣稱

- 不能說「開輸出與不開輸出的兩次計算結果相同」：兩次計算本來就有差（V7 未通過）。
- 不能說求解器可重現。
- 不能說輸出對計算「絕對」沒有影響：指紋不含 GPU 函式庫內部的狀態（記憶體配置、分解物件內部、編譯快取）。
- 不能說 gpufe 的判定數字與 FEBio 一致（V20、V21），也不能說 gpufe 已驗證或可以用於排名與判定：R04 維持。
- 傳入別的位置場的呼叫方式沒有驗。
- V19 升為通過是依註冊規則自行決定的，不是 PI 接受；PI 可以改回。
