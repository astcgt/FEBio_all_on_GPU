# FEBio_all_on_GPU

[English](README.md) | **繁體中文**

**gpufe：整個流程都在 GPU 上跑的隱式非線性有限元素求解器（組裝、接觸、牛頓迭代、稀疏直接解），讀 FEBio 格式的模型。**
用 Python 寫成，用 PyTorch、CuPy 與 NVIDIA cuDSS。這個 repo 也放了驗證它用的流程工具：先註冊再跑的檢查、
會拒絕「沒註冊」或「程式碼已改」的執行包裝、結論稽核，以及一個狀態檔（所有摘要句都從它產生）。

> **這不是 FEBio。** gpufe 是獨立的求解器，讀 FEBio 2.5 的輸入格式，並在註明處照 FEBio 的算法寫，
> 好讓結果能和 FEBio 逐項比對。本專案與 FEBio 團隊無關，也沒有得到其背書。
> 要在 GPU 上跑 FEBio 本身，請用姊妹 repo [GPU-FEBio-Converger](https://github.com/astcgt/GPU-FEBio-Converger)。

## 狀態：研究用程式，驗證進行中

23 個編號裡 7 個全過（V3、V4、V7、V11、V15、V19、V22），另有子項 V5b 通過；V2、V8、V9、V12、V16、V20、V21 有不通過的部分；V7：只有打開 deterministic 選項才通過（預設關；要互相比較的計算一律打開）；預設設定下兩次計算差 1.2e-4 與 0.003 mm，不通過；V15：計畫寫耗散 ≥ 0；註冊容許到外功的 −1 %，量到 −0.45 %，事後開發查明是測試程式記帳起點造成的（兩個面剛貼著時圓角懲罰已有 3.2 N 接觸力；起點改對後最低 −0.0001 %）；增量數 160 是看開發結果選的；計算途中整對接觸剛體轉動沒有考；V19：第一次註冊判定是不通過（開與不開輸出各算一次的比較 2 個都沒過）；第二次註冊改量「每次輸出前後狀態逐位元相同」（580 筆全過），依該註冊寫死的規則升為通過。

Not passed or open: V1 DEV, V2 FAILED_PART, V5 DEV, V6 OPEN, V8 FAILED, V9 FAILED_PART, V10 OPEN, V12 FAILED_PART, V13 OPEN, V14 OPEN, V16 FAILED_PART, V17 NOT_GPUFE, V18 OPEN, V20 FAILED_PART, V21 FAILED_PART, V23 OPEN。（FAILED_PART：有註冊的部分沒通過。OPEN：還沒做。DEV：開發中。NOT_GPUFE：這一項是關於 FEBio，不是 gpufe。）

在我們自己的研究裡的限制：R04 stays: gpufe results are not used to rank a design or to give a verdict; label GPUFE suspended。白話說：驗證計畫通過之前，gpufe 的結果只用來開發與交叉檢查。
每一項的表格與稽核連結在 [results/gpufe_verify/VERIFICATION.md](results/gpufe_verify/VERIFICATION.md)；
驗證計畫（含每一項的通過規則）在 [docs/GPUFE_VERIFICATION_PLAN.md](docs/GPUFE_VERIFICATION_PLAN.md)。
上面的狀態句是匯出時（來源 commit ad64641）由 [status.json](results/gpufe_verify/status.json) 自動產生的，不是手打的。

## 怎麼用

需求、快速開始、哪些檢查不需要私有資料、驗證流程五步驟，請看英文版 [README.md](README.md)
與 [harness/WORKFLOW.md](harness/WORKFLOW.md)。

## 這一版沒有放的東西

專案裡有幾項關於 FEBio 的發現還在審閱中。依賴它們的程式與紀錄（V20 項）先不放，`gpufe/solver.py` 裡一段說明縮短了；
程式碼本身沒有改。每個沒放的檔案、匯出時做的每一處修改，都列在 `EXPORT_MANIFEST.json`。

## 授權

MIT（見 [LICENSE](LICENSE)）。
