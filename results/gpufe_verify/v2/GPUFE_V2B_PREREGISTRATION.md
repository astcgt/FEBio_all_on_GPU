> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V2B

Written: 2026-12-14 15:41 (+0800). **This file was written and committed before any computation that produces a conclusion was run.**

## Question and why we ask it
V2b of the verification plan (`docs/GPUFE_VERIFICATION_PLAN.md`): "same contact resultant". In the same deformed state, how much does the force computed by the contact formulation of our own GPU solver gpufe differ from the force FEBio reports itself? The threshold of the plan is ≤ 5 % (a tolerance set by the PI, not to be changed).

Picture: two people measure the same sponge under pressure. Never mind who pressed the sponge into that shape. Give both people the same "pressed-down shape" and ask whether the total force they compute, and the place where the force acts, are the same. This question tests the formulation only. It does not test the solving.

Why now: the second registration of V20 did not pass (通過). While we looked for the cause, we found that gpufe computes contact at the "corner points of the face", and FEBio computes it at the "integration points inside the face". After that, gpufe got two options (both off by default). The plan says for V10: "quantified by V2b, and the Gauss formulation is ported only if a threshold is exceeded". The options now exist, so V2b must be measured formally once: how much each of the three methods differs.

Three methods (all use the FEBio penalty form `auto_penalty_modulus='febio'`, penalty rounding width 1e-5 mm, which is the value used in the window runs):
- `nodes`: compute at the nodes of the slave surface (solver default).
- `gauss_master`: compute at the integration points of the slave surface, with the thrust along the normal of the master surface (`contact_points="gauss"`).
- `gauss_slave`: compute at the integration points of the slave surface, with the thrust along the normal of the slave surface itself, the way FEBio does it (add `contact_normal="slave"`).

The three methods are judged separately. Whether "passes only when an option is on" counts as passing V2b is the PI's decision (precedent: V7 of pending item 52). I will list it as a separate question and will not record it as a pass myself.

Differences from the text of the plan (a reason for each):
1. The plan says "FEBio reruns with rtol > 0". This time there is no rerun. Reason: we compare the contact forces of both sides on "the same displacement field". Both numbers are determined only by that displacement field. Whether FEBio converged to equilibrium does not affect this comparison.
2. The plan says "per interface". This time we judge only the two sliding interfaces of the cage upper and lower surfaces against the endplates. The other two kinds of interface cannot be judged. We only record them and do not judge them:
   - Tied interface: the FEBio output file has no force for it. It can be seen only indirectly (whether the gpufe sliding force plus the tied force add up to near zero in the FEBio state).
   - Facet joint: FEBio uses the augmented Lagrangian, the multipliers are not in the output file, and the force cannot be rebuilt from the same state.
   So even if this passes, it is only a part of V2b. The rest stays unverified.

## Data and construction (fixed in advance)
- FEBio data (read-only, not rerun): platform `human_study/al_v2/tied_cov_split/<design>/` (the coverage set of the tied class). For each design we use the t 2.0 state of the parent run (the moment the tie forms, used only for the item that is not judged) and the output files of the two restart windows `w_flexion` and `w_extension`.
- Eligible designs (we look only at whether files exist, never at any value): designs gpufe has not touched (excluding p000 p010 p012 p037 p039 p046 p121 p131 p137), and for which the parent run and both windows have `case.xplt` and `case.feb`. There are 34 of them.
- Selection: sort the eligible designs by number and take 1 of every 3 starting from the first. This gives 12: p005 p016 p020 p030 p034 p044 p080 p090 p098 p106 p119 p141 (folders p005_gpu5 p016_gpu5 p020_gpu3 p030_gpu5 p034_gpu5 p044_gpu5 p080_gpu6 p090_gpu6 p098_gpu6 p106_gpu6 p119_gpu6 p141_gpu6). We do not touch the other 22 this time. They are kept for a possible registration after V20.
- States: all states with t ≥ 3.5 in the output file of each window (the t 3.5 repeated in a restart file counts only once).
- Program: `gpufe/verify/v02b_contact_resultant.py <parent run folder> <window> <name>`. It feeds the FEBio displacement field into gpufe and computes each of the three methods once. For each state and each face:
  - F_g: the resultant force (N, three components) that the gpufe sliding contact formulation exerts on the cage face nodes.
  - F_f: the `contact force` (net contact force of the face) that FEBio outputs for that face.
  - M_g, M_f: the resultant moment about the face centre c. On the FEBio side we use the `contact traction` of each facet times the facet area, placed at the facet centre.
  - e_F = |F_g − F_f| ÷ |F_f|; e_M = |M_g − M_f| ÷ max(|M_f|, |F_f|·r_g). r_g is the radius of gyration of the area about the face centre (about 5 mm). The denominator uses max so that it does not degenerate when the resultant passes exactly through the face centre and |M_f| is close to zero. In that case e_M means "the pressure centre is off by this percentage of r_g".
