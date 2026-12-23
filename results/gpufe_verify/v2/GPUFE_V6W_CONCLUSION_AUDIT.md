> English translation first; the Chinese original follows below, unchanged. ／ 前面是英文翻譯；後面是中文原文，未改動。

# GPUFE_V6W conclusion audit

**Audit time**: 2026-12-23 12:52 (+0800)
**Matching pre-registration**: results/gpufe_verify/v2/GPUFE_V6W_PREREGISTRATION.md
**Verdict**: cannot be judged (無法判定)

## Conclusion sentence

In the two dynamic steps of design p014, the tolerance ladder with "a fixed list of increments and deterministic switched on" **was not measured**: the verdict is "cannot be judged". There are two layers of reasons: (1) the registered gate requires that neither d1 nor g has a cut before t 3.15, and both were cut once at t 3.08125 (still so even with the iteration limit relaxed to 240); (2) because of this I stopped t10 at 12:52 and did not start t100, to leave the time for step 3, so the reason recorded by the read-out program is "t10 did not finish, t100 has no report".
Facts that are only listed and not taken as a verdict: the two deterministic computations (d1, g) have exactly the same slip at the 10 common time points (difference 0), and even the positions of the cuts are the same; two identical computations without deterministic (n1, n2) already differ by up to 7.2 times the bound within the clean range.

## 1. Method

- Physical quantity measured by the instrument: the slip difference of two gpufe computations at the same time (mean displacement of the cage nodes − mean displacement of the C4 endplate nodes, a vector, in millimetres)
- Physical quantity of the truth / comparison object: the V6 bound = 0.1 % × max(|slip|, 0.031 mm) (millimetres)
- Same kind of physical quantity: yes (millimetre against millimetre, the same time, the same starting state file, the same list of increments)
- If not, the legitimate statistic is: not applicable

## 2. Data

**Non-statistical conclusion**: each leg is one deterministic computation against a threshold fixed in advance; there is no sampling distribution; the denominator of the ratio has a lower limit of 0.031 mm × 0.1 % and will not degenerate.

- Sample size: n = 1 design (p014, used in development), 1 starting state; 8 legs plus the read-out were registered: d1, g, n1, n2, fn finished (exit code 0); t10 was computed up to t 3.18 and stopped by me; t100 was not started; hn was stopped by me 40 seconds after it started (exit code 143); the read-out has exit code 0.
- Coverage: only the deck of the extension window, t 3 to 4; the clean range is very short: pairs that include d1 are read only up to t 3.075 (3 time points), n1 against n2 is read up to t 3.15 (9 time points). No pair has the load window after t 3.5 in its clean range.
- Shape of the distribution of the denominator / null: not applicable (see the non-statistical conclusion above; results/gpufe_verify/v2/v06w_window_read_v6w_reg.json).

## 3. Background

- This conclusion must be consistent with these earlier results / literature:
  - results/gpufe_verify/v2/v20_window_dev_v6h_w_t100_p014.json: consistent. The ÷100 computation of development was cut at t 3.075; this one relaxes the iteration limit to 240 and has a finer list of increments, and d1 at the original tolerance was still cut at t 3.08125.
  - results/gpufe_verify/v2/GPUFE_V7_CONCLUSION_AUDIT.md: consistent. The V7 registration measured that repeated deterministic computations are identical bit for bit; in this one the slip difference of d1 and g at the 10 common time points is 0.
  - results/gpufe_verify/VERIFICATION.md: consistent. The V6 row states "the ladder of the window cannot tell the cause"; this one does not change that sentence, it only adds the fact that "the fixed list of increments cannot be held in this step".

## 4. Logic

