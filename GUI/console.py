# GUI/console.py
import tkinter as tk
from tkinter import ttk
import threading
import json

class ConsolePanel(ttk.Frame):
    def __init__(self, parent, run_callback=None):
        super().__init__(parent)
        self.run_callback = run_callback

        ttk.Label(self, text="Query Console:", font=("Segoe UI",10,"bold")).pack(anchor="w", pady=(2,0))
        qframe = ttk.Frame(self)
        qframe.pack(fill="x", pady=(4,6))
        self.query_text = tk.Text(qframe, height=4)
        self.query_text.pack(side="left", fill="x", expand=True)
        qbtn_frame = ttk.Frame(qframe)
        qbtn_frame.pack(side="left", padx=(8,0))
        ttk.Button(qbtn_frame, text="Run Query", command=self._run_query).pack(fill="x")
        ttk.Button(qbtn_frame, text="Clear", command=lambda:self.query_text.delete("1.0","end")).pack(fill="x", pady=(6,0))

        ttk.Label(self, text="Output / Logs:", font=("Segoe UI",10,"bold")).pack(anchor="w", pady=(4,0))
        self.output_text = tk.Text(self, height=6, bg="#101010", fg="#f6f7fb")
        self.output_text.pack(fill="both", pady=(4,0))

    def _run_query(self):
        q = self.query_text.get("1.0","end").strip()
        if not q or not self.run_callback:
            return
        threading.Thread(target=self._execute_async, args=(q,), daemon=True).start()

    def _execute_async(self, query):
        self._log(f">>> {query}")
        try:
            res = self.run_callback(query)
            try:
                pretty = json.dumps(res, indent=2, default=str)
            except:
                pretty = str(res)
            self._log(pretty)
        except Exception as e:
            self._log(str(e))

    def _log(self, text):
        self.output_text.insert("end", text+"\n")
        self.output_text.see("end")

    def run_query(self, query):
        if self.run_callback:
            self._execute_async(query)
