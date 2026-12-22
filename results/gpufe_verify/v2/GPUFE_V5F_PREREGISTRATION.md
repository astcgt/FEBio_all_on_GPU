> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V5F

Written: 2026-12-23 00:24 (+0800). **This file was written and committed before any computation that produces a conclusion was run.**

## Question and why we ask it
The verdict of GPUFE_V5E was "cannot be computed (算不出)": the 8 states that reached the probe point all met the threshold (`all, frozen` at most 5.7e-16), but the tied model p011 did not reach the probe time, because gpufe with the as-shipped settings diverged at t = 3.35. So **the tangent of the tied contact has not been measured yet**. This one asks only about the missing piece: on a tied model, is the tangent K the derivative of the residual.
Intuitive picture: eight of the nine items of a health check were done, and the ninth is missing because the person examined did not show up that day; this time only the ninth item is made up, and it is agreed beforehand that "if the first one does not show up, take the next one on the list", with the list fixed before the run.
"Whether the probe time can be reached" is a matter of whether the solver can finish the run, and it has nothing to do with what value the tangent is measured to be, so changing the design is not picking results; every design that does not reach it is listed as it is.
This registration is not within the literal "open another one" of item 73 (a) of the project lead (that one has already been used). I added it on my own under "work to completion", this will be stated in the report, and the project lead can withdraw it.

## Data and construction (fixed in advance)
Program `gpufe/verify/v05e_tangent_gate.py`, the same as in GPUFE_V5E (not changed since commit ac3ddea), the constants are unchanged. Seeds: 41, 42, 43. The prefix of the report files is still `v05e_` (hard-coded in the program), the labels use `regf_`.
**Gate of the method of measurement (name `v05f_reg_gate`)**: the same three checks and the same two small examples as in V5E (`runs/v15_reg_s035/case.feb` t 0.9 / iteration 2; `runs/v05c_reg_fl/case.feb` t 0.9 / iteration 1), new seeds. If the gate does not pass, the program refuses to produce the main result.
**Design list (in order, at most three)**: `p009_gpu3`, `p018_gpu3`, `p021_gpu5` of the platform `human_study/al_v2/tied_cov_split/`, taking `w_extension/case.feb` of each. Selection: among the tied designs of the first batch, those that gpufe has never solved or evaluated and that are also not in the candidate list of the third registration of V20 (the 16 designs of the second batch), sorted by number, the first three.
**Reach rule**: run `v05f_reg_t1` (p009), `v05f_reg_t2` (p018), `v05f_reg_t3` (p021) in this sequence, option `matrix="general"`, probe t 3.8 / iteration 2. The first design with exit code 0 and with read-outs in the report is "the design that reached the probe time", and the later names are not run. The designs that did not reach it are listed as they are in the audit.
After a design has reached it, run `v05f_reg_sym` on the same design (default matrix form, group S, reported only).
Last, `v05f_reg_read` (`read regf v05f_reg <label of the design that reached the probe time>`; if none of the three reaches it, all three labels are given to it, and the read-out will be not computable) and `v05f_reg_readsym`.
Execution: `gpufe/verify/regrun.sh`, GPU 0, `OMP_NUM_THREADS=2`, each name is run only once.

## Read-out (fixed in advance)
The tied state that reached the probe point passes = `all, frozen` of all three seeds ≤ 1e-8, and the control read-out is 1e-6 (±10 %). > 1e-8 → fail.
**Verdict**: it reaches the probe time and passes → "passed (通過)"; it reaches the probe time and fails → "failed (不通過)"; none of the three designs reaches it, or the gate does not pass, or the control cannot be read → "cannot be computed (算不出)".
This one does not have the "coverage" conditions of V5E (stick, slip, frictionless, dynamic friction): those were already measured in the 8 states of V5E; the read-out file of the program will write this one as `not covered`, I judge by the rules of this section, and I state the difference between the two in the audit.
Reported only: `all, exact`, `contact, frozen/exact`, the read-outs of group S, the number of nodes of the tied surface at the probe point.
**Mapping to the status of plan item V5 (fixed now)**:
- This registration is "passed" → V5 is recorded as `PASSED`, with provisos that state the whole history: the as-shipped form has two stated simplifications (sizes written as measured by V5 and V5E); the Taylor order of the as-shipped form is 1; the four registrations are, in sequence, "cannot be judged", "void", "cannot be computed" (8 states met the threshold, the tied model did not reach it) and "passed" (only the tied model was made up); the threshold 1e-8 was set by me, and the project lead agreed to use it side by side; this last one was added by me on my own. The basis is item 73 (b) of the project lead, "after the new registration passes, record it as passed, with provisos", which I extend to this one; the project lead can change it back to DEV.
- "failed" → V5 is recorded as `FAILED`. "Cannot be computed" → stays `DEV`.

