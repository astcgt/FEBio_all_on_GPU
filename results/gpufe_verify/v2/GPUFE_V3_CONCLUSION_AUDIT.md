> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_V3 conclusion audit

**Audit time**: 2026-12-13 18:01 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_V3_PREREGISTRATION.md
**Verdict**: pass (通過)

## Conclusion sentence

V3 (for each material, over the production strain range, the stress equals that of FEBio) passes.
For the two reserved states there are 12 materials in total (7 in p105 extension, 5 in p093 flexion), with 200 deformation gradients each. The largest relative stress difference from the FEBio single-element model is 1.52e-08 (threshold 1e-6). On samples with real stress the relative difference is of the order of 1e-12. The control of each material (stiffness raised by one part in ten thousand) differs by 2.03e-05 or more, which shows that this read-out catches a wrong material constant.

## 1. Method

- Physical quantity measured by the instrument: the six components of the Cauchy stress (MPa) that gpufe computes for one uniformly deformed single element, as a relative difference after dividing by the stress scale.
- Physical quantity of the truth / comparison object: the Cauchy stress (MPa, 12 significant digits) that FEBio computes for the same material settings and the same set of node displacements. The material formulation follows FEBio (the source of truth of V3 in the plan is F).
- Same kind of physical quantity: yes
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: for each material, the largest relative difference is compared with a threshold fixed in advance. The denominator is max(the largest stress of that sample, 1e-6 × the largest stress of that material). The floor is written in the registration and handles the degenerate denominator of undeformed samples (stress 1e-12 MPa).

- Sample size: n = 12 materials × 200 deformation gradients = 2400 samples (two input files).
- Coverage: cortical bone (orthotropic tetrahedra), cancellous bone (neo-Hookean tetrahedra), cartilage endplate (neo-Hookean hexahedra), and the cage materials of the two designs, 6 parameter sets in total (pre-strained Gent hexahedra). The strain measure |C − I| reaches up to 0.94 (the cage soft material of p093 flexion). The fibre material of the full segment is not included.

## 3. Background

- This conclusion must be consistent with these earlier results / literature:
  - `docs/GPUFE_VERIFICATION_PLAN.md` V3: consistent. The threshold follows the plan; the deformation gradients are now taken from the solved states of gpufe, and the reason is written in the registration.
  - `results/gpufe_verify/v2/v03_materials_dev_p014.json`: consistent. The development result on the tuning file was at worst 2.57e-08. This time 1.52e-08 and 1.02e-08 are of the same order, and both are decided by the few undeformed samples on the floor denominator.
  - `results/gpufe_verify/gate1/gate1_report.json`: consistent. Gate 1 had one deformation state per material, difference < 5e-12. This time the samples with real stress are also of the order of 1e-12.
  - `results/gpufe_verify/v2/GPUFE_V21D_CONCLUSION_AUDIT.md`: consistent. The material stress of the p093 flexion state agrees with FEBio, so the difference of V21D on p093 is not caused by the material formulation. The cause is still unknown.
  - `human_study/DECISIONS.md` 2026-11-06 item 3 and restriction R04: consistent. The result of this one does not lift R04.

## 4. Logic

1. p105 extension state: the largest relative differences of the 7 materials are 1.52e-08, 4.25e-09, 2.54e-11, 2.64e-12, 1.86e-12, 2.14e-12, 2.47e-12, all ≤ 1e-6. The controls are 2.03e-05 to 2.03e-04, all > 1e-6. The FEBio single-element computations all ended normally (evidence: results/gpufe_verify/v2/v03_materials_v3_p105_ext.json)
2. p093 flexion state: the 5 materials are 1.02e-08, 3.03e-09, 4.31e-12, 4.02e-12, 3.16e-12, all ≤ 1e-6. The controls are 1.00e-04 to 1.81e-04. FEBio ended normally in all cases (evidence: results/gpufe_verify/v2/v03_materials_v3_p093_flex.json)
3. Both meet the registered pass condition → verdict "pass" (evidence: results/gpufe_verify/v2/GPUFE_V3_PREREGISTRATION.md)
4. The worst numbers appear in the bone materials. The cause is the denominator floor: those samples are undeformed elements, the absolute difference is about 1e-12 MPa (rounding error of the prescribed displacement), and dividing by the floor (one millionth of the largest stress) gives 1e-8. It is not a difference of the material formulation (evidence: per_step in results/gpufe_verify/v2/v03_materials_dev_p014.json)
5. Program version: at run time HEAD was 2e188b6 (the registered commit), and `gpufe/` has no difference from the program commit b05337d to 2e188b6. The only uncommitted file is `verify/v17g_hold_restart.py`, which is not used this time (evidence: results/gpufe_verify/v2/logs/v3_git.txt)

