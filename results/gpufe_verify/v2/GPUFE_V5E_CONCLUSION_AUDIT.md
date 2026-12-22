> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_V5E conclusion audit

**Audit time**: 2026-12-23 00:22 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_V5E_PREREGISTRATION.md
**Verdict**: cannot be computed (算不出)

## Conclusion sentence

The verdict of GPUFE_V5E (is the tangent the derivative of the residual, third registration) is "cannot be computed (算不出)": 8 of the 9 states of group A passed, and the 9th (the extension window of the tied model p011) did not reach the probe time, because gpufe with the as-shipped settings diverged in the rotation step at t = 3.35 and still did not converge after 6 cuts; this is the solver failing to reach it, not a wrong measurement of the tangent. Following the rule fixed in advance, if one state cannot be computed, the whole registration is "cannot be computed", and V5 stays DEV.
The gate of the method of measurement (the three checks in the program) passed. The 8 states that reached the probe point, 24 sets of seeds: `all, frozen` at most 5.7e-16 (threshold 1e-8), `contact, frozen` at most 5.8e-14, all 24 sets of the control with a planted 1e-6 read 1.0000e-6; all three contact states stick, slip and frictionless are covered, and all 3 states that are dynamic with friction passed.

## 1. Method

- Physical quantity measured by the instrument: d = |K v + J v| ÷ |K v|: the difference between the force of the tangent times the direction (N) and the derivative of the residual along the same direction (N), divided by the size of the former (dimensionless).
- Physical quantity of the truth / comparison object: if the tangent is the derivative of the residual, the theoretical value of d is 0 (dimensionless); the threshold 1e-8 was set by me, and item 73 (c) of the project lead agreed that it can stand side by side with the Taylor order.
- Same kind of physical quantity: yes
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: each seed of each state is one deterministic computation, compared with thresholds fixed in advance; there is no sampling distribution; the denominator |K v| is of the order of thousands to millions, the smallest |K_c v| is about 14, neither comes close to 0 (the values of each state are in the report files).

- Sample size: n = 8 model states that reached the probe point × 3 seeds (31, 32, 33) = 24 sets; in addition 2 small example states of the gate × 3 seeds. Each of the 13 registered names was run once: 11 have exit code 0, `v05e_reg_p011tied` and `v05e_reg_p011sym` have exit code 1.
- Coverage: slave surface nodes, stick at most 778 (`v05e_reg_p125win`), slip at most 1116 (`v05e_reg_p117rel`), frictionless at most 16 (`v05e_reg_fl`) and 15 (`v05e_reg_p110win`); 3 states are dynamic with friction contact (load windows of p105, p125, p110). The tied model has 0 states (p011 did not reach the probe point), so the tangent of the tied contact was **not measured** this time.
- Shape of the distribution of the denominator / null: not applicable (see the non-statistical conclusion above; results/gpufe_verify/v2/v05e_reg_readout.json).

## 3. Background

- This conclusion must be consistent with these earlier results / literature:
  - docs/GPUFE_VERIFICATION_PLAN.md: pending. The plan says Taylor order 1.9–2.1; the threshold 1e-8 of this method of measurement was set by me, and the project lead has agreed to use it side by side; the verdict of this one is "cannot be computed", so there is no new verdict on V5.
  - results/gpufe_verify/v2/GPUFE_V5_CONCLUSION_AUDIT.md: consistent. The verdict of the first registration (Taylor) was "cannot be judged", with frozen order 2.00 in 7 states; in this one the frozen read-outs of 8 states are below 1e-15, the direction agrees.
  - results/gpufe_verify/v2/GPUFE_V5D_CONCLUSION_AUDIT.md: consistent. That one is void (the third check of the method of measurement used a guessed range); it observed frozen at most 5.8e-16 in 9 states, and the maximum in the 8 states of this one is 5.7e-16. Its tied model p007 reaches t 3.8 with the as-shipped settings; p011 of this one does not reach it; the two designs are different, so there is no contradiction.
  - results/gpufe_verify/v2/v05c_regsym_readout.json: consistent. For the symmetrized tangent the Taylor test read 1.5e-3 to 3.3e-3 (small example); the direct subtraction in the gate of this one gives p = 1.42e-3 to 1.83e-3 (denominator of the full model), the same order of magnitude.

## 4. Logic