- Control (sensitivity): the development window p131 extension (`tied_cov_split/p131_gpu6`, a hard-face design), with the same program, name `v2b_ctl_p131_extension`.
- Execution: `gpufe/verify/v02b_lane.sh` (through `regrun.sh`, each name run only once: `v2b_ctl_p131_extension`, `v2b_<design>_<window>` 24 in total, `v2b_read`). GPU 0, one at a time. A name that was interrupted is not rerun, and that window is recorded as missing.
- The program and this file are in the same commit. When it runs, `gpufe/` must equal HEAD (`regrun.sh` blocks it otherwise).

## Read-out (fixed in advance)
The read-out program is `gpufe/verify/v02b_read.py v2b v2b_ctl_p131_extension <12 designs>`, and it is the only judge. The constants are written at the top of the program:
- Unit: one face of one window of one design, 12 × 2 × 2 = 48 units in total.
- Counted states: |F_f| ≥ 5 N, and the read-in self-consistency check (the sum of facet traction times area, against the FEBio `contact force`, relative difference) ≤ 0.01.
- Counted units: at least 6 counted states.
- Verdict for each method:
  - "pass (通過)": for all counted states of all counted units, e_F ≤ 0.05 and e_M ≤ 0.05.
  - "fail (不通過)": any one exceeds.
  - "not computable (算不出)": a report is missing, a gate does not pass, the control does not pass, or the counted units are fewer than 80 % of 48 (fewer than 39).
- Also recorded, not part of the verdict: the largest e_F and e_M of each method and where they are; the units that were not counted; the forces of the facet joints on both sides; the resultant of tied plus sliding (the cage imbalance).

## Ruler checks (seven gates)
This is not a statistical test. Each cell is one definite number against one fixed line.

**V1 Dimension**: the question asks about the contact resultant force and moment. What is read is the resultant force (N against N) and the resultant moment (N·mm against N·mm), and the ratio is dimensionless. The second denominator of e_M, |F_f|·r_g, is also in N·mm. The same kind of quantity.
**V2 Null non-degeneracy**: there is no null distribution. The control is "can this program see a wrong formulation". During development `nodes` on hard-face designs had e_F from 0.08 to 0.70 (p137 flexion, report `v02b_dev_p137_flexion.json`). It is neither constant nor zero.
**V3 Null shape**: not applicable (there is no distribution). Handling of a degenerate denominator: e_F excludes states with small force by the 5 N floor; the denominator of e_M is max(|M_f|, |F_f|·r_g), which does not get close to zero.
**V4 Reachability**: reachable. Development window p137 flexion: `gauss_master` has a largest e_F of 0.017 and a largest e_M of 0.008; `gauss_slave` has 0.012 and 0.007. The 5 % threshold was set by the PI in the plan and is not defined by this result.
**V5 Comparability**: both sides use the same displacement field, the same face and the same face centre. Only the formulation differs. The FEBio moment is approximated at the facet centres (the distribution inside a facet is not seen), and the error is of second order in the facet size. The read-in self-consistency check was 6e-5 to 7e-4 during development, more than 70 times smaller than the threshold.
**V6 Composite score**: not applicable (there is no weighted sum; force and moment each go against the threshold).
**V7 Scale contrast**: a known detectable effect: `nodes` on hard-face and mixed-face designs has a force difference of 15 % to 145 % (development: p131, p121, the table in the V20 section of `results/gpufe_verify/VERIFICATION.md`). The 5 % threshold is one third to one twenty-ninth of it. If a difference is smaller than the level of the read-in self-consistency error (0.001), we can only say "no difference seen". We cannot say "exactly the same".

