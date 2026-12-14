> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V3

Written: 2026-12-13 17:59 (+0800). **This file was written and committed before any computation that produces a conclusion was run.**

## Question and why we ask it
V3 of the verification plan: for each material, over the strain range that production calculations actually meet, does the stress computed by gpufe equal the stress of FEBio?
Gate 1 checked only one deformation state per material. If a material formulation is wrong at large strain or for some parameter set, gate 1 cannot see it, and the results of the whole model will be silently off.
Method: from one solved production state, take the deformation gradients that actually occur in each material, 200 for each. Let FEBio compute a single-element model with the same material settings, and compare the stress one by one.

## Data and construction (fixed in advance)
- gpufe: `gpufe/` at commit `b05337d`. Program `gpufe/verify/v03_materials.py`. GPU 0, 2 CPU threads. Each one is run only once.
- Two reserved inputs and their solved states (the t 4.0 states left by the registered computation of V21D; the material parameters of these two designs were not used during development):
  1. `human_study/al_v2/pilot_mu03rN/p105/w_extension/case.feb`, state `results/gpufe_verify/v2/runs/v21d_p105_ext/final.pt`, label `v3_p105_ext`.
  2. `human_study/al_v2/pilot_mu03rN/p093/w_flexion/case.feb`, state `results/gpufe_verify/v2/runs/v21d_p093_flex/final.pt`, label `v3_p093_flex` (flexion, the moment reaches up to 3000 N·mm, and the strain is larger than in extension).
- Sampling (fixed by the program): for each material take the 20 integration points with the largest strain, and take the other 180 evenly by the rank of their strain size.
- FEBio: a single-element model (displacement prescribed on all nodes, uniform deformation, one deformation gradient per time step), with stress written out with 12 significant digits. It uses the same FEBio executable as gate 1. This is a single-element computation of a few seconds, not a FEBio case of the platform.
- The states come from gpufe and not from FEBio result files: the strain in a FEBio result file is single precision, and here we need only "deformation gradients that cover the actual range". Who solved them does not affect the comparison.

## Read-out (fixed in advance)
- For each material: the largest |stress difference| among the 200 samples ÷ max(the largest stress component of that sample, 1e-6 × the largest stress among the 200 samples of that material).
  The floor of the denominator is a necessary correction found during development: some samples contain undeformed elements (stress 1e-12 MPa). There, the rounding error of the prescribed displacement (1e-12 MPa) is the whole stress, and dividing by it has no meaning.
- Threshold: each material ≤ 1e-6 (the "Prop" threshold of the plan, already adopted).

## Ruler checks (seven gates)
**V1 Dimension**: the read-out is the stress difference divided by the stress (dimensionless). The question asks whether the stresses are the same, so it is the same kind of quantity.
**V2 Null non-degeneracy**: the control is the gpufe stress after the first stiffness parameter of the material is raised by one part in ten thousand, against the same FEBio stress, one for each material. It should be clearly larger than the threshold.
**V3 Null shape**: this is not a statistical test. Can the denominator degenerate? Yes (undeformed samples). It was handled with the floor, written in the read-out definition.
**V4 Reachability**: the development result on the tuning file was at worst 2.6e-8, and the control was 1.7e-5 to 2.0e-4. The threshold 1e-6 lies between the two, so it can be reached and can also be failed. The threshold comes from the plan.
**V5 Comparability**: both sides read the same material settings and the same set of node displacements. FEBio writes the stress with 12 significant digits, so the floor of the relative difference is about 1e-12.
**V6 Composite score**: not applicable.
**V7 Scale contrast**: known detectable effect = the control row (stiffness difference of one part in ten thousand → stress difference of 1.7e-5 or more). A read-out above 1e-6 is a fail (不通過).

## Gates and criteria (if the control fails, the result is void, we end early and do not look at the main result)
- Control: the control row of each material is > 1e-6. If the control row of any material is ≤ 1e-6, the result of that material is void (the read-out cannot see a wrong material constant).
- The FEBio single-element computation must end normally. Otherwise that material is "not computable (算不出)".
- Pass (通過): every material of both input files is ≤ 1e-6, the controls all hold, and FEBio ended normally in all cases. If any one fails, the verdict is "fail" and we say which one.

