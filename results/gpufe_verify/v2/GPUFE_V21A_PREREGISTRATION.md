> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V21A

Written: 2026-12-13 15:11 (+0800). **This file was written and committed before any computation that produces a conclusion was run.**

## Question and why we ask it
Today gpufe (our own GPU implicit solver) can for the first time compute a real friction production input file from t 0 to t 4.0 (distraction, insertion, release, follower load, extension or flexion window).
There is only one question to answer: **for the same input file, how much does the cage slip computed by gpufe differ from the one computed by FEBio?**
This is the "compare with FEBio" sub-item of V21 "friction cage" in the verification plan, so it is called V21a. The other sub-items of V21 (increment convergence, penalty sensitivity, friction coefficient sweep) are not part of this run.
Slip-out is the first-priority endpoint of the platform (PI 2026-12-13), so the slip is compared first.

## Data and construction (fixed in advance)
- Tuning input (does not count as held out): `human_study/al_v2/pilot_mu03rN/p014/w_extension/case.feb`. All the debugging of today was done on this one, and the rule of the contact rounding width (0.005 mm in the static step, 1e-5 mm in the dynamic step) was also set on this one. Its result is reported only as a "development result", not as verification evidence.
- Held-out inputs (gpufe never computed them; only the V1 file-reader audit ran on them, and that step does not read any result):
  1. `pilot_mu03rN/p038/w_extension/case.feb`
  2. `pilot_mu03rN/p038/w_flexion/case.feb`
  3. `pilot_mu03rN/p026/w_extension/case.feb`
  Reason for choosing these three: p038 is another design and has both an extension and a flexion window (flexion is a load direction that gpufe has never touched); p026 is a third design. FEBio ended normally on all three (41, 114, 39 increments).
- FEBio reference values: `C3pot.txt`, `cage_nodes.txt`, `C4_endplate_nodes.txt` written by FEBio itself in each window folder (computed by `restart.feb` continuing from `../case.dmp`, with the static friction memory on). FEBio is not rerun.
- gpufe: commit `64e776b`, the default options of `newton.NewtonSolver`, with no separate options for any of the inputs. Each held-out input is run **only once**, from t 0 to t 4.0. Program `gpufe/verify/v20_window.py`, labels `v21a_p038_ext`, `v21a_p038_flex`, `v21a_p026_ext`, GPU 0, 2 CPU threads, time limit 3000 s for each.
- Known difference: the FEBio window continues from its own earlier result, and gpufe computes from the start by itself, so the state at the start of the window is not exactly the same to begin with. What is compared is "the result of each own complete process".

## Read-outs (fixed in advance)
- **R1 slip vector** (used for the verdict): s(t) = mean displacement of all cage nodes − mean displacement of the C4 endplate nodes (three components, mm). The gpufe history is linearly interpolated to every FEBio output time.
  - R1-end: |s_gpufe − s_FEBio| at the last FEBio output time of the window.
  - R1-whole: the largest |s_gpufe − s_FEBio| over all FEBio output times in the window.
  - Tolerance L = max(5 % × |s_FEBio(end)|, 0.02 mm). 5 % is the PI tolerance of the plan. 0.02 mm is a floor, used for designs in which FEBio hardly slips: when the denominator is too small the percentage has no meaning, and the absolute difference is used instead. 0.02 mm is one tenth of the cage mesh edge length of 0.2 mm, and far smaller than any meaningful slip-out distance.
- **R2 free motion of the C3 vertebra** (for the report, with a separate verdict): the difference of the x and z positions of the C3 reference point at every FEBio output time, divided by the largest absolute value of that component in the window; tolerance 5 %. The prescribed rotation (thy) is not compared: it is an input, and comparing it would always pass.
- **Completion**: the run reaches t 4.0, and every increment converges by the stop condition.