## Gates and criteria (if the control fails, the result is void, we end early and do not look at the main result)
- Gate 1 (construction): in each report, the slave node set of that one gpufe contact equals the node set of that FEBio face (three methods × two faces, all 6 items correct). If it fails, all three methods are "not computable".
- Gate 2 (control, sensitivity): in the control report, `nodes` has at least one counted state with e_F > 0.05. If it fails, all three methods are "not computable" (this means the program cannot see a known difference).
- Gate 3 (completeness): all 24 reports are present. Any missing report gives "not computable".
- Criteria: see "Read-out". The threshold 0.05, the floor 5 N, 0.01, 6 states and 80 % will not be changed after we see the results.

## Background consistency (whom this prediction must agree with)
- results/gpufe_verify/VERIFICATION.md (section V20, force table on FEBio states): consistent. The table says `nodes` differs a lot on hard faces and the integration-point methods differ by less than 0.3 N. This time we measure the same thing formally, with designs not seen before and with moments added.
- docs/GPUFE_VERIFICATION_PLAN.md (rows V2b and V10): consistent. The plan wrote in advance that the nodal and Gauss formulations and the normal difference would cause differences. This time we measure how large it is.
- results/gpufe_verify/v2/GPUFE_V20B_CONCLUSION_AUDIT.md (second registration of V20, fail): consistent. That one compared the verdict read-outs after solving. This one compares the formulation on the same state. Today's development already saw that "the formulation agrees on the FEBio state" does not mean "the read-outs agree", so the result of this registration cannot be used to change the verdict of V20.
- results/gpufe_verify/v2/v02b_dev_p137_flexion.json (the development trial run of this program): consistent, and it is the basis of the prediction.

## Predictions made in advance (right or wrong, both recorded)
- `nodes`: fail (95 % confidence). On hard-face designs e_F will reach 0.3 or more.
- `gauss_master`: pass (75 % confidence). The most likely way to fail: for some design the normals of the two faces differ a lot, and e_F or e_M exceeds 0.05.
- `gauss_slave`: pass (85 % confidence). The largest e_F is below 0.02.
- 44 or more counted units (70 % confidence). During flexion the lower surface, and during extension one of the faces, may have a force below 5 N, so the whole unit is not counted.

## What must not be said
- Do not say "the gpufe contact is the same as FEBio". We test only two sliding interfaces, only without friction, and only window states of the tied class. The tied interface, the facet joint and friction are not tested.
- Do not say "so the verdict read-outs computed by gpufe will be the same as FEBio". Today's development already saw the opposite case (the formulation agrees, and the read-out still differs by 4 % to 8 %). The verdict of V20 does not change because of this.
- Do not say "V2b passes". Even if a method passes, it is only a part of V2b of the plan, and for a pass of a method other than the default, the PI decides whether it counts.
- Do not use this to lift restriction R04 or to change a capability label.
- Do not say the default method (`nodes`) is "wrong". It is another way of discretising, and on soft-face designs it is close to FEBio. This time we measure only how much it differs from FEBio on the same state.

## Output
- `results/gpufe_verify/v2/v02b_v2b_<design>_<window>.json` (24 files), `v02b_v2b_ctl_p131_extension.json`, `v02b_v2b_readout.json`.
- Run logs `results/gpufe_verify/v2/logs/v2b_*` (not in the repository).
- Conclusion audit `results/gpufe_verify/v2/GPUFE_V2B_CONCLUSION_AUDIT.md` (written after the run, and `postflight --check` must pass).

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V2B 的預先註冊