1. Registration commit ac3ddea (template time 23:25, commit 23:26:30), and the runs came only after it; each of the 13 names was run once from 23:27 to 00:21, and the records of `regrun.sh` are all there; `dirty_gpufe` in the provenance record is true, because of `gpufe/verify/v17g_hold_restart.py` of another work line, and this program does not read it (evidence: results/gpufe_verify/v2/GPUFE_V5E_PREREGISTRATION.md)
2. The gate of the method of measurement passed, and the program ran it first and wrote the file first: `all, frozen` of check 1 is 3.9e-16 to 4.4e-16 (required below 1e-12); the control of check 2 reads 1.0000e-6; p of check 3 is 1.42e-3, 1.47e-3, 1.83e-3, |d_s − p| is at most 2.1e-17 (required within 1e-8, p not less than 1e-6) (evidence: results/gpufe_verify/v2/v05e_reg_gate.json)
3. The 8 group A states that reached the probe point pass for every seed: `all, frozen` small examples 3.6e-16 to 4.6e-16, production friction models 5.6e-16 to 5.7e-16; `contact, frozen` (the denominator is |K_c v|) small examples 2.4e-15 to 5.8e-14, production friction models 2.0e-14 to 4.9e-14; all 24 control sets are 1.0000e-6 (evidence: results/gpufe_verify/v2/v05e_reg_readout.json)
4. The tied model p011 did not reach the probe point in both runs: `matrix="general"` and the default (symmetrized) both stopped at t = 3.35078 (a dynamic rotation step; 60 iterations, residual 1.0e7 and 1.6e7 N, 6 cuts); a residual this large is divergence, not being stuck at the edge of the tolerance (evidence: results/gpufe_verify/v2/logs/v05e_reg_p011tied.log)
5. Following the registered rules: probe point not reached → that state is not computable → the whole registration is "cannot be computed"; in addition, "all 13 names must have exit code 0" was also not met. The two rules give the same result, and no rule was changed afterwards (evidence: results/gpufe_verify/v2/GPUFE_V5E_PREREGISTRATION.md)
6. Size of simplification 1 (normals treated as constants), reported only: `all, exact` small examples 7.3e-5 to 9.8e-4, release step 3.8e-5, the three load windows 2.0e-6 to 5.0e-6; `contact, exact` small examples 2.0e-3 to 8.0e-3, release step 4.5e-3, load windows 1.1e-4 to 3.5e-4. Simplification 2 (symmetrization): only p of the small example in the gate = 1.4e-3 to 1.8e-3; there are no data for p011 of group S (evidence: results/gpufe_verify/v2/v05e_regsym_readout.json)
7. Predictions right or wrong: 1 is right (all three checks of the gate pass, p is between 3e-4 and 5e-3, |d_s − p| is below 1e-12). 2 is wrong: the whole verdict is not "passed"; the 8 states that reached the probe point are indeed all below 1e-12, but I did not expect that p011 would fail to reach it. 3 is partly wrong: `all, exact` are all within the predicted range; `contact, exact` in the three load windows is 1.1e-4 to 3.5e-4, below the predicted lower edge of 1e-3. 4 has no data. 5 is right on the control, right on the coverage, right on the 3 dynamic states with friction passing (evidence: results/gpufe_verify/v2/v05e_reg_readout.json)

## 5. Scale

- This effect: the read-out of the method of measurement for an error of known size. A planted relative error of 1e-6 reads 1.0000e-6 in all 24 sets; for the real symmetrization term of 1.4e-3 to 1.8e-3, the read-out differs from the direct subtraction of the two tangents by 2e-17.
- Known detectable effect in the same data: the planted 1e-6 (100 times larger than the threshold 1e-8).
- Ratio: 1.00 (control read-out ÷ planted value). So the method of measurement can resolve an error of 1e-6; the largest read-out of the 8 states that reached the probe point is 5.7e-16, 7 orders of magnitude below the threshold 1e-8. The verdict "cannot be computed" comes entirely from the one missing state, not from any measured number.

## 6. What cannot be claimed

- Do not say "V5 passes": the verdict of this registration is "cannot be computed"; the verdict of the first was "cannot be judged" and the second was void. V5 stays DEV.
- Do not state the numbers of the 8 states as "the whole registration passed"; what can be said is "the 8 states that reached the probe point all meet the threshold, and the tied model was not measured".
- Do not say the tangent of the tied contact has a problem or has no problem: it was not measured this time. The 5.6e-16 that the void GPUFE_V5D observed on p007 is only an observation.
- Do not describe the divergence of p011 as a problem of the tangent or as having a known cause: the cause was not investigated. The fact that can be stated is: gpufe with the as-shipped settings cannot compute up to t 3.5 on the extension input file of the tied design p011, and it is the same for both matrix forms. This matter is related to V20 (the tied window) and is recorded separately.
- Do not say the tangent has "no simplification": the as-shipped form has two stated simplifications, for their sizes see point 6 of section 4.
- Do not say this method of measurement is independent of automatic differentiation; do not extend to things not tested (the step that reduces to rigid body and joint degrees of freedom, integration point contact, the inertia terms of the rigid bodies themselves).
- Do not infer the convergence speed or the accuracy of the answer from the size of the simplifications.
- Do not lift restriction R04 or change the capability labels; neither the defaults nor the thresholds were changed.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V5E 結論稽核

