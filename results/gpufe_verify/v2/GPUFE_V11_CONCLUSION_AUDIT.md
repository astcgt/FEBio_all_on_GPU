> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_V11 conclusion audit

**Audit time**: 2026-12-14 18:01 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_V11_PREREGISTRATION.md
**Verdict**: pass (通過)

## Conclusion sentence

V11 (during sliding, tangential force / normal force = mu) is registered as "pass". The Newton solver, node algorithm, shipped default, ran to the end on 8 decks (mu 0.2, 0.3, 0.35, 0.5; normal force about 7 N and 28 N), and the ratio differs from mu by at most 1.27 % (threshold 2 %).
The leg with rounding changed to 1e-5 mm and the residual floor of FEBio also passes, with a difference of at most 1.06 %.
On the same decks, the own ratio of FEBio 4 (without stick-memory) exceeds 2 % on 6 decks and is up to 15 % low; these are FEBio numbers and do not enter the gpufe verdict.

## 1. Method

- Physical quantity measured by the instrument: the tangential component / normal component of the reaction force of the top face (the nodes with prescribed displacement) (N / N, dimensionless), taken for every increment of the sliding segment (t >= 0.85).
- Physical quantity of the truth / comparison object: the friction coefficient mu in the input file (dimensionless); the Coulomb law says the two are equal during sliding.
- Same kind of physical quantity: yes
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: each leg on each deck is one definite number against a line fixed in advance (2 %); there is no sampling distribution; the denominators are normal forces of 7 N and 28 N, not near zero.

- Sample size: n = 8 decks x 2 legs; the 9 registered names each ran once, all exit codes are 0.
- Coverage: all 16 leg results converged to t = 1, and the fraction of stuck nodes in the sliding segment is 0 everywhere. Only one kind of deck: flat on flat, static step, displacement control, dragged 0.3 mm.
- Denominator / null distribution shape: not applicable (see the non-statistical conclusion above; results/gpufe_verify/v2/v11_reg_readout.json).

## 3. Background

- This conclusion must be consistent with the following earlier results / literature:
  - docs/GPUFE_VERIFICATION_PLAN.md: contradicting. The status column of the plan says "not passed: mu 0.2 stops at t 0.04". Handling: that was the solver state of November; this time both mu 0.2 decks run to the end (differences 0.27 % and 1.05 %); the registered result prevails, and the status column of the plan must be updated.
  - results/gpufe_verify/gate1c/gate1c_report.json: consistent. Another solver (relaxation method) is also at about 0.5 % on the same kind of deck.
  - results/gpufe_verify/v2/v11_dev_mu03.json: consistent. The development deck (indentation 0.02 mm) differs by 0.50 %, which lies inside the range 0.25 % to 1.27 % of this time; the heavier the press, the larger the difference.
  - results/gpufe_verify/v2/GPUFE_V8V9_CONCLUSION_AUDIT.md: open. There the wide rounding makes the Hertz force 20 % larger; here, at indentation 0.01 mm, the normal forces of the two legs differ by only 0.1 %. The penetration of the two decks is different (here about 0.004 mm, the same order as the rounding width; Hertz is 4e-5 mm). The directions are consistent, but this was not checked one by one.

## 4. Logic

