[English](scoring.md) · [繁體中文](scoring.zh-TW.md)

# 計分

[回 README](../README.md)

`bench/score.py` 怎麼把一份原始回覆變成分數，以及怎麼分辨模型失敗和基礎設施失敗。

## 一則回覆怎麼計分

計分完全機械化。題目要求每份回覆最後一行是 `FINAL: <answer>`，計分器抓最後一個這種格式的行，取上面的答案，跟 `truth/tier{1,2,3}.json` 比對。比對前會先正規化答案：只留小寫的 ASCII 字母和數字，標點全部拿掉。結果寫進 `results/scores-tier{1,2,3}.json`，並印出比較表。

## 空回覆

空回覆不會被默默丟掉：

1. **模型超過自己的時間預算就算 0 分，不剔除。** 剔除逾時等於偏袒最慢的模型。逾時後重跑答出來的格子，按實際答案計分，另外列在「timeout then retry」那一欄。（舊版計分器會把這種格子釘在 0 分；後來發現 runner 會用空檔蓋掉已經答對的結果，那條規則就撤掉了。）
2. **基礎設施失敗（配額、節流、認證）排除不計**，那不是模型的問題。兩者靠 stderr 內容與耗時區分。

計分器在 stderr 裡找的標記：基礎設施失敗是 `eligibility check failed`、`authentication required`、`quota`、`resource_exhausted`；逾時是 `timeout waiting for response`。沒有輸出、非正常結束且耗時 590 秒以上，也視為逾時，因為 Tier 2、Tier 3 的 `agy --print-timeout` 是 600 秒。用來區分「被節流」和「真的逾時」的耗時表在 [bench.md](bench.zh-TW.md)。