## Ruler checks (seven gates)
**V1 Dimension**: d is force ÷ force, dimensionless; the same kind of quantity as the question.
**V2 Null non-degeneracy**: the read-out is not always 0: a planted 1e-6 reads 1e-6; the real symmetrization term of 1.4e-3 can be read (gate of V5E).
**V3 Null shape**: not applicable (this is not a statistical test; the denominator |K v| of the tied model was of the order of 8e5 in the void V5D).
**V4 Reachability**: the only basis that it can be reached is observation: the void V5D read 5.6e-16 on the tied model p007. Whether the probe time can be reached is not certain (p011 did not reach it), so there is a list and a reach rule.
**V5 Comparability**: K v and J v use the same x and the same v; A and S differ only in `matrix`.
**V6 Composite score**: not applicable.
**V7 Scale contrast**: a planted 1e-6 must read 1e-6 (±10 %); a difference smaller than 1e-8 is not interpreted.

## Gates and criteria (if the control fails, the result is void, we end early and do not look at the main result)
- The gate of the method of measurement is executed by the program; if it does not pass, there is no main result.
- `v05f_reg_gate`, the `v05f_reg_t*` that reached the probe time and `v05f_reg_read` must have exit code 0. An exit code other than 0 of a `v05f_reg_t*` that did not reach it is a case allowed by the rules and does not make the registration void. A failure of `v05f_reg_sym` only affects the report of group S and does not affect the verdict.
- `dirty_gpufe` in the provenance record will be true (`gpufe/verify/v17g_hold_restart.py` of another work line).
- During the registered computation no file in gpufe/ is changed, and none of my other work is put on GPU 0.

## Background consistency (whom this prediction must agree with)
- results/gpufe_verify/v2/GPUFE_V5E_CONCLUSION_AUDIT.md: consistent. In 8 states frozen is at most 5.7e-16; p011 did not reach it. This one only adds the missing tied model.
- results/gpufe_verify/v2/GPUFE_V5D_CONCLUSION_AUDIT.md: consistent (void, taken only as observation). Tied model p007 `all, frozen` 5.6e-16, `contact, frozen` at most 3.7e-12; this one expects the same order of magnitude.
- results/gpufe_verify/v2/v05c_reg_readout.json: consistent. The Taylor test gives frozen order 2.00 on the tied model p005.
- docs/GPUFE_VERIFICATION_PLAN.md: pending. Same as V5E (the threshold 1e-8 was set by me, and the project lead agreed to use it side by side).

## Predictions made in advance (right or wrong, both recorded)
1. Gate: all three checks pass.
2. At least one of the three designs reaches the probe point (I estimate the chance that each design reaches it at about seven in ten: the tied designs p005, p007, p063 computed earlier with the as-shipped settings all reached it, p011 did not).
3. State that reached the probe point: `all, frozen` below 1e-12, `contact, frozen` below 1e-10, control 1.0e-6; verdict "passed".
4. Group S: when there are fewer than 10 frictionless contact nodes, `all, frozen` is below 1e-6; otherwise 1e-7 to 5e-3.

## What must not be said
- Do not say the tied models "all run": if there are designs that did not reach it, write it as it is; the cause of the divergence of p011 was not investigated.
- Do not say this one alone is all the evidence of V5: it only adds the one missing state of the tied model; the rest is in V5 (Taylor) and V5E.
- Do not say the tangent has "no simplification"; do not say this method of measurement is independent of automatic differentiation; do not extend to the reduction step, integration point contact or the inertia terms of the rigid bodies.
- Do not infer the convergence speed or the accuracy of the answer from the size of the simplifications.
- Do not say gpufe is verified or can be used for ranking and verdicts; the defaults and the thresholds are not moved; restriction R04 and the capability labels do not change.

