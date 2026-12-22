> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_V5D conclusion audit

**Audit time**: 2026-12-22 06:22 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_V5D_PREREGISTRATION.md
**Verdict**: cannot be judged (無法判定)

## Conclusion sentence

This registration GPUFE_V5D (tangent check that needs no step size) is **void**: of the three "checks of the method of measurement itself" fixed in advance, the third did not pass. `contact, frozen` of the symmetrized small example `v05d_reg_flsym` reads 6.00e-3, 5.00e-3 and 1.034e-2 for the three seeds; the band that I wrote is 1e-3 to 1e-2, and the worst seed exceeds the upper edge by 3.4 %. The registration says "if they are not reproduced, the whole registration is void", so this registration has no verdict (the verdict field is written "cannot be judged (無法判定)", following the convention of this project for void registrations), and V5 stays DEV.
Measured numbers (observations only, not a registered "pass"): 9 states of group A with 3 seeds each, `all, frozen` (the denominator is |K v| of the full model) at most 5.8e-16; `contact, frozen` (the denominator is |K_c v| of the contact part) at most 5.8e-14 in the friction models and 3.7e-12 in the tied model; all 27 sets of the control with a planted 1e-6 read 1.00e-6.

## 1. Method

- Physical quantity measured by the instrument: d = |K v + J v| ÷ |K v|: the difference between the force of the tangent times the direction (N) and the derivative of the residual along the same direction (N), divided by the size of the former (dimensionless).
- Physical quantity of the truth / comparison object: if the tangent is the derivative of the residual, the theoretical value of d is 0 (dimensionless); the threshold 1e-8 was set by me (it is not the threshold of the plan).
- Same kind of physical quantity: yes
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: each seed of each state is one deterministic computation, compared with thresholds and bands fixed in advance; there is no sampling distribution; the denominator |K v| is 1.8e3 to 8.5e5 and |K_c v| is 94 to 1.9e4, neither comes close to 0.

- Sample size: n = 11 model states (9 in group A, 2 in group S) × 3 seeds (21, 22, 23); each of the 13 registered names was run once, and all exit codes are 0.
- Coverage: the probe points of all 11 states were reached. Slave surface nodes in group A: stick at most 819 (`v05d_reg_p086win`), slip at most 1091 (`v05d_reg_p093rel`), frictionless at most 94 (`v05d_reg_p086win`); 3 states are dynamic with friction contact (load windows of p079, p026, p086). The tied model p007 has only 1 to 2 frictionless nodes in contact at the probe point.
- Shape of the distribution of the denominator / null: not applicable (see the non-statistical conclusion above; results/gpufe_verify/v2/v05d_reg_readout.json).

## 3. Background

- This conclusion must be consistent with these earlier results / literature:
  - docs/GPUFE_VERIFICATION_PLAN.md: pending. The plan says Taylor order 1.9–2.1; this method of measurement has no "order", the threshold 1e-8 was set by me, and it is a deviation from the plan; and this registration is void, so there is no new verdict on plan item V5.
  - results/gpufe_verify/v2/GPUFE_V5_CONCLUSION_AUDIT.md: consistent. The verdict of the first registration (Taylor) was "cannot be judged" and V5 stays DEV; this one is void, so the status does not change.
  - results/gpufe_verify/v2/v05c_reg_readout.json: consistent. For the state that the Taylor test did not resolve (extension window of p079), `all, frozen` reads 5.6e-16 to 5.8e-16 this time; this is an observed number, and because this registration is void it is not a registered conclusion.
  - results/gpufe_verify/v2/v05c_regsym_readout.json: consistent. The Taylor test measured a first-order term of 1.5e-3 (all terms) to 3.3e-3 (only frictionless contact kept) on the symmetrized small example; this method gives `all, frozen` 1.0e-3 to 2.5e-3 and `contact, frozen` 5.0e-3 to 1.03e-2. The orders of magnitude are the same; the denominators and the directions v differ, so the numbers cannot be compared one by one.
  - results/gpufe_verify/v2/v05d_dev_readout.json: consistent. In development (seeds 0, 5) `contact, frozen` was 3.0e-3 and 3.5e-3, and the band was set from these two numbers; the three registered seeds are spread more widely than these two.
  - results/gpufe_verify/v2/v05d_devsym_readout.json: consistent. Same as above.

