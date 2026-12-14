> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_V2B2 conclusion audit

**Audit time**: 2026-12-14 17:02 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_V2B2_PREREGISTRATION.md
**Verdict**: fail (不通過)

## Conclusion sentence

Second registration of V2b: the nodal method (computing the contact force at the nodes of the slave surface, the default value of `contact_points`) is judged "fail". All three methods use the FEBio penalty rule (`auto_penalty_modulus="febio"`) and the rounding width 1e-5 mm. These two are not the shipped defaults, so what was measured is "the nodal method with the FEBio penalty", not "the whole shipped default". The penalty rule of the shipped default (`exact`) was not measured on these states. On FEBio's own states, the resultant sliding force it computes on the cage faces differs from FEBio by up to 87 %, and 11 of 12 units exceed 5 %.
The two option methods (computing at the slave integration points) are each judged "pass (通過)": the resultant force differs by up to 1.9 % (thrust along the master normal) and 1.1 % (along the slave normal), the resultant moment by up to 1.0 % and 0.7 %, and all 12 units are within 5 %.
V2b of the plan as a whole still does not pass: the nodal method fails; whether "passes only when an option is on" counts is for the PI to decide; the tied interface and the facet joint have no FEBio numbers to compare and were not tested. The threshold was not changed, and the nodal method was not changed.

## 1. Method

- Physical quantity measured by the instrument: feed the FEBio displacement field into the gpufe contact formulation, and compute the resultant force (N) of the sliding interfaces of the cage upper and lower surfaces, and the resultant moment (N·mm) about the face centre.
- Physical quantity of the truth / comparison object: the net contact force of that face (N) that FEBio outputs itself in the same state, and the resultant moment (N·mm) computed from the traction of each facet times its area.
- Same kind of physical quantity: yes
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: each face in each state is one definite number against one line fixed in advance (5 %). There is no sampling distribution. The denominator is handled with the 5 N floor and max(|M_f|, |F_f|·r_g), so it does not degenerate.

- Sample size: n = 4 designs (p087, p091, p108, p136), 12 units listed in advance, 131 counted states; 10 registered names were each run once, and all ended normally.
- Coverage: all 12 units are counted, the list is the same as in the registration, and the sha256 of the fact file is the same. Of the 12 units, 10 come from windows where FEBio did not reach t 4.0. Designs whose sliding interface carries no force (about one third of this set) cannot be tested. Only frictionless sliding interfaces.
- Denominator / shape of the null distribution: not applicable (see the non-statistical conclusion above; results/gpufe_verify/v2/v02b_v2b2_readout.json).

## 3. Background

- This conclusion must be consistent with these earlier results / literature:
  - results/gpufe_verify/v2/GPUFE_V2B_CONCLUSION_AUDIT.md: consistent. The descriptive numbers of the first one (not computable) were 77 % for nodes and 3.9 % and 1.5 % for integration points. This time, on 4 other designs, they are 87 %, 1.9 % and 1.1 %. The direction and the size agree.
  - results/gpufe_verify/VERIFICATION.md: consistent. The development table in section V20 had already seen that the nodal method differs a lot from FEBio in force on hard-face designs.
  - docs/GPUFE_VERIFICATION_PLAN.md: consistent. The plan wrote for V10: "quantified by V2b, and the Gauss formulation is ported only if a threshold is exceeded". This time we measured that the nodal method exceeds, and the Gauss formulation (integration points) does not.
  - results/gpufe_verify/v2/GPUFE_V20B_CONCLUSION_AUDIT.md: consistent, but this must be kept apart: that one compared the verdict read-outs after solving. A pass of the integration-point methods here does not mean V20 will pass. The development of V20 already saw windows where the formulation agrees and the read-out still differs by 4 % to 8 %.
  - results/gpufe_verify/v2/v20_dev_table_all.json: open. On the same state the force difference of the nodal method reaches 87 %, but its verdict read-outs after solving differ by at most 6.1 % over the 14 development windows. Both hold at the same time. Why the force difference is so large and the read-out difference so small has not been investigated.

## 4. Logic

