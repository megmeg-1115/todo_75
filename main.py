import tkinter as tk
from tkinter import ttk
from datetime import datetime

class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ToDo List")
        self.root.geometry("660x560")  # 横を少し広くして日付一覧を置く
        self.root.configure(bg="#f7f1ff")

        # 全タスクをここに保持する。表示用は毎回作り直す。
        # 1件の形：{"id": int, "text": str, "date": "YYYY-MM-DD", "done": bool}
        self.all_tasks = []
        self.next_id = 1
        self.current_date = datetime.today().strftime("%Y-%m-%d")

        title = tk.Label(
            root,
            text="ToDo List",
            bg="#f7f1ff",
            fg="#5c4b8a",
            font=("Meiryo", 18, "bold")
        )
        title.pack(pady=(12, 4))

        sub = tk.Label(
            root,
            text="日付を選んでやることを追加。日付ごとにチェックできます。",
            bg="#f7f1ff",
            fg="#7a6aa3",
            font=("Meiryo", 9)
        )
        sub.pack(pady=(0, 10))

        top_frame = tk.Frame(root, bg="#f7f1ff")
        top_frame.pack(fill="x", padx=12)

        # 左側：入力とリスト
        left_frame = tk.Frame(top_frame, bg="#f7f1ff")
        left_frame.pack(side="left", fill="both", expand=True)

        # 右側：日付一覧
        right_frame = tk.Frame(top_frame, bg="#f7f1ff", width=130)
        right_frame.pack(side="right", fill="y")
        self.date_list_frame = right_frame

        date_line = tk.Frame(left_frame, bg="#f7f1ff")
        date_line.pack(fill="x")

        tk.Label(
            date_line,
            text="日付(YYYY-MM-DD):",
            bg="#f7f1ff",
            fg="#4d4561",
            font=("Meiryo", 9)
        ).pack(side="left")

        self.date_entry = tk.Entry(date_line, width=12, font=("Meiryo", 9))
        self.date_entry.insert(0, self.current_date)
        self.date_entry.pack(side="left", padx=(4, 0))

        show_btn = tk.Button(
            date_line,
            text="この日を表示",
            command=self.change_date_from_entry,
            bg="#ffeef4",
            fg="#5c4b8a",
            relief="flat",
            font=("Meiryo", 9)
        )
        show_btn.pack(side="left", padx=(6, 0))

        entry_frame = tk.Frame(left_frame, bg="#f7f1ff")
        entry_frame.pack(padx=0, pady=(6, 0), fill="x")

        self.entry = tk.Entry(entry_frame, font=("Meiryo", 10))
        self.entry.pack(side="left", fill="x", expand=True, pady=4)

        add_btn = tk.Button(
            entry_frame,
            text="追加",
            command=self.add_task,
            bg="#ffdae8",
            fg="#67495b",
            activebackground="#ffcde0",
            relief="flat",
            font=("Meiryo", 9),
            width=6
        )
        add_btn.pack(side="left", padx=(6, 0))

        bar_frame = tk.Frame(left_frame, bg="#f7f1ff")
        bar_frame.pack(padx=0, pady=(14, 4), fill="x")

        self.progress = ttk.Progressbar(
            bar_frame,
            orient="horizontal",
            length=200,
            mode="determinate"
        )
        self.progress.pack(fill="x", expand=True)

        self.progress_label = tk.Label(
            left_frame,
            text="0 / 0 完了",
            bg="#f7f1ff",
            fg="#5c4b8a",
            font=("Meiryo", 9)
        )
        self.progress_label.pack(pady=(2, 6))

        hist_btn = tk.Button(
            left_frame,
            text="この日の記録を見る",
            command=self.show_day_summary,
            bg="#ffeef4",
            fg="#5c4b8a",
            relief="flat",
            font=("Meiryo", 9)
        )
        hist_btn.pack(pady=(0, 8), fill="x")

        list_frame_outer = tk.Frame(left_frame, bg="#f7f1ff")
        list_frame_outer.pack(pady=(0, 12), fill="both", expand=True)

        self.canvas = tk.Canvas(list_frame_outer, bg="#f7f1ff", highlightthickness=0)
        self.canvas.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(list_frame_outer, orient="vertical", command=self.canvas.yview)
        scrollbar.pack(side="right", fill="y")

        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.list_frame = tk.Frame(self.canvas, bg="#f7f1ff")
        self.canvas_window_id = self.canvas.create_window(
            (0, 0),
            window=self.list_frame,
            anchor="nw",
            width=self.canvas.winfo_reqwidth()
        )

        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.list_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.entry.bind("<Return>", lambda e: self.add_task())
        self.root.after(100, self.fix_canvas_width)

        # 日付一覧を最初に1つ作る
        self.refresh_date_list()
        # 表示も最初に出す（この時点では何も無い）
        self.refresh_task_list()

    def fix_canvas_width(self):
        self.canvas.itemconfig(self.canvas_window_id, width=self.canvas.winfo_width())

    def add_task(self):
        text = self.entry.get().strip()
        date_text = self.date_entry.get().strip()
        if not text:
            return
        if not date_text:
            date_text = datetime.today().strftime("%Y-%m-%d")

        task = {
            "id": self.next_id,
            "text": text,
            "date": date_text,
            "done": False
        }
        self.next_id += 1
        self.all_tasks.append(task)

        # 見ている日と同じなら表示も更新
        if date_text == self.current_date:
            self.refresh_task_list()

        # 日付一覧の更新
        self.refresh_date_list()

        self.entry.delete(0, tk.END)
        self.update_progress()

    def refresh_task_list(self):
        # 今表示しているlist_frameの中身をすべて消して、current_dateの分だけ描き直す
        for w in self.list_frame.winfo_children():
            w.destroy()

        for task in self.all_tasks:
            if task["date"] != self.current_date:
                continue

            row_frame = tk.Frame(self.list_frame, bg="#ffffff", bd=0, highlightthickness=0)
            row_frame.pack(fill="x", pady=4, padx=2)

            var = tk.BooleanVar(value=task["done"])
            chk = tk.Checkbutton(
                row_frame,
                variable=var,
                bg="#ffffff",
                activebackground="#ffffff",
                command=lambda t=task, v=var: self.on_check(t, v)
            )
            chk.pack(side="left", padx=(6, 6), pady=4)

            text_frame = tk.Frame(row_frame, bg="#ffffff")
            text_frame.pack(side="left", fill="x", expand=True)

            label = tk.Label(
                text_frame,
                text=task["text"],
                bg="#ffffff",
                fg="#4d4561",
                font=("Meiryo", 10)
            )
            label.pack(anchor="w")

            date_label = tk.Label(
                text_frame,
                text=f"📅 {task['date']}",
                bg="#ffffff",
                fg="#9a92ac",
                font=("Meiryo", 8)
            )
            date_label.pack(anchor="w", pady=(0, 2))

            del_btn = tk.Button(
                row_frame,
                text="×",
                command=lambda t=task: self.delete_task(t),
                bg="#ffe5ee",
                fg="#a54862",
                relief="flat",
                width=2
            )
            del_btn.pack(side="right", padx=6, pady=6)

        self.fix_canvas_width()
        self.update_progress()

    def on_check(self, task, var):
        task["done"] = bool(var.get())
        self.update_progress()

    def delete_task(self, task):
        self.all_tasks = [t for t in self.all_tasks if t["id"] != task["id"]]
        self.refresh_task_list()
        self.refresh_date_list()

    def update_progress(self):
        # 今見ている日付だけで進捗表示
        day_tasks = [t for t in self.all_tasks if t["date"] == self.current_date]
        total = len(day_tasks)
        done = sum(1 for t in day_tasks if t["done"])
        if total == 0:
            self.progress["value"] = 0
            self.progress_label.config(text="0 / 0 完了")
            return
        percent = (done / total) * 100
        self.progress["maximum"] = 100
        self.progress["value"] = percent
        self.progress_label.config(text=f"{done} / {total} 完了")

    def change_date_from_entry(self):
        date_text = self.date_entry.get().strip()
        if not date_text:
            return
        self.current_date = date_text
        self.refresh_task_list()

    def refresh_date_list(self):
        for w in self.date_list_frame.winfo_children():
            w.destroy()

        tk.Label(
            self.date_list_frame,
            text="日付一覧",
            bg="#f7f1ff",
            fg="#4d4561",
            font=("Meiryo", 9, "bold")
        ).pack(anchor="nw", pady=(0, 4))

        # 登録済み日付を古い順に並べる
        dates = sorted(set(t["date"] for t in self.all_tasks))
        if not dates:
            tk.Label(
                self.date_list_frame,
                text="まだなし",
                bg="#f7f1ff",
                fg="#7a6aa3",
                font=("Meiryo", 8)
            ).pack(anchor="nw")
            return

        for d in dates:
            b = tk.Button(
                self.date_list_frame,
                text=d,
                command=lambda x=d: self.jump_to_date(x),
                bg=("#ffeef4" if d == self.current_date else "#ffffff"),
                fg="#5c4b8a",
                relief="flat",
                font=("Meiryo", 8),
                width=12
            )
            b.pack(anchor="nw", pady=2)

    def jump_to_date(self, date_str):
        self.current_date = date_str
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, date_str)
        self.refresh_task_list()
        self.refresh_date_list()

    def show_day_summary(self):
        date_text = self.current_date
        day_tasks = [t for t in self.all_tasks if t["date"] == date_text]
        total = len(day_tasks)
        done = sum(1 for t in day_tasks if t["done"])

        win = tk.Toplevel(self.root)
        win.title(f"{date_text} の記録")
        win.geometry("320x280")
        win.configure(bg="#fff8fc")

        head = tk.Label(
            win,
            text=f"{date_text} の記録",
            bg="#fff8fc",
            fg="#5c4b8a",
            font=("Meiryo", 12, "bold")
        )
        head.pack(pady=(10, 4))

        info = tk.Label(
            win,
            text=f"完了 {done} / {total}",
            bg="#fff8fc",
            fg="#5c4b8a",
            font=("Meiryo", 10)
        )
        info.pack(pady=(0, 8))

        list_box = tk.Frame(win, bg="#fff8fc")
        list_box.pack(fill="both", expand=True, padx=10, pady=6)

        if not day_tasks:
            tk.Label(
                list_box,
                text="この日には登録されたタスクがありません。",
                bg="#fff8fc",
                fg="#7a6aa3",
                font=("Meiryo", 9)
            ).pack(anchor="w")
        else:
            for t in day_tasks:
                mark = "✔" if t["done"] else "・"
                tk.Label(
                    list_box,
                    text=f"{mark} {t['text']}",
                    bg="#fff8fc",
                    fg="#4d4561",
                    font=("Meiryo", 9)
                ).pack(anchor="w")

if __name__ == "__main__":
    root = tk.Tk()
    style = ttk.Style()
    style.theme_use("default")
    style.configure(
        "TProgressbar",
        troughcolor="#f3eaff",
        bordercolor="#f3eaff",
        background="#ff99c8"
    )
    app = TodoApp(root)
    root.mainloop()