## 4. Logic

1. Each of the 13 registered names was run once, exit code 0 (05:41 to 06:20); program commit 1e37a55, registration commit 7f4d221, report commit 832abde, the sequence is proven by the commit sequence; `dirty_gpufe` in the provenance record is true, because of `gpufe/verify/v17g_hold_restart.py` of another work line (evidence: results/gpufe_verify/v2/GPUFE_V5D_PREREGISTRATION.md, results/gpufe_verify/v2/v05d_reg_readout.json)
2. Gates one and two pass: `all, frozen` of `v05d_reg_slip035` is 3.2e-16 to 3.8e-16 (required below 1e-12); all 27 control sets of group A read 1.00e-6 (required ±10 %) (evidence: results/gpufe_verify/v2/v05d_reg_slip035.json, results/gpufe_verify/v2/v05d_reg_readout.json)
3. Gate three fails: `contact, frozen` of `v05d_reg_flsym` for seeds 21, 22, 23 is 5.999e-3, 5.000e-3, 1.0344e-2; the band is 1e-3 to 1e-2. The registration did not write which seed to use, and I take the worst seed following the rule used elsewhere in V5; 1.0344e-2 exceeds the upper edge. Changing to "two of the three" or taking the median after seeing the data would be moving the threshold, so it is not changed → the whole registration is void (evidence: results/gpufe_verify/v2/v05d_reg_flsym.json, results/gpufe_verify/v2/v05d_regsym_readout.json, results/gpufe_verify/v2/GPUFE_V5D_PREREGISTRATION.md)
4. Why the band was too narrow (inference): the band was set from the two development seeds (3.0e-3, 3.5e-3), leaving less than half an order of magnitude above and below; this read-out changes with the direction v, and the three registered seeds are spread from 5.0e-3 to 1.03e-2. No anomaly was seen in the method of measurement itself: the same example without symmetrization (`v05d_reg_fl`) has `contact, frozen` of 1.2e-15 to 1.7e-15 (evidence: results/gpufe_verify/v2/v05d_dev_flsym.json, results/gpufe_verify/v2/v05d_reg_fl.json)
5. Departure from the procedure: the registration says "if the control fails, end early and do not look at the main result". At 06:05 I first read the numbers of the 9 states that had finished, and only afterwards checked gate three; the lane script also ran the remaining names to the end as it was. So the main result was seen before the result of the gate was known (evidence: results/gpufe_verify/v2/v05d_reg_readout.json)
6. Observed numbers (not a verdict), 9 states of group A: `all, frozen` small examples 3.0e-16 to 4.6e-16, production friction models 5.6e-16 to 5.8e-16, tied model 5.6e-16 (the denominator is |K v| of the full model, about 8e5 for the production models, dominated by the elements). `contact, frozen` (the denominator is |K_c v|) small examples 6.7e-16 to 1.7e-15, production friction models 1.5e-14 to 5.8e-14, tied model `v05d_reg_p007tied` 3.2e-12 to 3.7e-12. The last one is higher than the "rounding is below 1e-13" written in the registration; the inferred cause is that the contact part is computed as "the whole K v minus the K v without contact", so two numbers of 8e5 subtract to leave 1e2 and the relative rounding is amplified; this cause was not tested separately (evidence: results/gpufe_verify/v2/v05d_reg_readout.json, results/gpufe_verify/v2/v05d_reg_p007tied.json)
7. Size of approximation one (normals treated as constants), reported only, each with its denominator. `all, exact` (denominator |K v| of the full model): small examples 2.8e-5 to 1.5e-3, production release step 3.1e-5 to 3.4e-5, the three load windows 1.3e-6 to 3.6e-6, tied model 3.3e-9 to 2.0e-8. `contact, exact` (denominator |K_c v|): small examples 5.5e-5 to 5.5e-3, production release step 4.4e-3 to 4.8e-3, the three load windows 6.5e-5 to 1.6e-4, tied model 2.8e-5 to 1.6e-4 (evidence: results/gpufe_verify/v2/v05d_reg_readout.json, results/gpufe_verify/v2/v05d_reg_p093rel.json, results/gpufe_verify/v2/v05d_reg_p086win.json)
8. Approximation two (symmetrization), group S, reported only: `all, frozen` of the small example `v05d_reg_flsym` 1.0e-3 to 2.5e-3, `contact, frozen` 5.0e-3 to 1.03e-2. `all, frozen` of the production tied model `v05d_reg_p007sym` 1.6e-8 to 3.0e-8, `contact, frozen` 1.4e-4 to 2.4e-4; this state has only 1 frictionless node in contact, so it hardly tests the symmetrization at all. `v05d_reg_p007tied` and `v05d_reg_p007sym` are also not the same state (2 nodes in contact against 1; the `matrix` option of the two computations differs, so the path to the probe point differs) (evidence: results/gpufe_verify/v2/v05d_regsym_readout.json, results/gpufe_verify/v2/v05d_reg_p007sym.json, results/gpufe_verify/v2/v05d_reg_p007tied.json)
9. Predictions right or wrong: 1 did not come about (the numbers are all below 1e-12, but the registration is void and there is no "pass"). 2 is wrong in several places: `all, exact` is below 5e-5 in `stick650` and `rot650` and below 1e-6 in the tied model; `contact, exact` is below 1e-3 in `stick650`, `rot650`, the three load windows and the tied model. The first half of 3 is right (`all, frozen` of `flsym` is within 5e-4 to 3e-3); the second half is wrong (`p007sym` reads 1.6e-8 to 3.0e-8, neither of the two branches). 4 is right for group A and `p007sym`; wrong for `flsym`: there the real term is larger than the planted one, and the control reads the real term (1.0e-3 to 2.5e-3), which I should have excluded in advance. The numbers of 5 are right (all three contact states are present, 3 dynamic states with friction), but the registration is void (evidence: results/gpufe_verify/v2/GPUFE_V5D_PREREGISTRATION.md, results/gpufe_verify/v2/v05d_reg_readout.json, results/gpufe_verify/v2/v05d_regsym_readout.json)