Predictions right or wrong: every material of both passes (predicted 90 %) → right.

## 5. Scale

- This effect: the largest relative difference is 1.52e-08 (p105) and 1.02e-08 (p093).
- Known detectable effect in the same data: control rows of 2.03e-05 or more (stiffness difference of one part in ten thousand); the development result of the same read-out on the tuning file, 2.57e-08.
- Ratio: 0.59 (the largest difference this time, 1.52e-08, ÷ the development result on the tuning file, 2.57e-08). It means the result on the reserved states is the same as on the tuning state and lies on the floor of numerical rounding. It is 66 times smaller than the threshold 1e-6, and about 1300 times smaller than the smallest control row.

## 6. What cannot be claimed

- Do not say the fibre material of the full segment is verified: the production friction files have no fibre material (it was verified only in one deformation state in gate 1).
- Do not say it covers the material parameters of all designs: there are only the two designs p105 and p093, plus the development result of the tuning design p014.
- Do not say element integration, assembly or contact is right: each sample is a single element under uniform deformation.
- Do not say the cause of the flexion difference of V21D has been found: this one only ruled out the material formulation.
- Do not say gpufe is "verified" or can be used for ranking or verdicts: R04 stays. Of the 23 items, the four that pass are V22, V3, V4 and V5b.

## Erratum (2026-12-13 18:26, after the independent audit; the verdict does not change)

- "12 materials" must be read as 12 material blocks with 9 different parameter sets: 3 sets of bone and cartilage endplate are the same in the two designs and also the same as in the tuning design p014. The ones not used during development are the 6 cage parameter sets.
- "On samples with real stress the relative difference is of the order of 1e-12" must be said separately: cage materials 2e-12 to 4e-12; among the bone materials, for samples whose stress is above the denominator floor, the worst is 3.35e-10 (p105 cortical bone); the worst above the floor in the p093 state is 8.2e-12. All are far below 1e-6.
- The control changes only the first stiffness parameter (E1, E or G) of each material, and its size is 20 to 200 times the threshold. It is not the "2 times the threshold" that section 2.4 of the verification plan prescribes. The Gent Jm, the bulk modulus, the pre-strain F0 and the other orthotropic constants have no controls of their own. So the control shows only that "a difference of one part in ten thousand in the first stiffness can be seen". The main read-out (the difference from FEBio) itself covers all parameters.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V3 結論稽核

**稽核時間**：2026-12-13 18:01 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_V3_PREREGISTRATION.md
**判定**：通過

## 結論句

V3（每種材料在生產應變範圍內的應力與 FEBio 相同）通過。
兩份保留狀態共 12 種材料（p105 後伸 7 種、p093 前屈 5 種），每種 200 個變形梯度，與 FEBio 單元素模型的應力最大相對差 1.52e-08（門檻 1e-6）；有實際應力的樣本上相對差在 1e-12 的量級。每種材料的對照（勁度調高萬分之一）差 2.03e-05 以上，表示這個讀數抓得到錯的材料常數。

## 一、方法

- 器材量的物理量：gpufe 對一個均勻變形的單元素算出的 Cauchy 應力六個分量（MPa），除以應力尺度後的相對差。
- 真值／比較對象的物理量：FEBio 對同一段材料設定、同一組節點位移算出的 Cauchy 應力（MPa，12 位有效數字）。材料公式以 FEBio 為準（計畫 V3 的真相來源是 F）。
- 同一種物理量嗎：是
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：逐種材料比最大相對差與事先寫死的門檻；分母是 max(該樣本的最大應力，1e-6 × 該材料的最大應力)，地板寫在註冊裡，用來處理沒變形的樣本（應力 1e-12 MPa）那種退化的分母。

- 樣本數：n = 12 種材料 × 200 個變形梯度 = 2400 個樣本（兩份輸入檔）。
- 覆蓋度：皮質骨（正交各向異性四面體）、鬆質骨（neo-Hookean 四面體）、軟骨終板（neo-Hookean 六面體）、兩個設計的 cage 材料共 6 組參數（預應變 Gent 六面體）。應變量 |C − I| 最大到 0.94（p093 前屈的 cage 軟材料）。不含完整節段的纖維材料。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - `docs/GPUFE_VERIFICATION_PLAN.md` V3：相容。門檻照計畫；變形梯度改從 gpufe 的已解狀態取，理由寫在註冊裡。
  - `results/gpufe_verify/v2/v03_materials_dev_p014.json`：相容。調參檔的開發結果最差 2.57e-08，本次 1.52e-08 與 1.02e-08，同一個量級，都由地板分母那幾個沒變形的樣本決定。
  - `results/gpufe_verify/gate1/gate1_report.json`：相容。gate 1 每種材料一個變形狀態，差 < 5e-12；本次有實際應力的樣本也是 1e-12 的量級。
  - `results/gpufe_verify/v2/GPUFE_V21D_CONCLUSION_AUDIT.md`：相容。p093 前屈狀態的材料應力與 FEBio 一致，所以 V21D 在 p093 的差異不是材料公式造成的；成因仍然未知。
  - `human_study/DECISIONS.md` 2026-11-06 第 3 項與限制 R04：相容。本次結果不解除 R04。