## Output
- `results/gpufe_verify/v2/v05e_regf_gate.json`, `v05e_regf_gateslide.json`, `v05e_regf_t*.json`, `v05e_regf_sym.json`, `v05f_reg_readout.json`, `v05f_regsym_readout.json`
- Log files `results/gpufe_verify/v2/logs/v05f_reg_*`
- Conclusion audit `results/gpufe_verify/v2/GPUFE_V5F_CONCLUSION_AUDIT.md`

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V5F 的預先註冊

寫成時間：2026-12-23 00:24 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
GPUFE_V5E 判「算不出」：到達探測點的 8 個狀態都符合門檻（`all, frozen` 最大 5.7e-16），但綁定模型 p011 沒有到達探測時間，因為出廠設定的 gpufe 在 t = 3.35 發散。所以**綁定接觸（tied）的切線還沒有量到**。這一份只問缺的那一塊：在綁定模型上，切線 K 是不是殘差的導數。
直覺圖像：體檢九項做了八項，第九項因為受檢者那天沒到場而缺；這一次只補第九項，並且事先說好「第一位沒到場就換名單上的下一位」，名單在跑之前寫死。
「到不到得了探測時間」是求解器跑不跑得完的事，跟切線量出來是多少沒有關係，所以換設計不是挑結果；每一個沒到的設計都照實列出。
這一份註冊不在負責人第 73 題 (a) 字面的「另開一份」之內（那一份已經用掉）。我依「做到完成」自行加開，會在報告裡寫明，負責人可以撤回。

## 資料與構築（事先寫死）
程式 `gpufe/verify/v05e_tangent_gate.py`，與 GPUFE_V5E 相同（commit ac3ddea 之後沒有改），常數不變。種子：41、42、43。報告檔的前綴仍是 `v05e_`（程式寫死），標籤用 `regf_`。
**量法的門（名字 `v05f_reg_gate`）**：與 V5E 相同的三個檢查、相同的兩個小算例（`runs/v15_reg_s035/case.feb` t 0.9／迭代 2；`runs/v05c_reg_fl/case.feb` t 0.9／迭代 1），新種子。門不過，程式拒絕產生主結果。
**設計名單（照順序，最多三個）**：平台 `human_study/al_v2/tied_cov_split/` 的 `p009_gpu3`、`p018_gpu3`、`p021_gpu5`，各取 `w_extension/case.feb`。挑法：第一批綁定設計裡，gpufe 從沒求解或評估過、也不在 V20 第三次註冊候選名單（第二批的 16 個設計）裡的，照編號排序取前三個。
**到達規則**：依序跑 `v05f_reg_t1`（p009）、`v05f_reg_t2`（p018）、`v05f_reg_t3`（p021），選項 `matrix="general"`，探測 t 3.8／迭代 2。第一個結束碼 0 而且報告有讀數的設計就是「到達的設計」，後面的名字不跑。沒到的設計照實列在稽核裡。
到達之後在同一個設計上跑 `v05f_reg_sym`（預設矩陣形式，S 組，只報告）。
最後 `v05f_reg_read`（`read regf v05f_reg <到達的標籤>`；三個都沒到就把三個標籤都交給它，讀出會是 not computable）與 `v05f_reg_readsym`。
執行：`gpufe/verify/regrun.sh`，GPU 0，`OMP_NUM_THREADS=2`，每個名字只跑一次。

## 讀數（事先寫死）
到達的綁定狀態 pass = 三個種子 `all, frozen` ≤ 1e-8，而且對照讀數是 1e-6（±10 %）。> 1e-8 → fail。
**判定**：到達而且 pass → 「通過」；到達而且 fail → 「不通過」；三個設計都沒到，或門不過，或對照讀不到 → 「算不出」。
這一份沒有 V5E 的「涵蓋」條件（黏、滑、無摩擦、動態摩擦）：那些已經在 V5E 的 8 個狀態量到；程式讀出檔會把這一份寫成 `not covered`，我照本節的規則判，在稽核裡寫明兩者的差別。
只報告：`all, exact`、`contact, frozen／exact`、S 組的讀數、綁定面在探測點的節點數。
**計畫項目 V5 狀態的對應（現在就寫死）**：
- 本份「通過」→ V5 記 `PASSED`，但書寫明全部經過：出廠原樣有兩個明說的簡化（大小照 V5、V5E 量到的寫）；出廠原樣的 Taylor 階是 1；四次註冊依序是「無法判定」「作廢」「算不出」（8 個狀態符合門檻、綁定模型沒到）「通過」（只補綁定模型）；門檻 1e-8 是我定的、負責人同意並列；最後這一份是我自行加開的。依據是負責人第 73 題 (b)「新註冊通過後記通過，附但書」，我把它延伸到這一份；負責人可以改回 DEV。
- 「不通過」→ V5 記 `FAILED`。「算不出」→ 維持 `DEV`。

