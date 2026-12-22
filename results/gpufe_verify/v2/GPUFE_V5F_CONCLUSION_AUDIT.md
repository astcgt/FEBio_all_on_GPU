> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_V5F conclusion audit

**Audit time**: 2026-12-23 00:46 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_V5F_PREREGISTRATION.md
**Verdict**: cannot be computed (算不出)

## Conclusion sentence

The verdict of GPUFE_V5F (tangent check that only adds the missing tied model) is "cannot be computed (算不出)": none of the three tied designs on the list, p009, p018, p021, reached the probe time t 3.8; gpufe with the as-shipped settings (`matrix="general"`) stopped at t = 3.531, 3.501, 3.551 respectively, with residuals of 9.8e4 to 1.6e7 N (divergence). The gate of the method of measurement passed, but there is not a single main result to read. V5 stays DEV.
Together with p011 of GPUFE_V5E, 4 of the 4 newly tried tied designs do not reach it; p007, which reached it this morning, still reaches it when rerun with the present program (development run, `all, frozen` 5.6e-16), so this is not caused by today's program changes.

## 1. Method

- Physical quantity measured by the instrument: d = |K v + J v| ÷ |K v|, dimensionless (force ÷ force). No state was measured in this one.
- Physical quantity of the truth / comparison object: if the tangent is the derivative of the residual, the theoretical value of d is 0 (dimensionless); threshold 1e-8.
- Same kind of physical quantity: yes
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: deterministic computations against rules fixed in advance; there is no sampling distribution; this one has no read-out, so there is also no denominator.

- Sample size: n = 0 states that reached the probe point (none of the 3 designs on the list reached it); 2 small example states of the gate × 3 seeds (41, 42, 43). 5 registered names were run: `v05f_reg_gate` (exit code 0), `v05f_reg_t1`, `t2`, `t3` (exit code 1, allowed by the rules), `v05f_reg_read` (exit code 0); `v05f_reg_sym` and `v05f_reg_readsym` were not run, following the rules.
- Coverage: tied model 0 states.
- Shape of the distribution of the denominator / null: not applicable (no read-out; results/gpufe_verify/v2/v05f_reg_readout.json).

## 3. Background

- This conclusion must be consistent with these earlier results / literature:
  - results/gpufe_verify/v2/GPUFE_V5E_CONCLUSION_AUDIT.md: consistent. p011 of that one diverged at t 3.351; the three designs of this one diverged at t 3.50 to 3.55. The same kind of phenomenon.
  - results/gpufe_verify/v2/GPUFE_V5D_CONCLUSION_AUDIT.md: consistent. The tied design p007 of that one (void) reaches t 3.8 with the as-shipped settings; p007 rerun today with the present program also reaches it (results/gpufe_verify/v2/v05d_dev_regress_p007.json). So it is "some tied designs reach it and some do not", not the program being broken today.
  - docs/GPUFE_VERIFICATION_PLAN.md: pending. There is no new verdict on V5.

## 4. Logic

1. Registration commit 541024c (template time 00:24, commit 00:24:57), and the runs came only after it (00:25 to 00:43); `dirty_gpufe` is true, because of `gpufe/verify/v17g_hold_restart.py` of another work line (evidence: results/gpufe_verify/v2/GPUFE_V5F_PREREGISTRATION.md)
2. The gate of the method of measurement passed (all three checks are true), so the program allowed the main result to be produced (evidence: results/gpufe_verify/v2/v05e_regf_gate.json)
3. The list was run to the end in order: p009 stopped at t 3.53135, p018 at t 3.50078, p021 at t 3.55078, all with 60 iterations and no convergence after 6 cuts, residuals 1.2e7, 9.8e4, 1.6e7 N; not one reached the probe point (evidence: results/gpufe_verify/v2/logs/v05f_reg_t1.log)
4. Following the registered rule "none of the three designs reaches it → cannot be computed", the verdict is "cannot be computed"; the read-out file of the program is also not computable (evidence: results/gpufe_verify/v2/v05f_reg_readout.json)
5. Ruling out "broken by a change today": p007 (reached it today at 05:46 at commit db7f761) was rerun with HEAD, reaches t 3.8, `all, frozen` 5.6e-16, `contact, frozen` 3.8e-12, control 1.000e-6. This is a development run, not a registered result (evidence: results/gpufe_verify/v2/v05d_dev_regress_p007.json)
6. Predictions right or wrong: 1 is right (the gate passes). 2 is wrong: I estimated that at least one design would reach it, and in the end none of the three did. 3 and 4 have no data (evidence: results/gpufe_verify/v2/v05f_reg_readout.json)

