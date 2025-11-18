# gui.py
import tkinter as tk
from tkinter import ttk, messagebox
from contextlib import redirect_stdout
import io
from GUI import functions, dialogs, tableview, console
from parser.command_parser import CommandParser

class DBApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Custom DBMS GUI")
        self.geometry("1200x700")
        self.minsize(900, 600)

        self.current_db = None
        self.current_group = None
        self.current_table = None
        self.node_meta = {}
        self.selected_row_index = None
        self.selected_row_data = None
        self.command_parser = CommandParser()

        self._setup_style()
        self._create_topbar()
        self._create_main_area()
        self._create_bottom_console()
        self._create_status_bar()

        self.refresh_databases()

    def _setup_style(self):
        self.style = ttk.Style(self)
        try: self.style.theme_use("clam")
        except: pass
        self.style.configure("TButton", padding=5)
        self.style.configure("TFrame", background="#f3f3f3")
        self.style.configure("Toolbar.TFrame", background="#bfe5ff")
        self.configure(bg="#f1f2f0")

    def _create_topbar(self):
        top = ttk.Frame(self, style="Toolbar.TFrame", padding=(10,8))
        top.pack(side="top", fill="x")

        btn_frame = ttk.Frame(top, style="Toolbar.TFrame")
        btn_frame.pack(side="left")
        for text, cmd in [
            ("Create DB", self._create_db),
            ("Create Group", self._create_group),
            ("Create Table", self._create_table),
            ("Remove Table", self._remove_table),
            ("Describe Table", self._describe_table),
            ("Insert Row", self._insert_row),
            ("Update Row", self._update_row),
            ("Delete Row", self._delete_row),
            ("Commit", self._commit_changes),
            ("Rollback", self._rollback_changes),
            ("Refresh", self.refresh_databases),
        ]:
            ttk.Button(btn_frame, text=text, command=cmd).pack(side="left", padx=3)

        self.query_var = tk.StringVar()
        query_frame = ttk.Frame(top, style="Toolbar.TFrame")
        query_frame.pack(side="right")
        ttk.Entry(query_frame, textvariable=self.query_var, width=40).pack(side="left", padx=(0,5))
        ttk.Button(query_frame, text="Run CLI Command", command=self._run_query).pack(side="left")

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
        self.table_panel = tableview.TablePanel(self.right_frame, on_row_select=self._on_row_selected)
        self.table_panel.pack(fill="both", expand=True)

    def _create_bottom_console(self):
        self.console_panel = console.ConsolePanel(self, run_callback=self._execute_query)
        self.console_panel.pack(side="bottom", fill="x")

    def refresh_databases(self):
        self.db_tree.delete(*self.db_tree.get_children())
        self.node_meta = {}
        dbs = functions.list_databases()
        for db in dbs:
            db_id = self.db_tree.insert("", "end", text=db, open=True)
            self.node_meta[db_id] = {"type": "db", "db": db}
            groups = functions.list_groups(db)
            for grp in groups:
                grp_id = self.db_tree.insert(db_id, "end", text=grp, open=False)
                self.node_meta[grp_id] = {"type": "group", "db": db, "group": grp}
                tables = functions.list_tables(db, grp)
                for tbl in tables:
                    tbl_id = self.db_tree.insert(grp_id, "end", text=tbl)
                    self.node_meta[tbl_id] = {"type": "table", "db": db, "group": grp, "table": tbl}
        self._update_selection_labels()

    def _on_tree_select(self, event):
        sel = self.db_tree.selection()
        if not sel:
            return
        node = sel[0]
        meta = self.node_meta.get(node)
        if not meta:
            return
        node_type = meta["type"]
        self.current_db = meta.get("db")
        self.current_group = meta.get("group")
        self.current_table = meta.get("table")
        if self.current_db:
            functions.use_database(self.current_db)
        if node_type == "table" and self.current_db and self.current_group and self.current_table:
            self.table_panel.load_table(self.current_db, self.current_group, self.current_table)
        self._update_selection_labels()

    def _create_db(self):
        name = dialogs.create_db_dialog(self)
        if not name: return
        if functions.create_database(name):
            messagebox.showinfo("Success", f"Database '{name}' created.")
            self.refresh_databases()
        else:
            messagebox.showerror("Error", f"Could not create database '{name}'.")

    def _create_table(self):
        if not (self.current_db and self.current_group):
            messagebox.showinfo("Select Group", "Pick a group first.")
            return
        result = dialogs.create_table_dialog(self, current_group=self.current_group)
        if not result: return
        table_name, columns = result
        if functions.create_table(self.current_db, self.current_group, table_name, columns):
            messagebox.showinfo("Success", f"Table '{table_name}' created.")
            self.refresh_databases()
        else:
            messagebox.showerror("Error", f"Could not create table '{table_name}'.")

    def _insert_row(self):
        if not (self.current_db and self.current_group and self.current_table):
            messagebox.showinfo("Select Table", "Pick a table first.")
            return
        fullname = f"{self.current_group}.{self.current_table}"
        row_data = dialogs.insert_row_dialog(self, self.current_db, fullname)
        if not row_data: return
        if functions.insert_row(self.current_db, self.current_group, self.current_table, row_data):
            self.table_panel.load_table(self.current_db, self.current_group, self.current_table)

    def _update_row(self):
        if not (self.current_db and self.current_group and self.current_table):
            messagebox.showinfo("Select Table", "Pick a table first.")
            return
        fullname = f"{self.current_group}.{self.current_table}"
        initial_data = self.selected_row_data
        row_data, condition = dialogs.update_row_dialog(self, self.current_db, fullname, initial_data=initial_data)
        if not row_data: return
        functions.update_rows(self.current_db, self.current_group, self.current_table, row_data, condition)
        self.table_panel.load_table(self.current_db, self.current_group, self.current_table)

    def _delete_row(self):
        if not (self.current_db and self.current_group and self.current_table):
            messagebox.showinfo("Select Table", "Pick a table first.")
            return
        fullname = f"{self.current_group}.{self.current_table}"
        condition = dialogs.delete_row_dialog(self, self.current_db, fullname)
        if not condition: return
        functions.delete_rows(self.current_db, self.current_group, self.current_table, condition)
        self.table_panel.load_table(self.current_db, self.current_group, self.current_table)

    def _run_query(self):
        q = self.query_var.get()
        if q:
            self.console_panel.run_query(q)

    def _execute_query(self, query):
        try:
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                text = query.strip()
                if text.lower() in {"exit", "quit"}:
                    print("GUI ignores exit/quit commands.")
                else:
                    self.command_parser.handle_command(query)
            output = buffer.getvalue().strip()
            return output or "Command executed."
        except SystemExit:
            return "Exit command ignored in GUI."
        except Exception as e:
            return str(e)

    # --- Additional helpers / features ---
    def _create_group(self):
        if not self.current_db:
            messagebox.showinfo("Select DB", "Pick a database first.")
            return
        name = dialogs.create_group_dialog(self)
        if not name:
            return
        if functions.create_group(self.current_db, name):
            messagebox.showinfo("Success", f"Group '{name}' created.")
            self.refresh_databases()
        else:
            messagebox.showerror("Error", f"Could not create group '{name}'.")

    def _drop_db(self):
        if not self.current_db:
            messagebox.showinfo("Select DB", "Pick a database first.")
            return
        if messagebox.askyesno("Confirm", f"Drop database '{self.current_db}'?"):
            if functions.drop_database(self.current_db):
                messagebox.showinfo("Dropped", f"Database '{self.current_db}' removed.")
                self.current_db = None
                self.current_group = None
                self.current_table = None
                self.refresh_databases()
            else:
                messagebox.showerror("Error", f"Could not drop '{self.current_db}'.")

    def _remove_table(self):
        if not (self.current_db and self.current_group and self.current_table):
            messagebox.showinfo("Select Table", "Pick a table first.")
            return
        name = f"{self.current_group}.{self.current_table}"
        if messagebox.askyesno("Confirm", f"Remove table '{name}'?"):
            if functions.remove_table(self.current_db, self.current_group, self.current_table):
                messagebox.showinfo("Removed", f"Table '{name}' deleted.")
                self.current_table = None
                self.refresh_databases()
            else:
                messagebox.showerror("Error", f"Could not remove '{name}'.")

    def _describe_table(self):
        if not (self.current_db and self.current_group and self.current_table):
            messagebox.showinfo("Select Table", "Pick a table first.")
            return
        attrs = functions.describe_table(self.current_db, self.current_group, self.current_table)
        if not attrs:
            messagebox.showinfo("Schema", "No attributes found.")
            return
        text = "\n".join(f"{name} : {dtype}" for name, dtype in attrs)
        messagebox.showinfo("Table Schema", text)

    def _commit_changes(self):
        result = functions.commit_changes()
        messagebox.showinfo("Commit", result.get("message", str(result)))

    def _rollback_changes(self):
        result = functions.rollback_changes()
        messagebox.showinfo("Rollback", result.get("message", str(result)))

    def _on_row_selected(self, index, row_data):
        self.selected_row_index = index
        self.selected_row_data = row_data
        self._update_selection_labels()

    def _create_status_bar(self):
        status = ttk.Frame(self, padding=(10,4))
        status.pack(side="bottom", fill="x")
        self.selection_vars = {
            "db": tk.StringVar(value="-"),
            "group": tk.StringVar(value="-"),
            "table": tk.StringVar(value="-"),
            "row": tk.StringVar(value="-")
        }
        ttk.Label(status, text="DB:").pack(side="left")
        ttk.Label(status, textvariable=self.selection_vars["db"], width=18).pack(side="left")
        ttk.Label(status, text="Group:").pack(side="left")
        ttk.Label(status, textvariable=self.selection_vars["group"], width=18).pack(side="left")
        ttk.Label(status, text="Table:").pack(side="left")
        ttk.Label(status, textvariable=self.selection_vars["table"], width=22).pack(side="left")
        ttk.Label(status, text="Row:").pack(side="left")
        ttk.Label(status, textvariable=self.selection_vars["row"], width=28).pack(side="left")

    def _update_selection_labels(self):
        self.selection_vars["db"].set(self.current_db or "-")
        self.selection_vars["group"].set(self.current_group or "-")
        self.selection_vars["table"].set(self.current_table or "-")
        if self.selected_row_index is None or not self.selected_row_data:
            self.selection_vars["row"].set("-")
        else:
            snippet = ", ".join(f"{k}={v}" for k, v in list(self.selected_row_data.items())[:3])
            self.selection_vars["row"].set(f"#{self.selected_row_index+1} {snippet}")

if __name__ == "__main__":
    app = DBApp()
    app.mainloop()