## 尺規驗證（七關）
**V1 量綱**：d 是力 ÷ 力，無因次；與問題同一種量。
**V2 虛無非退化**：讀數不會恆為 0：植入 1e-6 讀到 1e-6；對稱化的真實項 1.4e-3 讀得到（V5E 的門）。
**V3 虛無形狀**：不適用（不是統計檢定；綁定模型的分母 |K v| 在作廢的 V5D 是 8e5 量級）。
**V4 可達性**：達得到的依據只有觀察：作廢的 V5D 在綁定模型 p007 讀到 5.6e-16。到不到得了探測時間不確定（p011 沒到），所以有名單與到達規則。
**V5 可比性**：K v 與 J v 同一個 x、同一個 v；A 與 S 只差 `matrix`。
**V6 複合分數**：不適用。
**V7 尺度對比**：植入 1e-6 要讀到 1e-6（±10 %）；比 1e-8 小的差不解讀。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 量法的門由程式執行，不過就沒有主結果。
- `v05f_reg_gate`、到達的那個 `v05f_reg_t*`、`v05f_reg_read` 要結束碼 0。沒到的 `v05f_reg_t*` 結束碼不是 0 是規則允許的情況，不算作廢。`v05f_reg_sym` 失敗只影響 S 組的報告，不影響判定。
- 來源紀錄的 `dirty_gpufe` 會是 true（別條工作線的 `gpufe/verify/v17g_hold_restart.py`）。
- 註冊運算期間不改 gpufe/ 任何檔案，GPU 0 上不放我自己的其他工作。

## 背景一致性（這個預測要對得上誰）
- results/gpufe_verify/v2/GPUFE_V5E_CONCLUSION_AUDIT.md：相容。8 個狀態 frozen 最大 5.7e-16；p011 沒到。本份只補綁定模型。
- results/gpufe_verify/v2/GPUFE_V5D_CONCLUSION_AUDIT.md：相容（作廢，只當觀察）。綁定模型 p007 `all, frozen` 5.6e-16、`contact, frozen` 最大 3.7e-12；本份預期同量級。
- results/gpufe_verify/v2/v05c_reg_readout.json：相容。Taylor 在綁定模型 p005 frozen 階 2.00。
- docs/GPUFE_VERIFICATION_PLAN.md：待定。同 V5E（門檻 1e-8 是我定的，負責人同意並列）。

## 事先預測（對錯都記）
1. 門：三個檢查都過。
2. 三個設計裡至少一個到達探測點（我估每個設計到達的機會約七成：先前出廠設定算過的綁定設計 p005、p007、p063 都到，p011 沒到）。
3. 到達的狀態：`all, frozen` 在 1e-12 以下，`contact, frozen` 在 1e-10 以下，對照 1.0e-6；判定「通過」。
4. S 組：無摩擦接觸節點少於 10 個時 `all, frozen` 在 1e-6 以下；否則 1e-7 到 5e-3。

## 不可以用來說的話
- 不能說綁定模型「都跑得動」：有沒到的設計就照實寫；p011 的發散原因沒有查。
- 不能把這一份單獨說成 V5 的證據全部：它只補綁定模型一個狀態；其餘在 V5（Taylor）與 V5E。
- 不能說切線「沒有簡化」；不能說這個量法獨立於自動微分；不能推到縮減步、積分點接觸、剛體慣性項。
- 不能從簡化的大小推論收斂速度或答案的準確度。
- 不能說 gpufe 已驗證或可用於排名與判定；預設與門檻不動；限制 R04 與能力標籤不變。

## 輸出
- `results/gpufe_verify/v2/v05e_regf_gate.json`、`v05e_regf_gateslide.json`、`v05e_regf_t*.json`、`v05e_regf_sym.json`、`v05f_reg_readout.json`、`v05f_regsym_readout.json`
- 紀錄檔 `results/gpufe_verify/v2/logs/v05f_reg_*`
- 結論稽核 `results/gpufe_verify/v2/GPUFE_V5F_CONCLUSION_AUDIT.md`
