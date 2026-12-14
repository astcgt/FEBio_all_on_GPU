> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# Pre-registration of GPUFE_V19S

Written: 2026-12-14 02:52 (+0800). **This file was written and committed before any computation that produces a conclusion was run.**

## Question and why we ask it
In the first registration of V19 (`GPUFE_V19_PREREGISTRATION.md`), the item "switching on the plot-file output does not change the computation" used this method: compute the same input twice, once with output on and once with output off, and the two runs must agree to 1e-9. Both cases failed (1.2e-4 mm, 0.003 mm). A later check found that two runs that both have the output off differ by just as much (2.5e-6 to 4.8e-4 mm). So that method cannot separate "the difference caused by the output" from "the difference that the solver itself has in every run". It did not answer the original question. The verdict of that run (fail) stays as recorded and is not rewritten.
This time we measure the property itself:
- Question: after every call of the output program (`xplt_write.Plot.add()`), is the solver state **bit-for-bit identical** to the state before the call?
Analogy: we want to know whether taking a photo knocks the model out of place. Last time we built one model with photo and one without, and compared them, but two models are never exactly the same anyway. This time we measure all dimensions once before and once after the photo on the same model.
To compute the "simple mean of the stress at the integration points", the output program temporarily changes the integration-point weights and volumes of the element groups, and puts them back after the computation. If they are not put back, the later computation would use wrong weights. This is the error we want to catch.

## Data and construction (fixed in advance)
- Code: `gpufe/` at commit `9379668` (`verify/statefp.py`, the run option `plot=2` of `verify/v20_window.py`, the `state` mode of `verify/v19_plot.py`; `xplt_write.py` is not changed). Each command is run once through `gpufe/verify/regrun.sh`, GPU 0, 2 CPU threads. FEBio is not run.
- Two cases, the same as C of the first registration of V19 (development used only the last part of the p014 extension window):
  - T: `human_study/al_v2/physio_fix/p063_gpu3` (tied, full run, six directions).
  - F1: `human_study/al_v2/pilot_mu03rN/p038/w_extension` (friction, full run, extension window).
- Computation: `v20_window.py <case.feb> 9000 v19s_T plot=2` and `... v19s_F1 plot=2` (the solver options are the default values, the same as C of V19, V21A and V22). Then `v19_plot.py state v19s_T v19s_T` and `v19_plot.py state v19s_F1 v19s_F1`.
- What `plot=2` does: at the end of every increment, first take the fingerprint of the whole solver state, call `plot.add()` (it computes the same output content and writes it to the null device, so it uses no disk), then take the fingerprint again, and compare the two. The fingerprint walks every array, number, string and gpufe object reachable from the solver object (position, time, velocity and acceleration, every rigid body, every contact pass, and for every element group G, w, V0, the connectivity table, the load curves, the model dictionary, the quasi-Newton vectors, the random state). For each piece it computes one bit-for-bit checksum.
- These two are new computations (new label `v19s_*`). The registered computations of C of V19, V21A and V22 are not rerun, and speed is not assessed.

## Read-outs (fixed in advance)
- One entry per increment: the fingerprint before and after the call is the same or different. When different, record which pieces.
- `missing`: every state quantity saved by `_snap()` and the G, w, V0 and connectivity table of every element group must be found in the fingerprint (if not found, the fingerprint does not cover it).
- `skipped`: object types that the fingerprint did not walk into. Only two are allowed: Python functions and the factorization object of the linear solver (`nvmath...DirectSolver`). Any other type means fail.
- `first_call_diff`: the pieces that change when the output content is computed for the first time in the whole process. During development there was only one piece: `s._cfun.keys` (the kernel-function table gains the "with stress" version; the solver itself uses only the "without stress" version). This one call is done before the first increment and before the first check, and is listed separately.
- Controls (one set at the first increment and one at the end of the computation): (1) keep the changes that the output program makes temporarily and do not put them back (multi-integration-point groups changed to single-point weights; three-field groups changed to uniform weights and modified V0); (2) in the position, the element-group G, one rigid body, and several arrays of a contact pass, pick one value each and move it by the smallest floating-point step (flip a boolean); (3) draw one random number. For each item the fingerprint must change, and the piece that changes must be the piece that was touched; after restoring, the fingerprint must return to the original.

