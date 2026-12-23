# Kenneth Cheng · math-olympiad

## Cross-year practice · 跨年練習

Run `python scripts/topic_practice.py` to refresh both public language pages from the checked-in public topic records. The build uses `--check` to verify the PDF fingerprint, topic and clip counts, labels, and bilingual output. Keep raw manuscripts, original papers and private audit files outside the site.

更新讀本後，以 `python scripts/topic_practice.py --source <companion-directory>` 從附錄同編譯紀錄核對題號，並以 `pdftotext` 逐題確認可見標題嘅頁碼。讀本包含封面，PDF 頁碼比印刷頁碼多一。部分 TeX 標籤落在題目之前一頁，保留可見標題所在頁。只公開主題、編號、定位同連結。若題量、分類或影片清單改變，先逐項核對同更新驗證條件。

[English](https://skckenneth.github.io/math-olympiad/) · [繁體中文](https://skckenneth.github.io/math-olympiad/zh/) · [Directory](https://skckenneth.github.io/)

Competition archive, companion, chapters, subtitles and films. Use node scripts/sync-teaching-resources.mjs only for an intentional refresh from the approved public release. Normal builds use this repository alone.

## Maintenance · 維護

Use Node 22.19+ or 24, pnpm 11.7.0 and Python 3.10+. Run `pnpm install --frozen-lockfile`, `pnpm audit --audit-level low`, `pnpm run build`, then `pnpm preview`. Open `/math-olympiad/`. The Pages workflow checks the output on `main` before deployment and verifies the published revision. Each repository builds in isolation.

The editable, published page source is in `public/`, including its site-local HTML, JavaScript, styles and media. It originated in the [pre-migration Astro release](https://github.com/skcKenneth/skcKenneth.github.io/tree/2919653d5dd35fe60b695adf69715eeb31ee5f50). Retained source materials under `editorial/` where supplied are for editing and provenance. Changing a reference file alone does not regenerate its HTML. Astro copies the approved tree, emits the local crawler policy and runs the independent index and validation scripts. The validator rebuilds the sitemap, bilingual search where applicable and `release.json`. Keep private material out of the entire public repository.

以 `public/` 內中英文頁面為發佈版本。改動後同步檢查語言切換、站內搜尋、跨站回鏈、手機和桌機。替換圖檔、影片或教材時，核對來源後更新 `checksums.json` 內相應 SHA-256。提交前確認 `dist/` 只含本站公開資料。修改目錄或檔名時，同步更新舊頁轉址。保留使用中的活動編號及本機資料名稱。

For a rollback, check out a known good revision in a separate directory, rebuild it and verify its media checksums. Restore that version through a reviewed revert or a forward commit on `main`. Keep the current revision in history. Restore the destination before switching directory links. Never overwrite learners' local data.