## 5. Scale

**Scale exception**: this one measured no effect at all (0 states reached the probe point), and there is no read-out that can be compared. The only thing that can be compared is "the fraction that reaches it": of 4 newly tried tied designs, 0 reached it (p011 of V5E plus the 3 of this one); the tied designs p005, p007, p063 computed earlier with the as-shipped settings all reached it.

## 6. What cannot be claimed

- Do not say "V5 passes"; V5 stays DEV. The four registrations are, in sequence, "cannot be judged", "void", "cannot be computed", "cannot be computed".
- Do not say the tangent of the tied contact has a problem: it was not measured. Do not say it has no problem either: the registered evidence is 0 states; the 5.6e-16 of p007 is a development observation.
- Do not state the cause of the divergence: it was not investigated. The fact that can be stated is: gpufe with the as-shipped settings diverges on the extension input files of these 4 tied designs, between the later part of the rotation step and the start of the window (t 3.35 to 3.55).
- Do not extend "0 of 4" to all tied designs: the list is "the first few by number of the designs that had not been computed", not a random sample; the designs that could be computed earlier are ones used during development.
- Do not add a fifth registration with the same approach to make this up: whether it is reached is no longer a matter of luck, the divergence must be dealt with first, or the project lead decides how V5 is to be closed.
- Do not lift restriction R04 or change the capability labels; neither the defaults nor the thresholds were changed.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V5F 結論稽核

**稽核時間**：2026-12-23 00:46 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_V5F_PREREGISTRATION.md
**判定**：算不出

## 結論句

GPUFE_V5F（只補綁定模型的切線檢查）判「算不出」：名單上的三個綁定設計 p009、p018、p021 都沒有到達探測時間 t 3.8，出廠設定的 gpufe（`matrix="general"`）分別在 t = 3.531、3.501、3.551 停下，殘值 9.8e4 到 1.6e7 N（發散）。量法的門通過，但沒有任何一個主結果可以讀。V5 維持 DEV。
連同 GPUFE_V5E 的 p011，新試的 4 個綁定設計 4 個都跑不到；今天早上到得了的 p007 用現在的程式重跑一次仍然到得了（開發運算，`all, frozen` 5.6e-16），所以不是今天的程式改動造成的。

## 一、方法

- 器材量的物理量：d = |K v + J v| ÷ |K v|，無因次（力 ÷ 力）。這一份沒有任何狀態量到。
- 真值／比較對象的物理量：切線若是殘差的導數，d 的理論值是 0（無因次）；門檻 1e-8。
- 同一種物理量嗎：是
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：確定性的計算對事先寫死的規則；沒有抽樣分布；這一份沒有讀數，所以也沒有分母。