## Background consistency (whom this prediction must agree with)
- `docs/GPUFE_VERIFICATION_PLAN.md` V3: consistent. The threshold follows the plan. The plan says "take F from the production xplt". This time we take it from the solved states of gpufe, and the reason is written above.
- `results/gpufe_verify/v2/v03_materials_dev_p014.json`: consistent. The development result on the tuning file (six materials, 4.7e-12 to 2.6e-8).
- `results/gpufe_verify/gate1/gate1_report.json`: consistent. Gate 1 had one deformation state per material, difference < 5e-12.
- `results/gpufe_verify/v2/GPUFE_V21D_CONCLUSION_AUDIT.md`: consistent. This time we use the states left by V21D only as the source of the deformation gradients. V21D failing and the material formulation being right are two separate things, but if this one fails, it is the first candidate cause of the V21D flexion difference.
- `human_study/DECISIONS.md` 2026-11-06 item 3 and restriction R04: consistent. The result of this one does not lift R04.

## Predictions made in advance (right or wrong, both recorded)
- Probability that every material of both passes: 90 %.
- If it fails, the most likely cause is the cage soft material with the largest strain in the flexion state (pre-strained Gent, whose formulation is most sensitive near the stretch limit).

## What must not be said
- Do not say the fibre material of the full segment is verified: the production friction files have no fibre material, and this one does not cover it (gate 1 had only one deformation state).
- Do not say it covers the material parameters of all designs: there are only the parameter sets of two designs, plus the development result of the tuning design.
- Do not say element integration or assembly is right: each sample here is a single element under uniform deformation.
- Do not say gpufe is "verified": R04 stays.

## Output
`results/gpufe_verify/v2/v03_materials_v3_p105_ext.json`, `v03_materials_v3_p093_flex.json`, `GPUFE_V3_CONCLUSION_AUDIT.md`.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V3 的預先註冊

寫成時間：2026-12-13 17:59 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
驗證計畫 V3：每一種材料，在生產計算實際會遇到的應變範圍內，gpufe 算出的應力和 FEBio 一樣嗎？
gate 1 只驗過每種材料一個變形狀態。材料公式若在大應變或某個參數組合下有錯，gate 1 看不到，而整個模型的結果會默默偏掉。
做法：從一個已解完的生產狀態取出每種材料實際出現的變形梯度，各取 200 個，讓 FEBio 用同一段材料設定算一個單元素模型，逐個比應力。

## 資料與構築（事先寫死）
- gpufe：commit `b05337d` 的 `gpufe/`。程式 `gpufe/verify/v03_materials.py`。GPU 0，CPU 執行緒 2。每份只跑一次。
- 兩份保留輸入與它們的已解狀態（V21D 註冊計算留下的 t 4.0 狀態；這兩個設計的材料參數沒有在開發時用過）：
  1. `human_study/al_v2/pilot_mu03rN/p105/w_extension/case.feb`，狀態 `results/gpufe_verify/v2/runs/v21d_p105_ext/final.pt`，標籤 `v3_p105_ext`。
  2. `human_study/al_v2/pilot_mu03rN/p093/w_flexion/case.feb`，狀態 `results/gpufe_verify/v2/runs/v21d_p093_flex/final.pt`，標籤 `v3_p093_flex`（前屈，力矩最大到 3000 N·mm，應變比後伸大）。
- 取樣（程式固定）：每種材料取應變最大的 20 個積分點，其餘 180 個依應變大小的名次平均取。
- FEBio：單元素模型（所有節點指定位移，均勻變形，一個時間步一個變形梯度），應力以 12 位有效數字輸出。用關卡 1 同一個 FEBio 執行檔。這是幾秒鐘的單元素計算，不是平台的 FEBio 案例。
- 狀態來自 gpufe 而不是 FEBio 的結果檔：FEBio 結果檔的應變是單精度，而這裡只需要「涵蓋實際範圍的變形梯度」，由誰解出來不影響比較。