## 5. Scale

- This effect: the read-out of gate three exceeds the upper edge of the band by 3.4 % (1.0344e-2 against 1e-2).
- Known detectable effect in the same data: this read-out already differs by a factor of 2.1 among the three seeds (5.0e-3 to 1.03e-2); the control with a planted 1e-6 reads 1.00e-6.
- Ratio: 1.03 (1.0344e-2 ÷ 1e-2). The excess is much smaller than the spread among the seeds: this is what a band set too narrow looks like, not what a broken method of measurement looks like; but the band was fixed in advance and cannot be widened afterwards.

## 6. What cannot be claimed

- Do not say "V5 passes" or "V5 partly passes": this registration is void and has no verdict; the verdict of the first registration was "cannot be judged"; the Taylor order of the as-shipped form is 1. V5 stays DEV.
- Do not state the numbers of group A as "the result of a registration that passed": they are numbers observed in a void registration. Whether to accept them, or to open a new registration (new names, new seeds, the way the gate is computed written clearly in advance), is for the project lead to decide; I did not rerun, and I did not open a new registration on my own.
- Do not say this method of measurement is independent of automatic differentiation: the contact part of K is itself built from `pair_forces*` with automatic differentiation; what is compared here is two program paths, not two mathematical methods.
- Do not use the 3e-8 of `v05d_reg_p007sym` to say "symmetrization is negligible in the tied model": that state has only 1 frictionless node in contact. The size of the symmetrization in the tied model is still given by the numbers of p005 of the first registration (Taylor test that keeps only frictionless contact and moves only slave surface nodes, 1.4e-3; all-terms test 1.8e-6, denominator of the full model).
- Do not report only `all, frozen`: the denominator of the production models is dominated by the elements (|K v| about 8e5, |K_c v| about 1e2 to 2e4), so `contact, frozen` must be written too, with its own denominator.
- Do not extend to things not tested: the step that reduces to rigid body and joint degrees of freedom, integration point contact (off by default), the inertia terms of the rigid bodies themselves.
- Do not infer the convergence speed or the accuracy of the answer from the size of the approximations.
- Do not lift restriction R04 or change the capability labels; neither the defaults nor the thresholds were changed.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V5D 結論稽核

