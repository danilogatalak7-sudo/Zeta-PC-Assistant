
import os
import sys
import string
import sqlite3
import platform
import threading
from pathlib import Path
from datetime import datetime
from tkinter import messagebox

import customtkinter as ctk
import psutil
from send2trash import send2trash


# =====================================================
# 1. НАСТРОЙКИ
# =====================================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

BG = "#090909"
PANEL = "#151515"
CARD = "#202020"
RED = "#FF2020"
DARK_RED = "#A80000"
HOVER_RED = "#CC0000"
WHITE = "#FFFFFF"
GRAY = "#999999"

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "zeta_data_fixed.db"

app = ctk.CTk()
app.title("Zeta PC Assistant")
app.geometry("1150x750")
app.minsize(950, 600)
app.configure(fg_color=BG)


# =====================================================
# 2. БАЗА ДАННЫХ
# =====================================================

db = sqlite3.connect(str(DB_PATH))
cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    created_at TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT,
    created_at TEXT
)
""")

db.commit()


# =====================================================
# 3. ОСНОВНОЙ ИНТЕРФЕЙС
# =====================================================

sidebar = ctk.CTkFrame(
    app,
    width=220,
    fg_color=PANEL,
    corner_radius=0
)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

content = ctk.CTkFrame(
    app,
    fg_color=BG,
    corner_radius=0
)
content.pack(side="right", fill="both", expand=True)

pages = {}
menu_buttons = []


def create_page(name):
    page = ctk.CTkFrame(
        content,
        fg_color=BG,
        corner_radius=0
    )
    pages[name] = page
    return page


def show_page(name):
    for page in pages.values():
        page.pack_forget()

    pages[name].pack(fill="both", expand=True)

    for button, page_name in menu_buttons:
        if page_name == name:
            button.configure(
                fg_color=DARK_RED,
                text_color=WHITE
            )
        else:
            button.configure(
                fg_color="transparent",
                text_color=GRAY
            )


# =====================================================
# 4. БОКОВОЕ МЕНЮ
# =====================================================

ctk.CTkLabel(
    sidebar,
    text="ZETA",
    font=("Arial", 36, "bold"),
    text_color=RED
).pack(pady=(30, 0))

ctk.CTkLabel(
    sidebar,
    text="PC ASSISTANT",
    font=("Arial", 13, "bold"),
    text_color=GRAY
).pack(pady=(0, 30))


def add_menu_button(text, page_name):
    button = ctk.CTkButton(
        sidebar,
        text=text,
        anchor="w",
        height=45,
        corner_radius=8,
        fg_color="transparent",
        hover_color="#420D0D",
        text_color=GRAY,
        font=("Arial", 14, "bold"),
        command=lambda: show_page(page_name)
    )

    button.pack(fill="x", padx=12, pady=5)
    menu_buttons.append((button, page_name))


# =====================================================
# 5. ГЛАВНАЯ СТРАНИЦА
# =====================================================

home_page = create_page("Главная")

ctk.CTkLabel(
    home_page,
    text="ZETA PC ASSISTANT",
    font=("Arial", 30, "bold"),
    text_color=RED
).pack(anchor="w", padx=25, pady=(25, 5))

ctk.CTkLabel(
    home_page,
    text="Панель управления компьютером",
    text_color=GRAY,
    font=("Arial", 14)
).pack(anchor="w", padx=25, pady=(0, 20))


# Информация о компьютере

info_frame = ctk.CTkFrame(
    home_page,
    fg_color=PANEL,
    corner_radius=12
)
info_frame.pack(fill="x", padx=25, pady=10)

computer_info = (
    f"Система: {platform.system()} {platform.release()}\n"
    f"Процессор: {platform.processor() or 'Не определён'}\n"
    f"Компьютер: {platform.node()}\n"
    f"Python: {platform.python_version()}"
)

ctk.CTkLabel(
    info_frame,
    text=computer_info,
    font=("Arial", 14),
    text_color=WHITE,
    justify="left"
).pack(anchor="w", padx=20, pady=20)


# Мониторинг системы

ctk.CTkLabel(
    home_page,
    text="МОНИТОРИНГ СИСТЕМЫ",
    font=("Arial", 20, "bold"),
    text_color=RED
).pack(anchor="w", padx=25, pady=(20, 10))

monitor_frame = ctk.CTkFrame(
    home_page,
    fg_color=PANEL,
    corner_radius=12
)
monitor_frame.pack(fill="x", padx=25, pady=5)

cpu_label = ctk.CTkLabel(
    monitor_frame,
    text="CPU: 0%",
    font=("Arial", 16, "bold")
)
cpu_label.pack(anchor="w", padx=20, pady=(15, 5))

cpu_bar = ctk.CTkProgressBar(
    monitor_frame,
    progress_color=RED
)
cpu_bar.pack(fill="x", padx=20, pady=5)
cpu_bar.set(0)

ram_label = ctk.CTkLabel(
    monitor_frame,
    text="RAM: 0%",
    font=("Arial", 16, "bold")
)
ram_label.pack(anchor="w", padx=20, pady=(15, 5))

ram_bar = ctk.CTkProgressBar(
    monitor_frame,
    progress_color=RED
)
ram_bar.pack(fill="x", padx=20, pady=5)
ram_bar.set(0)

disk_label = ctk.CTkLabel(
    monitor_frame,
    text="Диск: 0%",
    font=("Arial", 16, "bold")
)
disk_label.pack(anchor="w", padx=20, pady=(15, 5))

disk_bar = ctk.CTkProgressBar(
    monitor_frame,
    progress_color=RED
)
disk_bar.pack(fill="x", padx=20, pady=(5, 20))
disk_bar.set(0)


def update_stats():
    if not app.winfo_exists():
        return

    try:
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory()

        system_disk = os.environ.get("SystemDrive", "C:")
        disk = psutil.disk_usage(system_disk + "\\")

        cpu_label.configure(
            text=f"CPU: {cpu:.1f}%"
        )
        cpu_bar.set(cpu / 100)

        ram_label.configure(
            text=(
                f"RAM: {ram.percent:.1f}% "
                f"({ram.used / (1024 ** 3):.1f} GB / "
                f"{ram.total / (1024 ** 3):.1f} GB)"
            )
        )
        ram_bar.set(ram.percent / 100)

        disk_label.configure(
            text=(
                f"Диск: {disk.percent:.1f}% "
                f"({disk.free / (1024 ** 3):.1f} GB свободно)"
            )
        )
        disk_bar.set(disk.percent / 100)

    except Exception as error:
        print("Ошибка мониторинга:", error)

    app.after(1500, update_stats)


# =====================================================
# 6. СТРАНИЦА ЗАДАЧ
# =====================================================

tasks_page = create_page("Задачи")

ctk.CTkLabel(
    tasks_page,
    text="МОИ ЗАДАЧИ",
    font=("Arial", 30, "bold"),
    text_color=RED
).pack(anchor="w", padx=25, pady=25)

task_entry = ctk.CTkEntry(
    tasks_page,
    placeholder_text="Введите новую задачу...",
    height=40
)
task_entry.pack(fill="x", padx=25, pady=5)

tasks_frame = ctk.CTkScrollableFrame(
    tasks_page,
    fg_color=PANEL
)
tasks_frame.pack(
    fill="both",
    expand=True,
    padx=25,
    pady=15
)


def refresh_tasks():
    for widget in tasks_frame.winfo_children():
        widget.destroy()

    cursor.execute(
        "SELECT id, title FROM tasks ORDER BY id DESC"
    )

    for task_id, title in cursor.fetchall():
        row = ctk.CTkFrame(
            tasks_frame,
            fg_color=CARD
        )
        row.pack(fill="x", pady=5, padx=5)

        ctk.CTkLabel(
            row,
            text=title,
            font=("Arial", 14),
            wraplength=550
        ).pack(side="left", padx=12, pady=12)

        ctk.CTkButton(
            row,
            text="Удалить",
            width=85,
            fg_color=DARK_RED,
            hover_color=HOVER_RED,
            command=lambda i=task_id: delete_task(i)
        ).pack(side="right", padx=10, pady=8)


def add_task():
    title = task_entry.get().strip()

    if not title:
        messagebox.showwarning(
            "Zeta",
            "Введите название задачи."
        )
        return

    cursor.execute(
        """
        INSERT INTO tasks (title, created_at)
        VALUES (?, ?)
        """,
        (
            title,
            datetime.now().strftime("%d.%m.%Y %H:%M")
        )
    )

    db.commit()
    task_entry.delete(0, "end")
    refresh_tasks()


def delete_task(task_id):
    cursor.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )
    db.commit()
    refresh_tasks()


ctk.CTkButton(
    tasks_page,
    text="＋ ДОБАВИТЬ ЗАДАЧУ",
    fg_color=RED,
    hover_color=HOVER_RED,
    height=42,
    command=add_task
).pack(fill="x", padx=25, pady=(0, 15))


# =====================================================
# 7. СТРАНИЦА ЗАМЕТОК
# =====================================================

notes_page = create_page("Заметки")

ctk.CTkLabel(
    notes_page,
    text="МОИ ЗАМЕТКИ",
    font=("Arial", 30, "bold"),
    text_color=RED
).pack(anchor="w", padx=25, pady=20)

note_title = ctk.CTkEntry(
    notes_page,
    placeholder_text="Название заметки...",
    height=40
)
note_title.pack(fill="x", padx=25, pady=5)

note_text = ctk.CTkTextbox(
    notes_page,
    height=180,
    fg_color=PANEL
)
note_text.pack(
    fill="both",
    expand=True,
    padx=25,
    pady=10
)

selected_note_id = None

notes_list_frame = ctk.CTkScrollableFrame(
    notes_page,
    fg_color=PANEL,
    height=130
)
notes_list_frame.pack(fill="x", padx=25, pady=10)


def clear_note():
    global selected_note_id

    selected_note_id = None
    note_title.delete(0, "end")
    note_text.delete("1.0", "end")


def load_note(note_id):
    global selected_note_id

    cursor.execute(
        "SELECT title, content FROM notes WHERE id = ?",
        (note_id,)
    )

    note = cursor.fetchone()

    if note:
        selected_note_id = note_id

        note_title.delete(0, "end")
        note_title.insert(0, note[0])

        note_text.delete("1.0", "end")
        note_text.insert("1.0", note[1] or "")


def refresh_notes():
    for widget in notes_list_frame.winfo_children():
        widget.destroy()

    cursor.execute(
        "SELECT id, title FROM notes ORDER BY id DESC"
    )

    notes = cursor.fetchall()

    for note_id, title in notes:
        row = ctk.CTkFrame(
            notes_list_frame,
            fg_color=CARD
        )
        row.pack(fill="x", padx=5, pady=3)

        ctk.CTkButton(
            row,
            text=title,
            anchor="w",
            fg_color="transparent",
            hover_color="#420D0D",
            command=lambda i=note_id: load_note(i)
        ).pack(side="left", fill="x", expand=True, padx=5)

        ctk.CTkButton(
            row,
            text="X",
            width=35,
            fg_color=DARK_RED,
            hover_color=HOVER_RED,
            command=lambda i=note_id: delete_note(i)
        ).pack(side="right", padx=5, pady=5)


def save_note():
    global selected_note_id

    title = note_title.get().strip()
    content_text = note_text.get("1.0", "end").strip()

    if not title:
        messagebox.showwarning(
            "Zeta",
            "Введите название заметки."
        )
        return

    if selected_note_id is None:
        cursor.execute(
            """
            INSERT INTO notes (title, content, created_at)
            VALUES (?, ?, ?)
            """,
            (
                title,
                content_text,
                datetime.now().strftime("%d.%m.%Y %H:%M")
            )
        )
    else:
        cursor.execute(
            """
            UPDATE notes
            SET title = ?, content = ?
            WHERE id = ?
            """,
            (title, content_text, selected_note_id)
        )

    db.commit()
    clear_note()
    refresh_notes()

    messagebox.showinfo(
        "Zeta",
        "Заметка сохранена!"
    )


def delete_note(note_id):
    global selected_note_id

    cursor.execute(
        "DELETE FROM notes WHERE id = ?",
        (note_id,)
    )

    db.commit()

    if selected_note_id == note_id:
        clear_note()

    refresh_notes()


notes_buttons = ctk.CTkFrame(
    notes_page,
    fg_color="transparent"
)
notes_buttons.pack(fill="x", padx=25, pady=5)

ctk.CTkButton(
    notes_buttons,
    text="СОХРАНИТЬ",
    fg_color=RED,
    hover_color=HOVER_RED,
    command=save_note
).pack(side="left", expand=True, fill="x", padx=5)

ctk.CTkButton(
    notes_buttons,
    text="НОВАЯ ЗАМЕТКА",
    fg_color=DARK_RED,
    hover_color=HOVER_RED,
    command=clear_note
).pack(side="left", expand=True, fill="x", padx=5)


# =====================================================
# 8. ZETA DISK CLEANER
# =====================================================

cleaner_page = create_page("Очистка диска")

ctk.CTkLabel(
    cleaner_page,
    text="DISK CLEANER",
    font=("Arial", 30, "bold"),
    text_color=RED
).pack(anchor="w", padx=25, pady=(25, 5))

ctk.CTkLabel(
    cleaner_page,
    text="Поиск файлов размером от 1 GB",
    text_color=GRAY
).pack(anchor="w", padx=25, pady=5)

drives = [
    f"{letter}:\\"
    for letter in string.ascii_uppercase
    if os.path.exists(f"{letter}:\\")
]

disk_select = ctk.CTkOptionMenu(
    cleaner_page,
    values=drives if drives else ["C:\\"],
    fg_color=DARK_RED,
    button_color=RED,
    button_hover_color=HOVER_RED
)
disk_select.pack(anchor="w", padx=25, pady=10)

disk_info = ctk.CTkLabel(
    cleaner_page,
    text="Выбери диск для сканирования.",
    text_color=WHITE
)
disk_info.pack(anchor="w", padx=25, pady=5)

files_frame = ctk.CTkScrollableFrame(
    cleaner_page,
    fg_color=PANEL
)
files_frame.pack(
    fill="both",
    expand=True,
    padx=25,
    pady=10
)

found_files_entry = []
scan_in_progress = False


def scan_disk():
    global scan_in_progress

    if scan_in_progress:
        return

    found_files_entry.clear()

    for widget in files_frame.winfo_children():
        widget.destroy()

    disk = disk_select.get()

    disk_info.configure(
        text="Сканирование... Это может занять некоторое время."
    )

    scan_button.configure(state="disabled")
    scan_in_progress = True

    def worker():
        results = []

        ignored = {
            "Windows",
            "Program Files",
            "Program Files (x86)",
            "ProgramData",
            "$Recycle.Bin",
            "System Volume Information",
            "Recovery"
        }

        def on_error(error):
            pass

        try:
            for root, dirs, files in os.walk(
                disk,
                topdown=True,
                onerror=on_error
            ):
                dirs[:] = [
                    directory
                    for directory in dirs
                    if directory not in ignored
                ]

                for filename in files:
                    path = os.path.join(root, filename)

                    try:
                        if os.path.islink(path):
                            continue

                        size = os.path.getsize(path)

                        if size >= 1024 ** 3:
                            results.append((path, size))

                    except OSError:
                        continue

            results.sort(
                key=lambda item: item[1],
                reverse=True
            )

            app.after(
                0,
                lambda: show_scan_results(results)
            )

        except Exception as error:
            app.after(
                0,
                lambda e=str(error): scan_failed(e)
            )

    threading.Thread(
        target=worker,
        daemon=True
    ).start()


def scan_failed(error):
    global scan_in_progress

    scan_in_progress = False
    scan_button.configure(state="normal")

    disk_info.configure(
        text="Ошибка сканирования."
    )

    messagebox.showerror(
        "Zeta Cleaner",
        error
    )


def show_scan_results(results):
    global scan_in_progress

    scan_in_progress = False
    scan_button.configure(state="normal")

    if not results:
        disk_info.configure(
            text="Больших файлов не найдено."
        )
        return

    disk_info.configure(
        text=f"Найдено файлов: {len(results)}"
    )

    for path, size in results:
        gb = size / (1024 ** 3)

        row = ctk.CTkFrame(
            files_frame,
            fg_color=CARD
        )
        row.pack(fill="x", padx=5, pady=5)

        checkbox = ctk.CTkCheckBox(
            row,
            text=f"{os.path.basename(path)} | {gb:.2f} GB"
        )
        checkbox.pack(anchor="w", padx=10, pady=5)

        ctk.CTkLabel(
            row,
            text=path,
            text_color=GRAY,
            wraplength=700,
            justify="left"
        ).pack(anchor="w", padx=10, pady=5)

        found_files_entry.append((checkbox, path))


def delete_selected():
    selected = [
        path
        for checkbox, path in found_files_entry
        if checkbox.get()
    ]

    if not selected:
        messagebox.showinfo(
            "Zeta Cleaner",
            "Сначала выбери файлы."
        )
        return

    confirm = messagebox.askyesno(
        "Подтверждение",
        f"Выбрано файлов: {len(selected)}\n\n"
        "Отправить их в Корзину Windows?"
    )

    if not confirm:
        return

    deleted = 0
    failed = 0

    for path in selected:
        try:
            if (
                os.path.isfile(path)
                and not os.path.islink(path)
            ):
                send2trash(path)
                deleted += 1
            else:
                failed += 1

        except OSError:
            failed += 1

    messagebox.showinfo(
        "Zeta Cleaner",
        f"Отправлено в Корзину: {deleted}\n"
        f"Не удалось переместить: {failed}"
    )

    scan_disk()


scan_button = ctk.CTkButton(
    cleaner_page,
    text="СКАНИРОВАТЬ ДИСК",
    fg_color=RED,
    hover_color=HOVER_RED,
    height=45,
    command=scan_disk
)
scan_button.pack(fill="x", padx=25, pady=5)

ctk.CTkButton(
    cleaner_page,
    text="ОТПРАВИТЬ В КОРЗИНУ",
    fg_color=DARK_RED,
    hover_color=HOVER_RED,
    height=45,
    command=delete_selected
).pack(fill="x", padx=25, pady=(5, 15))


# =====================================================
# 9. МЕНЮ
# =====================================================

add_menu_button("🏠  Главная", "Главная")
add_menu_button("✅  Задачи", "Задачи")
add_menu_button("📝  Заметки", "Заметки")
add_menu_button("🗑  Очистка диска", "Очистка диска")


# =====================================================
# 10. ЗАКРЫТИЕ ПРОГРАММЫ
# =====================================================

def close_app():
    try:
        db.commit()
        db.close()
    finally:
        app.destroy()


app.protocol("WM_DELETE_WINDOW", close_app)


# =====================================================
# 11. ЗАПУСК
# =====================================================

refresh_tasks()
refresh_notes()

show_page("Главная")
update_stats()

app.mainloop()