寫成時間：2026-12-14 15:41 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
驗證計畫（`docs/GPUFE_VERIFICATION_PLAN.md`）的 V2b：「接觸合力相同」。同一個變形狀態下，自製 GPU 求解器 gpufe 的接觸公式算出來的力，跟 FEBio 自己報的力，差多少。計畫的門檻是 ≤ 5 %（負責人定的容差，不動）。

圖像：兩個人量同一塊被壓住的海綿。先不管誰把海綿壓成什麼樣子；把同一張「壓下去的形狀」交給兩個人，問他們算出來的總力與力的作用位置一不一樣。這一題只考公式，不考求解。

為什麼現在做：V20 的第二次註冊沒過，查原因時發現 gpufe 的接觸在「面的角點」算，FEBio 在「面裡面的積分點」算。之後 gpufe 加了兩個選項（預設都不動）。計畫的 V10 寫「由 V2b 定量，超標才移植 Gauss 式」。現在選項已經有了，V2b 要正式量一次：三種算法各差多少。

三種算法（都用 FEBio 的罰則形式 `auto_penalty_modulus='febio'`，罰則圓角寬度 1e-5 mm，就是窗口運算用的值）：
- `nodes`：在從面的節點算（求解器預設）。
- `gauss_master`：在從面的積分點算，推力沿主面的法線（`contact_points="gauss"`）。
- `gauss_slave`：在從面的積分點算，推力沿從面自己的法線，FEBio 的做法（再加 `contact_normal="slave"`）。

三種算法分開判。「選項打開才過」算不算 V2b 通過，是負責人的決定（前例：待決第 52 題的 V7），我會另列一題問，不自己記成通過。

與計畫條文的差別（每一條寫理由）：
1. 計畫寫「FEBio 用 rtol > 0 重跑」。這一次不重跑。理由：比的是「同一份位移場」上兩邊的接觸力。兩邊的數字都只由那份位移場決定，FEBio 有沒有收斂到平衡不影響這個比較。
2. 計畫寫「每介面」。這一次只判籠子上、下表面對終板的兩個滑動介面。另外兩種介面判不了，只記錄、不判：
   - 黏死介面：FEBio 的輸出檔沒有它的力。只能間接看（gpufe 的滑動力加黏死力在 FEBio 的狀態上合起來是否接近零）。
   - 小面關節：FEBio 用增廣拉格朗日，乘子不在輸出檔裡，同一個狀態重建不出它的力。
   所以這一次就算通過，也只是 V2b 的一部分；其餘部分維持未驗。

## 資料與構築（事先寫死）
- FEBio 資料（唯讀，不重跑）：平台 `human_study/al_v2/tied_cov_split/<設計>/`（黏死類別的涵蓋集）。每個設計用母運算的 t 2.0 狀態（黏死形成的時刻，只給不判的那一項用）和兩個重啟窗口 `w_flexion`、`w_extension` 的輸出檔。
- 合格設計（只看檔案在不在，不看任何數值）：gpufe 沒碰過的設計（排除 p000 p010 p012 p037 p039 p046 p121 p131 p137），而且母運算與兩個窗口的 `case.xplt`、`case.feb` 都在。共 34 個。
- 選法：合格設計依編號排序，從第一個起每 3 個取 1 個。得 12 個：p005 p016 p020 p030 p034 p044 p080 p090 p098 p106 p119 p141（資料夾 p005_gpu5 p016_gpu5 p020_gpu3 p030_gpu5 p034_gpu5 p044_gpu5 p080_gpu6 p090_gpu6 p098_gpu6 p106_gpu6 p119_gpu6 p141_gpu6）。其餘 22 個這一次不碰，留給 V20 之後可能的註冊。
- 狀態：每個窗口輸出檔裡 t ≥ 3.5 的全部狀態（重啟檔重複的 t 3.5 只算一次）。
- 程式：`gpufe/verify/v02b_contact_resultant.py <母運算資料夾> <窗口> <名稱>`。把 FEBio 的位移場灌進 gpufe，三種算法各算一次。每個狀態、每個面：
  - F_g：gpufe 滑動接觸公式作用在籠面節點上的合力（N，三個分量）。
  - F_f：FEBio 輸出的該面 `contact force`（面的淨接觸力）。
  - M_g、M_f：對面心 c 的合力矩。FEBio 那邊用每個小面的 `contact traction` 乘小面面積，放在小面中心。
  - e_F = |F_g − F_f| ÷ |F_f|；e_M = |M_g − M_f| ÷ max(|M_f|, |F_f|·r_g)。r_g 是面積對面心的迴轉半徑（約 5 mm）。分母用 max 是為了合力剛好通過面心、|M_f| 接近零的時候不退化；這時 e_M 的意思是「壓力中心偏了 r_g 的百分之幾」。
