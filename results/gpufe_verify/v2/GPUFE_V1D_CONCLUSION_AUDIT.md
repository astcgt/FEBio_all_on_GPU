> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_V1D conclusion audit

**Audit time**: 2026-12-22 09:46 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_V1D_PREREGISTRATION.md
**Verdict**: pass (通過)

## Conclusion sentence

The three parts of V1 that were not yet done all pass on the hold-out input files. Stage switching: 27 input files, 12610 increments, 611300 comparisons; the settings that gpufe actually switched on at each increment are the same as those that the input file requires, 0 differences; all applicable deliberately wrong controls are reported. Tag audit: the 121 input files have no defect and no tag of unknown origin. Mesh: 110 computation folders; the node coordinates (28.08 million, bit for bit in single precision), element connectivity (14.95 million elements) and springs (7150) that FEBio wrote into the output files are the same as what gpufe read, 0 differences.
Plan item V1 is still DEV: the points of the load curves, the node sets and the surfaces have no FEBio output to compare against, and in addition "raise an error if not supported", which is outside the plan, was added today; these two matters need a decision by the PI.

## 1. Method

- Physical quantity measured by the instrument: the setting values that gpufe holds at each increment (penalty scale, friction coefficient, rigid body force in N and N·mm, rigid body position in mm, mask of fixed nodes, tolerances and so on); the mesh that gpufe read (coordinates in mm, numbers); the classification of each tag of the input files.
- Physical quantity of the truth / comparison object: the same quantity, the value that the test program computes itself from the XML of the input file (stage switching); the mesh that FEBio wrote into the output file (coordinates in mm single precision, numbers); the tag classification table.
- Same kind of physical quantity: yes
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: a deterministic check that compares value by value, with no sampling distribution and no denominator; the verdict is that the number of differences equals 0.

- Sample size: n = 27 input files (stage switching: 6 friction, 8 tied, 1 insertion file of the 8-cycle set, 1 old format, 6 load windows of hold-out designs, 3 windows with joints, 2 8-cycle windows); 121 files (tag audit); 110 computation folders (mesh). Each of the three registered names `v01d_reg_tags`, `v01d_reg_mesh`, `v01d_reg_switch` was run once, and all exit codes are 0.
- Coverage: number of stage switching comparisons by category: rigid body type 151320, rigid body force 151320, penalty scale 79860, friction coefficient 75660, prescribed rigid body position and orientation 73280, increment time / dynamic or static / tolerance / node fixing / joint / pre-strain 12610 each, tied 4200; prescribed node displacement and surface load 0 (the input files of the list have neither). Increments with tied and sliding switched on at the same time: 9 input files (8 files with 111 each, the old-format one with 231). Non-empty comparisons of the joint category: 60 increments (3 files). The 3 input files with joints are the same design as the one used in development.
- Shape of the distribution of the denominator / null: not applicable (see the non-statistical conclusion above; results/gpufe_verify/v2/v01d_stage_switch_reg.json).

## 3. Background

- This conclusion must be consistent with these earlier results / literature:
  - docs/GPUFE_VERIFICATION_PLAN.md: consistent. Each of the five stage switching items that V1 writes (lc16, lc17, ramp force, cage_hold release, tied+sliding active at the same time) maps to one category of comparison; "nodes against FEBio" is done by the mesh comparison; "curves against FEBio" cannot be done (FEBio does not output the points of the curves) and is written under what cannot be claimed.
  - results/gpufe_verify/v2/GPUFE_V1B_CONCLUSION_AUDIT.md: consistent. The echo comparison confirmed that the parameter values are read correctly; this registration confirms that the values are used at the right time and that the mesh is the same. V1B wrote "node coordinates and element connectivity were not compared", and this registration fills this in.
  - results/gpufe_verify/v2/v01d_stage_switch_dev7.json: consistent. The 7 development input files have 0 differences; the 27 registered ones also have 0.
  - results/gpufe_verify/v2/v01f_mesh_plot_dev.json: consistent. In the 4 development folders the coordinates are bit-for-bit identical; in the 110 registered ones too.
  - results/gpufe_verify/v2/v01e_step_load_error.json: consistent. A surface load inside a step raises an error; the registered input files have no surface loads, so it was not triggered.
  - results/gpufe_verify/v2/GPUFE_V20_CONCLUSION_AUDIT.md: pending. gpufe and FEBio differ in the verdict metrics of the tied cage; this registration rules out two causes, "different mesh" and "settings switched on at the wrong time" (within the tested range), and the other causes are not here.

## 4. Logic