## Ruler verification (seven checks)
**V1 Dimension**: R1 is a displacement difference (mm), and the question asks how much the slip differs (mm), the same kind of quantity. R2 is a position difference divided by a position, dimensionless, and asks whether the motion paths look alike.
**V2 Null not degenerate**: The control is the FEBio results of three different designs / loads, not a constant. On the tuning file, the end slip of FEBio is 0.831 mm.
**V3 Null shape**: There are only three, so there is no talk of a distribution. The case of a degenerate denominator (FEBio slip very small) is handled by the 0.02 mm floor, and in that case only the absolute difference is reported, not a percentage.
**V4 Reachability**: The development result on the tuning file is R1-end 0.0045 mm (0.54 %), R1-whole 0.024 mm (2.9 % of the end slip), with tolerance 0.0415 mm, so the threshold is reachable in principle. The 5 % threshold comes from the plan (PI tolerance), not from the result of this run.
**V5 Comparability**: Both sides read the same input file. There are four differences, and all must be written in the report: (1) FEBio continues from its own restart file, and gpufe computes from the start; (2) the contact rounding of 0.005 mm in the gpufe static step is not the pure penalty of FEBio (in the low-load block test the normal force differs by 209 %, see the control row of gate 1c); (3) the contact discretization is different (node-to-triangle / integration on the face, the normal force of the block test differs by 3 %); (4) FEBio convergence looks only at displacement and energy (rtol 0), and gpufe additionally has an absolute residual floor of 0.05 N.
**V6 Composite score**: Not applicable (there is no weighted sum).
**V7 Scale contrast**: The known detectable difference = the difference between the two rounding-width procedures on the tuning file: end slip vector 0.0096 mm against 0.0045 mm (both against FEBio). If the difference of R1 is smaller than 0.01 mm, it is not interpreted as one side being more accurate.

## Gates and criteria (if a control fails, the run is void: end early and do not look at the main result)
- Gate 1: the V1 file-reader audit has 0 defects and 0 unknowns on the three held-out inputs (already run: `v01_reader_audit_dev_holdout.json`, passed).
- Gate 2: control rows. The low-load narrow-rounding row of gate 1c passes, and its wide-rounding control row fails; the three negative controls of gate 1e all fail the threshold. If any one is the other way round, this run is void.
- Verdict for each input: if it did not reach t 4.0 → that input is "not computable (算不出)". If it finished and both R1-end and R1-whole are ≤ L → R1 is met.
- Overall verdict:
  - All three R1 met, and all R2 ≤ 5 % → **pass (通過)** (only for this V21a sub-item).
  - All three R1 met, but some R2 > 5 % → **grey zone (灰區)**: the slip matches, but the C3 translation path does not; according to the plan, V21 does not count as passed until the cause is quantified.
  - Any R1 not met or not computable → **fail (不通過)**.
- The held-out inputs are run only once. If the code is changed after the run to improve the result, these three are no longer held out, and others must be chosen.

## Consistency with background (whom this prediction must agree with)
- `docs/GPUFE_VERIFICATION_PLAN.md` V21: consistent. The 5 % threshold follows the plan; this run does only the "compare with FEBio" sub-item, and the other sub-items stay owed as before.
- `results/gpufe_verify/v2/v20_window_dev_p014_full1.json`: consistent. The development result on the tuning file (0.54 %) is the basis of the prediction, not evidence.
- `results/gpufe_verify/gate1c/gate1c_report.json`: open. The normal force of the block test is 3 % higher than FEBio (independent of load), and the cause is not quantified; if the slip difference of the held-out inputs comes close to 5 %, this is the first thing to check.
- `human_study/DECISIONS.md` 2026-11-06 item 3 and restriction R04 (gpufe must not be used for ranking or verdicts): consistent. The result of this run does not lift R04.
- `results/gpufe_verify/v2/GPUFE_V22_CONCLUSION_AUDIT.md`: consistent. V22 measures the speed on a tied file, and this run measures the slip on a friction file; neither replaces the other.

## Predictions made in advance (right or wrong, both are recorded)
- Probability that all three reach t 4.0: 60 % (the flexion window was never tried; FEBio used 114 increments in flexion, which is harder than extension).
- Probability that R1 is met for each one that finishes: 75 %.
- Probability that the x component of R2 exceeds 5 %: 70 % (on the tuning file x differs by 9 % at the start of the window and 3 % at the end). So the most likely overall verdict is "grey zone".

## What must not be said
- Do not say gpufe is "verified" or "can be used for ranking or verdicts": R04 stays, and V1–V23 have not all passed yet.
- Do not say that a pass of V21a is a pass of V21.
- Do not use the 0.54 % of the tuning file p014 as verification evidence.
- Do not report a speed ratio: the time of FEBio is only the window (continued from a restart file), and the time of gpufe is the whole process; the two are not the same thing.
- For designs where the FEBio slip is smaller than 0.4 mm, do not report a percentage, only mm.
- Do not say gpufe is more or less accurate than FEBio: this run measures only the difference between the two.

## Output
`results/gpufe_verify/v2/v20_window_v21a_p038_ext.json`, `v20_window_v21a_p038_flex.json`, `v20_window_v21a_p026_ext.json`, `logs/v21a_*.log` and `.done`, `GPUFE_V21A_CONCLUSION_AUDIT.md`.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V21A 的預先註冊