- 對照（靈敏度）：開發窗口 p131 後伸（`tied_cov_split/p131_gpu6`，硬面設計），同一支程式、名稱 `v2b_ctl_p131_extension`。
- 執行：`gpufe/verify/v02b_lane.sh`（經 `regrun.sh`，每個名稱只跑一次：`v2b_ctl_p131_extension`、`v2b_<設計>_<窗口>` 共 24 個、`v2b_read`）。GPU 0，一次一條。中斷的名稱不重跑，該窗口記為缺。
- 程式與本檔同一個 commit；跑的時候 `gpufe/` 必須等於 HEAD（`regrun.sh` 會擋）。

## 讀數（事先寫死）
讀數程式 `gpufe/verify/v02b_read.py v2b v2b_ctl_p131_extension <12 個設計>`，它是唯一的裁判。常數寫在程式開頭：
- 單位：一個設計的一個窗口的一個面，共 12 × 2 × 2 = 48 個單位。
- 計入的狀態：|F_f| ≥ 5 N，而且讀檔自洽檢查（小面牽引力乘面積的總和，對 FEBio 的 `contact force`，相對差）≤ 0.01。
- 計入的單位：至少有 6 個計入的狀態。
- 每種算法的判定：
  - 「通過」：所有計入單位的所有計入狀態，e_F ≤ 0.05 而且 e_M ≤ 0.05。
  - 「不通過」：有任何一個超過。
  - 「算不出」：有報告缺、閘門不過、對照不過，或計入的單位少於 48 的 80 %（少於 39 個）。
- 另外記錄、不進判定：每種算法最大的 e_F、e_M 與它在哪裡；沒計入的單位；小面關節兩邊的力；黏死加滑動的合力（籠子不平衡量）。

## 尺規驗證（七關）
不是統計檢定；每一格是一個確定的數字對一條固定的線。

**V1 量綱**：問題問的是接觸合力與合力矩，讀的就是合力（N 對 N）與合力矩（N·mm 對 N·mm），相除後無因次。e_M 的第二個分母 |F_f|·r_g 也是 N·mm。同一種量。
**V2 虛無非退化**：沒有虛無分布。對照是「這支程式看得出錯的公式嗎」：開發時 `nodes` 在硬面設計上 e_F 是 0.08 到 0.70（p137 前屈，報告 `v02b_dev_p137_flexion.json`），不是常數，也不是零。
**V3 虛無形狀**：不適用（沒有分布）。分母退化的處理：e_F 用 5 N 的下限把小力的狀態排除；e_M 的分母取 max(|M_f|, |F_f|·r_g)，不會接近零。
**V4 可達性**：可達。開發窗口 p137 前屈：`gauss_master` 的 e_F 最大 0.017、e_M 最大 0.008；`gauss_slave` 最大 0.012、0.007。門檻 5 % 是計畫裡負責人定的，不由這次的結果界定。
**V5 可比性**：兩邊用同一份位移場、同一個面、同一個面心。不同的只有公式。FEBio 那邊的力矩是用小面中心近似的（小面內的分布看不到），誤差是小面尺寸的二次項；讀檔自洽檢查在開發時是 6e-5 到 7e-4，比門檻小 70 倍以上。
**V6 複合分數**：不適用（沒有加權和；力與力矩各自對門檻）。
**V7 尺度對比**：已知可偵測的效應：`nodes` 在硬面與混合面設計上，力差 15 % 到 145 %（開發：p131、p121，`results/gpufe_verify/VERIFICATION.md` V20 一節的表）。門檻 5 % 是它的三分之一到二十九分之一。差距若小於讀檔自洽誤差（0.001）的等級，只能說「看不出差別」，不能說「完全相同」。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 閘門 1（建構）：每份報告裡，gpufe 那一個接觸的從面節點集合，等於 FEBio 那個面的節點集合（三種算法 × 兩個面，6 項全對）。不過 → 三種算法都「算不出」。
- 閘門 2（對照，靈敏度）：對照報告裡 `nodes` 至少有一個計入的狀態 e_F > 0.05。不過 → 三種算法都「算不出」（表示這支程式看不出已知的差）。
- 閘門 3（完整）：24 份報告都在。缺任何一份 → 「算不出」。
- 判準：見「讀數」。門檻 0.05、下限 5 N、0.01、6 個狀態、80 % 都不會在看到結果之後改。