**稽核時間**：2026-12-23 00:22 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_V5E_PREREGISTRATION.md
**判定**：算不出

## 結論句

GPUFE_V5E（切線是不是殘差的導數，第三次註冊）判「算不出」：A 組 9 個狀態裡 8 個通過，第 9 個（綁定模型 p011 的後伸窗口）沒有到達探測時間，因為出廠設定的 gpufe 在 t = 3.35 的旋轉步發散、切 6 次仍不收斂；這是求解器跑不到，不是切線量出來不對。照事先寫死的規則，有一個狀態算不出，整份就是「算不出」，V5 維持 DEV。
量法的門（程式裡的三個檢查）通過。到達探測點的 8 個狀態、24 組種子：`all, frozen` 最大 5.7e-16（門檻 1e-8），`contact, frozen` 最大 5.8e-14，植入 1e-6 的對照 24 組都讀到 1.0000e-6；黏、滑、無摩擦三種接觸狀態都涵蓋到，動態且有摩擦的狀態 3 個都過。

## 一、方法

- 器材量的物理量：d = |K v + J v| ÷ |K v|：切線乘方向的力（N）與殘差沿同一方向的導數（N）之差，除以前者的大小（無因次）。
- 真值／比較對象的物理量：切線若是殘差的導數，d 的理論值是 0（無因次）；門檻 1e-8 是我定的，負責人第 73 題 (c) 同意它與 Taylor 階並列。
- 同一種物理量嗎：是
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：每個狀態每個種子是一組確定的計算，對事先寫死的門檻；沒有抽樣分布；分母 |K v| 在千到百萬的量級，|K_c v| 最小約 14，都不接近 0（各狀態的值在報告檔裡）。

- 樣本數：n = 8 個到達探測點的模型狀態 × 3 個種子（31、32、33）= 24 組；另有門的 2 個小算例狀態 × 3 個種子。13 個註冊名稱各跑一次：11 個結束碼 0，`v05e_reg_p011tied` 與 `v05e_reg_p011sym` 結束碼 1。
- 覆蓋度：從面節點數，黏著最多 778（`v05e_reg_p125win`）、滑動最多 1116（`v05e_reg_p117rel`）、無摩擦最多 16（`v05e_reg_fl`）與 15（`v05e_reg_p110win`）；動態而且有摩擦接觸的狀態 3 個（p105、p125、p110 的負載窗口）。綁定模型 0 個狀態（p011 沒到探測點），所以綁定接觸（tied）的切線這一次**沒有量到**。
- 分母／虛無的分布形狀：不適用（見上面的非統計結論；results/gpufe_verify/v2/v05e_reg_readout.json）。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - docs/GPUFE_VERIFICATION_PLAN.md：待定。計畫寫 Taylor 階 1.9–2.1；本量法的門檻 1e-8 是我定的，負責人已同意並列；本份判「算不出」，對 V5 沒有新的判定。
  - results/gpufe_verify/v2/GPUFE_V5_CONCLUSION_AUDIT.md：相容。第一次註冊（Taylor）判「無法判定」，7 個狀態 frozen 階 2.00；本份 8 個狀態 frozen 讀數在 1e-15 以下，方向一致。
  - results/gpufe_verify/v2/GPUFE_V5D_CONCLUSION_AUDIT.md：相容。那份作廢（量法的第三個檢查用了猜的範圍）；它觀察到 9 個狀態 frozen 最大 5.8e-16，本份 8 個狀態最大 5.7e-16。它的綁定模型 p007 用出廠設定算得到 t 3.8；本份的 p011 算不到，兩個設計不同，不矛盾。
  - results/gpufe_verify/v2/v05c_regsym_readout.json：相容。對稱化的切線 Taylor 讀到 1.5e-3 到 3.3e-3（小算例）；本份門裡直接相減得到 p = 1.42e-3 到 1.83e-3（全模型分母），同量級。

## 四、邏輯

