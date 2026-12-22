> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_V5 conclusion audit

**Audit time**: 2026-12-22 05:41 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_V5_PREREGISTRATION.md
**Verdict**: cannot be judged (無法判定)

## Conclusion sentence

The verdict of this registration of V5 (is the tangent the derivative of the residual) is "cannot be judged (無法判定)": 7 of the 8 states of group A pass (after the vertex normals are fixed, the Taylor order is 1.996 to 2.004), and for the 8th (the extension load window of the production friction model p079, dynamic step) 2 of the 3 seeds are "not resolved": the order is still climbing toward 2 (the smallest three pairs 1.81, 1.89, 1.93) when it meets the rounding noise floor. This state shows no plateau of a first-order term, but order 2 was not measured either; so for this kind of state, "dynamic load window with friction", this registration has no conclusion.
Measured facts (not a verdict): the tangent has two deliberate approximations. One, the vertex normals are treated as constants: the order of the as-shipped form is 1. Two, when no friction is active the tangent of the frictionless contact takes the symmetric part: for the same small example, changing only the `matrix` option changes the order from 2.0 to 1.0; the default of the production tied model (p005) is this form.

## 1. Method

- Physical quantity measured by the instrument: the logarithmic slope (order, dimensionless) of the Taylor remainder R(e) = |r(x + e v) − r(x) + e K v| (force, N) between two neighbouring step sizes, and the relative size R ÷ (e |K v|) (dimensionless) of the first-order term.
- Physical quantity of the truth / comparison object: if the tangent is the derivative of the residual, the theoretical value of the order is 2 (dimensionless); the band of the plan is 1.9 to 2.1.
- Same kind of physical quantity: yes
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: each seed of each state is one deterministic computation, compared with a band fixed in advance (1.9–2.1); there is no sampling distribution; the denominator |K v| is the norm of the tangent times the direction and does not come close to 0.

- Sample size: n = 10 model states (8 in group A, 2 in group S) × 3 seeds (11, 12, 13); each of the 13 registered names was run once, and all exit codes are 0.
- Coverage: the probe points of all 10 states were reached; the control (tangent multiplied by 1.001) responded in all 30 sets; the second control (multiplied by 1.0001) responded in all 8 states of group A. Slave surface nodes that the group A states with a pass kept in the all-terms test: stick at most 251 (p038), slip at most 1340 (p038), frictionless at most 293 (p005); the not resolved p079 has stick 701, slip 5, frictionless 9. The reduced tests of the production models (A reduced) are all not computable in group A (there are node switches at every step size).
- Shape of the distribution of the denominator / null: not applicable (see the non-statistical conclusion above; results/gpufe_verify/v2/v05c_reg_readout.json).

## 3. Background

- This conclusion must be consistent with these earlier results / literature:
  - docs/GPUFE_VERIFICATION_PLAN.md: consistent. The plan says "convergence order 1.9–2.1; deliberate approximations must be stated". The order of the as-shipped form is 1, so the literal threshold is not met; this registration measures the two approximations separately. The status of V5 stays DEV, following the mapping fixed in the registration.
  - results/gpufe_verify/v2/v05_tangent_w_extension.json: consistent. The element tangent differs from automatic differentiation by 5e-15; this time the E tests without contact are order 2.0 in all 10 states.
  - results/gpufe_verify/v2/v05_taylor_dev_prod_t2.35.json: consistent. The old program read 1.1–1.5 on the production model, which is the result of not excluding switching pairs and not fixing the normals; this time the production state of the release step (p038) gives 1.997–2.004 after the normals are fixed.
  - results/gpufe_verify/v2/v05c_devF_readout.json: consistent. All 7 development states pass; among them the load window state used in development (p014 t 3.9) passes, and the load window state used in the registration (p079 t 3.8) is not resolved. The development one cannot replace the registered one.
  - results/gpufe_verify/v2/v05c_devFsym_readout.json: consistent. The symmetrized small example read order 1.0 and size 1.8e-3 in development; the registered small example (different press and drag amounts) reads 1.5e-3 (all terms) to 3.3e-3 (only frictionless contact kept).
  - results/gpufe_verify/v2/GPUFE_V15_CONCLUSION_AUDIT.md: consistent. The state with the whole example rotated by 10 degrees (`reg_rot650`) is at the same level as the one not rotated (1.997–2.001 against 1.999–2.002).