1. The registration commit d384d4f (09:13) came first, and the three computations after it (started at 09:14, 09:17, 09:33); the programs are the versions of commit fc1e889; all exit codes are 0. `dirty_gpufe` in the provenance record is true, because of `gpufe/verify/v17g_hold_restart.py` of another work line. During the two computations of tags and mesh, my own development computation (V6) was on GPU 0; these two use only the CPU, and the registration had stated that this is allowed; during the stage switching computation, none of my other work was on GPU 0 (the development computation was stopped before 09:33) (evidence: results/gpufe_verify/v2/GPUFE_V1D_PREREGISTRATION.md, results/gpufe_verify/v2/logs/v01d_reg_switch.before.txt)
2. The gates pass: the seven kinds of stage switching controls report differences on every applicable input file, and only in their own category (penalty 27 files, node fixing late by one step 27, ramp starting from 0 27, rigid body type 27, friction late by one increment 18, tied late by one increment 9, relative taken as absolute 8; the 46 file-control combinations that are not applicable are input files without the corresponding content). All four mesh controls are reported (evidence: results/gpufe_verify/v2/v01d_stage_switch_reg.json, results/gpufe_verify/v2/v01f_mesh_plot_reg.json)
3. Main result of stage switching: 27 files, 611300 comparisons, 0 differences; the sets of pre-strain curve numbers are the same in all 27 files; there are increments with tied and sliding switched on at the same time; the joint category has 60 non-empty increments (evidence: results/gpufe_verify/v2/v01d_stage_switch_reg.json)
4. Tag audit: 121 files, USED 80100714, IGNORED 3852777, DEFECT 0, UNKNOWN 0. The restart file check that the program also does is true for all 11 files (as registered, it does not enter the verdict and is listed here) (evidence: results/gpufe_verify/v2/v01_reader_audit_v1d_reg.json)
5. Mesh: 110 folders, 9360158 nodes (28080474 coordinates bit-for-bit identical), 14952266 elements, 7150 springs, 0 differences, no folder that cannot be read (evidence: results/gpufe_verify/v2/v01f_mesh_plot_reg.json)
6. All three items meet the conditions fixed in the registration → verdict "pass"; following the mapping fixed in the registration, V1 stays DEV (evidence: results/gpufe_verify/v2/GPUFE_V1D_PREREGISTRATION.md)
7. Predictions right or wrong: 1 right (27 files with 0 differences); 2 did not happen (the old-format file could be read; no input file fixes a rigid body degree of freedom again after it has moved); 3 right but incomplete (8 tied files with 111 increments each; the old-format file also has a tied contact, 231 increments, which was not expected in advance); 4, 5, 6 right (evidence: results/gpufe_verify/v2/GPUFE_V1D_PREREGISTRATION.md, results/gpufe_verify/v2/v01d_stage_switch_reg.json)
8. A potential defect seen by reading the program and not triggered by this registration: gpufe sets a "fixed" rigid body degree of freedom back to 0, while FEBio leaves it where it is; an input file that fixes a rigid body again after it has moved will be computed wrongly. The 27 input files do not have this way of writing (still 0 differences after the known movement was placed) (evidence: results/gpufe_verify/v2/v01d_stage_switch_reg.json)

## 5. Scale

- This effect: 0 differences (stage switching 611300 comparisons; mesh 28.08 million coordinates and 14.95 million elements; tags 121 files).
- Known detectable effect in the same data: penalty scale difference of 0.1 %, switch late by one increment (0.01 time units), one coordinate different by 1e-5; all controls are reported.
- **Scale exception**: this conclusion is "0 differences", which is a count and not a quantity that can be divided by a known effect. The scale that can be stated is the detection lower limit: stage switching, relative difference 1e-9; mesh, the last digit of single precision (about 6e-8 relative); the differences used by the controls are more than 5 orders of magnitude larger than these, and all are reported.

## 6. What cannot be claimed

- Do not say "V1 passes": V1 stays DEV, waiting for the PI to decide whether to accept the gaps.
- Do not say the points of the load curves, the node sets or the surfaces were compared against FEBio: the FEBio output has no curves; the surface section of the output file was not read. The value of the linear curves at each increment was compared only with the value that the test program computes itself from the input file; smooth type curves (ligament springs) were not tested here.
- Do not say the start point of the ramp force is the right reaction force, and do not say the start point of a relative prescription was tested on a really solved movement: both use known values placed by the test, and what is confirmed is "gpufe takes the value stored at the moment of activation".
- Do not say the F0, scale and curve number of the pre-strain were compared after being read independently from the input file: these three are taken from the gpufe side.
- Do not say the switching of the tangent matrix is right too: that was seen by reading the program and was not tested.
- Do not say the FEBio rule "conditions of a step are active only in that step" is itself verified: the expected values and gpufe use the same understanding.
- Do not say prescribed node displacement and surface loads were tested on production input files: 0 comparisons.
- The 3 input files with joints are the same design (p014) as the one used in development; they are not independent hold-out designs.
- Do not say gpufe is verified or can be used for ranking and verdicts. Restriction R04 and the capability labels do not change.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V1D 結論稽核