- 樣本數：n = 0 個到達探測點的狀態（名單 3 個設計都沒到）；門的 2 個小算例狀態 × 3 個種子（41、42、43）。註冊名稱跑了 5 個：`v05f_reg_gate`（結束碼 0）、`v05f_reg_t1`、`t2`、`t3`（結束碼 1，規則允許）、`v05f_reg_read`（結束碼 0）；`v05f_reg_sym` 與 `v05f_reg_readsym` 照規則沒有跑。
- 覆蓋度：綁定模型 0 個狀態。
- 分母／虛無的分布形狀：不適用（沒有讀數；results/gpufe_verify/v2/v05f_reg_readout.json）。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - results/gpufe_verify/v2/GPUFE_V5E_CONCLUSION_AUDIT.md：相容。那份的 p011 在 t 3.351 發散；這一份的三個設計在 t 3.50 到 3.55 發散。同一類現象。
  - results/gpufe_verify/v2/GPUFE_V5D_CONCLUSION_AUDIT.md：相容。那份（作廢）的綁定設計 p007 用出廠設定到得了 t 3.8；今天用現在的程式重跑 p007 也到得了（results/gpufe_verify/v2/v05d_dev_regress_p007.json）。所以「有的綁定設計跑得到、有的跑不到」，不是程式今天壞掉。
  - docs/GPUFE_VERIFICATION_PLAN.md：待定。V5 沒有新的判定。

## 四、邏輯

1. 註冊 commit 541024c（範本時間 00:24，commit 00:24:57），之後才跑（00:25 到 00:43）；`dirty_gpufe` 是 true，原因是別條工作線的 `gpufe/verify/v17g_hold_restart.py`（證據：results/gpufe_verify/v2/GPUFE_V5F_PREREGISTRATION.md）
2. 量法的門通過（三個檢查都是 true），所以程式允許產生主結果（證據：results/gpufe_verify/v2/v05e_regf_gate.json）
3. 名單照順序跑完：p009 在 t 3.53135、p018 在 t 3.50078、p021 在 t 3.55078 停下，都是 60 次迭代、切 6 次不收斂，殘值 1.2e7、9.8e4、1.6e7 N；沒有一個到達探測點（證據：results/gpufe_verify/v2/logs/v05f_reg_t1.log）
4. 照註冊的規則「三個設計都沒到 → 算不出」，判定就是「算不出」；程式讀出檔也是 not computable（證據：results/gpufe_verify/v2/v05f_reg_readout.json）
5. 排除「今天改壞」：p007（今天 05:46 在 commit db7f761 到得了）用 HEAD 重跑，到 t 3.8，`all, frozen` 5.6e-16、`contact, frozen` 3.8e-12、對照 1.000e-6。這是開發運算，不是註冊結果（證據：results/gpufe_verify/v2/v05d_dev_regress_p007.json）
6. 預測對錯：1 對（門過）。2 錯：我估至少一個設計到得了，結果三個都沒到。3、4 沒有資料（證據：results/gpufe_verify/v2/v05f_reg_readout.json）

## 五、尺度

**尺度例外**：這一份沒有量到任何效應（0 個狀態到達），沒有可以相比的讀數。可以比的只有「到得了的比例」：新試的綁定設計 4 個裡 0 個到達（V5E 的 p011 加這一份的 3 個）；先前用出廠設定算過的綁定設計 p005、p007、p063 都到達。

## 六、不能宣稱

- 不能說「V5 通過」；V5 維持 DEV。四次註冊依序是「無法判定」「作廢」「算不出」「算不出」。
- 不能說綁定接觸的切線有問題：沒有量到。也不能說它沒問題：註冊的證據是 0 個狀態；p007 的 5.6e-16 是開發觀察。
- 不能說發散的原因：沒有查。可以說的事實是：出廠設定的 gpufe 在這 4 個綁定設計的後伸輸入檔上，在旋轉步後段到窗口開頭（t 3.35 到 3.55）發散。
- 不能把「4 個裡 0 個」推到所有綁定設計：名單是「沒算過的設計照編號取前幾個」，不是隨機抽樣；先前算得動的設計是開發時用過的。
- 不能再用同一套做法加開第五次註冊來補：到不到得了已經不是運氣問題，要先處理發散，或由負責人決定 V5 怎麼收。
- 不能解除限制 R04 或改能力標籤；預設與門檻都沒有動。