**稽核時間**：2026-12-22 06:22 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_V5D_PREREGISTRATION.md
**判定**：無法判定

## 結論句

GPUFE_V5D（不需步長的切線檢查）這一份註冊**作廢**：事先寫死的三個「量法本身的檢查」裡，第三個沒有過。對稱化小算例 `v05d_reg_flsym` 的 `contact, frozen` 三個種子讀到 6.00e-3、5.00e-3、1.034e-2，我寫的帶是 1e-3 到 1e-2，最壞的種子超出上緣 3.4 %。註冊寫「不重現就整份作廢」，所以這份註冊沒有判定（判定欄照本專案作廢註冊的慣例寫「無法判定」），V5 維持 DEV。
量到的數（只是觀察，不是註冊的「通過」）：A 組 9 個狀態、每個 3 個種子，`all, frozen`（分母是全模型的 |K v|）最大 5.8e-16；`contact, frozen`（分母是接觸部分的 |K_c v|）在摩擦模型最大 5.8e-14、綁定模型 3.7e-12；植入 1e-6 的對照 27 組都讀到 1.00e-6。

## 一、方法

- 器材量的物理量：d = |K v + J v| ÷ |K v|：切線乘方向的力（N）與殘差沿同一方向的導數（N）之差，除以前者的大小（無因次）。
- 真值／比較對象的物理量：切線若是殘差的導數，d 的理論值是 0（無因次）；我定的門檻 1e-8（不是計畫的門檻）。
- 同一種物理量嗎：是
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：每個狀態每個種子是一組確定的計算，對事先寫死的門檻與帶；沒有抽樣分布；分母 |K v| 是 1.8e3 到 8.5e5，|K_c v| 是 94 到 1.9e4，都不接近 0。

- 樣本數：n = 11 個模型狀態（A 組 9 個、S 組 2 個）× 3 個種子（21、22、23）；13 個註冊名稱各跑一次，結束碼都是 0。
- 覆蓋度：11 個狀態的探測點都到了。A 組的從面節點：黏著最多 819（`v05d_reg_p086win`）、滑動最多 1091（`v05d_reg_p093rel`）、無摩擦最多 94（`v05d_reg_p086win`）；動態而且有摩擦接觸的狀態 3 個（p079、p026、p086 的負載窗口）。綁定模型 p007 在探測點只有 1 到 2 個無摩擦節點在接觸。
- 分母／虛無的分布形狀：不適用（見上面的非統計結論；results/gpufe_verify/v2/v05d_reg_readout.json）。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - docs/GPUFE_VERIFICATION_PLAN.md：待定。計畫寫 Taylor 階 1.9–2.1；本量法沒有「階」，門檻 1e-8 是我定的，屬於對計畫的偏離；而且這份註冊作廢，所以對計畫項目 V5 沒有新的判定。
  - results/gpufe_verify/v2/GPUFE_V5_CONCLUSION_AUDIT.md：相容。第一次註冊（Taylor）判「無法判定」，V5 維持 DEV；本份作廢，狀態不變。
  - results/gpufe_verify/v2/v05c_reg_readout.json：相容。Taylor 沒解析的那個狀態（p079 後伸窗口）這次 `all, frozen` 讀到 5.6e-16 到 5.8e-16；這是觀察到的數，本份作廢所以不是註冊的結論。
  - results/gpufe_verify/v2/v05c_regsym_readout.json：相容。Taylor 在對稱化小算例量到一次項 1.5e-3（全部項）到 3.3e-3（只留無摩擦接觸）；本量法 `all, frozen` 1.0e-3 到 2.5e-3、`contact, frozen` 5.0e-3 到 1.03e-2。量級相同；分母與方向 v 不同，不能逐一對數字。
  - results/gpufe_verify/v2/v05d_dev_readout.json：相容。開發（種子 0、5）`contact, frozen` 是 3.0e-3 與 3.5e-3，帶就是從這兩個數定的；註冊的三個種子散得比這兩個開。
  - results/gpufe_verify/v2/v05d_devsym_readout.json：相容。同上。

## 四、邏輯

