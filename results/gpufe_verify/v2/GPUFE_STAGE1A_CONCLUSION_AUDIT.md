> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_STAGE1A conclusion audit

**Audit time**: 2026-12-13 17:54 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_STAGE1A_PREREGISTRATION.md
**Verdict**: pass (通過)

## Conclusion sentence

V4 (objectivity) and V5b (normal force continuous at the stick-slip switch) of stage 1 pass.
V4: for every element group, spring, and the net force and net moment of the whole, in both input files, the difference before and after rotation is at most 9.23e-13 (threshold 1e-8). The control row (reference force not rotated) is at least 0.389, which shows that the read-out can see a rotation error.
V5b: over 30 rows at the three rounding widths, the normal force difference between stick and sliding at the same penetration is 0 (threshold 1 %). The jump of the tangential force on the two sides of the Coulomb limit is 1.0e-6 (threshold 2e-6). The control of the old formulation differs by 0.917, which shows that this test catches the original defect.

## 1. Method

- Physical quantity measured by the instrument: the internal force vector (V4) and the contact normal force (V5b) computed by gpufe, taken as a relative difference between two states (dimensionless).
- Physical quantity of the truth / comparison object: the same kind of force computed by the same program in an equivalent state: for V4 "compute the force first, then rotate", for V5b the stick state at the same penetration. The truth is a mathematical identity, not FEBio.
- Same kind of physical quantity: yes
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: identity check, with the relative difference compared row by row against a threshold fixed in advance. The denominators are the internal force norm of each group (0.263 to 3.78e+04, none zero) and the largest normal force (rows with zero normal force are not given a relative difference).

- Sample size: n = 2 input files (V4: production friction file p131 extension, full segment file ar_pos_z; in total 8 element group rows, 2 spring rows, 2 whole-model rows) and 30 rows (V5b: 3 rounding widths × 10 penetrations).
- Coverage: V4 covers five materials (orthotropic, neo-Hookean tetrahedra and hexahedra, fibre, pre-strained Gent) and springs. It does not include contact. V5b has only one node on a plane.

## 3. Background

- This conclusion must be consistent with these earlier results / literature:
  - `docs/GPUFE_VERIFICATION_PLAN.md` V4, V5b: consistent. The thresholds follow the plan. The "known defect" of V5b disappeared after the contact law was rewritten on 12-13, and the old formulation is kept as a control.
  - `results/gpufe_verify/v2/v04_objectivity_dev_fsu_intact.json`: consistent. The development result is 9.2e-13. The numbers of the full segment file this time are the same as it, because the reference files of the two directions are the same model (they differ only in the load, and this test does not use the load). So "not used during development" holds for this one only in the file name. The production file p131 is the model that was really not used.
  - `results/gpufe_verify/v2/v05b_stick_slip_normal_dev2.json`: consistent. The development result is the same (difference 0, control 0.92). This is a pure formulation test, and there is no reserved input to speak of.
  - `results/gpufe_verify/gate1c/gate1c_report.json`: consistent. The 209 % difference of the normal force from FEBio at wide rounding is another matter, and V5b does not cover it.
  - `human_study/DECISIONS.md` 2026-11-06 item 3 and restriction R04: consistent. The result of this one does not lift R04.

## 4. Logic

1. V4 production file p131: four element groups 1.71e-13, 1.92e-13, 4.01e-13, 7.58e-13, spring 1.84e-14, whole-model net force 7.29e-18 and net moment 1.05e-18, all ≤ 1e-8. The control rows are 0.449 to 0.564, all > 1e-3 (evidence: results/gpufe_verify/v2/v04_objectivity_stage1a_prod.json)
2. V4 full segment file: four element groups 4.09e-13, 6.12e-13, 9.23e-13, 8.90e-13, spring 2.09e-14, whole 3.49e-18 and 3.41e-18, all ≤ 1e-8. The control rows are 0.389 to 0.509 (evidence: results/gpufe_verify/v2/v04_objectivity_stage1a_fsu.json)
3. V5b: the largest relative normal force difference over the 30 rows is 0; the largest tangential force jump is 1.0000012e-06 ≤ 2e-6; the largest difference between F_t / F_n and μ during sliding is 5.6e-17 ≤ 1e-9; 23 rows really go from stick to sliding; the control (old formulation, rounding 0.005 mm, penetration 5.4e-5 mm) is 0.917 > 1 % → V5b passes (evidence: results/gpufe_verify/v2/v05b_stick_slip_normal_stage1a.json)
4. Both questions pass → by the registration the overall verdict is "pass" (evidence: results/gpufe_verify/v2/GPUFE_STAGE1A_PREREGISTRATION.md)
5. Program version: at run time HEAD was c7620ff (the registered commit), and `gpufe/` has no difference from 9cfb721 to c7620ff. The only uncommitted items are two files not used this time (evidence: results/gpufe_verify/v2/logs/stage1a_git.txt)