## Ruler verification (seven checks)
**V1 Dimension**: The read-out is "how many state pieces differ before and after the call", and the question asks the same thing (was the state changed). It is not inferred from displacement differences.
**V2 Null not degenerate**: The controls make the fingerprint change (during development every one of the ten controls was caught, in both sets); this is not a gauge that is "always identical".
**V3 Null shape**: This is not a statistical test. There is no distribution and no denominator.
**V4 Reachability**: Reachable. During development (p014 extension window, t 3.5 to 4, 20 increments, 194 iterations) all 20 entries were identical, `missing` was empty, `skipped` had only the two allowed types, and `first_call_diff` had only the kernel-function table. The threshold (0 pieces different) is set by the question itself, not by the data.
**V5 Comparability**: What is compared is the two fingerprints of the same solver object at the same time, before and after, and between them there is only one `plot.add()`.
**V6 Composite score**: Not applicable.
**V7 Scale contrast**: The smallest detectable change = one smallest floating-point step of one value (this is what the controls inject, the smallest possible change). The threshold is 0 pieces different, so any change of at least one step is judged fail. Item 4 of section 2 of the plan, "the control injects 2 times the threshold", does not apply here (the threshold is 0). Instead we use "the smallest possible change must be caught".

## Gates and criteria (if a control fails, the run is void: end early and do not look at the main result)
- Gate: if `regrun.sh` refuses to run, the run does not count as run. If in any set of controls one item is not caught or not restored, that case is void (write "cannot be judged").
- Each case passes (`pass` of `v19_plot.py state`): the computation finished (`finished`); every increment has one check entry; every entry is identical; `missing` is empty; `skipped` has only the two allowed types; `first_call_diff` is only `s._cfun.keys` or empty; both sets of controls (first increment, end) have every item caught and restored, and each set contains "not put back", position, group G, rigid body, at least one contact-pass array, and the random number.
- Overall verdict: write "pass" only when both T and F1 pass.
- Rule for the state of V19 (fixed in advance): if this run passes, the state of V19 changes to pass, and the same row states that the "on / off comparison" of the first registration failed and why; if this run fails, V19 stays fail. This rule is put into the pending items, and the PI can change it back to "partial pass".
- The thresholds (0 pieces different, two allowed types) are frozen before the run.

## Consistency with background (whom this prediction must agree with)
- `results/gpufe_verify/v2/GPUFE_V19_CONCLUSION_AUDIT.md`: consistent. The "on / off" fail of C in that file stays as recorded. Its audit already states that the method cannot separate the output from the spread of the solver, and it suggests measuring the state itself. This run does not rewrite that verdict.
- `results/gpufe_verify/v2/v19_state_dev_p014.json`: consistent. Development result: all 20 entries identical; both sets of 10 controls were caught and restored.
- `results/gpufe_verify/v2/v19_onoff_v19c_T.json`: open. The two computations with output on and off differ by 1.2e-4 mm. If this run passes, this difference can only be attributed to the spread of the solver in each computation (the question of V7); if this run fails, the output is also one source.
- `docs/GPUFE_VERIFICATION_PLAN.md`: consistent. The criterion of V19 (feeding FEBio data gives the same output) already passed 3 cases in the first registration; this run is an extra check and does not relax it.
- `human_study/DECISIONS.md`: consistent. Restriction R04 stays; a pass of this run does not lift R04.

## Predictions made in advance (right or wrong, both are recorded)
- T passes: 85 %. The most likely error: the tied case has a tied pass and six dynamic steps, and an object type not seen during development may appear (`skipped` gets one more type), or the first call may change one more cache piece.
- F1 passes: 88 %. It is of the same kind as the development case (friction window), but the full run includes insertion and release.
- Both pass: 78 %.
- If it fails, the most likely reason is "the coverage rule of the fingerprint must be extended" and not "the output really changed the state". In that case it is still written as fail by the rule, and after the extension a new registration is needed.

## What must not be said
- Do not say "the results of the two computations with output on and output off are the same": the two computations differ anyway (V7). This run measures whether the state was changed by the output program.
- Do not say the solver is reproducible: that is V7, not yet passed.
- Do not claim anything about places the fingerprint does not cover: the internal state of GPU libraries (memory allocation, the inside of the linear-solver factorization object, compile caches) is not in the fingerprint.
- Do not say that the gpufe verdict numbers agree with FEBio (V20, V21), and do not say gpufe is verified or can be used for ranking and verdicts: R04 stays.
- Only the default way of calling `plot.add()` (current state, current time) was verified; calls that pass in another position field were not verified.

## Output
`results/gpufe_verify/v2/v20_window_v19s_{T,F1}.json`, `v19_state_v19s_{T,F1}.json`, `logs/regrun_*`; audit `results/gpufe_verify/v2/GPUFE_V19S_CONCLUSION_AUDIT.md`.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V19S 的預先註冊

寫成時間：2026-12-14 02:52 (+0800)。**本檔在跑任何會產生結論的運算之前寫完並 commit。**