1. 13 個註冊名稱各跑一次、結束碼 0（05:41 到 06:20）；程式 commit 1e37a55，註冊 commit 7f4d221，報告 commit 832abde，先後由 commit 順序證明；來源紀錄的 `dirty_gpufe` 是 true，原因是別條工作線的 `gpufe/verify/v17g_hold_restart.py`（證據：results/gpufe_verify/v2/GPUFE_V5D_PREREGISTRATION.md、results/gpufe_verify/v2/v05d_reg_readout.json）
2. 閘門一、二過：`v05d_reg_slip035` 的 `all, frozen` 是 3.2e-16 到 3.8e-16（要求小於 1e-12）；A 組 27 組對照都讀到 1.00e-6（要求 ±10 %）（證據：results/gpufe_verify/v2/v05d_reg_slip035.json、results/gpufe_verify/v2/v05d_reg_readout.json）
3. 閘門三不過：`v05d_reg_flsym` 的 `contact, frozen` 種子 21、22、23 是 5.999e-3、5.000e-3、1.0344e-2；帶是 1e-3 到 1e-2。註冊沒有寫用哪個種子，我照 V5 其他地方的規則取最壞的種子，1.0344e-2 超出上緣。看過資料才改成「三個裡兩個」或取中位數，等於動門檻，所以不改 → 整份作廢（證據：results/gpufe_verify/v2/v05d_reg_flsym.json、results/gpufe_verify/v2/v05d_regsym_readout.json、results/gpufe_verify/v2/GPUFE_V5D_PREREGISTRATION.md）
4. 帶為什麼太窄（推論）：帶是從開發的兩個種子（3.0e-3、3.5e-3）定的，上下各留不到半個數量級；這個讀數隨方向 v 變，註冊的三個種子散在 5.0e-3 到 1.03e-2。量法本身沒有看到異常：同一個算例不對稱化（`v05d_reg_fl`）`contact, frozen` 是 1.2e-15 到 1.7e-15（證據：results/gpufe_verify/v2/v05d_dev_flsym.json、results/gpufe_verify/v2/v05d_reg_fl.json）
5. 程序上的出入：註冊寫「對照不過就提前結束、不看主結果」。我在 06:05 先讀了已完成的 9 個狀態的數，之後才核對閘門三；車道腳本也照原樣把剩下的名字跑完。所以主結果是在知道閘門結果之前就看過的（證據：results/gpufe_verify/v2/v05d_reg_readout.json）
6. 觀察到的數（不是判定），A 組 9 個狀態：`all, frozen` 小算例 3.0e-16 到 4.6e-16，正式摩擦模型 5.6e-16 到 5.8e-16，綁定模型 5.6e-16（分母是全模型的 |K v|，正式模型約 8e5，由元素主導）。`contact, frozen`（分母是 |K_c v|）小算例 6.7e-16 到 1.7e-15，正式摩擦模型 1.5e-14 到 5.8e-14，綁定模型 `v05d_reg_p007tied` 3.2e-12 到 3.7e-12。最後一個高於註冊寫的「捨入在 1e-13 以下」；推論的原因是接觸部分用「全部的 K v 減掉沒有接觸的 K v」算，兩個 8e5 的數相減剩 1e2，相對捨入被放大；這個原因沒有另外測（證據：results/gpufe_verify/v2/v05d_reg_readout.json、results/gpufe_verify/v2/v05d_reg_p007tied.json）
7. 近似一（法向當常數）的大小，只報告，各寫分母。`all, exact`（分母全模型 |K v|）：小算例 2.8e-5 到 1.5e-3，正式釋放步 3.1e-5 到 3.4e-5，三個負載窗口 1.3e-6 到 3.6e-6，綁定模型 3.3e-9 到 2.0e-8。`contact, exact`（分母 |K_c v|）：小算例 5.5e-5 到 5.5e-3，正式釋放步 4.4e-3 到 4.8e-3，三個負載窗口 6.5e-5 到 1.6e-4，綁定模型 2.8e-5 到 1.6e-4（證據：results/gpufe_verify/v2/v05d_reg_readout.json、results/gpufe_verify/v2/v05d_reg_p093rel.json、results/gpufe_verify/v2/v05d_reg_p086win.json）
8. 近似二（對稱化），S 組，只報告：小算例 `v05d_reg_flsym` 的 `all, frozen` 1.0e-3 到 2.5e-3、`contact, frozen` 5.0e-3 到 1.03e-2。正式綁定模型 `v05d_reg_p007sym` 的 `all, frozen` 1.6e-8 到 3.0e-8、`contact, frozen` 1.4e-4 到 2.4e-4；這個狀態只有 1 個無摩擦節點在接觸，所以它幾乎沒有考到對稱化。`v05d_reg_p007tied` 與 `v05d_reg_p007sym` 也不是同一個狀態（在接觸的節點 2 個對 1 個；兩次運算的 `matrix` 選項不同，走到探測點的路徑不同）（證據：results/gpufe_verify/v2/v05d_regsym_readout.json、results/gpufe_verify/v2/v05d_reg_p007sym.json、results/gpufe_verify/v2/v05d_reg_p007tied.json）
9. 預測對錯：1 沒有實現（數字都在 1e-12 以下，但註冊作廢，沒有「通過」）。2 多處錯：`all, exact` 在 `stick650`、`rot650` 低於 5e-5，在綁定模型低於 1e-6；`contact, exact` 在 `stick650`、`rot650`、三個負載窗口、綁定模型低於 1e-3。3 前半對（`flsym` 的 `all, frozen` 在 5e-4 到 3e-3 之內）；後半錯（`p007sym` 讀到 1.6e-8 到 3.0e-8，兩支都不是）。4 在 A 組與 `p007sym` 對；在 `flsym` 錯：那裡真實的項比植入的大，對照讀到的是真實的項（1.0e-3 到 2.5e-3），這一點我事先該排除。5 的數字對（三種接觸狀態都有，動態有摩擦的狀態 3 個），但註冊作廢（證據：results/gpufe_verify/v2/GPUFE_V5D_PREREGISTRATION.md、results/gpufe_verify/v2/v05d_reg_readout.json、results/gpufe_verify/v2/v05d_regsym_readout.json）

