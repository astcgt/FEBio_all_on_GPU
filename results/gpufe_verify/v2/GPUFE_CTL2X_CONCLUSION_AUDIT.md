> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_CTL2X conclusion audit

**Audit time**: 2026-12-13 18:45 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_CTL2X_PREREGISTRATION.md
**Verdict**: pass (通過)

## Conclusion sentence

The three read-outs V3, V4 and V5b can all tell apart errors on the two sides of the threshold: when an error of 2 times the threshold is injected, all 49 rows are caught; when an error of half the threshold is injected, none of the 49 rows raises a false alarm; without injection, all five cases reproduce the original registered values.
V4 (threshold 1e-8): 14 rows read 2.000e-8, and 14 rows read 5.000e-9. V5b (threshold 1 %): 23 rows read 2.000 %, and 23 rows read 0.500 %. V3 (threshold 1e-6): 12 rows read 2.0000e-6 to 2.0002e-6, and 12 rows read 5.0000e-7 to 5.0019e-7.
This fills in the control required by item 4 of section 2 of the verification plan (injected amount = 2 times the threshold). The number of passed plan items does not change.

## 1. Method

- Physical quantity measured by the instrument: the read-out of the original registered program (relative difference of force or stress, dimensionless), taken after a defect of known size has been added to the output of the program under test.
- Physical quantity of the truth / comparison object: the threshold of the same kind of relative difference (V4 1e-8, V5b 1 %, V3 1e-6), and the injected amounts computed in advance from the thresholds (2 times and 0.5 times the threshold).
- Same kind of physical quantity: yes
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: each row's read-out is compared with a threshold fixed in advance, and the injected amounts are computed in advance from the threshold. The denominators are the same as in the original registration (internal force norm of each group, largest normal force, largest stress of that time step with a floor), and none of them can degenerate.

- Sample size: n = 5 commands, with 49 rows injected at 2 times and 49 rows injected at 0.5 times (V4: 2 input files × 7 rows; V5b: 23 rows; V3: 7 + 5 material blocks). V5b also has 7 rows that cannot be injected (no contact force, or stick and sliding do not both occur).
- Coverage: for V4, every element group, the springs, the net force and the net moment; for V5b, the three rounding widths; for V3, all 12 material blocks of the two states. Each read-out is injected with only one kind of defect.

## 3. Background

- This conclusion must be consistent with these earlier results / literature:
  - `docs/GPUFE_VERIFICATION_PLAN.md`: consistent. Item 4 of section 2 requires the injected amount to be 2 times the threshold; this one does so, and the thresholds are unchanged.
  - `results/gpufe_verify/v2/GPUFE_STAGE1A_CONCLUSION_AUDIT.md`: consistent. The erratum has already withdrawn "the control proves discrimination". This one fills that gap, and the original verdict is not judged again. The worst V4 values without injection, 7.58e-13 and 9.23e-13, are the same as the original values.
  - `results/gpufe_verify/v2/GPUFE_V3_CONCLUSION_AUDIT.md`: consistent. The worst value of each material without injection is the same as in the original registration (largest 1.52e-8 and 1.02e-8).
  - `results/gpufe_verify/v2/v_ctl2x_v4_dev_p014.json`: consistent. The development result (tuning file) is the same: caught at 2.0e-8, no false alarm at 5.0e-9.
  - `results/gpufe_verify/v2/v_ctl2x_v3_dev_p014.json`: consistent. The development result is 2.000e-6 to 2.003e-6 and 5.000e-7 to 5.03e-7. The deviations this time are smaller (2.0002e-6, 5.0019e-7).
  - `results/gpufe_verify/v2/v_ctl2x_v5b_dev.json`: consistent. V5b has no input file, and the registered run and the development run are the same computation with the same numbers. This item can count only as a record, not as a blind test.
  - `human_study/DECISIONS.md`: consistent. Restriction R04 stays. The result of this one does not lift R04.

## 4. Logic