## 4. Logic

1. Each of the 13 registered names was run once, exit code 0; program commit 20e41dd, registration commit 536bcd1, the sequence is proven by the commit sequence; `dirty_gpufe` in the provenance record is true, because of `gpufe/verify/v17g_hold_restart.py` of another work line (evidence: results/gpufe_verify/v2/v05c_reg_readout.json, results/gpufe_verify/v2/GPUFE_V5_PREREGISTRATION.md)
2. The gates pass: the controls of the 3 seeds of each state all respond (order 1.0, size 1.0e-3); P1 without contact passes in every state (evidence: results/gpufe_verify/v2/v05c_reg_readout.json, results/gpufe_verify/v2/v05c_regsym_readout.json)
3. 7 states of group A pass: judged order with fixed normals, small examples 1.996–2.002 (`reg_slip035`, `reg_slip02`, `reg_stick650`, `reg_rot650`, `reg_fl`), production release step `reg_p038rel` 1.997–2.004, production tied model `reg_p005tied` 2.000 (evidence: results/gpufe_verify/v2/v05c_reg_readout.json)
4. The 8th state of group A, `reg_p079win`: seed 11 passes (all terms 1.943–1.984); the all-terms tests of seeds 12 and 13 are 1.813–1.932 and 1.841–1.943, and the orders of the smallest pair are 1.93 and 1.94 (not below 1.5), so it is "not resolved" and not "fail". Read-out `not resolved` → verdict "cannot be judged" (evidence: results/gpufe_verify/v2/v05c_reg_p079win.json, results/gpufe_verify/v2/v05c_reg_readout.json)
5. On the not resolved state, R ÷ (e |K v|) of the fixed-normal tests at the smallest countable step size: all-terms test 8.5e-6, test that keeps only friction contact and moves only slave surface nodes 4.3e-5. This is the upper bound of "there is no first-order term larger than this", not a measured first-order term (evidence: results/gpufe_verify/v2/v05c_reg_p079win.json)
6. Size of approximation one (normals treated as constants), each with the test name and the denominator: all-terms node test (the denominator is |K v| of the full model), small examples 3.2e-5 to 7.2e-4, production release step 4.4e-5; test that keeps only friction contact and moves slave plus master surface nodes (the denominator is |K v| of that test), small examples 4.6e-5 to 1.2e-3, production release step 1.3e-4; test of the load window that keeps only frictionless contact (facet joints, 9 nodes) 1.4e-2, while the all-terms test of the same state resolved no first-order term. For tests that move only slave surface nodes, exact and frozen are the same (evidence: results/gpufe_verify/v2/v05c_reg_slip035.json, results/gpufe_verify/v2/v05c_reg_p038rel.json, results/gpufe_verify/v2/v05c_reg_p079win.json)
7. Approximation two (symmetrization), group S, reported only: the small example `reg_flsym` is still order 1.0 with fixed normals, first-order term 1.5e-3 (all terms) to 3.3e-3 (only frictionless contact kept); the same example with `matrix="general"` (`reg_fl`) is order 2.0. Production tied model `reg_p005sym`: the test that keeps only frictionless contact and moves only slave surface nodes is order 1.0 with first-order term 1.4e-3; the all-terms test reads 1.8e-6 (the denominator is the full model). The frictionless contact of that model is one face of the cage (296 nodes), not the facet joints (0 nodes) (evidence: results/gpufe_verify/v2/v05c_regsym_readout.json, results/gpufe_verify/v2/v05c_reg_p005sym.json, results/gpufe_verify/v2/v05c_reg_fl.json)
8. Predictions right or wrong: 1 went to the 30 % branch that I wrote (the load window of p079 was not resolved → cannot be judged); 2, 3, 5, 6 right; the premise of 4 was wrong (I thought that what would be symmetrized in the tied model was the facet joints, but it is actually the frictionless face of the cage, so `reg_p005sym` fails); 7 is mostly right, but the reduced test of seed 11 of `reg_p005sym` is computable (evidence: results/gpufe_verify/v2/GPUFE_V5_PREREGISTRATION.md, results/gpufe_verify/v2/v05c_regsym_readout.json)

