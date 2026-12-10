# 課表小工具 — 第 1 支影片程式碼

對應影片：《Python 新手第一支程式：用 SQLite 做一個課表小工具，30 分鐘做完》
檔案：`timetable.py`（Python 3 內建 `sqlite3`，不用裝任何套件）

> 不保證收入、不保證觀看數。2027/2/1 起 YPP 新申請門檻加倍（長片 8,000 小時／Shorts 2,000 萬次）。開頻道、兩步驟驗證、AdSense／身份／銀行驗證、W-8BEN、上傳，全部是 Mii 本人必須做的事，本包不代做。

## 如何跑

```bash
# 1. 確認 Python 3 有裝（3.10 以上都可以）
python3 --version

# 2. 進到這個資料夾，跑程式
python3 timetable.py
```

第一次跑會自動產生 `timetable.db`，那個檔案就是你的資料庫。
主選單：`1 加課／2 查全部／3 查某一天／4 刪課／0 離開`。

快速體驗（不想一堂一堂打）：

```bash
python3 timetable.py --demo    # 先加 3 堂示範課，再進主選單
python3 timetable.py --today   # 直接印今天的課表，不進選單
```

## 每段程式對應腳本哪個時間點

| 腳本時間 | 段落 | 對應程式碼 |
|---|---|---|
| 1:20–2:30 | 準備工作 | `python3 --version`、`import sqlite3`；整個檔案只有 `timetable.py`＋自動產生的 `timetable.db` |
| 2:30–4:30 | 步驟一：建資料庫、建表 | `init_db()`：`sqlite3.connect("timetable.db")`＋`CREATE TABLE IF NOT EXISTS courses (...)`，欄位 `id`、`name`、`weekday`、`period`、`classroom`；跑完 `ls` 會看到 `timetable.db` |
| 4:30–6:30 | 步驟二：加課、查課表 | `add_course()`：`INSERT INTO courses ... VALUES (?, ?, ?, ?)`；`list_by_weekday()`：`SELECT ... WHERE weekday = ? ORDER BY period`；`list_all()`：全部照星期、節次排 |
| 6:30–8:00 | 步驟三：刪課、加一點防呆 | `delete_course()`：`DELETE FROM courses WHERE id = ?`；`ask_int()`：星期打 8、節次打錯會重問、不當掉；課名空白會擋；主選單在 `main()` 的 `while True` 迴圈 |
| 8:00–9:15 | 常見卡關 | `no such table`＝`timetable.db` 跟 `timetable.py` 不在同一個資料夾；課加了卻不見＝`add_course()`／`delete_course()` 裡的 `conn.commit()` 被拿掉；`database is locked`＝兩個程式同時開同一個 `.db` 檔，或上一個沒關好 |

## 資料怎麼存

- 星期幾用數字存：1＝星期一 … 5＝星期五（`WEEKDAY_NAMES` 負責印成中文）
- 節次用數字存：1–10，這樣 `ORDER BY period` 才能照順序排
- 教室是文字，可空白
- 資料庫檔案 `timetable.db` 跟 `timetable.py` 放在同一個資料夾，備份、帶著走都只要複製這個檔案

## 延伸作業（影片結尾 CTA 用的那個）

1. 把自己這學期的課都加進去，跑 `python3 timetable.py --today` 看今天的課表
2. 試著加一個功能：查「明天」的課表，或加一個「已上完打勾」的功能
3. 卡住時，留言貼錯誤訊息的前兩行就好

## 常見問題

- **跑了卻沒看到 `timetable.db`？** 確認你是在這個資料夾跑的，`timetable.db` 會生在你下指令的那個資料夾。
- **加了課，關掉再開就不見？** 檢查 `add_course()` 裡有沒有 `conn.commit()`，沒存檔就等於沒寫進去。
- **`database is locked`？** 把其他正在跑這個程式的終端機關掉，重跑一次。