Predictions right or wrong: V4 both pass (predicted 97 %) → right. V5b passes (predicted 97 %) → right.

## 5. Scale

- This effect: the largest V4 relative difference is 9.23e-13; the V5b normal force relative difference is 0.
- Known detectable effect in the same data: the floor of double-precision rounding, measured on another production file during development as 6.86e-13 (`v04_objectivity_dev2_prod.json`). The threshold 1e-8 is four orders of magnitude above it. The control rows 0.389–0.917 are more than five orders of magnitude above the threshold.
- Ratio: 1.35 (the largest V4 difference this time, 9.23e-13, ÷ the rounding floor of development, 6.86e-13). It means the result lies on the rounding error, and there is no identifiable systematic difference. It is still about ten thousand times away from the threshold 1e-8.

## 6. What cannot be claimed

- Do not say the contact force and the friction force are objective: V4 covers only the element internal forces and the springs. Coordinate invariance of contact is V15 of the plan, which has not been done yet.
- Do not say V5b covers all geometries: only one node on a plane was tested, and edges and vertices were not.
- Do not say the normal force at wide rounding (0.005 mm) is right: V5b says only that stick and sliding use the same normal force.
- Do not say gpufe is "verified" or can be used for ranking or verdicts: R04 stays. Of the 23 items, the three that pass are V22, V4 and V5b.
- The full segment file cannot count as evidence on a new model: it is the same model that ran during development.

## Erratum (2026-12-13 18:26, after the independent audit; the verdict does not change)

- The conclusion sentence says the control row "shows that the read-out can see a rotation error" and "shows that this test catches the original defect". These two sentences go too far:
  - The control of V4 (compare directly without rotating the reference force) is always 0.4–0.6 whenever the rotation is not zero. It cannot fail, so it cannot prove anything. The main read-out of V4 itself can fail (if the formulation is not objective, the difference will not be 1e-13).
  - The control of V5b computes the difference of two formulations (k·g against k·smooth_pos(g)) directly in the script, without passing through the contact program under test, and the old formulation is not kept in the program. With the current formulation, stick and sliding use the same normal force function, so the main read-out of V5b is structurally always 0. It is a regression check that prevents a return to the old formulation. It is not a test that has a chance to fail.
- Neither of these two controls follows the practice "inject an error of 2 times the threshold" of section 2.4 of the verification plan. The verdict (the main read-outs of both questions are within the threshold) is not affected, but "the control proves discrimination" cannot be claimed.
- V5b is a deterministic formulation check, and the registered result and the development result are the same row by row. "Register first, then run" has no meaning of a blind test here.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_STAGE1A 結論稽核

**稽核時間**：2026-12-13 17:54 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_STAGE1A_PREREGISTRATION.md
**判定**：通過

## 結論句

階段 1 的 V4（客觀性）與 V5b（黏滑切換時法向力連續）通過。
V4：兩份輸入檔的每個元素群、彈簧與整體淨力、淨力矩，旋轉前後的差最大 9.23e-13（門檻 1e-8）；對照列（參考力不旋轉）最小 0.389，表示讀數看得出旋轉錯誤。
V5b：三個圓角寬度共 30 列，同一穿透量下黏著與滑動的法向力差 0（門檻 1 %）；庫倫極限兩側切向力跳動 1.0e-6（門檻 2e-6）；舊寫法的對照差 0.917，表示這個測試抓得到原來的缺陷。

## 一、方法

- 器材量的物理量：gpufe 算出的內力向量（V4）與接觸法向力（V5b），取兩個狀態之間的相對差（無量綱）。
- 真值／比較對象的物理量：同一支程式在等價狀態下算出的同一種力：V4 是「先算力再旋轉」，V5b 是同一穿透量下的黏著狀態。真值是數學恆等式，不是 FEBio。
- 同一種物理量嗎：是
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：恆等式檢查，逐列比相對差與事先寫死的門檻；分母是各群自己的內力範數（0.263 到 3.78e+04，都不是零）與法向力最大值（法向力為零的列不算相對差）。

- 樣本數：n = 2 份輸入檔（V4：生產摩擦檔 p131 後伸、完整節段檔 ar_pos_z；共 8 個元素群列、2 個彈簧列、2 個整體列）與 30 列（V5b：3 個圓角寬度 × 10 個穿透量）。
- 覆蓋度：V4 涵蓋五種材料（正交各向異性、neo-Hookean 四面體與六面體、纖維、預應變 Gent）與彈簧；不含接觸。V5b 只有平面上一個節點。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - `docs/GPUFE_VERIFICATION_PLAN.md` V4、V5b：相容。門檻照計畫；V5b 的「已知缺陷」在 12-13 改寫接觸法則後消失，舊寫法保留成對照。
  - `results/gpufe_verify/v2/v04_objectivity_dev_fsu_intact.json`：相容。開發結果 9.2e-13；本次完整節段檔的數字與它相同，因為兩個方向的參考檔是同一個模型（只差載荷，而這個測試不用載荷）。所以「開發時沒用過」對這一份只在檔名上成立；生產檔 p131 才是真正沒用過的模型。
  - `results/gpufe_verify/v2/v05b_stick_slip_normal_dev2.json`：相容。開發結果相同（差 0，對照 0.92）；這是純公式測試，沒有保留輸入可言。
  - `results/gpufe_verify/gate1c/gate1c_report.json`：相容。寬圓角下法向力與 FEBio 差 209 % 是另一件事，V5b 不涵蓋。
  - `human_study/DECISIONS.md` 2026-11-06 第 3 項與限制 R04：相容。本次結果不解除 R04。