## 5. Scale

- This effect: on the not resolved state, the upper bound of the first-order term is 4.3e-5 (relative size).
- Known detectable effect in the same data: a planted error of 1e-4 (second control) is seen in the same state; a planted 1e-3 is certainly seen.
- Ratio: 0.43 (4.3e-5 ÷ 1e-4). The upper bound is smaller than the smallest planted amount that can be seen, but the order did not enter the band, so we can only say "not seen", not "does not exist".

## 6. What cannot be claimed

- Do not say "V5 passes": the verdict of this registration is cannot be judged; and the order of the as-shipped form is 1, so the literal threshold of the plan is not met. V5 stays DEV.
- Do not say "the tangent has been verified on the dynamic load window with friction": among the registered states only one is of this kind, and it is the not resolved one. In development the load window of another design passed, but that is development data and cannot replace it.
- Do not say "the normals and the symmetrization are the only missing terms": say only that on the 7 passed states no other first-order term larger than 3.0e-5 was seen (for the upper bound of each state see the read-out file).
- Do not state 1.4e-2 as "the size of approximation one is 1.4 %": it is the sub-test that keeps only the 9 nodes of the facet joints, and the denominator is |K v| of that sub-test itself; under the full-model denominator nothing was resolved.
- Do not infer the convergence speed or the accuracy of the answer from the size of the approximations: the residual is computed exactly, and the iteration count was not measured here.
- Do not extend to things not tested: integration point contact (off by default), the switching points themselves, the excluded switching pairs, the reduced degrees of freedom of the production models when there is contact.
- The rules (the 3 pairs with the smallest steps, 1/4 decade, the "not resolved" category) were set only after seeing the results of the development state p014; the states and seeds used in the registration are new.
- Do not lift restriction R04 or change the capability labels; neither the defaults nor the thresholds were changed. Whether to change the default of `matrix` is for the project lead to decide.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V5 結論稽核

**稽核時間**：2026-12-22 05:41 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_V5_PREREGISTRATION.md
**判定**：無法判定

## 結論句

V5（切線是不是殘差的導數）這一次註冊判「無法判定」：A 組 8 個狀態裡 7 個過（把頂點法向固定之後，Taylor 階 1.996 到 2.004），第 8 個（正式摩擦模型 p079 的後伸負載窗口，動態步）3 個種子裡 2 個「未解析」：階還在往 2 爬（最小三對 1.81、1.89、1.93），就碰到捨入底噪。這個狀態沒有看到一次項的平台，但也沒有量到階 2；所以對「有摩擦的動態負載窗口」這一類狀態，這次註冊沒有結論。
量到的事實（不是判定）：切線有兩個刻意的近似。一、頂點法向當常數：出廠原樣的階是 1。二、沒有摩擦作用時無摩擦接觸的切線取對稱部分：同一個小算例只改 `matrix` 選項，階從 2.0 變 1.0；正式的綁定模型（p005）預設就是這個形式。

## 一、方法

- 器材量的物理量：Taylor 餘項 R(e) = |r(x + e v) − r(x) + e K v|（力，N）在相鄰兩個步長之間的對數斜率（階，無因次），以及一次項的相對大小 R ÷ (e |K v|)（無因次）。
- 真值／比較對象的物理量：切線若是殘差的導數，階的理論值是 2（無因次）；計畫的帶是 1.9 到 2.1。
- 同一種物理量嗎：是
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：每個狀態每個種子是一組確定的計算，對事先寫死的帶（1.9–2.1）；沒有抽樣分布；分母 |K v| 是切線乘方向的範數，不接近 0。

