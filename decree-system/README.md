# 古堡自動發詔系統（CDG）

本工程正式建置於 `jetbomb2012/command` repository，作為古堡長期詔令管理及自動排版系統。

## 母版與版式
第十六號詔為本案直接母版依據。現階段以包大人提供的第十六詔手機截圖重建紅金頂匾、詔號牌、正文、副本框、徽章、永生印璽、欽此及底部格言。此為程式化重建版，尚待與原始圖檔逐項校準，不宣稱像素級複製。

## 目錄
- `generator/decree_generator.py`：PNG、Markdown、SHA-256 產生器
- `schemas/decree.schema.json`：資料格式規格
- `examples/decree-0017.json`：第十七詔待核資料
- `records/README.md`：狀態、版本與封存規則
- `requirements.txt`：Python 相依套件

## 安裝與執行
安裝 Pillow 與支援繁體中文的 Noto CJK 字型，或以 `--font` 指定字型檔。

```bash
python -m pip install -r decree-system/requirements.txt
python decree-system/generator/decree_generator.py decree-system/examples/decree-0017.json --out /tmp/castle-decree-0017
```

產生 PNG、Markdown 與 SHA-256 清單。程式只接受 `DRAFT`，不會自動核准或發布。

## 永久流程
草稿建立 → 文字校勘 → 包大人核准 → 核准版封存 → SHA-256 校驗 → GitHub 正式存檔 → 公告欄部署 → 實際瀏覽驗收。

## 安全原則
- 不得因為 GitHub 有檔案就視為正式發布。
- DRAFT、APPROVED、PUBLISHED、SUPERSEDED 狀態必須分明。
- 正式版本不得覆寫；更正需保留舊版與更正理由。
- SHA-256 只檢查檔案完整性，發布者身分須由 GitHub 權限與核准紀錄另行驗證。
- 自動化不得繞過包大人最終核定。

## 現況
第一階段程式與資料結構已提交。第十七詔仍為待核草稿；尚未核准、尚未完成正式刊登。