1. All 10 registered names were run only once, with exit code 0. Gate 1 (same node set) and gate 3 (all 8 reports present, and the fact file sha256 and the list of 12 units are the same as in the registration) both pass (evidence: results/gpufe_verify/v2/v02b_v2b2_readout.json, results/gpufe_verify/v2/v02b_facts_reserve.json)
2. The control passes: on the development window p131 extension the e_F of the nodal method reaches 0.66, above 0.05, so the program can see a known difference (evidence: results/gpufe_verify/v2/v02b_v2b2_ctl_p131_extension.json)
3. Nodal method: 122 of the 131 counted states exceed 5 %, and 11 of 12 units exceed (only the p087 extension lower surface does not); the largest e_F is 0.87 at the p091 extension lower surface, and the largest e_M is 0.35, so fail (evidence: results/gpufe_verify/v2/v02b_v2b2_readout.json, results/gpufe_verify/v2/v02b_v2b2_p091_extension.json)
4. Integration points, master normal: 0 states exceed; the largest e_F is 0.0185 and the largest e_M is 0.0097, both at the p108 extension lower surface, so pass (evidence: results/gpufe_verify/v2/v02b_v2b2_readout.json, results/gpufe_verify/v2/v02b_v2b2_p108_extension.json)
5. Integration points, slave normal: 0 states exceed; the largest e_F is 0.0106 and the largest e_M is 0.0067, in the same unit, so pass (evidence: results/gpufe_verify/v2/v02b_v2b2_readout.json)
6. Predictions right or wrong: all four are right (nodes fail 97 %; master normal pass 88 %; slave normal pass 92 %; all 12 units counted 97 %). "The most likely place to fail is the p091 lower surface" did not happen, and the largest value is at the p108 lower surface. These predictions had already seen the data of the first one before registration, so they do not count as independent predictions (evidence: results/gpufe_verify/v2/GPUFE_V2B2_PREREGISTRATION.md)

## 5. Scale