## 問題與為什麼要問
V19 第一次註冊（`GPUFE_V19_PREREGISTRATION.md`）裡，「打開繪圖檔輸出不會改變計算」這一條用的方法是：同一份輸入算兩次，一次開輸出、一次不開，兩次要相同到 1e-9。結果兩個案例都不通過（1.2e-4 mm、0.003 mm）。事後查到：兩次都不開輸出，差也一樣大（2.5e-6 到 4.8e-4 mm）。所以那個方法分不出「輸出造成的差」與「求解器自己每次算都有的差」，它沒有回答原本的問題。那次的判定（不通過）照記，不改寫。
本次改成直接量這個性質本身：
- 問題：每一次呼叫輸出程式（`xplt_write.Plot.add()`）之後，求解器的狀態與呼叫之前**逐位元相同**嗎？
比喻：想知道拍照會不會碰歪模型。上次的做法是拍與不拍各做一個模型再比，但兩個模型本來就不會一模一樣。這次改成在同一個模型上，拍照前後各量一次全部尺寸。
輸出程式為了算「各積分點應力的簡單平均」，會暫時改掉元素群組的積分點權重與體積，算完再放回去。沒有放回去，後面的計算就會用到錯的權重；這是本次要抓的錯誤。

## 資料與構築（事先寫死）
- 程式：commit `9379668` 的 `gpufe/`（`verify/statefp.py`、`verify/v20_window.py` 的執行選項 `plot=2`、`verify/v19_plot.py` 的 `state` 模式、`xplt_write.py` 沒有改）。每個指令經 `gpufe/verify/regrun.sh` 跑一次，GPU 0，CPU 執行緒 2。不跑 FEBio。
- 兩個案例，與 V19 第一次註冊的 C 相同（開發只用 p014 後伸窗口的最後一段）：
  - T：`human_study/al_v2/physio_fix/p063_gpu3`（黏死，整段，六個方向）。
  - F1：`human_study/al_v2/pilot_mu03rN/p038/w_extension`（摩擦，整段，後伸窗口）。
- 計算：`v20_window.py <case.feb> 9000 v19s_T plot=2` 與 `... v19s_F1 plot=2`（求解器選項是預設值，與 V19 的 C、V21A、V22 相同）。然後 `v19_plot.py state v19s_T v19s_T`、`v19_plot.py state v19s_F1 v19s_F1`。
- `plot=2` 做的事：每個增量結束時，先取整個求解器狀態的指紋，呼叫 `plot.add()`（算出同樣的輸出內容，寫到空裝置，不佔磁碟），再取一次指紋，比兩次。指紋走過從求解器物件到得了的每一個陣列、數字、字串與 gpufe 自己的物件（位置、時間、速度與加速度、每個剛體、每個接觸 pass、每個元素群組的 G、w、V0、連接表、載入曲線、模型字典、準牛頓向量、亂數狀態），每一片各算一個逐位元的檢查碼。
- 這兩次是新的計算（新標籤 `v19s_*`）。V19 的 C、V21A、V22 的已註冊計算不重跑，速度不評定。

## 讀數（事先寫死）
- 每個增量一筆：呼叫前後指紋相同或不同；不同時記下是哪幾片。
- `missing`：`_snap()` 存的每一個狀態量與每個元素群組的 G、w、V0、連接表，指紋裡要找得到（找不到就代表指紋沒蓋到）。
- `skipped`：指紋沒有走進去的物件型別。允許的只有兩種：Python 函式、線性求解器的分解物件（`nvmath...DirectSolver`）。出現別的型別就不通過。
- `first_call_diff`：整個程序第一次算輸出內容時改變的片。開發時只有一片：`s._cfun.keys`（核函式表多了「帶應力」的版本；求解器自己只用「不帶應力」的版本）。這一次呼叫在第一個增量、第一筆檢查之前做完，另外列出。
- 對照（第一個增量與計算結束各做一組）：(1) 把輸出程式暫時做的更動留著不放回去（多積分點群組換成單點權重；三場群組換成均勻權重與改過的 V0）；(2) 在位置、元素群組 G、一個剛體、接觸 pass 的幾個陣列裡，各挑一個值移動一個最小浮點刻度（布林值就反轉）；(3) 抽一個亂數。每一項指紋都必須變、而且變的那一片是被動到的那一片；復原之後指紋必須回到原樣。

