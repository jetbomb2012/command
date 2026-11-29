# 古堡詔令固定底圖制度

本工程位於 `jetbomb2012/command`，負責古堡詔令的長期格式與發布規範。

## 唯一固定底圖

- 固定底圖：`assets/decree-background.svg`
- 原始檔：`decree-system/assets/decree-background.svg`
- 此圖不含詔令編號、日期、受文者、主旨或正文。
- 每一道詔令網頁均直接引用同一張底圖，不複製、不重繪、不逐次填碼。
- 詔號、日期、主旨及正文只寫在網頁文章文字中，避免圖片與文章出現兩套編號。
- 不得把第十六詔含有「第十六號」及其正文的完整截圖當成第十七詔圖片；共用的是無編碼的固定底圖。

網頁引用方式：

```html
<img src="https://raw.githubusercontent.com/jetbomb2012/command/main/decree-system/assets/decree-background.svg"
     alt="古堡詔令固定底圖">
```

## 發布規則

1. 文章標題及文章內文負責呈現詔號與完整詔文。
2. 每篇文章只貼上方同一張固定底圖，不再生成帶有詔號的個別詔書圖片。
3. 更換詔文時只更新文章文字，不修改固定底圖。
4. 固定底圖若需修訂，須經包大人核准，並保留版本紀錄。
5. 詔令狀態仍依 `records/README.md` 管理；核准不等於已完成網站刊登及驗收。

## 自動排版程式

`generator/decree_generator.py` 為舊版逐張詔書圖產生器，僅供歷史留存與參考；不得再用它為每道新詔令產生帶有不同編號的圖片。新詔令採「文章文字 + 共用固定底圖」方式發布。

## 安全與版本

- 唯一識別碼格式：`castle-YYYY-NNNNNNNN`。
- 狀態：`DRAFT`、`APPROVED`、`PUBLISHED`、`SUPERSEDED`。
- 正式版本不得無痕覆寫；更正須保留原因及版本紀錄。
- SHA-256 用於檔案完整性校驗，不單獨代表核准或發布身分。
- 包大人保留最終核定權。
