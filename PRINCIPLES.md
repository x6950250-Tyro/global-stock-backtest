# Design Principles

The durable decision rules for this project, in priority order. When two
principles conflict, the earlier one wins. Agents: load this file before
proposing options on any tradeoff. Humans approve changes to this file.

## 1. 真實可驗證數據優先（Verifiable Real Data Over Estimated Completeness）

**Rule:** When 100% verifiable historical data conflicts with estimated adjustments (such as assumed dividend yields, backfilled pre-inception index values, or synthetic FX conversions), we choose verifiable real data and explicitly state its scope limits.
**Because:** 回測的公信力來自「任何人重跑腳本都能得到完全一致的數字」；一旦混入主觀假設，結論就無法獨立驗證。
**Example:** 滬深 300 官方發布於 2005-04-08，因此保留 2005 起算的真實資料並另附 1999 起算的上證指數；會否決「用模擬權重回推 1999–2004 滬深 300」或「假設每年固定配息 4% 估算含息報酬」的提案。

## 2. 零建置單檔離線直跑（Zero-Build Single-File Portability）

**Rule:** When zero-build, offline-capable single-file execution (`index.html` double-click and GitHub Pages direct deploy) conflicts with multi-file modularity, frontend frameworks, or external chart/CSS CDNs, we choose single-file self-contained portability.
**Because:** 使用者最常直接開 GitHub Pages 或下載 `index.html` 雙擊檢視；任何外部 CDN、建置工具或執行期 `fetch()` 都會在斷網或本機 `file://` 環境失效。
**Example:** 所有圖表皆以原生 HTML5 Canvas 自繪並將資料與 CSS 完整內嵌進 `index.html`；會否決「改用 React/Vite 重構」、「引入外部 Tailwind/Chart.js CDN」或「改成執行期 `fetch('data.json')`」的提案。

## 3. 同圖全局對比優先於極簡單線（Multi-Market Overlay Clarity Over Single-Series Minimalism）

**Rule:** When simultaneous multi-market comparison on a shared chart conflicts with single-market visual minimalism, we choose multi-market overlay by default with instant add/remove toggles, resolving visual density through color, line-style, and direct end-of-line labels instead of hiding markets behind tabs.
**Because:** 本專案的核心洞見在於「四大股市與美國無風險存款在同一條時間軸上的相對消長」，強制單市場切換會喪失全局比例感。
**Example:** 預設同圖疊加台股、美股、上證、日經 225 與美國利率存款（實線＝低點、虛線＝高點，右側附防重疊終點標籤），並支援自由增減；會否決「為了線條少一點，改回一次只能看一個市場」的提案。

## 4. 資金加權精確度優先於簡化公式（Cash-Flow-Accurate Finance Math Over Simplified Approximations）

**Rule:** When exact periodic-investment math (actual-date XIRR, monthly compounded benchmark interest rates, and undistorted round chart scales) conflicts with simpler approximations (naive CAGR, flat interest rates, or arbitrary raw-max axis ticks), we choose accurate financial math verified across both Python and JavaScript.
**Because:** 分批定投每筆資金在場時間不同，簡化公式會顯著失真；整數刻度與明確標註限幅區間能避免圖表視覺誤導，跨語言核對則確保動態重算零誤差。
**Example:** 以各年度精確高低點交易日解算 XIRR，用 325 個月真實 `^IRX` 逐月複利，並讓圖表採用乾淨整數刻度；會否決「為省計算量改用固定 2% 利率或簡化幾何平均」的提案。

## 5. 歷史事件與數據軸強制對齊（Event-Context Alignment Over Pure Price Curves）

**Rule:** When keeping charts free of annotations conflicts with anchoring major financial events onto the shared timeline, we choose aligned event guidelines across synchronized charts with collision avoidance and interactive pinning.
**Because:** 沒有歷史危機脈絡的資產曲線只是一條折線；將事件釘在精確日期上，才能直觀驗證「高點進場熬過股災」的長期復原力。
**Example:** 主圖與 XIRR 圖共用完全同步的日期軸與事件標記，點擊事件即可鎖定並列出當下所有市場資產與美國利率；會否決「把事件改為與圖表無關的靜態文字列表」的提案。

## 6. 版本化離線資料管線優先於即時爬蟲（Reproducible Offline Data Pipeline Over Live Browser Scraping）

**Rule:** When deterministic, script-generated historical snapshots committed to the repo conflict with live client-side API fetching in the browser, we choose reproducible offline Python scripts producing versioned JSON snapshots.
**Because:** 瀏覽器端直打免費財經 API 容易遭遇 CORS 封鎖與限流，會讓 GitHub Pages 隨時失效；靜態快照確保每次開啟都能秒開且結果可重現。
**Example:** 由 `scripts/` 抓取驗證後產出 `data/*.json` 並內嵌進網頁；會否決「網頁載入時直接向第三方股市 API 抓最新即時報價」的提案。

## Changelog

- 2026-12-29 — Initial 6 principles agreed with user after tradeoff interview.