- This effect: the largest relative difference of the integration-point method (master normal) from the FEBio resultant force is 0.0185.
- Known detectable effect in the same data: the threshold 0.05 (the PI's tolerance); on the same states the difference of the nodal method reaches 0.87.
- Ratio: 0.37 (0.0185 ÷ 0.05). It has a distance from the threshold and is not a borderline pass. The read-in self-consistency error is at the level of 0.001, one order of magnitude smaller than this difference, so it can be measured.

## 6. What cannot be claimed

- Do not say "V2b passes": the nodal method fails; the pass of the option methods covers only two frictionless sliding interfaces; the tied interface and the facet joint were not tested.
- Do not say "the gpufe contact is the same as FEBio", and do not say "after the option is turned on, the verdict read-outs will be the same as FEBio". The development of V20 saw the opposite case.
- Do not say the nodal method "computes wrongly". It is another way of discretising, and its read-outs after solving differ from FEBio by at most 6.1 % on the development windows. What was measured here is only "on the same state, its resultant force differs from FEBio".
- Do not change the solver default to the integration-point method on our own. The items that have already passed (V3, V4, V7, V19, V22) were all run with the nodal method, so changing the default means those items need to be confirmed again. This is the PI's decision.
- Do not say this covers the whole tied class: 4 designs, 12 units. Frictional contact was not tested (friction of the integration-point method is not implemented yet).
- Do not lift restriction R04 or change a capability label.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V2B2 結論稽核

**稽核時間**：2026-12-14 17:02 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_V2B2_PREREGISTRATION.md
**判定**：不通過

## 結論句

V2b 的第二次註冊：節點算法（在從面節點算接觸力，`contact_points` 的預設值）判「不通過」。三種算法都用 FEBio 的懲罰係數規則（`auto_penalty_modulus="febio"`）和圓角寬度 1e-5 mm；這兩項不是出廠預設，所以量到的是「節點算法配 FEBio 的懲罰係數」，不是「整套出廠預設」。出廠預設的懲罰係數規則（`exact`）沒有在這些狀態上量。在 FEBio 自己的狀態上，它算出的籠面滑動合力與 FEBio 最多差 87 %，12 個單位裡 11 個超過 5 %。
兩種選項算法（在從面積分點算）各自判「通過」：合力最多差 1.9 %（推力沿主面法線）與 1.1 %（沿從面法線），合力矩最多差 1.0 % 與 0.7 %，12 個單位都在 5 % 以內。
計畫的 V2b 整體仍然沒有通過：節點算法不過；選項打開才過算不算數要負責人決定；黏死介面與小面關節沒有 FEBio 的數字可比，沒有考。門檻沒有動，節點算法沒有改。

## 一、方法

- 器材量的物理量：把 FEBio 的位移場灌進 gpufe 的接觸公式，算籠子上、下表面滑動介面的合力（N）與對面心的合力矩（N·mm）。
- 真值／比較對象的物理量：FEBio 在同一個狀態自己輸出的該面淨接觸力（N），與由每個小面牽引力乘面積算出的合力矩（N·mm）。
- 同一種物理量嗎：是
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：每個狀態的每個面是一個確定的數字對一條事先寫死的線（5 %），沒有抽樣分布；分母用 5 N 的下限與 max(|M_f|, |F_f|·r_g) 處理，不會退化。

- 樣本數：n = 4 個設計（p087、p091、p108、p136）、12 個事先列死的單位、131 個計入的狀態；10 個註冊名稱各跑一次，全部正常結束。
- 覆蓋度：12 個單位全部計入，名單與註冊相同，事實檔的 sha256 相同。12 個單位裡 10 個來自 FEBio 沒算到 t 4.0 的窗口。滑動介面不受力的設計（這個集合約三分之一）考不到。只有無摩擦的滑動介面。
- 分母／虛無的分布形狀：不適用（見上面的非統計結論；results/gpufe_verify/v2/v02b_v2b2_readout.json）。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - results/gpufe_verify/v2/GPUFE_V2B_CONCLUSION_AUDIT.md：相容。第一次（算不出）的描述數字是節點 77 %、積分點 3.9 % 與 1.5 %；這一次在另外 4 個設計上是 87 %、1.9 %、1.1 %，方向與大小一致。
  - results/gpufe_verify/VERIFICATION.md：相容。V20 一節的開發表已經看到節點算法在硬面設計上與 FEBio 的力差很多。
  - docs/GPUFE_VERIFICATION_PLAN.md：相容。計畫的 V10 寫「由 V2b 定量，超標才移植 Gauss 式」；這一次量到節點算法超標，Gauss 式（積分點）不超標。
  - results/gpufe_verify/v2/GPUFE_V20B_CONCLUSION_AUDIT.md：相容，但要分清楚：那一次比的是求解之後的判定讀數。積分點算法在這裡通過，不代表 V20 會通過；V20 的開發已經看到公式一致、讀數仍差 4 % 到 8 % 的窗口。
  - results/gpufe_verify/v2/v20_dev_table_all.json：待定。節點算法在同一狀態上的力差到 87 %，但它求解之後的判定讀數在 14 個開發窗口上最多差 6.1 %。兩件事同時成立；為什麼力差這麼大而讀數差這麼小，沒有查清楚。

## 四、邏輯

1. 10 個註冊名稱都只跑一次、結束碼 0；閘門 1（節點集合相同）與閘門 3（8 份報告都在、事實檔 sha256 與 12 個單位名單與註冊相同）都過（證據：results/gpufe_verify/v2/v02b_v2b2_readout.json、results/gpufe_verify/v2/v02b_facts_reserve.json）
2. 對照過：開發窗口 p131 後伸上節點算法的 e_F 到 0.66，超過 0.05，這支程式看得出已知的差（證據：results/gpufe_verify/v2/v02b_v2b2_ctl_p131_extension.json）
3. 節點算法：131 個計入狀態裡 122 個超過 5 %，12 個單位裡 11 個超過（只有 p087 後伸下表面沒超過）；最大 e_F 0.87 在 p091 後伸下表面，最大 e_M 0.35 → 不通過（證據：results/gpufe_verify/v2/v02b_v2b2_readout.json、results/gpufe_verify/v2/v02b_v2b2_p091_extension.json）
4. 積分點、主面法線：0 個狀態超過；最大 e_F 0.0185、最大 e_M 0.0097，都在 p108 後伸下表面 → 通過（證據：results/gpufe_verify/v2/v02b_v2b2_readout.json、results/gpufe_verify/v2/v02b_v2b2_p108_extension.json）
5. 積分點、從面法線：0 個狀態超過；最大 e_F 0.0106、最大 e_M 0.0067，同一個單位 → 通過（證據：results/gpufe_verify/v2/v02b_v2b2_readout.json）
6. 預測對錯：四項都對（節點不通過 97 %；主面法線通過 88 %；從面法線通過 92 %；12 個單位全部計入 97 %）。「最可能不過的地方是 p091 下表面」沒有發生，最大值在 p108 下表面。這些預測在註冊前已經看過第一次的資料，不算獨立的預測（證據：results/gpufe_verify/v2/GPUFE_V2B2_PREREGISTRATION.md）

## 五、尺度

- 本效應：積分點算法（主面法線）與 FEBio 合力的最大相對差 0.0185。
- 同批資料裡已知可偵測的效應：門檻 0.05（負責人的容差）；同一批狀態上節點算法的差到 0.87。
- 比值：0.37（0.0185 ÷ 0.05）。離門檻有距離，不是邊緣通過；讀檔自洽誤差在 0.001 等級，比這個差小一個數量級，所以量得到。

## 六、不能宣稱

- 不能說「V2b 通過」：節點算法不通過；選項算法通過只涵蓋兩個無摩擦滑動介面；黏死介面與小面關節沒有考。
- 不能說「gpufe 的接觸跟 FEBio 一樣」，也不能說「打開選項之後判定讀數就會跟 FEBio 一樣」：V20 的開發看到相反的例子。
- 不能說節點算法「算錯」：它是另一種離散方式，求解之後的讀數在開發窗口上與 FEBio 最多差 6.1 %。這裡只量到「同一個狀態上，它的合力與 FEBio 不同」。
- 不能自己把求解器預設改成積分點算法：已經通過的項目（V3、V4、V7、V19、V22）都是用節點算法跑的，改預設等於那些項目要重新確認；這是負責人的決定。
- 不能說涵蓋了整個黏死類別：4 個設計、12 個單位。摩擦接觸沒有考（積分點算法的摩擦還沒有實作）。
- 不能解除限制 R04 或改能力標籤。
