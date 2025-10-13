# gui.py
import tkinter as tk
from tkinter import ttk, messagebox
from GUI import functions, dialogs, tableview, console

class DBApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Custom DBMS GUI")
        self.geometry("1200x700")
        self.minsize(900, 600)

        self.current_db = None
        self.current_table = None

        self._setup_style()
        self._create_topbar()
        self._create_main_area()
        self._create_bottom_console()

        self.refresh_databases()

    def _setup_style(self):
        self.style = ttk.Style(self)
        try: self.style.theme_use("clam")
        except: pass
        self.style.configure("TButton", padding=5)
        self.style.configure("TFrame", background="#f6f7fb")
        self.style.configure("Toolbar.TFrame", background="#ffffff")
        self.configure(bg="#f6f7fb")

    def _create_topbar(self):
        top = ttk.Frame(self, style="Toolbar.TFrame", padding=(10,8))
        top.pack(side="top", fill="x")

        ttk.Button(top, text="Create DB", command=self._create_db).pack(side="left", padx=5)
        ttk.Button(top, text="Create Table", command=self._create_table).pack(side="left", padx=5)
        ttk.Button(top, text="Insert Row", command=self._insert_row).pack(side="left", padx=5)
        ttk.Button(top, text="Update Row", command=self._update_row).pack(side="left", padx=5)
        ttk.Button(top, text="Delete Row", command=self._delete_row).pack(side="left", padx=5)
        ttk.Button(top, text="Refresh", command=self.refresh_databases).pack(side="left", padx=5)

        self.query_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.query_var, width=40).pack(side="left", padx=(20,5))
        ttk.Button(top, text="Run Query", command=self._run_query).pack(side="left")

    def _create_main_area(self):
        pw = ttk.Panedwindow(self, orient="horizontal")
        pw.pack(side="top", fill="both", expand=True, padx=10, pady=6)

        # Left DB explorer
        self.left_frame = ttk.Frame(pw, width=250)
        self.left_frame.pack_propagate(False)
        pw.add(self.left_frame, weight=1)
        ttk.Label(self.left_frame, text="Databases", font=("Segoe UI",11,"bold")).pack(anchor="nw", padx=5, pady=4)
        self.db_tree = ttk.Treeview(self.left_frame, show="tree")
        self.db_tree.pack(fill="both", expand=True, padx=5, pady=5)
        self.db_tree.bind("<<TreeviewSelect>>", self._on_tree_select)

        # Right table view
        self.right_frame = ttk.Frame(pw)
        pw.add(self.right_frame, weight=4)
        self.table_panel = tableview.TablePanel(self.right_frame)
        self.table_panel.pack(fill="both", expand=True)

    def _create_bottom_console(self):
        self.console_panel = console.ConsolePanel(self, run_callback=self._execute_query)
        self.console_panel.pack(side="bottom", fill="x")

    def refresh_databases(self):
        self.db_tree.delete(*self.db_tree.get_children())
        dbs = functions.list_databases()
        for db in dbs:
            db_id = self.db_tree.insert("", "end", text=db)
            for grp in functions.list_groups(db):
                grp_id = self.db_tree.insert(db_id, "end", text=grp)
                for tbl in functions.list_tables(db, grp):
                    self.db_tree.insert(grp_id, "end", text=tbl)

    def _on_tree_select(self, event):
        sel = self.db_tree.selection()
        if not sel: return
        node = sel[0]
        parent = self.db_tree.parent(node)
        grand = self.db_tree.parent(parent)
        text = self.db_tree.item(node, "text")
        if grand:  # node = table
            self.current_db = self.db_tree.item(grand, "text")
            self.current_table = text
            self.table_panel.load_table(self.current_db, self.current_table)
        elif parent:  # node = group
            self.current_db = self.db_tree.item(parent, "text")
            self.current_table = None
        else:  # node = db
            self.current_db = text
            self.current_table = None

    def _create_db(self):
        name = dialogs.create_db_dialog(self)
        if not name: return
        if functions.create_database(name):
            messagebox.showinfo("Success", f"Database '{name}' created.")
            self.refresh_databases()
        else:
            messagebox.showerror("Error", f"Could not create database '{name}'.")

    def _create_table(self):
        if not self.current_db:
            messagebox.showinfo("Select DB", "Pick a database first.")
            return
        result = dialogs.create_table_dialog(self)
        if not result: return
        table_name, columns = result
        if functions.create_table(self.current_db, table_name, columns):
            messagebox.showinfo("Success", f"Table '{table_name}' created.")
            self.refresh_databases()
        else:
            messagebox.showerror("Error", f"Could not create table '{table_name}'.")

    def _insert_row(self):
        if not (self.current_db and self.current_table): return
        row_data = dialogs.insert_row_dialog(self, self.current_db, self.current_table)
        if not row_data: return
        if functions.insert_row(self.current_db, self.current_table, row_data):
            self.table_panel.load_table(self.current_db, self.current_table)

    def _update_row(self):
        if not (self.current_db and self.current_table): return
        row_data, condition = dialogs.update_row_dialog(self, self.current_db, self.current_table)
        if not row_data: return
        functions.update_rows(self.current_db, self.current_table, row_data, condition)
        self.table_panel.load_table(self.current_db, self.current_table)

    def _delete_row(self):
        if not (self.current_db and self.current_table): return
        condition = dialogs.delete_row_dialog(self, self.current_db, self.current_table)
        if not condition: return
        functions.delete_rows(self.current_db, self.current_table, condition)
        self.table_panel.load_table(self.current_db, self.current_table)

    def _run_query(self):
        q = self.query_var.get()
        if q:
            self.console_panel.run_query(q)

    def _execute_query(self, query):
        # Simple query executor for console, can expand later
        # For now only select * from db.group.table
        try:
            if query.lower().startswith("select"):
                parts = query.split()
                if "from" in parts:
                    idx = parts.index("from")
                    table_name = parts[idx + 1]
                    rows = functions.select_rows(table_name)
                    return rows
            return "Query executed (stub)"
        except Exception as e:
            return str(e)

if __name__ == "__main__":
    app = DBApp()
    app.mainloop()