寫成時間：2026-12-13 15:11 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
gpufe（自製 GPU 隱式求解器）今天第一次能把真實摩擦的生產輸入檔從 t 0 算到 t 4.0（撐開、置入、釋放、隨動載荷、伸展或屈曲窗口）。
要回答的問題只有一個：**同一份輸入檔，gpufe 算出的 cage 滑動量，和 FEBio 算出的差多少？**
這是驗證計畫 V21「摩擦 cage」裡「與 FEBio 比」的那一小項，所以叫 V21a。V21 的其他小項（增量收斂、罰則敏感度、摩擦係數掃描）不在本次。
滑出是平台第一優先的終點（PI 2026-12-13），所以先比滑動量。

## 資料與構築（事先寫死）
- 調參用輸入（不算保留）：`human_study/al_v2/pilot_mu03rN/p014/w_extension/case.feb`。今天整天的除錯都在這一份上做，接觸圓角寬度的規則（靜態步 0.005 mm、動態步 1e-5 mm）也是在這一份上定的。它的結果只當「開發結果」報，不當驗證證據。
- 保留輸入（gpufe 從沒算過；只跑過 V1 讀檔稽核，那一步不讀任何結果）：
  1. `pilot_mu03rN/p038/w_extension/case.feb`
  2. `pilot_mu03rN/p038/w_flexion/case.feb`
  3. `pilot_mu03rN/p026/w_extension/case.feb`
  選這三份的理由：p038 是另一個設計而且同時有伸展與屈曲兩個窗口（屈曲是 gpufe 沒碰過的載荷方向）；p026 是第三個設計。FEBio 三份都正常結束（41、114、39 個增量）。
- FEBio 參考值：各窗口目錄裡 FEBio 自己寫的 `C3pot.txt`、`cage_nodes.txt`、`C4_endplate_nodes.txt`（由 `restart.feb` 從 `../case.dmp` 接續算，靜摩擦記憶開啟）。不重跑 FEBio。
- gpufe：commit `64e776b`，`newton.NewtonSolver` 的預設選項，不為任何一份另設選項。每份保留輸入**只跑一次**，從 t 0 算到 t 4.0。程式 `gpufe/verify/v20_window.py`，標籤 `v21a_p038_ext`、`v21a_p038_flex`、`v21a_p026_ext`，GPU 0，CPU 執行緒 2，每份時間上限 3000 s。
- 已知的不同：FEBio 的窗口是從它自己前段的結果接續算，gpufe 是自己從頭算，所以窗口起點的狀態本來就不會完全一樣；比較的是「各自完整流程的結果」。

## 讀數（事先寫死）
- **R1 滑動向量**（判定用）：s(t) = cage 全部節點位移的平均 − C4 終板節點位移的平均（三個分量，mm）。gpufe 的歷程線性內插到 FEBio 的每個輸出時間。
  - R1-終點：窗口最後一個 FEBio 輸出時間的 |s_gpufe − s_FEBio|。
  - R1-全程：窗口內所有 FEBio 輸出時間裡最大的 |s_gpufe − s_FEBio|。
  - 容許值 L = max(5 % × |s_FEBio(終點)|，0.02 mm)。5 % 是計畫的 PI 容差。0.02 mm 是地板，用在 FEBio 幾乎沒滑的設計：分母太小時百分比沒有意義，改看絕對差。0.02 mm 是 cage 網格邊長 0.2 mm 的十分之一，遠小於任何有意義的滑出距離。
- **R2 C3 椎體的自由運動**（報告用，另列判定）：C3 參考點的 x、z 位置，在 FEBio 每個輸出時間的差，除以該分量在窗口內的最大絕對值；容差 5 %。被指定的轉角（thy）不比：它是輸入，比了必過。
- **完成**：算到 t 4.0，每個增量都依停止條件收斂。

