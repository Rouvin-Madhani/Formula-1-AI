import threading
import tkinter as tk
from datetime import datetime
from tkinter import ttk

import fastf1
import pandas as pd


SESSION_TYPES = (
    ("Race", "R"),
    ("Qualifying", "Q"),
    ("Sprint Qualifying", "SQ"),
    ("Sprint", "S"),
    ("Free Practice 1", "FP1"),
    ("Free Practice 2", "FP2"),
    ("Free Practice 3", "FP3"),
)


class FormulaOneApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Formula 1 AI")
        self.geometry("980x640")
        self.minsize(760, 480)
        self.configure(bg="#0d1117")

        self._configure_styles()
        self._build_ui()

    def _configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("App.TFrame", background="#0d1117")
        style.configure("Panel.TFrame", background="#161b22")
        style.configure(
            "Title.TLabel",
            background="#0d1117",
            foreground="#f0f3f6",
            font=("Segoe UI", 22, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background="#0d1117",
            foreground="#8b949e",
            font=("Segoe UI", 10),
        )
        style.configure(
            "Field.TLabel",
            background="#161b22",
            foreground="#c9d1d9",
            font=("Segoe UI", 9, "bold"),
        )
        style.configure(
            "Status.TLabel",
            background="#161b22",
            foreground="#8b949e",
            font=("Segoe UI", 9),
        )
        style.configure(
            "Load.TButton",
            background="#e10600",
            foreground="white",
            font=("Segoe UI", 10, "bold"),
            borderwidth=0,
            padding=(18, 10),
        )
        style.map("Load.TButton", background=[("active", "#ff1e18")])

        style.configure(
            "Treeview",
            background="#0d1117",
            foreground="#f0f3f6",
            fieldbackground="#0d1117",
            borderwidth=0,
            rowheight=32,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background="#21262d",
            foreground="#f0f3f6",
            borderwidth=0,
            font=("Segoe UI", 9, "bold"),
        )
        style.map("Treeview", background=[("selected", "#30363d")])

    def _build_ui(self):
        root = ttk.Frame(self, style="App.TFrame", padding=(24, 18, 24, 24))
        root.pack(fill="both", expand=True)

        header = ttk.Frame(root, style="App.TFrame")
        header.pack(fill="x", pady=(0, 18))

        ttk.Label(
            header,
            text="FORMULA 1",
            style="Title.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            header,
            text="SESSION ANALYSIS",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        controls = ttk.Frame(root, style="Panel.TFrame", padding=16)
        controls.pack(fill="x", pady=(0, 16))

        fields = ttk.Frame(controls, style="Panel.TFrame")
        fields.pack(side="left", fill="x", expand=True)

        year_frame = ttk.Frame(fields, style="Panel.TFrame")
        year_frame.pack(side="left", padx=(0, 14))
        ttk.Label(year_frame, text="YEAR", style="Field.TLabel").pack(anchor="w")
        current_year = datetime.now().year
        self.year_var = tk.StringVar(value=str(current_year))
        year_entry = tk.Entry(
            year_frame,
            textvariable=self.year_var,
            width=10,
            relief="flat",
            bg="#0d1117",
            fg="#f0f3f6",
            insertbackground="#f0f3f6",
            font=("Segoe UI", 11),
        )
        year_entry.pack(ipady=7, pady=(6, 0))

        round_frame = ttk.Frame(fields, style="Panel.TFrame")
        round_frame.pack(side="left", padx=(0, 14))
        ttk.Label(round_frame, text="ROUND", style="Field.TLabel").pack(anchor="w")
        self.round_var = tk.StringVar(value="1")
        round_entry = tk.Entry(
            round_frame,
            textvariable=self.round_var,
            width=10,
            relief="flat",
            bg="#0d1117",
            fg="#f0f3f6",
            insertbackground="#f0f3f6",
            font=("Segoe UI", 11),
        )
        round_entry.pack(ipady=7, pady=(6, 0))

        session_frame = ttk.Frame(fields, style="Panel.TFrame")
        session_frame.pack(side="left")
        ttk.Label(session_frame, text="SESSION", style="Field.TLabel").pack(anchor="w")
        self.session_var = tk.StringVar(value="Race")
        self.session_combo = ttk.Combobox(
            session_frame,
            textvariable=self.session_var,
            values=[name for name, _ in SESSION_TYPES],
            state="readonly",
            width=22,
            font=("Segoe UI", 11),
        )
        self.session_combo.pack(ipady=6, pady=(6, 0))

        self.load_button = ttk.Button(
            controls,
            text="LOAD SESSION",
            style="Load.TButton",
            command=self.start_loading,
        )
        self.load_button.pack(side="right", pady=(18, 0))

        results_panel = ttk.Frame(root, style="Panel.TFrame", padding=(12, 10, 12, 12))
        results_panel.pack(fill="both", expand=True)

        self.status_var = tk.StringVar(value="Ready")
        status = ttk.Frame(results_panel, style="Panel.TFrame")
        status.pack(fill="x", pady=(0, 8))
        ttk.Label(status, text="RESULTS", style="Field.TLabel").pack(side="left")
        self.status_label = ttk.Label(
            status,
            textvariable=self.status_var,
            style="Status.TLabel",
        )
        self.status_label.pack(side="right")

        table_frame = ttk.Frame(results_panel, style="Panel.TFrame")
        table_frame.pack(fill="both", expand=True)

        columns = ("position", "driver", "team", "laps", "points")
        self.results_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
        )
        headings = {
            "position": "POS",
            "driver": "DRIVER",
            "team": "TEAM",
            "laps": "LAPS",
            "points": "PTS",
        }
        widths = {"position": 80, "driver": 170, "team": 300, "laps": 100, "points": 100}
        for column in columns:
            self.results_tree.heading(column, text=headings[column])
            self.results_tree.column(
                column,
                width=widths[column],
                anchor="center" if column != "team" else "w",
                minwidth=70,
            )

        vertical_scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.results_tree.yview,
        )
        self.results_tree.configure(yscrollcommand=vertical_scroll.set)
        self.results_tree.grid(row=0, column=0, sticky="nsew")
        vertical_scroll.grid(row=0, column=1, sticky="ns")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

    def start_loading(self):
        try:
            year = int(self.year_var.get().strip())
            round_num = int(self.round_var.get().strip())
        except ValueError:
            self.status_var.set("Enter a valid year and round")
            return

        session_name = self.session_var.get()
        session_type = next(code for name, code in SESSION_TYPES if name == session_name)

        self.load_button.configure(state="disabled")
        self.status_var.set("Loading FastF1 session...")
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        thread = threading.Thread(
            target=self._load_session,
            args=(year, round_num, session_type),
            daemon=True,
        )
        thread.start()

    def _load_session(self, year, round_num, session_type):
        try:
            session = fastf1.get_session(year, round_num, session_type)
            session.load(laps=True, telemetry=True, weather=True, messages=True)

            results = session.results[
                ["Abbreviation", "TeamName", "Position", "Laps", "Points"]
            ].copy()
            results["Position"] = results["Position"].apply(
                lambda pos: int(pos) if pd.notna(pos) else pos
            )
            rows = results.fillna("").itertuples(index=False)
            self.after(0, self._show_results, year, round_num, session_type, list(rows))
        except Exception as exc:
            message = str(exc).strip() or exc.__class__.__name__
            self.after(0, self._show_error, message)

    def _show_results(self, year, round_num, session_type, rows):
        for abbreviation, team, position, laps, points in rows:
            self.results_tree.insert(
                "",
                "end",
                values=(position, abbreviation, team, laps, points),
            )

        if not rows:
            self.status_var.set("No results available")
        else:
            self.status_var.set(
                f"{year} Round {round_num} · {session_type} · {len(rows)} drivers"
            )
        self.load_button.configure(state="normal")

    def _show_error(self, message):
        self.status_var.set(f"Unable to load session: {message}")
        self.load_button.configure(state="normal")