1. The 9 registered names each ran once with exit code 0; the read-out file lists the 8 decks and parameters written in the registration (evidence: results/gpufe_verify/v2/v11_reg_readout.json)
2. Control passes: the own err of FEBio reproduces the fact table (all 8 decks agree to the fourth decimal; 6 exceed 2 %, the largest 0.1515), so this read-out can see a ratio that deviates from mu (evidence: results/gpufe_verify/v2/v11_reg_c.json, results/gpufe_verify/v2/v11_facts_c.json, results/gpufe_verify/v2/v11_reg_h.json, results/gpufe_verify/v2/v11_facts_h.json)
3. `shipped` leg: all 8 decks converged, no stuck node in the sliding segment, and err is 0.0027, 0.0025, 0.0025, 0.0027 (indentation 0.01) and 0.0105, 0.0127, 0.0122, 0.0109 (indentation 0.04), all <= 0.02 -> pass (evidence: results/gpufe_verify/v2/v11_reg_a.json, results/gpufe_verify/v2/v11_reg_f.json, results/gpufe_verify/v2/v11_reg_readout.json)
4. `narrow` leg: err is 0.0025 to 0.0027 and 0.0098 to 0.0106 -> pass (evidence: results/gpufe_verify/v2/v11_reg_readout.json)
5. Predictions right and wrong: the verdict of item 1 is right, but the range is wrong (predicted 0.3 % to 1 %, actual 0.25 % to 1.27 %). Item 2 is wrong: on two decks the two legs differ by 0.24 and 0.29 percentage points (predicted less than 0.1). Item 3 is half wrong: at indentation 0.01 the normal forces of the two legs differ by only 0.13 % (predicted 5 % or more); at indentation 0.04, "within 2 %" is right. Item 4 is right (evidence: results/gpufe_verify/v2/GPUFE_V11_PREREGISTRATION.md, results/gpufe_verify/v2/v11_reg_a.json)

## 5. Scale

- This effect: the largest err of the `shipped` leg is 0.0127 (mu 0.3, indentation 0.04 mm).
- Effect known to be detectable in the same data: threshold 0.02; on the same decks the err of FEBio reaches 0.15.
- Ratio: 0.635 (0.0127 / 0.02). It is not a marginal pass, but it is not wide either: when the indentation goes from 0.01 to 0.04 mm, err rises from 0.27 % to 1.27 %. Heavier loads were not tested.

## 6. What cannot be claimed

- We cannot say "friction has been fully verified": there is only one kind of deck. Stick holding (V12), local sliding (V13), torsion (V14) and energy (V15) have not yet been tested.
- We cannot extrapolate to larger normal forces: err rises with indentation, and indentations above 0.04 mm were not tested.
- We cannot state "FEBio computes friction wrongly" as a conclusion about the platform: these are small decks without stick-memory, the cause is inferred and not tested, and the formal decks have that option.
- We cannot say the tangential force on the formal decks is accurate: the formal decks are dynamic steps, curved, and moment-driven.
- We cannot lift restriction R04 or change the capability labels; neither the defaults nor the thresholds were changed.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V11 結論稽核

**稽核時間**：2026-12-14 18:01 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_V11_PREREGISTRATION.md
**判定**：通過

## 結論句

V11（滑動時切向力 ÷ 正向力 = μ）註冊判「通過」。牛頓法求解器、節點算法、出廠預設，在 8 個算例上（μ 0.2、0.3、0.35、0.5；正向力約 7 N 與 28 N）都算到底，比值與 μ 最多差 1.27 %（門檻 2 %）。
圓角改成 1e-5 mm、殘差下限改用 FEBio 的那一支也過，最多差 1.06 %。
同一批算例上 FEBio 4（沒開 stick-memory）自己的比值有 6 個超過 2 %，最多低 15 %；這是 FEBio 的數字，不進 gpufe 的判定。

## 一、方法

- 器材量的物理量：頂面（指定位移的節點）反力的切向分量 ÷ 正向分量（N ÷ N，無因次），取滑動段（t ≥ 0.85）每個增量。
- 真值／比較對象的物理量：輸入檔裡的摩擦係數 μ（無因次）；庫倫定律說滑動時兩者相等。
- 同一種物理量嗎：是
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：每個算例每個支線是一個確定的數字對一條事先寫死的線（2 %），沒有抽樣分布；分母是正向力 7 N 與 28 N，不接近零。