1. V4 production file p131: the worst value without injection is 7.58e-13, equal to the original registered value. The 7 rows injected at 2 times all read 2.000e-8 (> 1e-8, caught), and the 7 rows injected at 0.5 times all read 5.000e-9 (≤ 1e-8, no false alarm) (evidence: results/gpufe_verify/v2/v_ctl2x_v4_ctl2x_prod.json)
2. V4 full segment file (including the fibre material group): the worst value without injection is 9.23e-13, equal to the original registered value. 7 rows at 2.000e-8 are caught, and 7 rows at 5.000e-9 raise no false alarm (evidence: results/gpufe_verify/v2/v_ctl2x_v4_ctl2x_fsu.json)
3. V5b: the worst value without injection is 0, equal to the original registered value. The 23 rows injected at 2 times read 0.0200 (> 0.01, caught), and the 23 rows injected at 0.5 times read 0.0050 (≤ 0.01, no false alarm). 7 rows cannot be injected (evidence: results/gpufe_verify/v2/v_ctl2x_v5b_ctl2x.json)
4. V3 p105 extension state: the values of the 7 material blocks without injection are the same as in the original registration. Injected at 2 times they read 2.0000e-6 to 2.0002e-6 (caught), and injected at 0.5 times they read 5.0000e-7 to 5.0019e-7 (no false alarm). FEBio was not run, and the reference stress is the file left by the original registered run (evidence: results/gpufe_verify/v2/v_ctl2x_v3_ctl2x_p105_ext.json)
5. V3 p093 flexion state: for the 5 material blocks, injected at 2 times they all read 2.0000e-6, and injected at 0.5 times they all read 5.0000e-7 (evidence: results/gpufe_verify/v2/v_ctl2x_v3_ctl2x_p093_flex.json)
6. All five commands pass and the gate (reproducing the original values without injection) passes in all of them → by the registration the overall verdict is "pass" (evidence: results/gpufe_verify/v2/GPUFE_CTL2X_PREREGISTRATION.md)
7. Program version: HEAD was 870170f (the registered commit) both before and after the run. `gpufe/` has no difference from 6a10f6d to 870170f. The only uncommitted file is `gpufe/verify/v17g_hold_restart.py`, which is not used this time (evidence: results/gpufe_verify/v2/logs/ctl2x_git_before.txt)

Predictions right or wrong: all five commands pass (predicted 95 %) → right. The two places predicted as the most likely to go wrong (the fibre material group, the cortical bone) did not go wrong.

## 5. Scale

- This effect: the read-out when 2 times the threshold is injected, in units of the injected amount: V4 1.0000, V5b 1.0000, V3 1.0000 to 1.0001 (cortical bone, because its error without injection, 1.5e-8, is added on top of 2e-6).
- Known detectable effect in the same data: the injected amount itself (2 times the threshold). The floor without injection is 1e-12 to 1.5e-8, more than two orders of magnitude smaller than the injected amount.
- Ratio: 1.00 (read-out ÷ injected amount; the largest deviation is 1.0001). It means the read-out returns the injected error as it is, with no cover by rounding error and no amplification.

## 6. What cannot be claimed

- Do not say the programs under test of V3, V4 and V5b are therefore free of errors: this one proves only that the read-outs can tell apart errors on the two sides of the threshold.
- Do not say the read-outs catch all kinds of errors: each read-out was injected with only one kind of defect (V4: a gain error of the x component in the fixed coordinate system and one net-force defect; V5b: a proportional error of the normal force of the sliding branch; V3: a proportional error of the whole set of moduli).
- Do not say the main read-out of V5b has testing power: the normal force of the new formulation is computed before the stick-slip branch, so by its construction the main read-out is always 0, and V5b is still a regression check. This control of V5b is also not a blind test (there is no input file, and it is the same as the development run).
- Do not count this as a new passed item: of the 23 numbered items, 3 still pass in full (V22, V3, V4), plus the sub-item V5b.
- Do not say gpufe is "verified" or can be used for ranking or verdicts: R04 stays.
- This result is almost inevitable in double precision (the differences to be told apart are more than four orders of magnitude larger than the rounding error). Its value is to complete the record the plan requires. It is not a new finding.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_CTL2X 結論稽核