## 四、邏輯

1. p105 後伸狀態：7 種材料的最大相對差 1.52e-08、4.25e-09、2.54e-11、2.64e-12、1.86e-12、2.14e-12、2.47e-12，都 ≤ 1e-6；對照 2.03e-05 到 2.03e-04，都 > 1e-6；FEBio 單元素計算都正常結束（證據：results/gpufe_verify/v2/v03_materials_v3_p105_ext.json）
2. p093 前屈狀態：5 種材料 1.02e-08、3.03e-09、4.31e-12、4.02e-12、3.16e-12，都 ≤ 1e-6；對照 1.00e-04 到 1.81e-04；FEBio 都正常結束（證據：results/gpufe_verify/v2/v03_materials_v3_p093_flex.json）
3. 兩份都符合註冊的通過條件 → 判定「通過」（證據：results/gpufe_verify/v2/GPUFE_V3_PREREGISTRATION.md）
4. 最差的數字出現在骨頭材料，原因是分母地板：那些樣本是沒變形的元素，絕對差約 1e-12 MPa（指定位移的捨入誤差），除以地板（最大應力的百萬分之一）得到 1e-8；不是材料公式的差（證據：results/gpufe_verify/v2/v03_materials_dev_p014.json 的 per_step）
5. 程式版本：執行時 HEAD 是 2e188b6（註冊的 commit），`gpufe/` 從程式的 commit b05337d 到 2e188b6 沒有差異；未 commit 的只有本次不用的 `verify/v17g_hold_restart.py`（證據：results/gpufe_verify/v2/logs/v3_git.txt）

事先預測的對錯：兩份每種材料都通過（預測 90 %）→ 對。

## 五、尺度

- 本效應：最大相對差 1.52e-08（p105）與 1.02e-08（p093）。
- 同批資料裡已知可偵測的效應：對照列 2.03e-05 以上（勁度差萬分之一）；調參檔上同一讀數的開發結果 2.57e-08。
- 比值：0.59（本次最大差 1.52e-08 ÷ 調參檔的開發結果 2.57e-08）。意思是保留狀態上的結果和調參狀態一樣，落在數值捨入的底上；它比門檻 1e-6 小 66 倍，比最小的對照列小約 1300 倍。

## 六、不能宣稱

- 不能說完整節段的纖維材料驗過：生產摩擦檔沒有纖維材料（它只在 gate 1 驗過一個變形狀態）。
- 不能說涵蓋所有設計的材料參數：只有 p105、p093 兩個設計，加上調參設計 p014 的開發結果。
- 不能說元素積分、組裝或接觸是對的：每個樣本都是均勻變形的單一元素。
- 不能說 V21D 的前屈差異已經找到原因：本次只排除了材料公式。
- 不能說 gpufe「已驗證」或可用來排名、判定：R04 維持；23 項裡通過的是 V22、V3、V4、V5b 四項。

## 勘誤（2026-12-13 18:26，獨立稽核之後；判定不變）

- 「12 種材料」應讀作 12 個材料區塊、9 組不同的參數：骨與軟骨終板 3 組在兩個設計裡相同，也與調參設計 p014 相同；開發時沒用過的是 6 組 cage 參數。
- 「有實際應力的樣本上相對差在 1e-12 的量級」要分開說：cage 材料 2e-12 到 4e-12；骨材料裡應力高於分母地板的樣本，最差 3.35e-10（p105 皮質骨）；p093 狀態高於地板的最差是 8.2e-12。都遠低於 1e-6。
- 對照只動每種材料的第一個勁度參數（E1、E 或 G），大小是門檻的 20–200 倍，不是驗證計畫第 2.4 節規定的 2 倍門檻；Gent 的 Jm、體積模數、預應變 F0、正交各向異性的其餘常數沒有各自的對照。所以對照只說明「第一個勁度差萬分之一看得出來」。主讀數（與 FEBio 的差）本身涵蓋所有參數。