- 樣本數：n = 8 個算例 × 2 個支線；9 個註冊名稱各跑一次，結束碼都是 0。
- 覆蓋度：16 個支線結果全部收斂到 t = 1，滑動段裡黏著節點比例都是 0。只有一種算例：平面對平面、靜態步、位移控制、拖 0.3 mm。
- 分母／虛無的分布形狀：不適用（見上面的非統計結論；results/gpufe_verify/v2/v11_reg_readout.json）。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - docs/GPUFE_VERIFICATION_PLAN.md：矛盾。計畫現況欄寫「未過：μ 0.2 在 t 0.04 停」。處理：那是 11 月的求解器狀態；這一次 μ 0.2 的兩個算例都算到底（差 0.27 % 與 1.05 %），以註冊結果為準，計畫的現況欄要更新。
  - results/gpufe_verify/gate1c/gate1c_report.json：相容。另一個求解器（鬆弛法）在同一種算例上也在 0.5 % 左右。
  - results/gpufe_verify/v2/v11_dev_mu03.json：相容。開發算例（壓入 0.02 mm）差 0.50 %，落在這次 0.25 % 到 1.27 % 之間；壓得越重差越大。
  - results/gpufe_verify/v2/GPUFE_V8V9_CONCLUSION_AUDIT.md：待定。那裡寬圓角讓 Hertz 的力多 20 %；這裡壓入 0.01 mm 時兩個支線的正向力只差 0.1 %。兩個算例的穿透量不同（這裡約 0.004 mm，與圓角寬度同級；Hertz 是 4e-5 mm），方向相容，但沒有逐一核對。

## 四、邏輯

1. 9 個註冊名稱各跑一次、結束碼 0；讀出檔列的是註冊寫的 8 個算例與參數（證據：results/gpufe_verify/v2/v11_reg_readout.json）
2. 對照過：FEBio 自己的 err 重現事實表（8 個算例都相同到小數第四位；6 個超過 2 %，最大 0.1515），所以這個讀數看得出偏離 μ 的比值（證據：results/gpufe_verify/v2/v11_reg_c.json、results/gpufe_verify/v2/v11_facts_c.json、results/gpufe_verify/v2/v11_reg_h.json、results/gpufe_verify/v2/v11_facts_h.json）
3. `shipped` 支線：8 個算例都收斂、滑動段沒有黏著節點、err 是 0.0027、0.0025、0.0025、0.0027（壓入 0.01）與 0.0105、0.0127、0.0122、0.0109（壓入 0.04），都 ≤ 0.02 → 過（證據：results/gpufe_verify/v2/v11_reg_a.json、results/gpufe_verify/v2/v11_reg_f.json、results/gpufe_verify/v2/v11_reg_readout.json）
4. `narrow` 支線：err 是 0.0025 到 0.0027 與 0.0098 到 0.0106 → 過（證據：results/gpufe_verify/v2/v11_reg_readout.json）
5. 預測對錯：第 1 項判定對，範圍寫錯（預測 0.3 % 到 1 %，實際 0.25 % 到 1.27 %）。第 2 項錯：兩個算例上兩支差 0.24 與 0.29 個百分點（預測不到 0.1）。第 3 項錯一半：壓入 0.01 時兩支的正向力只差 0.13 %（預測 5 % 以上）；壓入 0.04 時差 2 % 以內是對的。第 4 項對（證據：results/gpufe_verify/v2/GPUFE_V11_PREREGISTRATION.md、results/gpufe_verify/v2/v11_reg_a.json）

## 五、尺度

- 本效應：`shipped` 支線最大的 err 0.0127（μ 0.3、壓入 0.04 mm）。
- 同批資料裡已知可偵測的效應：門檻 0.02；同一批算例上 FEBio 的 err 到 0.15。
- 比值：0.635（0.0127 ÷ 0.02）。不是邊緣通過，但也不寬：壓入從 0.01 加到 0.04 mm，err 從 0.27 % 升到 1.27 %。更重的載重沒有考。

## 六、不能宣稱

- 不能說「摩擦已經驗證完」：只有一種算例。黏著保持（V12）、局部滑動（V13）、扭轉（V14）、能量（V15）還沒考。
- 不能外推到更大的正向力：err 隨壓入量上升，0.04 mm 以上沒有考。
- 不能說「FEBio 的摩擦算錯」當成平台結論：這是沒開 stick-memory 的小算例，原因是推測的，沒有測；正式算例有開那個選項。
- 不能說正式算例上的切向力準：正式算例是動態步、曲面、力矩驅動。
- 不能解除限制 R04 或改能力標籤；預設與門檻都沒有動。