## 讀數（事先寫死）
- 每種材料：200 個樣本裡最大的 |應力差| ÷ max(該樣本的最大應力分量，1e-6 × 該材料 200 個樣本的最大應力)。
  分母的地板是開發時發現的必要修正：樣本裡有沒變形的元素（應力 1e-12 MPa），那裡指定位移的捨入誤差（1e-12 MPa）就是全部的應力，除以它自己沒有意義。
- 門檻：每種材料 ≤ 1e-6（計畫的「提」門檻，已採用）。

## 尺規驗證（七關）
**V1 量綱**：讀數是應力差除以應力（無量綱），問題問的是應力是否相同，同一種量。
**V2 虛無非退化**：對照是「把材料的第一個勁度參數調高萬分之一」後的 gpufe 應力對同一份 FEBio 應力，每種材料各一個；它應該明顯大於門檻。
**V3 虛無形狀**：不是統計檢定。分母會不會退化：會（沒變形的樣本），已用地板處理，並寫在讀數定義裡。
**V4 可達性**：調參檔上的開發結果最差 2.6e-8，對照 1.7e-5 到 2.0e-4；門檻 1e-6 落在兩者之間，可達也可敗。門檻來自計畫。
**V5 可比性**：兩邊讀同一段材料設定、同一組節點位移。FEBio 的應力輸出 12 位有效數字，所以相對差的底約 1e-12。
**V6 複合分數**：不適用。
**V7 尺度對比**：已知可偵測的效應 = 對照列（勁度差萬分之一 → 應力差 1.7e-5 以上）。讀數超過 1e-6 就是不通過。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 對照：每種材料的對照列 > 1e-6。任何一種材料的對照列 ≤ 1e-6，該材料的結果作廢（讀數看不出錯的材料常數）。
- FEBio 單元素計算必須正常結束，否則該材料「算不出」。
- 通過：兩份輸入檔的每一種材料都 ≤ 1e-6、對照都成立、FEBio 都正常結束。任何一種不過，判「不通過」並指出是哪一種。

## 背景一致性（這個預測要對得上誰）
- `docs/GPUFE_VERIFICATION_PLAN.md` V3：相容。門檻照計畫；計畫寫「從生產 xplt 取 F」，本次改從 gpufe 的已解狀態取，理由寫在上面。
- `results/gpufe_verify/v2/v03_materials_dev_p014.json`：相容。調參檔的開發結果（六種材料 4.7e-12 到 2.6e-8）。
- `results/gpufe_verify/gate1/gate1_report.json`：相容。gate 1 每種材料一個變形狀態，差 < 5e-12。
- `results/gpufe_verify/v2/GPUFE_V21D_CONCLUSION_AUDIT.md`：相容。本次只用 V21D 留下的狀態當變形梯度的來源；V21D 不通過與材料公式對不對是兩件事，但若本次不通過，就是 V21D 前屈差異的第一個候選成因。
- `human_study/DECISIONS.md` 2026-11-06 第 3 項與限制 R04：相容。本次結果不解除 R04。

## 事先預測（對錯都記）
- 兩份的每一種材料都通過的機率 90 %。
- 若不過，最可能是前屈狀態裡應變最大的 cage 軟材料（預應變 Gent，接近伸長極限時公式最敏感）。

## 不可以用來說的話
- 不能說完整節段的纖維材料驗過：生產摩擦檔沒有纖維材料，本次不涵蓋（gate 1 只有一個變形狀態）。
- 不能說涵蓋所有設計的材料參數：只有兩個設計的參數組，加上調參設計的開發結果。
- 不能說元素積分或組裝是對的：這裡每個樣本都是均勻變形的單一元素。
- 不能說 gpufe「已驗證」：R04 維持。

## 輸出
`results/gpufe_verify/v2/v03_materials_v3_p105_ext.json`、`v03_materials_v3_p093_flex.json`、`GPUFE_V3_CONCLUSION_AUDIT.md`。
