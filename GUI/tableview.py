# GUI/tableview.py
import tkinter as tk
from tkinter import ttk
from GUI import functions

class TablePanel(ttk.Frame):
    def __init__(self, parent, on_row_select=None):
        super().__init__(parent)
        self.pack(fill="both", expand=True)
        self.columns = []
        self.rows = []
        self.on_row_select = on_row_select
        self.current_group = None
        self.current_table = None

        # Top info
        top_info = ttk.Frame(self)
        top_info.pack(fill="x", padx=6, pady=(6,0))
        self.table_label = ttk.Label(top_info, text="No table selected", font=("Segoe UI",12))
        self.table_label.pack(side="left")
        self.row_count_label = ttk.Label(top_info, text="", foreground="#555")
        self.row_count_label.pack(side="left", padx=(12,0))

        # Treeview
        tv_container = ttk.Frame(self)
        tv_container.pack(fill="both", expand=True, padx=6, pady=8)
        self.tree = ttk.Treeview(tv_container, show="headings", selectmode="browse")
        self.tree.pack(side="left", fill="both", expand=True)
        vscroll = ttk.Scrollbar(tv_container, orient="vertical", command=self.tree.yview)
        vscroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=vscroll.set)
        hscroll = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        hscroll.pack(side="bottom", fill="x")
        self.tree.configure(xscrollcommand=hscroll.set)
        self.tree.bind("<<TreeviewSelect>>", self._on_row_select)

    def load_table(self, db_name, group_name, table_name):
        """Load table data using functions from backend"""
        self.current_group = group_name
        self.current_table = table_name
        display_name = f"{group_name}.{table_name}" if group_name else table_name
        self.table_label.config(text=display_name or "No table selected")
        try:
            rows = functions.select_rows(db_name, group_name, table_name)
            attrs = functions.describe_table(db_name, group_name, table_name)
            columns = [a[0] for a in attrs] if attrs else []
            self.display(columns, rows)
        except Exception as e:
            self.tree.delete(*self.tree.get_children())
            self.row_count_label.config(text=f"Error: {e}")
            self.rows = []
            if self.on_row_select:
                self.on_row_select(None, None)

    def display(self, columns, rows):
        self.columns = columns
        self.rows = rows
        self.tree["columns"] = columns
        # configure columns
        for c in columns:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120, anchor="w")
        # clear old rows
        self.tree.delete(*self.tree.get_children())
        # insert new rows
        for r in rows:
            vals = [r.get(col,"") for col in columns]
            self.tree.insert("", "end", values=vals)
        self.row_count_label.config(text=f"Rows: {len(rows)}")
        if self.on_row_select:
            self.on_row_select(None, None)

    def _on_row_select(self, event):
        if not self.on_row_select:
            return
        sel = self.tree.selection()
        if not sel:
            self.on_row_select(None, None)
            return
        index = self.tree.index(sel[0])
        row_data = self.rows[index] if index < len(self.rows) else None
        self.on_row_select(index, row_data)

    def get_selected_row(self):
        sel = self.tree.selection()
        if not sel:
            return None
        index = self.tree.index(sel[0])
        if index >= len(self.rows):
            return None
        return self.rows[index]