- 樣本數：n = 10 個模型狀態（A 組 8 個、S 組 2 個）× 3 個種子（11、12、13）；13 個註冊名稱各跑一次，結束碼都是 0。
- 覆蓋度：10 個狀態的探測點都到了；對照（切線乘 1.001）30 組全部有反應；第二對照（乘 1.0001）在 A 組 8 個狀態都有反應。A 組 pass 的狀態留在全部項測試裡的從面節點：黏著最多 251（p038）、滑動最多 1340（p038）、無摩擦最多 293（p005）；沒解析的 p079 有黏著 701、滑動 5、無摩擦 9。正式模型的縮減測試（A reduced）在 A 組都算不出（每個步長都有節點切換）。
- 分母／虛無的分布形狀：不適用（見上面的非統計結論；results/gpufe_verify/v2/v05c_reg_readout.json）。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - docs/GPUFE_VERIFICATION_PLAN.md：相容。計畫寫「收斂階 1.9–2.1；刻意近似須明說」。出廠原樣的階是 1，字面門檻沒有達到；本註冊把兩個近似分開量。V5 的狀態照註冊寫死的對應維持 DEV。
  - results/gpufe_verify/v2/v05_tangent_w_extension.json：相容。元素切線對自動微分的差 5e-15；這次沒有接觸的 E 測試 10 個狀態都是階 2.0。
  - results/gpufe_verify/v2/v05_taylor_dev_prod_t2.35.json：相容。舊程式在正式模型讀到 1.1–1.5，是沒排除切換對、沒固定法向的結果；這次釋放步的正式狀態（p038）固定法向後 1.997–2.004。
  - results/gpufe_verify/v2/v05c_devF_readout.json：相容。開發的 7 個狀態都過；其中開發用的負載窗口狀態（p014 t 3.9）過，註冊用的負載窗口狀態（p079 t 3.8）沒解析。開發的那一個不能代替註冊的這一個。
  - results/gpufe_verify/v2/v05c_devFsym_readout.json：相容。對稱化的小算例開發讀到階 1.0、大小 1.8e-3；註冊的小算例（不同的壓入量與拖動量）讀到 1.5e-3（全部項）到 3.3e-3（只留無摩擦接觸）。
  - results/gpufe_verify/v2/GPUFE_V15_CONCLUSION_AUDIT.md：相容。整個算例轉 10 度的狀態（`reg_rot650`）與不轉的同級（1.997–2.001 對 1.999–2.002）。

## 四、邏輯