## 五、尺度

- 本效應：閘門三的讀數超出帶的上緣 3.4 %（1.0344e-2 對 1e-2）。
- 同批資料裡已知可偵測的效應：這個讀數在三個種子之間本來就差 2.1 倍（5.0e-3 到 1.03e-2）；植入 1e-6 的對照讀到 1.00e-6。
- 比值：1.03（1.0344e-2 ÷ 1e-2）。超出的量比種子之間的散布小得多：這是帶定得太窄的樣子，不是量法壞掉的樣子；但帶是事先寫死的，不能事後放寬。

## 六、不能宣稱

- 不能說「V5 通過」或「V5 部分通過」：這份註冊作廢，沒有判定；第一次註冊判「無法判定」；出廠原樣的 Taylor 階是 1。V5 維持 DEV。
- 不能把 A 組的數說成「註冊通過的結果」：它們是一份作廢註冊裡觀察到的數。要不要採信，或另開一份新註冊（新名字、新種子、閘門的算法事先寫清楚），由負責人決定；我沒有重跑，也沒有自己開新的註冊。
- 不能說這個量法獨立於自動微分：K 的接觸部分本身就是用自動微分從 `pair_forces*` 做出來的；這裡比的是兩條程式路徑，不是兩種數學方法。
- 不能用 `v05d_reg_p007sym` 的 3e-8 說「對稱化在綁定模型可以忽略」：那個狀態只有 1 個無摩擦節點在接觸。綁定模型的對稱化大小仍以第一次註冊 p005 的數為準（只留無摩擦接觸、只動從面節點的 Taylor 測試 1.4e-3；全部項測試 1.8e-6，分母全模型）。
- 不能只報 `all, frozen`：正式模型的分母由元素主導（|K v| 約 8e5，|K_c v| 約 1e2 到 2e4），要同時寫 `contact, frozen` 與它自己的分母。
- 不能推到沒考的東西：縮減到剛體與關節自由度的那一步、積分點接觸（預設關）、剛體自身的慣性項。
- 不能從近似的大小推論收斂速度或答案的準確度。
- 不能解除限制 R04 或改能力標籤；預設與門檻都沒有動。