1. 註冊 commit ac3ddea（範本時間 23:25，commit 23:26:30），之後才跑；13 個名字 23:27 到 00:21 各跑一次，`regrun.sh` 的紀錄都在；來源紀錄的 `dirty_gpufe` 是 true，原因是別條工作線的 `gpufe/verify/v17g_hold_restart.py`，本程式不讀它（證據：results/gpufe_verify/v2/GPUFE_V5E_PREREGISTRATION.md）
2. 量法的門通過，而且是程式先跑、先寫檔：檢查 1 的 `all, frozen` 是 3.9e-16 到 4.4e-16（要求小於 1e-12）；檢查 2 的對照讀到 1.0000e-6；檢查 3 的 p 是 1.42e-3、1.47e-3、1.83e-3，|d_s − p| 最大 2.1e-17（要求 1e-8 以內、p 不小於 1e-6）（證據：results/gpufe_verify/v2/v05e_reg_gate.json）
3. 到達探測點的 8 個 A 組狀態每個種子都過：`all, frozen` 小算例 3.6e-16 到 4.6e-16、正式摩擦模型 5.6e-16 到 5.7e-16；`contact, frozen`（分母 |K_c v|）小算例 2.4e-15 到 5.8e-14、正式摩擦模型 2.0e-14 到 4.9e-14；對照 24 組都是 1.0000e-6（證據：results/gpufe_verify/v2/v05e_reg_readout.json）
4. 綁定模型 p011 兩次都沒到探測點：`matrix="general"` 與預設（對稱化）都在 t = 3.35078 停下（動態的旋轉步；60 次迭代、殘值 1.0e7 與 1.6e7 N、切 6 次），殘值這麼大是發散，不是卡在容差邊上（證據：results/gpufe_verify/v2/logs/v05e_reg_p011tied.log）
5. 照註冊的規則：探測點沒到 → 該狀態 not computable → 整份「算不出」；另外「13 個名字都要結束碼 0」也沒有滿足。兩條規則給同一個結果，沒有事後改規則（證據：results/gpufe_verify/v2/GPUFE_V5E_PREREGISTRATION.md）
6. 簡化 1（法向當常數）的大小，只報告：`all, exact` 小算例 7.3e-5 到 9.8e-4，釋放步 3.8e-5，三個負載窗口 2.0e-6 到 5.0e-6；`contact, exact` 小算例 2.0e-3 到 8.0e-3，釋放步 4.5e-3，負載窗口 1.1e-4 到 3.5e-4。簡化 2（對稱化）：只有門裡的小算例 p = 1.4e-3 到 1.8e-3；S 組的 p011 沒有資料（證據：results/gpufe_verify/v2/v05e_regsym_readout.json）
7. 預測對錯：1 對（門三個檢查都過，p 在 3e-4 到 5e-3 之間，|d_s − p| 在 1e-12 以下）。2 錯：整份不是「通過」；到達的 8 個狀態確實都在 1e-12 以下，但我沒有預料到 p011 跑不到。3 部分錯：`all, exact` 都在預測範圍內；`contact, exact` 在三個負載窗口是 1.1e-4 到 3.5e-4，低於預測的下緣 1e-3。4 沒有資料。5 對照對、涵蓋對、動態且有摩擦的 3 個過對（證據：results/gpufe_verify/v2/v05e_reg_readout.json）

## 五、尺度

- 本效應：量法對一個已知大小的錯的讀數。植入 1e-6 的相對誤差，24 組都讀到 1.0000e-6；對稱化的真實項 1.4e-3 到 1.8e-3，讀數與兩個切線直接相減的差是 2e-17。
- 同批資料裡已知可偵測的效應：植入的 1e-6（比門檻 1e-8 大 100 倍）。
- 比值：1.00（對照讀數 ÷ 植入值）。所以量法分辨得出 1e-6 的錯；到達的 8 個狀態讀數最大是 5.7e-16，在門檻 1e-8 之下 7 個數量級。判「算不出」完全來自缺的那一個狀態，不是來自任何一個量到的數。

## 六、不能宣稱

- 不能說「V5 通過」：這份註冊判「算不出」；第一次判「無法判定」、第二次作廢。V5 維持 DEV。
- 不能把 8 個狀態的數說成「整份註冊通過」；可以說的是「到達探測點的 8 個狀態都符合門檻，綁定模型沒有量到」。
- 不能說綁定接觸的切線有問題或沒問題：這一次沒有量到。作廢的 GPUFE_V5D 在 p007 觀察到 5.6e-16，只是觀察。
- 不能把 p011 的發散說成切線的問題或說成已知原因：原因沒有查。可以說的事實是：出廠設定的 gpufe 在綁定設計 p011 的後伸輸入檔上算不到 t 3.5，兩種矩陣形式都一樣。這件事與 V20（綁定窗口）有關，另外記錄。
- 不能說切線「沒有簡化」：出廠原樣有兩個明說的簡化，大小見第四段第 6 點。
- 不能說這個量法獨立於自動微分；不能推到沒考的東西（縮減到剛體與關節自由度的那一步、積分點接觸、剛體自身的慣性項）。
- 不能從簡化的大小推論收斂速度或答案的準確度。
- 不能解除限制 R04 或改能力標籤；預設與門檻都沒有動。