## 尺規驗證（七關）
**V1 量綱**：R1 是位移差（mm），問題問的是滑動量差多少（mm），同一種量。R2 是位置差除以位置，無量綱，問的是運動路徑像不像。
**V2 虛無非退化**：對照是 FEBio 三份不同設計／載荷的結果，不是常數。調參檔上 FEBio 的終點滑動量是 0.831 mm。
**V3 虛無形狀**：只有三份，不談分布。分母退化的情形（FEBio 滑動量很小）已用 0.02 mm 地板處理，並且那時只報絕對差、不報百分比。
**V4 可達性**：調參檔上的開發結果是 R1-終點 0.0045 mm（0.54 %）、R1-全程 0.024 mm（終點滑動量的 2.9 %），容許值 0.0415 mm，所以門檻在原理上可達。門檻 5 % 來自計畫（PI 容差），不是由這次的結果定的。
**V5 可比性**：兩邊讀同一份輸入檔。不同處有四個，報告時都要寫：(1) FEBio 從自己的存檔接續，gpufe 從頭算；(2) gpufe 靜態步的接觸圓角 0.005 mm 不是 FEBio 的純罰則（低載荷方塊測試法向力差 209 %，見 gate 1c 的對照列）；(3) 接觸離散方式不同（節點對三角形／面上積分，方塊測試法向力差 3 %）；(4) FEBio 的收斂只看位移與能量（rtol 0），gpufe 另有 0.05 N 的絕對殘差地板。
**V6 複合分數**：不適用（沒有加權和）。
**V7 尺度對比**：已知可偵測的差 = 調參檔上兩種圓角寬度流程的差：終點滑動向量 0.0096 mm 對 0.0045 mm（都對 FEBio）。R1 的差若小於 0.01 mm，不解讀成哪一邊比較準。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 閘門 1：V1 讀檔稽核對三份保留輸入 0 缺陷、0 未知（已跑：`v01_reader_audit_dev_holdout.json`，通過）。
- 閘門 2：對照列。gate 1c 的低載荷窄圓角列通過、寬圓角對照列不通過；gate 1e 的三個負對照都不通過門檻。任何一個反過來，本次作廢。
- 逐份判定：沒算到 t 4.0 → 該份「算不出」。算完且 R1-終點與 R1-全程都 ≤ L → R1 符合。
- 總判定：
  - 三份 R1 都符合，且 R2 都 ≤ 5 % → **通過**（只限 V21a 這一小項）。
  - 三份 R1 都符合，但有 R2 > 5 % → **灰區**：滑動量符合，C3 平移路徑不符；依計畫，成因量化之前 V21 不算過。
  - 任何一份 R1 不符合或算不出 → **不通過**。
- 保留輸入只跑一次。跑完之後若為了改善結果而改程式，這三份就不再是保留輸入，要另選。

## 背景一致性（這個預測要對得上誰）
- `docs/GPUFE_VERIFICATION_PLAN.md` V21：相容。門檻 5 % 照計畫；本次只做「與 FEBio 比」一小項，其他小項照舊欠著。
- `results/gpufe_verify/v2/v20_window_dev_p014_full1.json`：相容。調參檔的開發結果（0.54 %）是預測的依據，不是證據。
- `results/gpufe_verify/gate1c/gate1c_report.json`：待定。方塊測試法向力比 FEBio 高 3 %（與載荷無關），成因未量化；若保留輸入的滑動量差接近 5 %，這是第一個要查的。
- `human_study/DECISIONS.md` 2026-11-06 第 3 項與限制 R04（gpufe 不可用於排名或判定）：相容。本次結果不解除 R04。
- `results/gpufe_verify/v2/GPUFE_V22_CONCLUSION_AUDIT.md`：相容。V22 量的是黏死檔的速度，本次量的是摩擦檔的滑動量，互不取代。

## 事先預測（對錯都記）
- 三份都算到 t 4.0 的機率 60 %（屈曲窗口沒試過；FEBio 在屈曲用了 114 個增量，比伸展難）。
- 算完的每一份 R1 符合的機率 75 %。
- R2 的 x 分量超過 5 % 的機率 70 %（調參檔上 x 在窗口開頭差到 9 %，終點 3 %）。所以最可能的總判定是「灰區」。

## 不可以用來說的話
- 不能說 gpufe「已驗證」或「可用來排名或判定」：R04 維持，V1–V23 還沒全過。
- 不能把 V21a 通過說成 V21 通過。
- 不能拿調參檔 p014 的 0.54 % 當驗證證據。
- 不能報速度比：FEBio 的時間只有窗口（從存檔接續），gpufe 的時間是整個流程，兩者不是同一件事。
- FEBio 滑動量小於 0.4 mm 的設計不報百分比，只報 mm。
- 不能說 gpufe 比 FEBio 準或不準：本次只量兩者的差。

## 輸出
`results/gpufe_verify/v2/v20_window_v21a_p038_ext.json`、`v20_window_v21a_p038_flex.json`、`v20_window_v21a_p026_ext.json`、`logs/v21a_*.log` 與 `.done`、`GPUFE_V21A_CONCLUSION_AUDIT.md`。