1. Gate rule (registration file): the ratio of g against d1 up to t 3.15 is ≤ 0.01, and neither of the two has a cut before that → the first cut of both d1 and g is at t 3.08125, the clean range reaches only t 3.075, and the gate does not pass (evidence: legs.d1.first_cut_t, legs.g.first_cut_t, pairs.g_vs_d1.fully_read = false in results/gpufe_verify/v2/v06w_window_read_v6w_reg.json)
2. The gate does not pass → by the registration "if it does not pass, it cannot be judged, and the other numbers are only listed and not interpreted"; at this point t10 had just been computed up to t 3.18 (already cut once), and if t100 waited for t10 to finish, it would be past the lane deadline 13:15 and could not be started → at 12:52 I stopped t10, did not start t100, and ran the read-out directly (evidence: results/gpufe_verify/v2/logs/v6w_reg_lane_gpu2.log)
3. The read-out program first checks whether the required legs are complete, so the reason it records is "t10 did not finish, t100 has no report", with the verdict "cannot be judged" (無法判定); even if all four had finished, the gate of step 1 would give the same verdict (evidence: why and verdict in results/gpufe_verify/v2/v06w_window_read_v6w_reg.json; gpufe/verify/v06w_window_read.py)
4. Only listed: the ratio of d1 against g at the three clean time points is 0; I also compared all 10 common time points of the two reports directly (including after the cut), the slip differences are all 0, and the cut positions of the two are the same (evidence: results/gpufe_verify/v2/v20_window_v6w_reg_d1.json, results/gpufe_verify/v2/v20_window_v6w_reg_g.json)
5. Only listed: n1 against n2 (identical settings, without deterministic) is at most 7.2 times the bound in the clean range (up to t 3.15) (t 3.1125, 2.2e-4 mm); n1 was cut at t 3.15625 and n2 was not; after that the increments of the two differ, and it is not within the clean range (evidence: pairs.n1_vs_n2 in results/gpufe_verify/v2/v06w_window_read_v6w_reg.json)
6. Only listed: d1 against t10 is at most 0.64 times the bound at the three clean time points; fn against n1 is 2.75, smaller than its noise floor (7.2 of n1 against n2), so the effect of the 0.05 N floor cannot be told apart (evidence: pairs.d1_vs_t10, pairs.fn_vs_n1 in results/gpufe_verify/v2/v06w_window_read_v6w_reg.json)
7. Only listed: the largest accepted residual at the original tolerance is 0.49 N (d1), 1.03 N (n1), 0.71 N (n2); all increments were accepted by the ratio check (except fn, which has 36 accepted by the 0.05 N floor) (evidence: legs in results/gpufe_verify/v2/v06w_window_read_v6w_reg.json)
8. Deviations (recorded as they are): (a) hn was stopped by me at 12:40: two jobs of the main line were waiting for threads, the main line has priority, and I gave up the 2 threads of the GPU 0 lane; so the effect of the increment size was not measured in this one. (b) The commit in the provenance records of the legs differs (b8b44bd, 1564563, 9b50653, c28ab10): other work lines made commits during the computation; `git diff b8b44bd c28ab10 -- gpufe` is empty, and the solver program did not change. (c) The time rule was changed once before the registration, as written in the registration file. (d) The deterministic legs are on GPU 2, shared with a service of another account, with a margin of about 2.6 GB; the guard program did not trigger (evidence: results/gpufe_verify/v2/logs/v6w_reg_lane_gpu0.log)
9. Predictions made in advance, right or wrong: 1 (the gate passes) is wrong: the difference is 0, but it was blocked by the clause on cuts; 2 (t10, t100 will be cut) is right for t10, t100 was not measured; 3 was not measured; 4 (n1 against n2 > 1) is right; 5 (fn against n1 is of the same order as the noise) is right; 6 was not measured (evidence: results/gpufe_verify/v2/GPUFE_V6W_PREREGISTRATION.md)

## 5. Scale

- This effect: there is no main effect to report (the verdict is cannot be judged). The largest of the listed numbers is n1 against n2 at 7.2 times the bound.
- Known detectable effect in the same batch of data: the difference of the deterministic repeat (d1 against g) is 0; so 7.2 is not noise of the measuring method, but "without deterministic, two computations with the same settings really do arrive at different states".
- Ratio: 7.2 (slip difference of n1 against n2 ÷ V6 bound; the maximum over the 9 time points within the clean range). This number only shows that the difference between repeat runs exceeds the bound in this step; it is not a conclusion about the ladder.
- **Reference verified**: the reference is the V6 bound fixed in advance (0.1 % × max(|slip|, 0.031 mm), which is 3.1e-5 mm at t 3.1125), not a measured effect, so it will not degenerate; the noise of the measuring method itself is confirmed to be zero by the deterministic repeat (d1 against g, difference 0).

## 6. What cannot be claimed

- Do not say the tolerance ladder converges or does not converge: ÷10 against ÷100 was not measured.
- Do not say "a deterministic computation is certainly repeatable up to t 4": only the first 10 time points (up to t 3.15) were compared.
- Do not say "the stopping condition is (or is not) the reason why the answer of the window is unstable": the causes have still not been separated. This one only adds two things that we know: the fixed list of increments cannot be held in this step (it is still cut with an iteration limit of 240), and the difference between repeat runs without deterministic already reaches 7.2 times the bound within the first 9 increments.
- Do not extend the 7.2 of n1 against n2 to the load window (after t 3.5): that segment is not within the clean range. I also saw that the difference over the whole segment reaches at most 192 times the bound (t 3.575), but by then the increments of the two were already different, and the effect of the cuts is mixed in.
- Do not extend to other designs, the flexion window or shipped settings (this one uses `max_newton=240` and a fixed list of increments).
- The effect of the increment size was not measured in this one (hn was stopped); the development numbers from before the registration (the slip at t 3.25 changes from 0.0335 to 0.0572 mm with the increment) are still only development numbers.
- The status of V6 does not change (`OPEN`); restriction R04 and the capability labels do not change.