**稽核時間**：2026-12-13 18:45 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_CTL2X_PREREGISTRATION.md
**判定**：通過

## 結論句

V3、V4、V5b 三個讀數都分辨得出門檻兩側的錯：注入門檻 2 倍的錯，49 列全部抓到；注入門檻一半的錯，49 列全部沒有誤報；不注入時五個案例都重現原註冊的值。
V4（門檻 1e-8）：14 列讀到 2.000e-8，14 列讀到 5.000e-9。V5b（門檻 1 %）：23 列讀到 2.000 %，23 列讀到 0.500 %。V3（門檻 1e-6）：12 列讀到 2.0000e-6 到 2.0002e-6，12 列讀到 5.0000e-7 到 5.0019e-7。
這補上了驗證計畫第 2 節第 4 條要求的對照（注入量 = 門檻的 2 倍）。通過的計畫項目數不變。

## 一、方法

- 器材量的物理量：原註冊程式的讀數（力或應力的相對差，無量綱），在被測程式的輸出上加了已知大小的缺陷之後的值。
- 真值／比較對象的物理量：同一種相對差的門檻（V4 1e-8、V5b 1 %、V3 1e-6），以及事先由門檻算好的注入量（門檻的 2 倍與 0.5 倍）。
- 同一種物理量嗎：是
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：逐列比讀數與事先寫死的門檻，注入量由門檻事先算好；分母與原註冊相同（各群內力範數、法向力最大值、該時間步最大應力且有下限），沒有會退化的分母。

- 樣本數：n = 5 個指令，共 49 列注入 2 倍、49 列注入 0.5 倍（V4：2 份輸入檔 × 7 列；V5b：23 列；V3：7 + 5 個材料區塊）。V5b 另有 7 列無從注入（沒有接觸力，或沒有同時出現黏著與滑動）。
- 覆蓋度：V4 的每個元素群、彈簧、淨力、淨力矩；V5b 的三個圓角寬度；V3 兩個狀態的全部 12 個材料區塊。每個讀數只注入一種缺陷。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - `docs/GPUFE_VERIFICATION_PLAN.md`：相容。第 2 節第 4 條要求注入量是門檻的 2 倍；本次照做，門檻不變。
  - `results/gpufe_verify/v2/GPUFE_STAGE1A_CONCLUSION_AUDIT.md`：相容。更正段已撤回「對照證明有鑑別力」；本次補的是那個缺口，原判定不重判。不注入的 V4 最差值 7.58e-13 與 9.23e-13，與原值相同。
  - `results/gpufe_verify/v2/GPUFE_V3_CONCLUSION_AUDIT.md`：相容。不注入的各材料最差值與原註冊相同（最大 1.52e-8 與 1.02e-8）。
  - `results/gpufe_verify/v2/v_ctl2x_v4_dev_p014.json`：相容。開發結果（調參檔）相同：2.0e-8 抓到、5.0e-9 沒誤報。
  - `results/gpufe_verify/v2/v_ctl2x_v3_dev_p014.json`：相容。開發結果 2.000e-6 到 2.003e-6、5.000e-7 到 5.03e-7；本次的偏離更小（2.0002e-6、5.0019e-7）。
  - `results/gpufe_verify/v2/v_ctl2x_v5b_dev.json`：相容。V5b 沒有輸入檔，註冊執行與開發執行是同一個計算，數字相同；這一項只能算紀錄，不是盲測。
  - `human_study/DECISIONS.md`：相容。限制 R04 維持；本次結果不解除 R04。

## 四、邏輯

