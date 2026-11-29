# 古堡自動發詔系統（CDG）

以 Python + Pillow 建立可重複使用的古堡詔令排版 MVP。版式依包大人提供的第十六詔手機截圖重建，包含紅金頂匾、詔號牌、正文、副本框、徽章、永生印璽、欽此及底部格言。

## 安全原則
- 本程式只產生 DRAFT 草稿，不自動發布，也不代表包大人核准。
- 正式發布前須逐字比對圖像與文字稿，經包大人核定。
- 每次輸出 PNG、Markdown 及 SHA-256 清單。
- SHA-256 用於檢查完整性，不單獨證明發布者身分。
- 正式版本不得直接覆寫；更正應保留版本及更正紀錄。

## 安裝與執行
安裝 Pillow，並安裝 Noto CJK 繁體中文字型（或用 --font 指定字型檔）。

    python -m pip install -r requirements.txt
    python decree_generator.py examples/decree-0017.json

預設輸出至 output/。本工具不連線 GitHub、不會自行刊登。

## 後續工程
1. 詔號登記簿與防重號鎖。
2. 核准簽核、角色權限與發布者身分驗證。
3. GitHub、古堡公告欄及 XOOPS 通知整合。
4. 歷史版本、撤銷與更正紀錄。