---

<a id="chinese-original"></a>

**中文原文（Chinese original）**

# GPUFE_V6W 結論稽核

**稽核時間**：2026-12-23 12:52 (+0800)
**對應預先註冊**：results/gpufe_verify/v2/GPUFE_V6W_PREREGISTRATION.md
**判定**：無法判定

## 結論句

在設計 p014 的兩個動態步上，「固定增量表、打開 deterministic」的容差階梯**沒有量成**：判定是「無法判定」。原因有兩層：(1) 註冊的閘門要求 d1 與 g 在 t 3.15 之前都不切步，兩條都在 t 3.08125 切了一次（迭代上限已放寬到 240 次仍然如此）；(2) 我因此在 12:52 停掉 t10、沒有開始 t100，把時間留給第 3 步，所以讀出程式記的理由是「t10 沒算完、t100 沒有報告」。
只列出、不作為判定的事實：deterministic 的兩次運算（d1、g）在共有的 10 個時間上滑移完全相同（差 0），連切步的位置都相同；不開 deterministic 的兩次相同運算（n1、n2）在乾淨範圍內就差到界限的 7.2 倍。

## 一、方法

- 器材量的物理量：兩次 gpufe 運算在同一個時間的滑移差（籠子節點平均位移 − C4 終板節點平均位移，向量，毫米）
- 真值／比較對象的物理量：V6 的界限 = 0.1 % × max(|滑移|, 0.031 mm)（毫米）
- 同一種物理量嗎：是（毫米對毫米，同一個時間、同一個起始狀態檔、同一張增量表）
- 若否，合法的統計量是：不適用

## 二、資料

**非統計結論**：每條腿是一次確定的計算，對事先寫死的門檻；沒有抽樣分布；比值的分母有下限 0.031 mm × 0.1 %，不會退化。

- 樣本數：n = 1 個設計（p014，開發用過）、1 個起始狀態；註冊 8 條腿加讀出：d1、g、n1、n2、fn 算完（結束碼 0）；t10 算到 t 3.18 被我停掉；t100 沒有開始；hn 開始 40 秒後被我停掉（結束碼 143）；讀出結束碼 0。
- 覆蓋度：只有後伸窗口的輸入檔、t 3 到 4；乾淨範圍很短：含 d1 的配對只讀到 t 3.075（3 個時間），n1 對 n2 讀到 t 3.15（9 個時間）。t 3.5 之後的負載窗口沒有任何一對在乾淨範圍內。
- 分母／虛無的分布形狀：不適用（見上面的非統計結論；results/gpufe_verify/v2/v06w_window_read_v6w_reg.json）。

## 三、背景

- 這個結論必須與下列先前結果／文獻相容：
  - results/gpufe_verify/v2/v20_window_dev_v6h_w_t100_p014.json：相容。開發的 ÷100 運算在 t 3.075 切步；本份放寬迭代上限到 240、增量表更細，原始容差的 d1 仍在 t 3.08125 切步。
  - results/gpufe_verify/v2/GPUFE_V7_CONCLUSION_AUDIT.md：相容。V7 註冊量到 deterministic 的重複運算逐位元相同；本份 d1 與 g 在 10 個共有時間上滑移差是 0。
  - results/gpufe_verify/VERIFICATION.md：相容。V6 列寫「窗口的階梯讀不出原因」；本份沒有改變這一句，只多了「固定增量表在這一步守不住」這件事。

## 四、邏輯