1. V4 生產檔 p131：不注入最差 7.58e-13，等於原註冊值；7 列注入 2 倍都讀到 2.000e-8（> 1e-8，抓到），7 列注入 0.5 倍都讀到 5.000e-9（≤ 1e-8，沒誤報）（證據：results/gpufe_verify/v2/v_ctl2x_v4_ctl2x_prod.json）
2. V4 完整節段檔（含纖維材料群）：不注入最差 9.23e-13，等於原註冊值；7 列 2.000e-8 抓到，7 列 5.000e-9 沒誤報（證據：results/gpufe_verify/v2/v_ctl2x_v4_ctl2x_fsu.json）
3. V5b：不注入最差 0，等於原註冊值；23 列注入 2 倍讀到 0.0200（> 0.01，抓到），23 列注入 0.5 倍讀到 0.0050（≤ 0.01，沒誤報）；7 列無從注入（證據：results/gpufe_verify/v2/v_ctl2x_v5b_ctl2x.json）
4. V3 p105 後伸狀態：7 個材料區塊不注入的值與原註冊相同；注入 2 倍讀到 2.0000e-6 到 2.0002e-6（抓到），注入 0.5 倍讀到 5.0000e-7 到 5.0019e-7（沒誤報）；沒有跑 FEBio，參考應力是原註冊執行留下的檔（證據：results/gpufe_verify/v2/v_ctl2x_v3_ctl2x_p105_ext.json）
5. V3 p093 前屈狀態：5 個材料區塊，注入 2 倍都讀到 2.0000e-6，注入 0.5 倍都讀到 5.0000e-7（證據：results/gpufe_verify/v2/v_ctl2x_v3_ctl2x_p093_flex.json）
6. 五個指令都通過，閘門（不注入重現原值）都過 → 依註冊總判定「通過」（證據：results/gpufe_verify/v2/GPUFE_CTL2X_PREREGISTRATION.md）
7. 程式版本：執行前後 HEAD 都是 870170f（註冊的 commit）；`gpufe/` 從 6a10f6d 到 870170f 沒有差異；未 commit 的只有本次不用的 `gpufe/verify/v17g_hold_restart.py`（證據：results/gpufe_verify/v2/logs/ctl2x_git_before.txt）

事先預測的對錯：五個指令都通過（預測 95 %）→ 對。預測最可能出錯的兩處（纖維材料群、皮質骨）都沒有出錯。

## 五、尺度

- 本效應：注入 2 倍門檻時的讀數，以注入量為單位：V4 1.0000、V5b 1.0000、V3 1.0000 到 1.0001（皮質骨，因為不注入的誤差 1.5e-8 疊在 2e-6 上）。
- 同批資料裡已知可偵測的效應：注入量本身（門檻的 2 倍）；不注入的底是 1e-12 到 1.5e-8，比注入量小兩個數量級以上。
- 比值：1.00（讀數 ÷ 注入量；最大偏離 1.0001）。意思是讀數把注入的錯原樣讀出來，沒有被捨入誤差蓋掉，也沒有放大。

## 六、不能宣稱

- 不能說 V3、V4、V5b 的被測程式因此沒有錯：本次只證明讀數分辨得出門檻兩側的錯。
- 不能說讀數抓得到所有種類的錯：每個讀數只注入一種缺陷（V4：固定座標系裡 x 分量的增益誤差與一個淨力缺陷；V5b：滑動分支法向力的比例誤差；V3：整組模數的比例誤差）。
- 不能說 V5b 的主讀數有檢定力：新公式的法向力在黏滑分支之前算好，主讀數依寫法恆為 0，V5b 仍是回歸檢查。V5b 的這個對照也不是盲測（沒有輸入檔，與開發執行相同）。
- 不能把本次算成新的通過項目：23 個編號裡仍是 3 個全過（V22、V3、V4），另加子項 V5b。
- 不能說 gpufe「已驗證」或可用來排名、判定：R04 維持。
- 這個結果在雙精度下幾乎是必然的（要分辨的差比捨入誤差大四個數量級以上）；它的價值是補齊計畫要求的紀錄，不是新的發現。
