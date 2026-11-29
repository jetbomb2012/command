# 詔令版本與狀態規範

唯一識別碼格式：`castle-YYYY-NNNNNNNN`。

狀態定義：
- `DRAFT`：草稿，未核准。
- `APPROVED`：包大人已核准，尚未完成公告欄部署。
- `PUBLISHED`：已部署公告欄並實際驗收。
- `SUPERSEDED`：已有更正版或後續版本取代。

每道詔令保存 JSON 原始資料、Markdown 文字、PNG 圖像、SHA-256 清單、核准紀錄、Git commit 及公告網址。更正採新增版本，不覆寫已核准或已發布版本。SHA-256 不等於數位簽章，也不能單獨證明發布者身分。