1. 閘門規則（註冊檔）：g 對 d1 到 t 3.15 的比值 ≤ 0.01，而且兩條在那之前都沒有切步 → d1 與 g 的第一次切步都在 t 3.08125，乾淨範圍只到 t 3.075，閘門不過（證據：results/gpufe_verify/v2/v06w_window_read_v6w_reg.json 的 legs.d1.first_cut_t、legs.g.first_cut_t、pairs.g_vs_d1.fully_read = false）
2. 閘門不過 → 依註冊「不過就是無法判定，其他數字只列出、不解讀」；這時 t10 剛算到 t 3.18（已切步一次），t100 若等 t10 算完會超過跑道期限 13:15 而不能開始 → 我在 12:52 停掉 t10、不開始 t100，直接讀出（證據：results/gpufe_verify/v2/logs/v6w_reg_lane_gpu2.log）
3. 讀出程式先檢查必要的腿是否齊全，所以它記的理由是「t10 沒算完、t100 沒有報告」，判定「cannot be judged」= 無法判定；就算四條都算完，第 1 步的閘門也會給同一個判定（證據：results/gpufe_verify/v2/v06w_window_read_v6w_reg.json 的 why 與 verdict；gpufe/verify/v06w_window_read.py）
4. 只列出：d1 對 g 在三個乾淨時間的比值是 0；我另外直接比了兩份報告全部 10 個共有時間（含切步之後），滑移差都是 0，兩條的切步位置相同（證據：results/gpufe_verify/v2/v20_window_v6w_reg_d1.json、results/gpufe_verify/v2/v20_window_v6w_reg_g.json）
5. 只列出：n1 對 n2（設定相同、不開 deterministic）在乾淨範圍（到 t 3.15）最大 7.2 倍界限（t 3.1125，2.2e-4 mm）；n1 在 t 3.15625 切步、n2 沒有切；之後兩條的增量不同，不在乾淨範圍內（證據：results/gpufe_verify/v2/v06w_window_read_v6w_reg.json 的 pairs.n1_vs_n2）
6. 只列出：d1 對 t10 在三個乾淨時間最大 0.64 倍界限；fn 對 n1 是 2.75，小於它的噪音底（n1 對 n2 的 7.2），分不出 0.05 N 下限的效應（證據：results/gpufe_verify/v2/v06w_window_read_v6w_reg.json 的 pairs.d1_vs_t10、pairs.fn_vs_n1）
7. 只列出：原始容差下被接受的殘差最大 0.49 N（d1）、1.03 N（n1）、0.71 N（n2）；全部增量都是由比值檢查接受（fn 除外，它有 36 個由 0.05 N 下限接受）（證據：results/gpufe_verify/v2/v06w_window_read_v6w_reg.json 的 legs）
8. 偏離（照實記）：(a) hn 在 12:40 被我停掉：主線有兩件工作在等執行緒，主線優先，我讓出 GPU 0 那條跑道的 2 個執行緒；所以增量大小的效應這一份沒有量到。(b) 各條腿的來源紀錄裡 commit 不同（b8b44bd、1564563、9b50653、c28ab10）：運算期間別的工作線有 commit；`git diff b8b44bd c28ab10 -- gpufe` 是空的，求解器程式沒有變。(c) 時間規則在註冊前改過一次，寫在註冊檔。(d) deterministic 的腿在 GPU 2，與別的帳號的服務共用，餘裕約 2.6 GB；看守程式沒有觸發（證據：results/gpufe_verify/v2/logs/v6w_reg_lane_gpu0.log）
9. 事先預測的對錯：1（閘門過）錯：差是 0，但被切步的條款擋下；2（t10、t100 會切步）t10 對，t100 沒有量；3 沒有量；4（n1 對 n2 > 1）對；5（fn 對 n1 與噪音同量級）對；6 沒有量（證據：results/gpufe_verify/v2/GPUFE_V6W_PREREGISTRATION.md）

## 五、尺度

- 本效應：沒有主效應可報（判定是無法判定）。列出的數字裡最大的是 n1 對 n2 的 7.2 倍界限。
- 同批資料裡已知可偵測的效應：deterministic 重複（d1 對 g）的差是 0；所以 7.2 不是量法的噪音，是「不開 deterministic 時，同樣設定的兩次運算真的走到不同的狀態」。
- 比值：7.2（n1 對 n2 的滑移差 ÷ V6 的界限；乾淨範圍內 9 個時間的最大值）。這個數只說明重跑差在這一步超過界限，不是階梯的結論。
- **參照已驗證**：參照是 V6 事先寫死的界限（0.1 % × max(|滑移|, 0.031 mm)，t 3.1125 時是 3.1e-5 mm），不是量出來的效應，所以不會退化；量法本身的噪音由 deterministic 的重複（d1 對 g，差 0）確認為零。

## 六、不能宣稱

- 不能說容差階梯收斂或不收斂：÷10 對 ÷100 沒有量到。
- 不能說「deterministic 的運算一定可重複到 t 4」：只比了前 10 個時間（到 t 3.15）。
- 不能說「停止條件是（或不是）窗口答案不穩的原因」：原因仍然沒有分開。這一份只多知道兩件事：固定增量表在這一步守不住（迭代上限 240 次仍會切步），以及不開 deterministic 的重跑差在前 9 個增量內就到 7.2 倍界限。
- 不能把 n1 對 n2 的 7.2 推到負載窗口（t 3.5 之後）：那一段不在乾淨範圍內。我另外看到整段的差最大到 192 倍界限（t 3.575），但那時兩條的增量已經不同，混了切步的效應。
- 不能推到其他設計、屈曲窗口、出廠設定（本份用 `max_newton=240` 與固定的增量表）。
- 增量大小的效應這一份沒有量（hn 被停掉）；註冊前的開發數字（t 3.25 的滑移隨增量從 0.0335 變到 0.0572 mm）仍然只是開發數字。
- V6 的狀態不變（`OPEN`）；限制 R04 與能力標籤不變。