1. 13 個註冊名稱各跑一次、結束碼 0；程式 commit 20e41dd，註冊 commit 536bcd1，先後由 commit 順序證明；來源紀錄的 `dirty_gpufe` 是 true，原因是別條工作線的 `gpufe/verify/v17g_hold_restart.py`（證據：results/gpufe_verify/v2/v05c_reg_readout.json、results/gpufe_verify/v2/GPUFE_V5_PREREGISTRATION.md）
2. 閘門過：每個狀態 3 個種子的對照都有反應（階 1.0、大小 1.0e-3）；每個狀態沒有接觸的 P1 都過（證據：results/gpufe_verify/v2/v05c_reg_readout.json、results/gpufe_verify/v2/v05c_regsym_readout.json）
3. A 組 7 個狀態 pass：固定法向的判定階，小算例 1.996–2.002（`reg_slip035`、`reg_slip02`、`reg_stick650`、`reg_rot650`、`reg_fl`），正式釋放步 `reg_p038rel` 1.997–2.004，正式綁定模型 `reg_p005tied` 2.000（證據：results/gpufe_verify/v2/v05c_reg_readout.json）
4. A 組第 8 個狀態 `reg_p079win`：種子 11 過（全部項 1.943–1.984）；種子 12、13 的全部項測試是 1.813–1.932 與 1.841–1.943，最小一對的階是 1.93 與 1.94（不低於 1.5），所以是「未解析」而不是「不過」。讀數 `not resolved` → 判定「無法判定」（證據：results/gpufe_verify/v2/v05c_reg_p079win.json、results/gpufe_verify/v2/v05c_reg_readout.json）
5. 沒解析的狀態上，固定法向測試在最小可計步長的 R ÷ (e |K v|)：全部項測試 8.5e-6，只留摩擦接觸、只動從面節點的測試 4.3e-5。這是「沒有比這更大的一次項」的上界，不是量到的一次項（證據：results/gpufe_verify/v2/v05c_reg_p079win.json）
6. 近似一（法向當常數）的大小，各寫測試名與分母：全部項節點測試（分母是全模型的 |K v|）小算例 3.2e-5 到 7.2e-4、正式釋放步 4.4e-5；只留摩擦接觸、動從面加主面節點的測試（分母是該測試的 |K v|）小算例 4.6e-5 到 1.2e-3、正式釋放步 1.3e-4；負載窗口只留無摩擦接觸（小面關節，9 個節點）的測試 1.4e-2，同一狀態的全部項測試沒有解析出一次項。只動從面節點的測試 exact 與 frozen 相同（證據：results/gpufe_verify/v2/v05c_reg_slip035.json、results/gpufe_verify/v2/v05c_reg_p038rel.json、results/gpufe_verify/v2/v05c_reg_p079win.json）
7. 近似二（對稱化），S 組，只報告：小算例 `reg_flsym` 固定法向仍是階 1.0，一次項 1.5e-3（全部項）到 3.3e-3（只留無摩擦接觸）；同一算例 `matrix="general"`（`reg_fl`）階 2.0。正式綁定模型 `reg_p005sym`：只留無摩擦接觸、只動從面節點的測試階 1.0、一次項 1.4e-3；全部項測試讀到 1.8e-6（分母是全模型）。那個模型的無摩擦接觸是 cage 的一個面（296 個節點），不是小面關節（0 個）（證據：results/gpufe_verify/v2/v05c_regsym_readout.json、results/gpufe_verify/v2/v05c_reg_p005sym.json、results/gpufe_verify/v2/v05c_reg_fl.json）
8. 預測對錯：1 走到我寫的三成那一支（p079 的負載窗口沒解析 → 無法判定）；2、3、5、6 對；4 的前提錯了（我以為綁定模型裡會被對稱化的是小面關節，實際是 cage 那個無摩擦的面，所以 `reg_p005sym` 不過）；7 大致對，但 `reg_p005sym` 種子 11 的縮減測試算得出（證據：results/gpufe_verify/v2/GPUFE_V5_PREREGISTRATION.md、results/gpufe_verify/v2/v05c_regsym_readout.json）

## 五、尺度

- 本效應：沒解析的狀態上，一次項的上界是 4.3e-5（相對大小）。
- 同批資料裡已知可偵測的效應：植入 1e-4 的錯（第二對照）在同一個狀態看得到；植入 1e-3 一定看得到。
- 比值：0.43（4.3e-5 ÷ 1e-4）。上界比看得到的最小植入量小，但階沒有進帶，所以只能說「沒有看到」，不能說「沒有」。

## 六、不能宣稱

- 不能說「V5 通過」：這次註冊判無法判定；而且出廠原樣的階是 1，計畫字面門檻沒有達到。V5 維持 DEV。
- 不能說「有摩擦的動態負載窗口上切線已經驗過」：註冊的狀態裡只有一個這種狀態，就是沒解析的那一個。開發時另一個設計的負載窗口過了，那是開發資料，不能代替。
- 不能說「法向與對稱化是僅有的漏項」：只能說在 7 個過的狀態上，沒有看到比 3.0e-5 更大的其他一次項（各狀態的上界見讀出檔）。
- 不能把 1.4e-2 說成「近似一的大小是 1.4 %」：那是只留小面關節 9 個節點的子測試，分母是那個子測試自己的 |K v|；全模型的分母下沒有解析出來。
- 不能從近似的大小推論收斂速度或答案的準確度：殘差是精確算的，這裡沒有量迭代次數。
- 不能推到沒考的東西：積分點接觸（預設關）、切換點本身、被排除的切換對、正式模型有接觸時的縮減自由度。
- 規則（最小 3 對、1/4 十進位、「未解析」這一類）是看了開發狀態 p014 的結果才定的；註冊用的狀態與種子是新的。
- 不能解除限制 R04 或改能力標籤；預設與門檻都沒有動。要不要改 `matrix` 的預設由負責人決定。
