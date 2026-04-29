ى"""
dashboard_tab.py — Hospital Management System
Live stats dashboard built from the in-memory PatientStore.
"""

import tkinter as tk
from datetime import datetime
from models import store
from widgets import COLORS, FONT_TITLE, FONT_LABEL, FONT_BOLD, FONT_SMALL, card


class DashboardTab(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, bg=COLORS["bg"], **kwargs)
        self._build_ui()
        self.refresh()

    # ── Layout ──────────────────────────────────────────────────────────────

    def _build_ui(self):
        banner = tk.Frame(self, bg=COLORS["accent"])
        banner.pack(fill="x")

        tk.Label(
            banner,
            text="🏥  Hospital Management System",
            font=("Cairo", 26, "bold"),
            bg=COLORS["accent"],
            fg=COLORS["white"]
        ).pack(pady=(18, 4))

        self._date_lbl = tk.Label(
            banner,
            text="",
            font=FONT_LABEL,
            bg=COLORS["accent"],
            fg="#cce5ff"
        )
        self._date_lbl.pack(pady=(0, 14))

        kpi_row = tk.Frame(self, bg=COLORS["bg"])
        kpi_row.pack(fill="x", padx=24, pady=20)

        self._kpi_values: dict[str, tk.Label] = {}
        kpis = [
            ("👥", "Total Patients", "total", COLORS["accent"]),
            ("♂", "Male", "male", COLORS["purple"]),
            ("♀", "Female", "female", COLORS["warning"]),
            ("📅", "Average Age", "avg_age", COLORS["success"]),
        ]

        for i, (icon, title, key, color) in enumerate(kpis):
            kpi_row.columnconfigure(i, weight=1)
            c = tk.Frame(kpi_row, bg=color, bd=0)
            c.grid(row=0, column=i, padx=10, pady=4, sticky="ew", ipady=14)

            tk.Label(
                c,
                text=icon,
                font=("Arial", 26),
                bg=color,
                fg=COLORS["white"]
            ).pack(pady=(6, 0))

            lbl = tk.Label(
                c,
                text="0",
                font=("Cairo", 22, "bold"),
                bg=color,
                fg=COLORS["white"]
            )
            lbl.pack()

            tk.Label(
                c,
                text=title,
                font=FONT_SMALL,
                bg=color,
                fg="#ccddee"
            ).pack(pady=(0, 6))

            self._kpi_values[key] = lbl

        panels = tk.Frame(self, bg=COLORS["bg"])
        panels.pack(fill="both", expand=True, padx=24, pady=(0, 20))
        panels.columnconfigure(0, weight=3)
        panels.columnconfigure(1, weight=2)

        left = card(panels)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=4)

        tk.Label(
            left,
            text="👤  Registered Patients",
            font=FONT_BOLD,
            bg=COLORS["card"],
            fg=COLORS["accent"]
        ).pack(anchor="w", padx=14, pady=(12, 6))

        self._patient_list = tk.Text(
            left,
            font=FONT_LABEL,
            height=10,
            state="disabled",
            relief="flat",
            bg=COLORS["card"],
            fg=COLORS["text"],
            wrap="word"
        )
        self._patient_list.pack(fill="both", expand=True, padx=14, pady=(0, 12))

        right = card(panels)
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=4)

        tk.Label(
            right,
            text="🩸  Blood Type Distribution",
            font=FONT_BOLD,
            bg=COLORS["card"],
            fg=COLORS["accent"]
        ).pack(anchor="w", padx=14, pady=(12, 6))

        self._blood_frame = tk.Frame(right, bg=COLORS["card"])
        self._blood_frame.pack(fill="both", expand=True, padx=14, pady=(0, 12))

        tk.Button(
            self,
            text="🔄  Refresh",
            font=FONT_BOLD,
            bg=COLORS["accent"],
            fg=COLORS["white"],
            activebackground=COLORS["accent"],
            activeforeground=COLORS["white"],
            relief="flat",
            cursor="hand2",
            padx=20,
            pady=8,
            command=self.refresh
        ).pack(pady=(0, 16))

    # ── Refresh ─────────────────────────────────────────────────────────────

    def refresh(self):
        now = datetime.now()
        self._date_lbl.configure(
            text=f"{now.strftime('%A')}  —  {now.strftime('%Y-%m-%d   %H:%M:%S')}"
        )

        stats = store.stats()
        self._kpi_values["total"].configure(text=str(stats["total"]))
        self._kpi_values["male"].configure(text=str(stats["male"]))
        self._kpi_values["female"].configure(text=str(stats["female"]))
        self._kpi_values["avg_age"].configure(text=str(stats["avg_age"]))

        patients = store.get_all()
        self._patient_list.configure(state="normal")
        self._patient_list.delete("1.0", "end")

        for p in patients:
            line = (
                f"  •  {p.name:<20}  |  {p.age} years  |  "
                f"{p.blood_type}  |  {p.phone}\n"
            )
            self._patient_list.insert("end", line)

        if not patients:
            self._patient_list.insert("end", "  No patients registered yet.")

        self._patient_list.configure(state="disabled")

        for w in self._blood_frame.winfo_children():
            w.destroy()

        blood = stats["blood_counts"]
        total = stats["total"] or 1

        bar_colors = {
            "A+": "#3498db", "A-": "#2980b9",
            "B+": "#e74c3c", "B-": "#c0392b",
            "O+": "#2ecc71", "O-": "#27ae60",
            "AB+": "#9b59b6", "AB-": "#8e44ad",
        }

        for bt, count in sorted(blood.items()):
            row = tk.Frame(self._blood_frame, bg=COLORS["card"])
            row.pack(fill="x", pady=3)

            tk.Label(
                row,
                text=f"{bt:<4}",
                font=FONT_LABEL,
                width=5,
                bg=COLORS["card"],
                fg=COLORS["text"]
            ).pack(side="left")

            bar_bg = tk.Frame(row, bg=COLORS["border"], height=16)
            bar_bg.pack(side="left", fill="x", expand=True, padx=6)
            bar_bg.update_idletasks()

            fill_pct = count / total
            color = bar_colors.get(bt, COLORS["accent"])

            bar_fill = tk.Frame(bar_bg, bg=color, height=16)
            bar_fill.place(relwidth=fill_pct, relheight=1.0)

            tk.Label(
                row,
                text=f"{count}",
                font=FONT_SMALL,
                width=3,
                bg=COLORS["card"],
                fg=COLORS["muted"]
            ).pack(side="left")