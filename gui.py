import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from tkinter import filedialog
from tkcalendar import DateEntry
import csv

class MainWindow:
    def __init__(self, root, db_manager):
        self.root = root
        self.db = db_manager
        self.root.title("АІС 'Агро-Облік' (Курсова робота)")
        self.root.geometry("1200x700")

        # Змінні для сортування
        self.sort_column_name = "wl.work_date"
        self.sort_descending = True
        
        # Карта відповідності колонок інтерфейсу до колонок SQL
        self.column_map = {
            "date": "wl.work_date",
            "employee": "e.full_name",
            "machinery": "m.machinery_name",
            "field": "f.field_number",
            "operation": "o.operation_name",
            "amount": "wl.amount_done"
        }

        self.setup_styles()
        self.create_menu()
        self.create_widgets()
        self.refresh_data()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", rowheight=25, font=('Arial', 10))
        style.configure("Treeview.Heading", font=('Arial', 10, 'bold'))

    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        ref_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Довідники", menu=ref_menu)
        ref_menu.add_command(label="Працівники", command=self.open_employee_manager)
        ref_menu.add_command(label="Техніка", command=self.open_machinery_manager)
        
        report_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Звіти", menu=report_menu)
        report_menu.add_command(label="Звіт по працівниках (CSV)", command=self.generate_report)
        
        menubar.add_command(label="Вихід", command=self.root.quit)

    def create_widgets(self):
        # --- Панель інструментів ---
        toolbar = tk.Frame(self.root, bd=1, relief=tk.RAISED)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

        # Кнопки керування
        btn_frame = tk.Frame(toolbar)
        btn_frame.pack(side=tk.LEFT)
        
        tk.Button(btn_frame, text="+ Додати", command=self.open_add_work_dialog, bg="#28a745", fg="white", width=10).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Редагувати", command=self.edit_record, width=10).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Видалити", command=self.delete_record, bg="#dc3545", fg="white", width=10).pack(side=tk.LEFT, padx=2)

        # Пошук
        search_frame = tk.Frame(toolbar)
        search_frame.pack(side=tk.RIGHT)
        
        tk.Label(search_frame, text="Пошук:").pack(side=tk.LEFT, padx=5)
        self.search_entry = tk.Entry(search_frame, width=25)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind('<Return>', lambda event: self.refresh_data()) # Пошук по Enter
        
        tk.Button(search_frame, text="Знайти", command=self.refresh_data).pack(side=tk.LEFT, padx=5)
        tk.Button(search_frame, text="Скинути", command=self.reset_search).pack(side=tk.LEFT, padx=2)

        # --- Таблиця ---
        columns = ("id", "date", "employee", "machinery", "field", "operation", "amount", "unit")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", selectmode="browse")

        headers = ["ID", "Дата ▼", "Працівник", "Техніка", "Поле", "Робота", "Обсяг", "Од."]
        widths = [40, 90, 200, 200, 100, 150, 80, 50]

        for col, text, width in zip(columns, headers, widths):
            self.tree.heading(col, text=text, command=lambda c=col: self.sort_by_column(c))
            self.tree.column(col, width=width, anchor=tk.CENTER if width < 100 else tk.W)

        scrollbar = ttk.Scrollbar(self.root, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    # ================= ЛОГІКА ПОШУКУ ТА СОРТУВАННЯ =================

    def reset_search(self):
        self.search_entry.delete(0, tk.END)
        self.refresh_data()

    def sort_by_column(self, col):
        """Обробка кліку по заголовку таблиці."""
        # Отримуємо SQL назву колонки
        sql_col = self.column_map.get(col)
        if not sql_col: return

        # Змінюємо напрямок
        if self.sort_column_name == sql_col:
            self.sort_descending = not self.sort_descending
        else:
            self.sort_column_name = sql_col
            self.sort_descending = False # За замовчуванням ASC

        self.refresh_data()

    def refresh_data(self):
        """Завантаження даних з урахуванням пошуку і сортування."""
        for row in self.tree.get_children():
            self.tree.delete(row)

        # Базовий запит
        base_query = """
            SELECT wl.id, wl.work_date, e.full_name, 
                   CONCAT(m.machinery_name, ' (', m.registration_number, ')'), 
                   f.field_number, o.operation_name, wl.amount_done, o.unit_of_measure
            FROM work_log wl
            JOIN employees e ON wl.employee_id = e.id
            JOIN machinery m ON wl.machinery_id = m.id
            JOIN fields f ON wl.field_id = f.id
            JOIN operations o ON wl.operation_id = o.id
        """

        # Додаємо пошук (WHERE)
        search_text = self.search_entry.get()
        params = []
        if search_text:
            base_query += " WHERE e.full_name LIKE %s OR m.machinery_name LIKE %s OR o.operation_name LIKE %s"
            search_pattern = f"%{search_text}%"
            params = [search_pattern, search_pattern, search_pattern]

        # Додаємо сортування (ORDER BY)
        direction = "DESC" if self.sort_descending else "ASC"
        base_query += f" ORDER BY {self.sort_column_name} {direction}"

        rows = self.db.fetch_query(base_query, tuple(params) if params else None)
        for row in rows:
            self.tree.insert("", tk.END, values=row)

    # ================= ЗВІТНІСТЬ =================
    
    def generate_report(self):
        """Генерує звіт по зарплаті (Виправлено відображення даних)."""
        win = tk.Toplevel(self.root)
        win.title("Звіт: Нарахування зарплати")
        win.geometry("700x450")

        lbl_title = tk.Label(win, text="Відомість нарахування зарплати", font=("Arial", 14, "bold"))
        lbl_title.pack(pady=10)

        cols = ("employee", "pos", "count", "salary")
        tree = ttk.Treeview(win, columns=cols, show="headings", height=10)
        
        tree.heading("employee", text="ПІБ Працівника")
        tree.heading("pos", text="Посада")
        tree.heading("count", text="Роботи (шт)")
        tree.heading("salary", text="До видачі (грн)")
        
        tree.column("employee", width=200)
        tree.column("pos", width=150)
        tree.column("count", width=100, anchor=tk.CENTER)
        tree.column("salary", width=150, anchor=tk.E)

        tree.pack(fill=tk.BOTH, expand=True, padx=10)

        # --- ВИПРАВЛЕНИЙ ЗАПИТ (LEFT JOIN замість JOIN) ---
        query = """
            SELECT 
                e.full_name, 
                IFNULL(p.position_name, 'Не вказано'), -- Якщо посади немає, пишемо 'Не вказано'
                COUNT(wl.id) as operations_count, 
                SUM(wl.amount_done * o.cost_per_unit) as total_salary
            FROM work_log wl
            JOIN employees e ON wl.employee_id = e.id
            LEFT JOIN positions p ON e.position_id = p.id    -- <--- БУЛО JOIN, СТАЛО LEFT JOIN
            JOIN operations o ON wl.operation_id = o.id
            GROUP BY e.id, e.full_name, p.position_name
            ORDER BY total_salary DESC
        """
        
        # Додаємо print для діагностики (результат буде в терміналі VS Code)
        print("Виконується запит звіту...")
        data = self.db.fetch_query(query)
        print(f"Знайдено рядків для звіту: {len(data)}")

        total_fund = 0.0

        for row in data:
            salary = row[3] if row[3] is not None else 0.0 # Захист від NULL у сумі
            total_fund += float(salary)
            
            formatted_row = (
                row[0], 
                row[1], 
                row[2], 
                f"{salary:,.2f} грн"
            )
            tree.insert("", tk.END, values=formatted_row)

        footer_frame = tk.Frame(win, bg="#f0f0f0", bd=1, relief=tk.SUNKEN)
        footer_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(footer_frame, text="РАЗОМ:", font=("Arial", 12, "bold"), bg="#f0f0f0").pack(side=tk.LEFT, padx=10, pady=10)
        tk.Label(footer_frame, text=f"{total_fund:,.2f} грн", font=("Arial", 12, "bold"), fg="green", bg="#f0f0f0").pack(side=tk.RIGHT, padx=10, pady=10)

        def save_csv():
            filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
            if filename:
                try:
                    with open(filename, mode='w', newline='', encoding='utf-8-sig') as file:
                        writer = csv.writer(file, delimiter=';')
                        writer.writerow(["ПІБ", "Посада", "Кількість", "Зарплата"])
                        for row in data:
                            sal = row[3] if row[3] is not None else 0.0
                            writer.writerow([row[0], row[1], row[2], f"{sal:.2f}".replace('.', ',')])
                        writer.writerow([])
                        writer.writerow(["", "", "РАЗОМ:", f"{total_fund:.2f}".replace('.', ',')])
                    messagebox.showinfo("Успіх", "Збережено!")
                except Exception as e:
                    messagebox.showerror("Помилка", str(e))

        tk.Button(win, text="Зберегти в Excel", command=save_csv, bg="#007bff", fg="white").pack(pady=10)

    def delete_record(self):
        selected = self.tree.selection()
        if not selected: return
        rid = self.tree.item(selected)['values'][0]
        if messagebox.askyesno("?", f"Видалити ID {rid}?"):
            self.db.execute_query("DELETE FROM work_log WHERE id=%s", (rid,))
            self.refresh_data()

    def edit_record(self):
        selected = self.tree.selection()
        if not selected: return
        rid = self.tree.item(selected)['values'][0]
        raw = self.db.fetch_query("SELECT * FROM work_log WHERE id=%s", (rid,))
        if raw: self.open_work_dialog("edit", rid, raw[0])

    def open_add_work_dialog(self): self.open_work_dialog("add")

    def open_work_dialog(self, mode="add", record_id=None, current_data=None):
        # ... (Скопіюй цей метод повністю з попереднього мого повідомлення) ...
        # Щоб код працював, цей метод має бути тут.
        # Якщо тобі важко зібрати докупи - скажи, я надішлю файл цілком ще раз.
        dialog = tk.Toplevel(self.root)
        dialog.title("Редагування" if mode == "edit" else "Додати запис")
        dialog.geometry("450x420")
        dialog.grab_set()

        employees = self.db.fetch_query("SELECT id, full_name FROM employees")
        machinery = self.db.fetch_query("SELECT id, CONCAT(machinery_name, ' - ', registration_number) FROM machinery")
        fields = self.db.fetch_query("SELECT id, field_number FROM fields")
        operations = self.db.fetch_query("SELECT id, operation_name FROM operations")
        pad = {'padx': 10, 'pady': 10}

        tk.Label(dialog, text="Дата:").grid(row=0, column=0, **pad)
        de = DateEntry(dialog, width=30, date_pattern='yyyy-mm-dd')
        de.grid(row=0, column=1, **pad)
        
        tk.Label(dialog, text="Працівник:").grid(row=1, column=0, **pad)
        ce = ttk.Combobox(dialog, values=[i[1] for i in employees], width=30, state="readonly")
        ce.grid(row=1, column=1, **pad)
        
        tk.Label(dialog, text="Техніка:").grid(row=2, column=0, **pad)
        cm = ttk.Combobox(dialog, values=[i[1] for i in machinery], width=30, state="readonly")
        cm.grid(row=2, column=1, **pad)

        tk.Label(dialog, text="Поле:").grid(row=3, column=0, **pad)
        cf = ttk.Combobox(dialog, values=[i[1] for i in fields], width=30, state="readonly")
        cf.grid(row=3, column=1, **pad)

        tk.Label(dialog, text="Робота:").grid(row=4, column=0, **pad)
        co = ttk.Combobox(dialog, values=[i[1] for i in operations], width=30, state="readonly")
        co.grid(row=4, column=1, **pad)

        tk.Label(dialog, text="Обсяг:").grid(row=5, column=0, **pad)
        ae = tk.Entry(dialog, width=32); ae.grid(row=5, column=1, **pad)

        if mode == "edit" and current_data:
            de.set_date(current_data[1])
            ae.insert(0, str(current_data[6]))
            def set_c(combo, lst, tid):
                for i, item in enumerate(lst): 
                    if item[0] == tid: combo.current(i); break
            set_c(ce, employees, current_data[2])
            set_c(cm, machinery, current_data[3])
            set_c(cf, fields, current_data[4])
            set_c(co, operations, current_data[5])

        def save():
            try:
                d=de.get_date(); a=float(ae.get())
                if ce.current()<0 or cm.current()<0: return
                eid=employees[ce.current()][0]; mid=machinery[cm.current()][0]
                fid=fields[cf.current()][0]; oid=operations[co.current()][0]
                
                if mode=="add":
                    q="INSERT INTO work_log (work_date, employee_id, machinery_id, field_id, operation_id, amount_done) VALUES (%s,%s,%s,%s,%s,%s)"
                    p=(d,eid,mid,fid,oid,a)
                else:
                    q="UPDATE work_log SET work_date=%s, employee_id=%s, machinery_id=%s, field_id=%s, operation_id=%s, amount_done=%s WHERE id=%s"
                    p=(d,eid,mid,fid,oid,a,record_id)
                
                if self.db.execute_query(q,p):
                    dialog.destroy(); self.refresh_data()
            except: messagebox.showerror("Err", "Помилка")
        
        tk.Button(dialog, text="Зберегти", command=save, bg="green", fg="white").grid(row=6, columnspan=2, pady=20)

    def open_employee_manager(self):
        # Простий метод, скопіюй з минулого разу або залиш порожнім, якщо не треба
        win = tk.Toplevel(self.root); win.title("Працівники")
        tk.Label(win, text="Тут можна додати працівників (код з минулого кроку)").pack(pady=20)

    def open_machinery_manager(self):
        win = tk.Toplevel(self.root); win.title("Техніка")
        tk.Label(win, text="Тут можна додати техніку (код з минулого кроку)").pack(pady=20)