**稽核時間**：2026-12-22 09:46 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_V1D_PREREGISTRATION.md
**判定**：通過

## 結論句

V1 還沒做的三個部分在保留的輸入檔上都通過。階段切換：27 份輸入檔、12610 個增量、611300 筆比較，gpufe 每個增量實際打開的設定和輸入檔要求的相同，差異 0；適用的故意寫錯對照全部報出。標籤稽核：121 份輸入檔沒有缺陷、沒有來路不明的標籤。網格：110 個運算資料夾，FEBio 寫進輸出檔的節點座標（2808 萬個，單精度逐位元）、元素連接（1495 萬個元素）、彈簧（7150 條）和 gpufe 讀到的相同，差異 0。
計畫項目 V1 仍是 DEV：載荷曲線的點、節點組、表面沒有任何 FEBio 輸出可以對，另外今天加了計畫外的「不支援就報錯」；這兩件要 PI 決定。

## 一、方法

- 器材量的物理量：gpufe 在每個增量手上的設定值（懲罰倍率、摩擦係數、剛體力 N 與 N·mm、剛體位置 mm、節點固定的遮罩、容差等）；gpufe 讀到的網格（座標 mm、編號）；輸入檔每個標籤的分類。
- 真值／比較對象的物理量：同一個量，由測試程式自己從輸入檔 XML 算出的值（階段切換）；FEBio 寫進輸出檔的網格（座標 mm 單精度、編號）；標籤分類表。
- 同一種物理量嗎：是
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：逐值比對的確定性檢查，沒有抽樣分布也沒有分母；判定是差異數等於 0。

- 樣本數：n = 27 份輸入檔（階段切換：摩擦 6、黏死 8、8 圈放入檔 1、舊格式 1、保留設計的載荷窗口 6、有接頭的窗口 3、8 圈窗口 2）；121 份（標籤稽核）；110 個運算資料夾（網格）。三個註冊名稱 `v01d_reg_tags`、`v01d_reg_mesh`、`v01d_reg_switch` 各跑一次，結束碼都是 0。
- 覆蓋度：階段切換各類比較筆數：剛體型式 151320、剛體力 151320、懲罰倍率 79860、摩擦係數 75660、剛體指定位置與方向 73280、增量時間／動靜態／容差／節點固定／接頭／預應變各 12610、黏死 4200；節點指定位移與表面載荷 0 筆（清單裡的輸入檔沒有這兩樣）。黏死與滑動同時打開的增量：9 份輸入檔（8 份各 111 個、舊格式那份 231 個）。接頭類非空的比較 60 個增量（3 份）。有 3 份有接頭的輸入檔與開發用的那份是同一個設計。
- 分母／虛無的分布形狀：不適用（見上面的非統計結論；results/gpufe_verify/v2/v01d_stage_switch_reg.json）。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - docs/GPUFE_VERIFICATION_PLAN.md：相容。V1 寫的五樣階段切換（lc16、lc17、ramp 力、cage_hold 釋放、tied＋sliding 同時有效）各對到一類比較；「節點對 FEBio」由網格比對做到；「曲線對 FEBio」做不到（FEBio 沒有輸出曲線的點），寫在不能宣稱。
  - results/gpufe_verify/v2/GPUFE_V1B_CONCLUSION_AUDIT.md：相容。回顯比對確認參數值讀對；本註冊確認值在對的時間用上、網格相同。V1B 寫「節點座標、元素連接沒有對到」，本註冊補上。
  - results/gpufe_verify/v2/v01d_stage_switch_dev7.json：相容。開發的 7 份輸入檔 0 差異；註冊的 27 份也是 0。
  - results/gpufe_verify/v2/v01f_mesh_plot_dev.json：相容。開發 4 個資料夾座標逐位元相同；註冊 110 個也是。
  - results/gpufe_verify/v2/v01e_step_load_error.json：相容。步裡的表面載荷會報錯；註冊的輸入檔沒有表面載荷，沒有觸發。
  - results/gpufe_verify/v2/GPUFE_V20_CONCLUSION_AUDIT.md：待定。gpufe 與 FEBio 在黏死 cage 的判定指標有差；本註冊排除了「網格不同」與「設定在錯的時間打開」這兩種原因（在考到的範圍內），其餘原因不在這裡。

## 四、邏輯

