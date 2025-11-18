# GUI/dialogs.py
import tkinter as tk
from tkinter import ttk, simpledialog, messagebox

# --- Create Database Dialog ---
class CreateDBDialog(simpledialog.Dialog):
    def body(self, master):
        ttk.Label(master, text="Database name:").grid(row=0, column=0, sticky="w", padx=8, pady=4)
        self.name_var = tk.StringVar()
        ttk.Entry(master, textvariable=self.name_var).grid(row=0, column=1, padx=8, pady=4)
        return None

    def apply(self):
        self.result = self.name_var.get().strip()

# --- Create Table Dialog ---
class CreateTableDialog(tk.Toplevel):
    def __init__(self, parent, current_group=None):
        super().__init__(parent)
        self.title("Create Table")
        self.transient(parent)
        self.grab_set()
        self.result = None
        self.current_group = current_group

        ttk.Label(self, text=f"Group: {current_group or '(select group first)'}").grid(
            row=0, column=0, columnspan=2, sticky="w", padx=8, pady=(8,4)
        )

        ttk.Label(self, text="Table name:").grid(row=1, column=0, sticky="w", padx=8, pady=4)
        self.name_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.name_var).grid(row=1, column=1, padx=8, pady=4)

        ttk.Label(self, text="Columns (comma separated):").grid(row=2, column=0, sticky="w", padx=8, pady=4)
        self.cols_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.cols_var, width=40).grid(row=2, column=1, padx=8, pady=4)

        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=8)
        ttk.Button(btn_frame, text="Create", command=self._on_create).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side="left", padx=6)

    def _on_create(self):
        name = self.name_var.get().strip()
        cols = [c.strip() for c in self.cols_var.get().split(",") if c.strip()]
        if not self.current_group:
            messagebox.showwarning("Missing group", "Select a group before creating tables.")
            return
        if not name or not cols:
            messagebox.showwarning("Missing info", "Provide table name and at least one column.")
            return
        self.result = (name, cols)
        self.destroy()

# --- Create Group Dialog ---
class CreateGroupDialog(simpledialog.Dialog):
    def body(self, master):
        ttk.Label(master, text="Group name:").grid(row=0, column=0, sticky="w", padx=8, pady=4)
        self.name_var = tk.StringVar()
        ttk.Entry(master, textvariable=self.name_var).grid(row=0, column=1, padx=8, pady=4)
        return None

    def apply(self):
        self.result = self.name_var.get().strip()

# --- Insert / Update Row Dialog ---
class InsertUpdateDialog(tk.Toplevel):
    def __init__(self, parent, columns, mode="Insert", initial_data=None):
        super().__init__(parent)
        self.title(f"{mode} Row")
        self.transient(parent)
        self.grab_set()
        self.result = None
        self.entries = {}

        frm = ttk.Frame(self, padding=8)
        frm.pack(fill="both", expand=True)
        for i, col in enumerate(columns):
            ttk.Label(frm, text=col + ":").grid(row=i, column=0, sticky="e", padx=(4,8), pady=6)
            var = tk.StringVar()
            if initial_data and col in initial_data:
                var.set(str(initial_data[col]))
            ttk.Entry(frm, textvariable=var, width=40).grid(row=i, column=1, sticky="w", padx=(0,8), pady=6)
            self.entries[col] = var

        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=8)
        ttk.Button(btn_frame, text="OK", command=self._on_ok).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side="left", padx=6)

    def _on_ok(self):
        self.result = {col: var.get() for col, var in self.entries.items()}
        self.destroy()

# --- Utility functions to open dialogs ---
def create_db_dialog(parent):
    dlg = CreateDBDialog(parent)
    return dlg.result

def create_table_dialog(parent, current_group=None):
    dlg = CreateTableDialog(parent, current_group=current_group)
    parent.wait_window(dlg)
    return dlg.result

def create_group_dialog(parent):
    dlg = CreateGroupDialog(parent)
    return dlg.result

def insert_row_dialog(parent, db_name, table_name, columns=None):
    if columns is None:
        from GUI import functions
        group_name, tbl_name = table_name.split(".", 1)
        columns = [c[0] for c in functions.describe_table(db_name, group_name, tbl_name)]
    dlg = InsertUpdateDialog(parent, columns, mode="Insert")
    parent.wait_window(dlg)
    return dlg.result

def update_row_dialog(parent, db_name, table_name, initial_data=None):
    from GUI import functions
    group_name, tbl_name = table_name.split(".", 1)
    columns = [c[0] for c in functions.describe_table(db_name, group_name, tbl_name)]
    dlg = InsertUpdateDialog(parent, columns, mode="Update", initial_data=initial_data)
    parent.wait_window(dlg)
    # Here, no specific condition input. You may extend for condition later.
    return dlg.result, None

def delete_row_dialog(parent, db_name, table_name):
    # Simple delete all rows dialog (condition can be extended)
    resp = messagebox.askyesno("Delete All Rows", f"Do you want to delete all rows in {table_name}?")
    if resp:
        return lambda r: True
    return None