## 尺規驗證（七關）
**V1 量綱**：讀數是「呼叫前後有幾片狀態不同」，問題問的也是這個（狀態有沒有被改）。不是用位移差去推論。
**V2 虛無非退化**：對照會讓指紋改變（開發時十項對照每項都被抓到，兩組都是）；不是「永遠相同」的量具。
**V3 虛無形狀**：不是統計檢定，沒有分布，沒有分母。
**V4 可達性**：可達。開發時（p014 後伸窗口，t 3.5 到 4，20 個增量、194 次迭代）20 筆全部相同，`missing` 空，`skipped` 只有允許的兩種，`first_call_diff` 只有核函式表。門檻（0 片不同）由問題本身界定，不是由資料界定。
**V5 可比性**：比的是同一個求解器物件、同一個時刻的前後兩次指紋，中間只有一次 `plot.add()`。
**V6 複合分數**：不適用。
**V7 尺度對比**：能偵測的最小變化 = 一個值的一個最小浮點刻度（對照注入的就是這個量，是可能的最小更動）；門檻是 0 片不同，所以任何大於等於一個刻度的更動都會被判不通過。計畫第 2 節第 4 條「對照注入門檻的 2 倍」在這裡不適用（門檻是 0），改用「最小可能更動必須被抓到」。

## 閘門與判準（對照不過就作廢，提前結束、不看主結果）
- 閘門：`regrun.sh` 拒跑就不算跑過。任何一組對照有一項沒被抓到或沒復原，該案例作廢（寫「無法判定」）。
- 每個案例通過（`v19_plot.py state` 的 `pass`）：計算跑完（`finished`）；每個增量都有一筆檢查；每一筆都相同；`missing` 空；`skipped` 只有允許的兩種；`first_call_diff` 只有 `s._cfun.keys` 或是空的；兩組對照（第一個增量、結束時）每一項都被抓到並復原，而且每組都含「不放回去」、位置、群組 G、剛體、至少一個接觸 pass 陣列、亂數。
- 總判定：T 與 F1 都通過才寫「通過」。
- 對 V19 狀態的規則（事先寫死）：本次通過，V19 的狀態改為通過，並在同一列寫明第一次註冊的「開／不開比較」不通過與原因；本次不通過，V19 維持不通過。這條列入待決事項，PI 可以改回「部分通過」。
- 門檻（0 片不同、允許型別兩種）在跑之前凍結。

## 背景一致性（這個預測要對得上誰）
- `results/gpufe_verify/v2/GPUFE_V19_CONCLUSION_AUDIT.md`：相容。那份的 C「開／不開」不通過照記；它的稽核已寫明該方法分不出輸出與求解器離散度，並建議改量狀態本身。本次不改寫那份判定。
- `results/gpufe_verify/v2/v19_state_dev_p014.json`：相容。開發結果：20 筆全部相同，對照兩組各 10 項都抓到並復原。
- `results/gpufe_verify/v2/v19_onoff_v19c_T.json`：待定。開／不開兩次計算差 1.2e-4 mm。如果本次通過，這個差就只能歸到求解器每次計算的離散度（V7 的題目）；如果本次不通過，輸出也是來源之一。
- `docs/GPUFE_VERIFICATION_PLAN.md`：相容。V19 的判準（餵 FEBio 資料輸出相同）已在第一次註冊通過 3 個案例；本次是多加的檢查，不放寬它。
- `human_study/DECISIONS.md`：相容。限制 R04 維持；本次通過不解除 R04。

## 事先預測（對錯都記）
- T 通過：85 %。最可能出錯：黏死案例有 tied pass 與六個動態步驟，可能出現開發時沒見過的物件型別（`skipped` 多一種）或第一次呼叫多改一片快取。
- F1 通過：88 %。與開發案例同類（摩擦窗口），但整段含插入與釋放。
- 兩個都通過：78 %。
- 如果不通過，最可能是「指紋的涵蓋規則要補」而不是「輸出真的改了狀態」；那種情況照規則仍寫不通過，補完要重新註冊。

## 不可以用來說的話
- 不能說「開輸出與不開輸出的兩次計算結果相同」：兩次計算本來就有差（V7），本次量的是狀態有沒有被輸出程式改動。
- 不能說求解器可重現：那是 V7，尚未通過。
- 指紋蓋不到的地方不能宣稱：GPU 函式庫內部的狀態（記憶體配置、線性求解器分解物件內部、編譯快取）不在指紋裡。
- 不能說 gpufe 的判定數字與 FEBio 一致（V20、V21），也不能說 gpufe 已驗證或可用於排名與判定：R04 維持。
- 只驗了 `plot.add()` 預設呼叫方式（目前狀態、目前時間）；傳入別的位置場的呼叫方式沒有驗。

## 輸出
`results/gpufe_verify/v2/v20_window_v19s_{T,F1}.json`、`v19_state_v19s_{T,F1}.json`、`logs/regrun_*`；稽核 `results/gpufe_verify/v2/GPUFE_V19S_CONCLUSION_AUDIT.md`。
