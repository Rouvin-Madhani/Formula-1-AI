"""Tkinter dashboard for the Formula 1 AI project."""

from __future__ import annotations

import math
import threading
import tkinter as tk
from tkinter import ttk
from typing import Any

import fastf1
import pandas as pd


class FormulaOneApp(tk.Tk):
    """A responsive-looking race strategy dashboard backed by FastF1 results."""

    BG = "#07100d"
    SURFACE = "#101b17"
    SURFACE_2 = "#172720"
    PANEL = "#0d1814"
    LINE = "#294137"
    TEXT = "#eef8f0"
    MUTED = "#91a399"
    ACCENT = "#d7ff3f"
    ACCENT_INK = "#172100"
    CYAN = "#74e6ff"

    MODE_DATA = {
        "Live": {
            "gap": "+3.8s",
            "life": "68%",
            "window": "L41–44",
            "delta": "−0.18s",
            "call": "Extend to L43",
            "note": "Protects the clean-air exit",
            "confidence": "82%",
            "profile": [0.20, 0.27, 0.24, 0.42, 0.38, 0.57, 0.52, 0.72, 0.66, 0.84],
        },
        "5-lap window": {
            "gap": "+2.6s",
            "life": "61%",
            "window": "L40–42",
            "delta": "−0.31s",
            "call": "Box on L41",
            "note": "Creates an undercut on P3",
            "confidence": "78%",
            "profile": [0.18, 0.29, 0.34, 0.38, 0.51, 0.62, 0.70, 0.78, 0.86, 0.91],
        },
        "Full stint": {
            "gap": "+5.0s",
            "life": "46%",
            "window": "L43–47",
            "delta": "−0.08s",
            "call": "Extend to L45",
            "note": "Reduces late-stint degradation",
            "confidence": "71%",
            "profile": [0.24, 0.31, 0.39, 0.43, 0.56, 0.59, 0.66, 0.64, 0.72, 0.75],
        },
    }

    def __init__(self) -> None:
        super().__init__()
        self.title("Atlas · Formula 1 AI")
        self.geometry("1180x790")
        self.minsize(1020, 700)
        self.configure(bg=self.BG)

        self.mode = tk.StringVar(value="Live")
        self.year_var = tk.StringVar(value="2024")
        self.round_var = tk.StringVar(value="1")
        self.session_var = tk.StringVar(value="R")
        self.event_var = tk.StringVar(value="British GP · Race control")
        self.status_var = tk.StringVar(value="Ready to load a Formula 1 session")
        self.position_var = tk.StringVar(value="P4")
        self.gap_var = tk.StringVar()
        self.tyre_life_var = tk.StringVar()
        self.pit_window_var = tk.StringVar()
        self.pace_delta_var = tk.StringVar()
        self.call_var = tk.StringVar()
        self.call_note_var = tk.StringVar()
        self.confidence_var = tk.StringVar()
        self.mode_buttons: dict[str, tk.Button] = {}

        self._configure_styles()
        self._build_shell()
        self._set_mode("Live")
        self.after(100, self._draw_pace_graph)

    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Results.Treeview",
            background=self.PANEL,
            fieldbackground=self.PANEL,
            foreground=self.TEXT,
            borderwidth=0,
            rowheight=27,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Results.Treeview.Heading",
            background=self.SURFACE_2,
            foreground=self.MUTED,
            relief="flat",
            borderwidth=0,
            font=("Segoe UI", 8, "bold"),
        )
        style.map(
            "Results.Treeview",
            background=[("selected", "#223b2e")],
            foreground=[("selected", self.TEXT)],
        )

    def _build_shell(self) -> None:
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_rail()

        content = tk.Frame(self, bg=self.BG)
        content.grid(row=0, column=1, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(4, weight=1)

        self._build_header(content)
        self._build_session_bar(content)
        self._build_metric_cards(content)
        self._build_dashboard(content)
        self._build_results(content)
        self._build_status_bar(content)

    def _build_rail(self) -> None:
        rail = tk.Frame(self, width=178, bg=self.SURFACE, highlightthickness=1, highlightbackground=self.LINE)
        rail.grid(row=0, column=0, sticky="nsw")
        rail.grid_propagate(False)

        brand = tk.Frame(rail, bg=self.SURFACE)
        brand.pack(fill="x", padx=20, pady=(24, 29))
        tk.Label(
            brand, text="✦", width=2, bg=self.ACCENT, fg=self.ACCENT_INK,
            font=("Segoe UI", 15, "bold"),
        ).pack(side="left", padx=(0, 9))
        name = tk.Frame(brand, bg=self.SURFACE)
        name.pack(side="left")
        tk.Label(name, text="ATLAS", bg=self.SURFACE, fg=self.TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w")
        tk.Label(name, text="RACE INTELLIGENCE", bg=self.SURFACE, fg=self.MUTED, font=("Segoe UI", 7, "bold")).pack(anchor="w")

        tk.Label(rail, text="RACE CENTRE", bg=self.SURFACE, fg=self.MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=22, pady=(0, 8))
        for index, label in enumerate(("Live pace", "Strategy", "Weather", "Radio log")):
            active = index == 0
            tk.Label(
                rail, text=f"  {label}", anchor="w", padx=9, pady=9,
                bg="#1a2c23" if active else self.SURFACE,
                fg=self.TEXT if active else self.MUTED,
                font=("Segoe UI", 10, "bold" if active else "normal"),
            ).pack(fill="x", padx=12, pady=2)

        sync = tk.Frame(rail, bg=self.SURFACE)
        sync.pack(side="bottom", fill="x", padx=20, pady=24)
        tk.Frame(sync, bg=self.LINE, height=1).pack(fill="x", pady=(0, 13))
        tk.Label(sync, text="●  SCENARIO LOCKED", bg=self.SURFACE, fg=self.ACCENT, font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(sync, text="Signals refresh every 3 sec", bg=self.SURFACE, fg=self.MUTED, font=("Segoe UI", 8)).pack(anchor="w", pady=(4, 0))

    def _build_header(self, parent: tk.Frame) -> None:
        header = tk.Frame(parent, bg=self.BG)
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))
        header.grid_columnconfigure(0, weight=1)
        heading = tk.Frame(header, bg=self.BG)
        heading.grid(row=0, column=0, sticky="w")
        tk.Label(heading, textvariable=self.event_var, bg=self.BG, fg=self.MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(heading, text="Choose the next call.", bg=self.BG, fg=self.TEXT, font=("Segoe UI", 24, "bold")).pack(anchor="w", pady=(2, 0))

        badge = tk.Frame(header, bg=self.SURFACE, highlightthickness=1, highlightbackground=self.LINE)
        badge.grid(row=0, column=1, sticky="e")
        tk.Label(badge, text="●", bg=self.SURFACE, fg=self.ACCENT, font=("Segoe UI", 11, "bold")).pack(side="left", padx=(10, 4), pady=8)
        tk.Label(badge, text="SIMULATED · LAP 38 / 52", bg=self.SURFACE, fg=self.MUTED, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 11), pady=8)

    def _build_session_bar(self, parent: tk.Frame) -> None:
        bar = tk.Frame(parent, bg=self.SURFACE, highlightthickness=1, highlightbackground=self.LINE)
        bar.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 10))
        for column in (1, 3, 5):
            bar.grid_columnconfigure(column, weight=1)
        tk.Label(bar, text="Load real results", bg=self.SURFACE, fg=self.TEXT, font=("Segoe UI", 10, "bold")).grid(row=0, column=0, padx=(14, 10), pady=11)
        self._field(bar, "Year", self.year_var, 1, 6)
        self._field(bar, "Round", self.round_var, 3, 5)

        session = tk.Frame(bar, bg=self.SURFACE)
        session.grid(row=0, column=5, sticky="w", padx=(0, 12), pady=8)
        tk.Label(session, text="SESSION", bg=self.SURFACE, fg=self.MUTED, font=("Segoe UI", 7, "bold")).pack(anchor="w")
        ttk.Combobox(session, textvariable=self.session_var, values=("R", "Q", "SQ", "S", "FP1", "FP2", "FP3"), state="readonly", width=8).pack(anchor="w", pady=(3, 0), ipady=2)

        self.load_button = tk.Button(
            bar, text="Load session", command=self.load_session,
            bg=self.ACCENT, fg=self.ACCENT_INK, activebackground="#efff9a",
            activeforeground=self.ACCENT_INK, relief="flat", bd=0,
            cursor="hand2", font=("Segoe UI", 9, "bold"), padx=14, pady=7,
        )
        self.load_button.grid(row=0, column=6, padx=(10, 14), pady=10)

    def _field(self, parent: tk.Frame, label: str, variable: tk.StringVar, column: int, width: int) -> None:
        group = tk.Frame(parent, bg=self.SURFACE)
        group.grid(row=0, column=column, sticky="w", padx=(0, 12), pady=8)
        tk.Label(group, text=label.upper(), bg=self.SURFACE, fg=self.MUTED, font=("Segoe UI", 7, "bold")).pack(anchor="w")
        tk.Entry(
            group, textvariable=variable, width=width, bg=self.PANEL, fg=self.TEXT,
            insertbackground=self.TEXT, highlightthickness=1, highlightbackground=self.LINE,
            highlightcolor=self.ACCENT, relief="flat", font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(3, 0), ipady=3)

    def _build_metric_cards(self, parent: tk.Frame) -> None:
        metrics = tk.Frame(parent, bg=self.BG)
        metrics.grid(row=2, column=0, sticky="ew", padx=24, pady=(0, 10))
        for column in range(4):
            metrics.grid_columnconfigure(column, weight=1)
        self._metric_card(metrics, 0, "POSITION", self.position_var, "Projected net position", True)
        self._metric_card(metrics, 1, "GAP TO PODIUM", self.gap_var, "Target N4")
        self._metric_card(metrics, 2, "TYRE LIFE", self.tyre_life_var, "Medium compound")
        self._metric_card(metrics, 3, "PIT WINDOW", self.pit_window_var, "Optimal interval")

    def _metric_card(self, parent: tk.Frame, column: int, label: str, value: tk.StringVar, note: str, accent: bool = False) -> None:
        card = tk.Frame(parent, bg=self.SURFACE, highlightthickness=1, highlightbackground=self.LINE)
        card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 5, 5 if column < 3 else 0))
        tk.Label(card, text=label, bg=self.SURFACE, fg=self.MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=13, pady=(11, 0))
        tk.Label(card, textvariable=value, bg=self.SURFACE, fg=self.ACCENT if accent else self.TEXT, font=("Segoe UI", 19, "bold")).pack(anchor="w", padx=13, pady=(4, 0))
        tk.Label(card, text=note, bg=self.SURFACE, fg=self.MUTED, font=("Segoe UI", 8)).pack(anchor="w", padx=13, pady=(2, 11))

    def _build_dashboard(self, parent: tk.Frame) -> None:
        dashboard = tk.Frame(parent, bg=self.BG)
        dashboard.grid(row=3, column=0, sticky="ew", padx=24, pady=(0, 10))
        dashboard.grid_columnconfigure(0, weight=3)
        dashboard.grid_columnconfigure(1, weight=2)

        pace = tk.Frame(dashboard, bg=self.SURFACE, highlightthickness=1, highlightbackground=self.LINE)
        pace.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        pace.grid_columnconfigure(0, weight=1)
        tk.Label(pace, text="Relative pace", bg=self.SURFACE, fg=self.TEXT, font=("Segoe UI", 11, "bold")).grid(row=0, column=0, sticky="w", padx=14, pady=11)
        controls = tk.Frame(pace, bg=self.SURFACE)
        controls.grid(row=0, column=1, sticky="e", padx=12, pady=8)
        for option in self.MODE_DATA:
            button = tk.Button(
                controls, text=option, command=lambda value=option: self._set_mode(value),
                bg=self.SURFACE, fg=self.MUTED, activebackground=self.SURFACE_2,
                activeforeground=self.TEXT, relief="flat", bd=0, cursor="hand2",
                font=("Segoe UI", 8, "bold"), padx=7, pady=4,
            )
            button.pack(side="left", padx=2)
            self.mode_buttons[option] = button
        self.pace_canvas = tk.Canvas(pace, height=153, bg=self.PANEL, highlightthickness=0)
        self.pace_canvas.grid(row=1, column=0, columnspan=2, sticky="ew", padx=14, pady=(0, 10))
        self.pace_canvas.bind("<Configure>", lambda _event: self._draw_pace_graph())

        strategy = tk.Frame(dashboard, bg=self.SURFACE, highlightthickness=1, highlightbackground=self.LINE)
        strategy.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
        tk.Label(strategy, text="Strategy forecast", bg=self.SURFACE, fg=self.TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=14, pady=(11, 7))
        recommendation = tk.Frame(strategy, bg="#193122")
        recommendation.pack(fill="x", padx=14, pady=(0, 8))
        tk.Label(recommendation, text="RECOMMENDED", bg="#193122", fg=self.ACCENT, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=12, pady=(10, 0))
        tk.Label(recommendation, textvariable=self.call_var, bg="#193122", fg=self.TEXT, font=("Segoe UI", 15, "bold")).pack(anchor="w", padx=12, pady=(4, 0))
        note = tk.Frame(recommendation, bg="#193122")
        note.pack(fill="x", padx=12, pady=(5, 10))
        tk.Label(note, textvariable=self.call_note_var, bg="#193122", fg=self.MUTED, font=("Segoe UI", 8)).pack(side="left")
        tk.Label(note, textvariable=self.confidence_var, bg="#193122", fg=self.TEXT, font=("Segoe UI", 9, "bold")).pack(side="right")

        tyres = tk.Frame(strategy, bg=self.SURFACE)
        tyres.pack(fill="x", padx=14, pady=(0, 10))
        self._tyre_row(tyres, self.ACCENT, "Medium", "Current · 19 laps", "0.18s")
        self._tyre_row(tyres, self.CYAN, "Hard", "Projected finish", "+0.42s")

    def _tyre_row(self, parent: tk.Frame, color: str, name: str, note: str, value: str) -> None:
        row = tk.Frame(parent, bg=self.SURFACE)
        row.pack(fill="x", pady=4)
        tk.Canvas(row, width=19, height=19, bg=self.SURFACE, highlightthickness=0).pack(side="left", padx=(0, 9))
        ring = row.winfo_children()[-1]
        ring.create_oval(3, 3, 16, 16, outline=color, width=3)
        text = tk.Frame(row, bg=self.SURFACE)
        text.pack(side="left")
        tk.Label(text, text=name, bg=self.SURFACE, fg=self.TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(text, text=note, bg=self.SURFACE, fg=self.MUTED, font=("Segoe UI", 8)).pack(anchor="w")
        tk.Label(row, text=value, bg=self.SURFACE, fg=self.TEXT, font=("Segoe UI", 9, "bold")).pack(side="right")

    def _build_results(self, parent: tk.Frame) -> None:
        results = tk.Frame(parent, bg=self.SURFACE, highlightthickness=1, highlightbackground=self.LINE)
        results.grid(row=4, column=0, sticky="nsew", padx=24, pady=(0, 10))
        tk.Label(
            results,
            text="Session results",
            bg=self.SURFACE,
            fg=self.TEXT,
            font=("Segoe UI", 10, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=14, pady=(10, 6))

        columns = ("Driver", "Team", "Position", "Laps", "Points")
        self.results_table = ttk.Treeview(
            results,
            columns=columns,
            show="headings",
            style="Results.Treeview",
            height=7,
        )
        widths = (220, 250, 90, 70, 70)
        for column, width in zip(columns, widths):
            self.results_table.heading(column, text=column)
            self.results_table.column(column, width=width, anchor="w")
        self.results_table.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 10))
        results.grid_columnconfigure(0, weight=1)
        results.grid_rowconfigure(1, weight=1)

    def _build_status_bar(self, parent: tk.Frame) -> None:
        status = tk.Frame(parent, bg=self.PANEL, highlightthickness=1, highlightbackground=self.LINE)
        status.grid(row=5, column=0, sticky="ew", padx=24, pady=(0, 12))
        status.grid_columnconfigure(0, weight=1)
        status.grid_columnconfigure(1, weight=2)
        tk.Label(
            status,
            textvariable=self.status_var,
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Segoe UI", 8),
        ).grid(row=0, column=0, sticky="w", padx=12, pady=8)
        self.weather_var = tk.StringVar(value="Weather: unavailable")
        self.message_var = tk.StringVar(value="Race control: unavailable")
        tk.Label(
            status,
            textvariable=self.weather_var,
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Segoe UI", 8),
        ).grid(row=0, column=1, sticky="w", padx=12, pady=8)
        tk.Label(
            status,
            textvariable=self.message_var,
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Segoe UI", 8),
        ).grid(row=0, column=2, sticky="e", padx=12, pady=8)

    def _set_mode(self, mode: str) -> None:
        data = self.MODE_DATA[mode]
        self.mode.set(mode)
        self.gap_var.set(data["gap"])
        self.tyre_life_var.set(data["life"])
        self.pit_window_var.set(data["window"])
        self.pace_delta_var.set(data["delta"])
        self.call_var.set(data["call"])
        self.call_note_var.set(data["note"])
        self.confidence_var.set(data["confidence"])

        for name, button in self.mode_buttons.items():
            active = name == mode
            button.configure(
                bg=self.SURFACE_2 if active else self.SURFACE,
                fg=self.ACCENT if active else self.MUTED,
            )
        self._draw_pace_graph()

    def _draw_pace_graph(self) -> None:
        if not hasattr(self, "pace_canvas"):
            return
        canvas = self.pace_canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 200)
        height = max(canvas.winfo_height(), 100)
        profile = self.MODE_DATA[self.mode.get()]["profile"]
        left, right, top, bottom = 24, 12, 18, 24
        plot_width = width - left - right
        plot_height = height - top - bottom

        for index in range(6):
            y = top + plot_height * index / 5
            canvas.create_line(left, y, width - right, y, fill=self.LINE, width=1)
        if len(profile) > 1:
            points: list[float] = []
            for index, value in enumerate(profile):
                x = left + plot_width * index / (len(profile) - 1)
                y = bottom + plot_height * (1 - value)
                points.extend((x, y))
            canvas.create_line(points, fill=self.ACCENT, width=3, smooth=True)
            for index in range(len(profile)):
                x = left + plot_width * index / (len(profile) - 1)
                y = bottom + plot_height * (1 - profile[index])
                canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill=self.ACCENT, outline=self.ACCENT)

    def load_session(self) -> None:
        try:
            year = int(self.year_var.get().strip())
            round_number = int(self.round_var.get().strip())
        except ValueError:
            self.status_var.set("Year and round must be valid integers")
            return

        session_type = self.session_var.get().strip().upper()
        if year < 1950 or round_number < 1:
            self.status_var.set("Enter a valid year and round number")
            return

        self.load_button.configure(state="disabled")
        self.status_var.set(f"Loading {year} round {round_number} {session_type}...")

        def worker() -> None:
            try:
                session = fastf1.get_session(year, round_number, session_type)
                session.load(laps=True, telemetry=True, weather=True, messages=True)
                self.after(0, lambda: self._populate_session(session, year, round_number, session_type))
            except Exception as exc:
                self.after(0, lambda: self._show_load_error(exc))

        threading.Thread(target=worker, daemon=True).start()

    def _populate_session(
        self,
        session: Any,
        year: int,
        round_number: int,
        session_type: str,
    ) -> None:
        for item in self.results_table.get_children():
            self.results_table.delete(item)

        results = session.results
        if results is None or results.empty:
            self.status_var.set("Session loaded, but no results are available")
        else:
            for _, row in results.iterrows():
                name = row.get("Name")
                if pd.isna(name):
                    first_name = row.get("FirstName", "")
                    last_name = row.get("LastName", "")
                    name = f"{first_name} {last_name}".strip()
                if not name:
                    name = row.get("Abbreviation", "")
                team = row.get("TeamName", "")
                position = row.get("Position", "")
                laps = row.get("Laps", "")
                points = row.get("Points", "")
                if pd.notna(position):
                    try:
                        position = int(position)
                    except (TypeError, ValueError):
                        pass
                self.results_table.insert(
                    "",
                    "end",
                    values=(name, team, position, laps, points),
                )
            self.status_var.set(f"Loaded {year} round {round_number} · {session_type}")

        event_name = session.event.get("EventName") if hasattr(session, "event") else None
        if isinstance(event_name, str) and event_name:
            event_label = f"{event_name} · {session_type}"
            self.event_var.set(event_label)

        weather_data = getattr(session, "weather_data", None)
        if weather_data is not None and not weather_data.empty:
            latest = weather_data.iloc[-1]
            air = latest.get("AirTemp")
            track = latest.get("TrackTemp")
            rainfall = latest.get("Rainfall")
            rain_label = "Rain" if bool(rainfall) else "Dry"
            self.weather_var.set(
                f"Weather: {air:.1f}°C air · {track:.1f}°C track · {rain_label}"
                if pd.notna(air) and pd.notna(track)
                else f"Weather: {rain_label}"
            )

        race_control = getattr(session, "race_control_messages", None)
        if race_control is not None and not race_control.empty:
            latest = race_control.iloc[-1]
            message = latest.get("Message", latest.get("Text", ""))
            category = latest.get("Category", "")
            if pd.notna(message) and str(message).strip():
                prefix = f"{category}: " if pd.notna(category) and str(category).strip() else ""
                text = f"{prefix}{message}"
                self.message_var.set(f"Race control: {text[:90]}")

        laps = getattr(session, "laps", None)
        if laps is not None and not laps.empty and "LapTime" in laps.columns:
            fastest_lap = laps.pick_fastest()
            if fastest_lap is not None:
                lap_time = fastest_lap.get("LapTime")
                if pd.notna(lap_time):
                    minutes = int(lap_time.total_seconds() // 60)
                    seconds = lap_time.total_seconds() - minutes * 60
                    driver = fastest_lap.get("Driver", fastest_lap.get("Abbreviation", ""))
                    self.status_var.set(
                        f"{self.status_var.get()} · Fastest lap {minutes}:{seconds:06.3f} · {driver}"
                    )
        self.load_button.configure(state="normal")

    def _show_load_error(self, exc: Exception) -> None:
        self.status_var.set(f"Could not load session: {exc}")
        self.load_button.configure(state="normal")