1. 註冊 commit d384d4f（09:13）在先，三次運算在後（09:14、09:17、09:33 開始）；程式是 commit fc1e889 的版本；結束碼都是 0。來源紀錄的 `dirty_gpufe` 是 true，原因是別條工作線的 `gpufe/verify/v17g_hold_restart.py`。標籤與網格兩次運算期間 GPU 0 上有我自己的開發運算（V6），這兩次只用 CPU，註冊已寫明可以；階段切換運算期間 GPU 0 上沒有我的其他工作（開發運算在 09:33 前停掉）（證據：results/gpufe_verify/v2/GPUFE_V1D_PREREGISTRATION.md、results/gpufe_verify/v2/logs/v01d_reg_switch.before.txt）
2. 閘門過：階段切換的七種對照，在每一份適用的輸入檔上都報出差異、而且只在自己那一類（懲罰 27 份、節點固定晚一步 27、ramp 從 0 開始 27、剛體型式 27、摩擦晚一個增量 18、黏死晚一個增量 9、相對當絕對 8；不適用的 46 份次是輸入檔沒有對應內容）。網格的四個對照都報出（證據：results/gpufe_verify/v2/v01d_stage_switch_reg.json、results/gpufe_verify/v2/v01f_mesh_plot_reg.json）
3. 階段切換主結果：27 份、611300 筆比較，差異 0；預應變曲線編號集合 27 份都相同；有黏死與滑動同時打開的增量；接頭類有 60 個非空的增量（證據：results/gpufe_verify/v2/v01d_stage_switch_reg.json）
4. 標籤稽核：121 份，USED 80100714 筆、IGNORED 3852777 筆、DEFECT 0、UNKNOWN 0。程式另做的重啟檔檢查 11 份都是 true（照註冊，不進判定，在此列出）（證據：results/gpufe_verify/v2/v01_reader_audit_v1d_reg.json）
5. 網格：110 個資料夾，節點 9360158 個（座標 28080474 個逐位元相同）、元素 14952266 個、彈簧 7150 條，差異 0，沒有讀不了的資料夾（證據：results/gpufe_verify/v2/v01f_mesh_plot_reg.json）
6. 三件事都符合註冊寫死的條件 → 判「通過」；照註冊寫死的對應，V1 維持 DEV（證據：results/gpufe_verify/v2/GPUFE_V1D_PREREGISTRATION.md）
7. 預測對錯：1 對（27 份 0 差異）；2 沒有發生（舊格式那份讀得了；沒有輸入檔把動過的剛體自由度再固定）；3 對但不完整（8 份黏死檔各 111 個增量；舊格式那份也有黏死接觸，231 個增量，事先沒料到）；4、5、6 對（證據：results/gpufe_verify/v2/GPUFE_V1D_PREREGISTRATION.md、results/gpufe_verify/v2/v01d_stage_switch_reg.json）
8. 讀程式看到、本註冊沒有觸發的潛在缺陷：gpufe 把「固定」的剛體自由度設回 0，FEBio 是留在原地；剛體動過之後再固定的輸入檔會算錯。27 份輸入檔沒有這種寫法（放了已知移動之後仍是 0 差異）（證據：results/gpufe_verify/v2/v01d_stage_switch_reg.json）

## 五、尺度

- 本效應：差異 0 筆（階段切換 611300 筆比較；網格 2808 萬個座標與 1495 萬個元素；標籤 121 份）。
- 同批資料裡已知可偵測的效應：懲罰倍率差 0.1 %、切換晚一個增量（0.01 時間單位）、一個座標差 1e-5，對照都報出。
- **尺度例外**：這個結論是「差異 0 筆」，是計數，不是一個可以和已知效應相除的量。能說的尺度是偵測下限：階段切換相對差 1e-9；網格是單精度的最後一位（約 6e-8 相對）；對照用的差比這些大 5 個數量級以上，全部報出。

## 六、不能宣稱

- 不能說「V1 通過」：V1 維持 DEV，等 PI 決定是否接受缺口。
- 不能說載荷曲線的點、節點組、表面對過 FEBio：FEBio 的輸出沒有曲線；輸出檔的表面區段沒有讀。線性曲線在每個增量的值只對過測試程式自己從輸入檔算的值；平滑型曲線（韌帶彈簧）沒有在這裡考。
- 不能說 ramp 力的起點是對的反力、也不能說相對指定的起點在真的解出來的移動上考過：兩者用的都是測試放的已知值，確認的是「gpufe 取啟動那一刻存著的值」。
- 不能說預應變的 F0、倍率、曲線編號是從輸入檔獨立讀來比的：這三樣取自 gpufe 那一側。
- 不能說切線矩陣的開關也對：那是讀程式看的，沒有測。
- 不能說「步的條件只在那一步有效」這條 FEBio 規則本身被驗證：期望值與 gpufe 用的是同一個理解。
- 不能說節點指定位移與表面載荷在正式輸入檔上考過：0 筆比較。
- 有接頭的 3 份輸入檔和開發用的那份是同一個設計（p014），不是獨立的保留設計。
- 不能說 gpufe 已驗證或可用於排名與判定。限制 R04 與能力標籤不變。