## 四、邏輯

1. V4 生產檔 p131：四個元素群 1.71e-13、1.92e-13、4.01e-13、7.58e-13，彈簧 1.84e-14，整體淨力 7.29e-18、淨力矩 1.05e-18，都 ≤ 1e-8；對照列 0.449 到 0.564，都 > 1e-3（證據：results/gpufe_verify/v2/v04_objectivity_stage1a_prod.json）
2. V4 完整節段檔：四個元素群 4.09e-13、6.12e-13、9.23e-13、8.90e-13，彈簧 2.09e-14，整體 3.49e-18、3.41e-18，都 ≤ 1e-8；對照列 0.389 到 0.509（證據：results/gpufe_verify/v2/v04_objectivity_stage1a_fsu.json）
3. V5b：30 列的法向力相對差最大 0；切向力跳動最大 1.0000012e-06 ≤ 2e-6；滑動時 F_t / F_n 與 μ 的差最大 5.6e-17 ≤ 1e-9；23 列真的從黏著走到滑動；對照（舊寫法、圓角 0.005 mm、穿透 5.4e-5 mm）0.917 > 1 % → V5b 通過（證據：results/gpufe_verify/v2/v05b_stick_slip_normal_stage1a.json）
4. 兩題都通過 → 依註冊總判定「通過」（證據：results/gpufe_verify/v2/GPUFE_STAGE1A_PREREGISTRATION.md）
5. 程式版本：執行時 HEAD 是 c7620ff（註冊的 commit），`gpufe/` 從 9cfb721 到 c7620ff 沒有差異；未 commit 的只有本次不用的兩個檔案（證據：results/gpufe_verify/v2/logs/stage1a_git.txt）

事先預測的對錯：V4 兩份通過（預測 97 %）→ 對。V5b 通過（預測 97 %）→ 對。

## 五、尺度

- 本效應：V4 最大相對差 9.23e-13；V5b 法向力相對差 0。
- 同批資料裡已知可偵測的效應：雙精度捨入的底，開發時在另一份生產檔上量到 6.86e-13（`v04_objectivity_dev2_prod.json`）；門檻 1e-8 比它高四個數量級；對照列 0.389–0.917 比門檻高五個數量級以上。
- 比值：1.35（本次 V4 最大差 9.23e-13 ÷ 開發時的捨入底 6.86e-13）。意思是結果就落在捨入誤差上，沒有可辨識的系統性差異；它離門檻 1e-8 還有約一萬倍的距離。

## 六、不能宣稱

- 不能說接觸力與摩擦力是客觀的：V4 只涵蓋元素內力與彈簧；接觸的座標不變性是計畫的 V15，還沒做。
- 不能說 V5b 涵蓋所有幾何：只測平面上一個節點，邊與頂點沒有測。
- 不能說寬圓角（0.005 mm）下的法向力是對的：V5b 只說黏著與滑動用同一個法向力。
- 不能說 gpufe「已驗證」或可用來排名、判定：R04 維持；23 項裡通過的是 V22、V4、V5b 三項。
- 完整節段檔那一份不能算新模型上的證據：它與開發時跑的是同一個模型。

## 勘誤（2026-12-13 18:26，獨立稽核之後；判定不變）

- 結論句說對照列「表示讀數看得出旋轉錯誤」「表示這個測試抓得到原來的缺陷」，這兩句說過頭了：
  - V4 的對照（參考力不旋轉就直接比）只要旋轉不是零就一定是 0.4–0.6，它不可能失敗，所以不能證明什麼。V4 的主讀數本身是會失敗的（公式若不客觀，差就不是 1e-13）。
  - V5b 的對照是腳本裡直接算兩個公式（k·g 對 k·smooth_pos(g)）的差，沒有經過被測的接觸程式；舊寫法也沒有保留在程式裡。在現行寫法下，黏著與滑動用同一個法向力函數，V5b 的主讀數在結構上恆為 0：它是防止退回舊寫法的回歸檢查，不是有機會失敗的測試。
- 這兩個對照都不符合驗證計畫第 2.4 節「注入 2 倍門檻的錯誤」的做法。判定（兩題的主讀數都在門檻內）不受影響，但「對照證明有鑑別力」不能宣稱。
- V5b 是確定性的公式檢查，註冊結果與開發結果逐列相同；「先註冊再跑」在這裡沒有盲測的意義。
