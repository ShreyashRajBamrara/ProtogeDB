# GUI/tableview.py
import tkinter as tk
from tkinter import ttk
from GUI import functions

class TablePanel(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill="both", expand=True)
        self.columns = []
        self.rows = []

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
        self.tree = ttk.Treeview(tv_container, show="headings")
        self.tree.pack(side="left", fill="both", expand=True)
        vscroll = ttk.Scrollbar(tv_container, orient="vertical", command=self.tree.yview)
        vscroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=vscroll.set)
        hscroll = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        hscroll.pack(side="bottom", fill="x")
        self.tree.configure(xscrollcommand=hscroll.set)

    def load_table(self, db_name, table_name):
        """Load table data using functions from backend"""
        self.table_label.config(text=table_name)
        try:
            rows = functions.select_rows(f"{table_name}")
            attrs = functions.describe_table(f"{table_name}", return_attrs=True)
            columns = [a[0] for a in attrs] if attrs else []
            self.display(columns, rows)
        except Exception as e:
            self.tree.delete(*self.tree.get_children())
            self.row_count_label.config(text=f"Error: {e}")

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
