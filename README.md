# 極媽光屬單人攻略（碧藍幻想 ヴェルサシア・ジェネシス 光ソロ）

網頁：`index.html`（純靜態單檔，可直接開啟；GitHub Pages 發佈於 repo 的 Pages 網址）。

內容整理自：
- ibuki 的影片「ヴェルサシア光ソロ 妥協なし編成 赤ルート・青ルート(スマホ単窓操作)」（2026-10-15）：影片每秒一格讀取後整理的紅 73T／藍 78T 逐回合操作、50 則留言問答、片尾神器頁。
- sus翔「極媽機制試煉圖文講解」（機制速覽）、NGA wshzhu「虛詐萬聖狗光極媽 solo」（對照章節）、gamewith／神ゲー攻略 行動表、note 與巴哈的光 solo 文章。
- 譯名依碧藍幻想中文維基（灰機）轉繁體。

## 目錄
- `index.html` 攻略網頁（建置產物，請勿手改）
- `src/template.html` 版面與固定內容
- `src/turns_red.js`、`src/turns_blue.js` 逐回合資料（`[T, 影片秒數, 敵HP%, 預兆, 操作, 防禦, 備註]`），`phases` 內含每階段注意事項
- `src/omens.js` 特動圖鑑資料
- `src/now.js` 「現在按什麼」作戰小抄的資料（階段、預兆列、循環四格）；`ref`／`refs`／`ex` 指向逐回合資料的回合（`r`＝紅、`b`＝藍），按鍵由該回合帶出，不另外抄寫
- `src/glossary.py` 日→中術語表（`NAMES` 會包成可切換顯示原名的標記，`VOCAB` 直接替換）
- `src/build.py`、`src/static_render.py` 建置腳本：套用術語表、把逐 T 與圖鑑預先渲染成靜態 HTML
- `src/notes/` 研究筆記；`src/analysis/` 影片逐段影格解析原始報告

## 重新建置
```bash
python src/build.py
```
會重新產生 `index.html`。

本頁為粉絲整理，非官方資料；影片、攻略內容版權屬原作者。
