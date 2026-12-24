[English](README.en.md) · **繁體中文**

# solver-verified-bench

我想知道 Antigravity CLI（`agy`）裡的模型哪個比較會解題，結果第一版題庫五個模型有四個拿滿分。後來又加了兩層更難的題目，分數才拉開：第三層從 15% 到 85%。33 題裡有 20 題的答案由程式算出或重算過，其餘手寫；計分完全機械化，原始回覆全部留在 repo 裡。

<img src="docs/img/tier-means.png" width="760" alt="三層題目的平均分數：第一層五個模型中四個拿 100%，第三層從 15% 拉開到 85%">

引用任何數字之前先讀 [METHODOLOGY.md](METHODOLOGY.md)。模型在每一次作答時都有 shell 和程式執行權，也真的拿來寫 Python 搜尋規則，所以這些分數代表「模型 + 工具」，不能當成推理能力。每個模型權限相同，彼此比較仍然公平。另外，每格只有 2 到 5 次 trial（`H1_arc2` 例外），只有一家供應商、一天（2026-08-30）的資料。

## 題庫是怎麼長出三層的

| 層 | 題目 | 每格 trial | 為什麼有這一層 |
|---|---|---|---|
| 1 基準 | 12 道推理 + 3 組事實測驗 | 2 | 起點。四個模型全對，`gpt-oss-120b-medium` 96.7%，只看得出下限。 |
| 2 硬題 | 14 道 | 3 | 因為第一層幾乎分不出高下，才加這一層。8 道的答案由生成器算出（暴力搜尋、DFS 等），另外 6 道手寫。 |
| 3 範例歸納 | 4 條網格變換規則 | 5 | 為了釐清第二層分歧最大的那一題。 |

那一題是 `H1_arc2`：看四組 4×4 的 0/1 網格，推出變換規則（順時針轉 90 度，再逐欄 XOR 原圖該欄的奇偶）。`gemini-3.6-flash-high` 九次全對，`gemini-3.7-flash-high` 八次只拿到 38%。但把同類題目擴成第三層的四條規則，兩個模型各跑二十次，結果打平，都是 85.0%。新一代的 3.7 在這份題庫上沒有贏過 3.6。

每格的分數在 [docs/results.zh-TW.md](docs/results.zh-TW.md)。`⚠` 表示有格子的 trial 數不到該層目標，`partial` 表示有題目沒跑、不給平均。延遲表也在那裡；兩個訂閱帳號的延遲不能互比，見 [ACCOUNT-PROVENANCE.md](ACCOUNT-PROVENANCE.md)。

## 量測上的三個問題與對策

**每個模型都答錯，先懷疑答案。** 有一題問 IEEE 754 binary64 能精確表示的最大整數，key 寫 `2^53`，所有模型都回 `2^1024 - 2^971`。模型是對的，`2^53` 回答的是另一個問題。這條規則抓出兩個錯的 key，修正對所有模型一視同仁，見 [docs/answer-keys.zh-TW.md](docs/answer-keys.zh-TW.md)。

**並行度會改變分數。** 三個第三層格子同時跑時，有個模型每次都固定在約 201 秒失敗、回覆是空的。單獨跑、把預算放寬到十五分鐘，同一題 3 分 14 秒就答對了。那是被節流，照樣計分就會把它記成解不出來。

**逾時要算 0 分。** 模型用完自己的時間預算、什麼都沒交，計 0；剔除掉等於偏袒最慢的模型。配額、節流、認證這類基礎設施失敗則排除。重跑後答出來的格子照實計分，「逾時後重試」的次數另外列出，見 [docs/scoring.zh-TW.md](docs/scoring.zh-TW.md)。

## 重新計分

需要 Python 3。用 repo 裡的原始回覆就能重算，不需要 `agy`：

```bash
python3 bench/score.py             # 從原始回覆重算三層分數
python3 bench/make_tier1.py && python3 bench/make_tier2.py && python3 bench/make_tier3.py
python3 bench/verify_tier1.py      # 重算第一層裡可計算的答案
python3 bench/audit_ambiguity.py   # 檢查 H1_arc2 的範例是否只指向一個答案
```

2026-12-22 重跑過一次：分數檔、題目檔和答案檔都與 repo 裡的逐位元相同，`verify_tier1.py` 回報 8 項相符、0 項不符、7 項無法用程式計算。

要跑新模型就沒這麼順。`bench/run-model.sh` 還在用發布前的目錄配置（`bench/tasks/`、`tasks2/`、`out/`），照現在的 repo 直接跑不起來，而且 agy 的測試自 2026-10-10 起暫停。`bench/render_readme.py` 是舊版 README 的產生器，執行它會覆蓋這份手寫的說明。

## 目錄

- `tasks/`：實際送給模型的題目全文。
- `truth/`：答案（資料，不是程式碼），[truth/README.md](truth/README.md) 說明兩次改 key。
- `results/`：分數 JSON，以及全部原始回覆、stderr、計時。
- `bench/`：生成器、runner、計分器、歧義稽核。
- 延伸說明：[runner 與並行度](docs/bench.zh-TW.md)。

## 授權

MIT，詳見 [LICENSE](LICENSE)。
