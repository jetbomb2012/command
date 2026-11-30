---
layout: post
title: 古堡詔令圖片掛載複測（非正式測試）
date: 2026-12-01 00:11:00 +0800
permalink: /blog/decree-image-mount-retest/
description: 重新驗證 GitHub Pages 專案站 baseurl 與詔令圖片路徑，非正式詔令，不占用正式詔號。
image: decree-standard-visual-test.svg
---

![古堡詔令標準視覺測試：見詔如見包大人親臨]({{ '/assets/img/decree-standard-visual-test.svg' | relative_url }})

<badge>非正式掛圖複測｜不占用正式詔號</badge>

奉天承運，古堡詔令。

**測試目的：** 重新驗證 GitHub Pages 專案站的圖片掛載路徑。

**路徑規則：**
- Repository 內實際檔案：`assets/img/decree-standard-visual-test.svg`
- 網站部署 baseurl：`/command`
- 本頁圖片網址由 Jekyll `relative_url` 自動組成，不在正文手動重複拼接 Repository 名稱。

**驗收項目：**
一、公告頁可正常開啟。
二、公告正文上方的詔令圖片可正常載入。
三、圖片網址應解析為 `/command/assets/img/decree-standard-visual-test.svg`。
四、重新讀取 GitHub 正本，核對提交內容與路徑。
五、實際網站未通過瀏覽器驗收前，不得宣稱完成。

**聲明：本頁僅為技術複測，不是第二十一號正式詔令，不新增、不占用任何正式詔號。**

發布性質：非正式測試稿。