## 背景一致性（這個預測要對得上誰）
- results/gpufe_verify/VERIFICATION.md（V20 一節，FEBio 狀態上的力表）：相容。那張表說 `nodes` 在硬面差很多、積分點算法差 0.3 N 以內；這一次用沒看過的設計、加上力矩，正式量同一件事。
- docs/GPUFE_VERIFICATION_PLAN.md（V2b、V10 兩列）：相容。計畫事先寫了節點式與 Gauss 式、法向差會造成差異；這一次量它的大小。
- results/gpufe_verify/v2/GPUFE_V20B_CONCLUSION_AUDIT.md（V20 第二次註冊，不通過）：相容。那一次比的是求解之後的判定讀數；這一次比的是同一狀態上的公式。今天的開發已經看到「公式在 FEBio 狀態上一致」不代表「讀數一致」，所以這一次的結果不能拿去改 V20 的判定。
- results/gpufe_verify/v2/v02b_dev_p137_flexion.json（本程式的開發試跑）：相容，是預測的依據。

## 事先預測（對錯都記）
- `nodes`：不通過（把握 95 %）。硬面設計的 e_F 會到 0.3 以上。
- `gauss_master`：通過（把握 75 %）。最可能不過的方式：某個設計兩面法線差得多，e_F 或 e_M 超過 0.05。
- `gauss_slave`：通過（把握 85 %）。最大 e_F 在 0.02 以下。
- 計入的單位 44 個以上（把握 70 %）；前屈時下表面、後伸時某一面的力可能低於 5 N 而整個單位不計入。

## 不可以用來說的話
- 不能說「gpufe 的接觸跟 FEBio 一樣」：只考兩個滑動介面、只考無摩擦、只考黏死類別的窗口狀態。黏死介面、小面關節、摩擦都沒考。
- 不能說「所以 gpufe 算出來的判定讀數會跟 FEBio 一樣」：今天的開發已經看到相反的例子（公式一致，讀數還是差 4 % 到 8 %）。V20 的判定不因這一次而改。
- 不能說「V2b 通過」：就算有算法通過，也只是計畫 V2b 的一部分，而且預設算法以外的通過要負責人決定算不算。
- 不能拿來解除限制 R04 或改能力標籤。
- 不能說預設算法（`nodes`）「錯」：它是另一種離散方式，在軟面設計上與 FEBio 接近；這一次只量它在同一狀態上與 FEBio 差多少。

## 輸出
- `results/gpufe_verify/v2/v02b_v2b_<設計>_<窗口>.json`（24 份）、`v02b_v2b_ctl_p131_extension.json`、`v02b_v2b_readout.json`。
- 執行紀錄 `results/gpufe_verify/v2/logs/v2b_*`（不進版本庫）。
- 結論稽核 `results/gpufe_verify/v2/GPUFE_V2B_CONCLUSION_AUDIT.md`（跑完之後寫，`postflight --check` 要過）。
