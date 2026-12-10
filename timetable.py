#!/usr/bin/env python3
"""
課表小工具 — Python 新手第一支程式
YouTube 第 1 支影片《Python 新手第一支程式：用 SQLite 做一個課表小工具，30 分鐘做完》示範程式碼

功能：加課、查全部、查某一天、刪課，資料存在 SQLite（timetable.db）
只需要 Python 3，不用裝任何套件。

用法：
    python3 timetable.py
    python3 timetable.py --demo   # 先加 3 堂示範課，再進主選單
    python3 timetable.py --today  # 直接印今天的課表（1=星期一 ... 7=星期日，週末印提示）
"""

import sqlite3
import sys
from datetime import date

DB_NAME = "timetable.db"

WEEKDAY_NAMES = {1: "星期一", 2: "星期二", 3: "星期三", 4: "星期四", 5: "星期五", 6: "星期六", 7: "星期日"}


def get_conn():
    """連到資料庫。如果 timetable.db 還不存在，SQLite 會幫你建一個新的。"""
    return sqlite3.connect(DB_NAME)


def init_db():
    """建表。表名 courses，欄位：id、課名、星期幾、節次、教室。"""
    conn = get_conn()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS courses (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            name      TEXT    NOT NULL,
            weekday   INTEGER NOT NULL,
            period    INTEGER NOT NULL,
            classroom TEXT    NOT NULL DEFAULT ''
        )
        """
    )
    conn.commit()
    conn.close()


def add_course(name, weekday, period, classroom=""):
    """加一堂課。回傳新課程的 id。"""
    conn = get_conn()
    cursor = conn.execute(
        "INSERT INTO courses (name, weekday, period, classroom) VALUES (?, ?, ?, ?)",
        (name, weekday, period, classroom),
    )
    conn.commit()  # 一定要 commit，不然關掉程式資料就不見了
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def list_all():
    """查全部課程，照星期、節次排好。"""
    conn = get_conn()
    rows = conn.execute(
        "SELECT id, name, weekday, period, classroom FROM courses ORDER BY weekday, period"
    ).fetchall()
    conn.close()
    return rows


def list_by_weekday(weekday):
    """查某一天的課，照節次排好。"""
    conn = get_conn()
    rows = conn.execute(
        "SELECT id, name, weekday, period, classroom FROM courses "
        "WHERE weekday = ? ORDER BY period",
        (weekday,),
    ).fetchall()
    conn.close()
    return rows


def delete_course(course_id):
    """刪一堂課。回傳 True 表示真的有刪到，False 表示編號不存在。"""
    conn = get_conn()
    cursor = conn.execute("DELETE FROM courses WHERE id = ?", (course_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


def print_courses(rows):
    """把查詢結果印成課表樣子。"""
    if not rows:
        print("目前沒有課。先選 1 加一堂課吧！")
        return
    print(f"{'編號':<6}{'課程':<16}{'星期':<8}{'節次':<6}教室")
    print("-" * 50)
    for course_id, name, weekday, period, classroom in rows:
        print(f"{course_id:<6}{name:<16}{WEEKDAY_NAMES.get(weekday, str(weekday)):<8}第 {period} 節  {classroom}")


def ask_int(prompt, low, high):
    """問一個整數，輸入錯誤或超出範圍就重問，不會直接當掉。"""
    while True:
        text = input(prompt).strip()
        try:
            value = int(text)
        except ValueError:
            print(f"請輸入數字（{low} 到 {high}）。")
            continue
        if value < low or value > high:
            print(f"請輸入 {low} 到 {high} 之間的數字。")
            continue
        return value


def seed_demo():
    """示範資料：加 3 堂真實課表上的課（TronClass S1121132 顧晉瑋 1151 學期，
    2026-12-10 抓取；各取該課的第一節當代表節次）。
    注意：這是顧晉瑋的課表，不是 Mii（李羿慧 s1131241）的課表。"""
    add_course("統計學（一）", 2, 2, "主顧303")
    add_course("資料庫系統實作", 3, 5, "任垣5C310")
    add_course("資訊安全技術應用實務", 5, 5, "主顧316")
    print("已加入 3 堂課（星期二 1 堂、星期三 1 堂、星期五 1 堂）。")


def main():
    init_db()

    if "--demo" in sys.argv:
        if not list_all():
            seed_demo()
        else:
            print("資料庫裡已經有課了，這次就不加示範課。")

    if "--today" in sys.argv:
        weekday = date.today().isoweekday()  # 1=星期一 ... 7=星期日
        if weekday > 5:
            print(f"今天是{WEEKDAY_NAMES[weekday]}，沒有排課，休息一下吧！")
        else:
            print(f"今天是{WEEKDAY_NAMES[weekday]}，你的課表：")
            print_courses(list_by_weekday(weekday))
        return

    print("=== 課表小工具 ===")
    print("資料存在 timetable.db，關掉再開都還在。")
    while True:
        print()
        print("1 加課  2 查全部  3 查某一天  4 刪課  0 離開")
        choice = input("請選擇：").strip()

        if choice == "1":
            name = input("課名：").strip()
            if not name:
                print("課名不能空白喔，再試一次。")
                continue
            weekday = ask_int("星期幾（1=星期一 ... 5=星期五）：", 1, 5)
            period = ask_int("第幾節（1-10）：", 1, 10)
            classroom = input("教室（可空白）：").strip()
            new_id = add_course(name, weekday, period, classroom)
            print(f"加好了！編號是 {new_id}。")

        elif choice == "2":
            print_courses(list_all())

        elif choice == "3":
            weekday = ask_int("查星期幾（1=星期一 ... 5=星期五）：", 1, 5)
            print(f"{WEEKDAY_NAMES[weekday]}的課表：")
            print_courses(list_by_weekday(weekday))

        elif choice == "4":
            print_courses(list_all())
            course_id = ask_int("要刪哪一堂？輸入編號：", 1, 999999)
            if delete_course(course_id):
                print("刪掉了。")
            else:
                print("沒有這個編號，確認一下再試一次。")

        elif choice == "0":
            print("掰掰，明天上課見！")
            break

        else:
            print("沒有這個選項，請輸入 0-4。")


if __name__ == "__main__":
    main()
