import tkinter as tk
from tkinter import ttk
from gui.widgets import make_page_header, show_info, show_error
from utils.helpers import Helpers
import os
BG = "#121212"
CARD = "#252525"
ACCENT = "#00C896"
TEXT = "#FFFFFF"
TEXT2 = "#BDBDBD"
SUCCESS = "#4CAF50"
WARNING = "#FFC107"
INFO_C = "#2196F3"
DANGER = "#F44336"


class ReportsFrame(tk.Frame):
    def __init__(self, parent, report_svc):
        super().__init__(parent, bg=BG)
        self._svc = report_svc
        self._build()

    def _build(self):
        make_page_header(self, "📊  Reports & Analytics",
                         "Generate and export reports to CSV.")
        canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        sb = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self._sf = tk.Frame(canvas, bg=BG)
        self._sf.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self._sf, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)
        canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))
        self.refresh()

    def refresh(self):
        for w in self._sf.winfo_children():
            w.destroy()
        try:
            stats = self._svc.get_summary_stats()
        except Exception:
            stats = {}
        tk.Label(self._sf, text="Summary Statistics", font=("Segoe UI", 14, "bold"),
                 bg=BG, fg=TEXT).pack(anchor="w", padx=28, pady=(8, 6))
        cards_f = tk.Frame(self._sf, bg=BG)
        cards_f.pack(fill="x", padx=28, pady=(0, 20))
        cards_f.columnconfigure(tuple(range(4)), weight=1)
        stat_data = [
            ("💰", "Total Revenue",   Helpers.format_currency(stats.get("confirmed_revenue", 0)), ACCENT),
            ("📋", "Total Bookings",  str(stats.get("total_bookings", 0)),                        INFO_C),
            ("❌", "Cancellations",  str(stats.get("cancelled_count", 0)),                        DANGER),
            ("🌟", "Top Package",     Helpers.truncate(stats.get("top_package", "N/A"), 20),      WARNING),
        ]
        for col, (icon, label, value, color) in enumerate(stat_data):
            card = tk.Frame(cards_f, bg=CARD, padx=18, pady=16)
            card.grid(row=0, column=col, padx=6, sticky="ew")
            tk.Label(card, text=icon, font=("Segoe UI", 22), bg=CARD, fg=color).pack(anchor="w")
            tk.Label(card, text=value, font=("Segoe UI", 18, "bold"), bg=CARD, fg=TEXT).pack(anchor="w")
            tk.Label(card, text=label, font=("Segoe UI", 9), bg=CARD, fg=TEXT2).pack(anchor="w")
        tk.Label(self._sf, text="Generate Reports", font=("Segoe UI", 14, "bold"),
                 bg=BG, fg=TEXT).pack(anchor="w", padx=28, pady=(8, 6))
        reports = [
            ("📋  Booking Report",             "#1565C0", self._gen_booking,
             "All bookings with customer, package, status details."),
            ("💰  Revenue Report",             "#1B5E20", self._gen_revenue,
             "All payment transactions with tax and discount breakdown."),
            ("👥  Customer Report",            "#4A148C", self._gen_customer,
             "Customer list with total bookings and spending."),
            ("🌍  Package Popularity Report",  "#E65100", self._gen_package,
             "Package-wise booking count and revenue generated."),
            ("❌  Cancellation Report",        "#B71C1C", self._gen_cancellation, "All cancelled bookings with refund info."),
        ]
        for label, color, cmd, desc in reports:
            self._make_report_card(label, color, cmd, desc)
        exports_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "reports", "exports"
        )
        note_frame = tk.Frame(self._sf, bg="#1A1A1A", padx=18, pady=10)
        note_frame.pack(fill="x", padx=28, pady=(16, 24))
        tk.Label(note_frame, text="📁  Reports are saved to:", font=("Segoe UI", 9),
                 bg="#1A1A1A", fg=TEXT2).pack(anchor="w")
        tk.Label(note_frame, text=exports_path, font=("Segoe UI", 9, "bold"),
                 bg="#1A1A1A", fg=ACCENT).pack(anchor="w")

    def _make_report_card(self, label, color, command, description):
        card = tk.Frame(self._sf, bg=CARD)
        card.pack(fill="x", padx=28, pady=5)
        left = tk.Frame(card, bg=color, width=6)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        content = tk.Frame(card, bg=CARD, padx=16, pady=12)
        content.pack(side="left", fill="both", expand=True)
        tk.Label(content, text=label, font=("Segoe UI", 12, "bold"),
                 bg=CARD, fg=TEXT).pack(anchor="w")
        tk.Label(content, text=description, font=("Segoe UI", 9),
                 bg=CARD, fg=TEXT2).pack(anchor="w", pady=(2, 0))
        btn_frame = tk.Frame(card, bg=CARD, padx=14)
        btn_frame.pack(side="right", fill="y")
        btn = tk.Button(btn_frame, text="⬇ Export CSV", font=("Segoe UI", 9, "bold"),
                        bg=color, fg=TEXT, relief="flat", cursor="hand2",
                        padx=14, pady=6, command=command)
        btn.pack(side="left", pady=12)
        btn.bind("<Enter>", lambda e, b=btn, c=color: b.config(bg=self._lighten(c)))
        btn.bind("<Leave>", lambda e, b=btn, c=color: b.config(bg=c))

    def _gen_booking(self):
        try:
            path = self._svc.generate_booking_report()
            show_info(self, f"Booking Report exported!\n\n{path}")
        except Exception as e:
            show_error(self, str(e))

    def _gen_revenue(self):
        try:
            path = self._svc.generate_revenue_report()
            show_info(self, f"Revenue Report exported!\n\n{path}")
        except Exception as e:
            show_error(self, str(e))

    def _gen_customer(self):
        try:
            path = self._svc.generate_customer_report()
            show_info(self, f"Customer Report exported!\n\n{path}")
        except Exception as e:
            show_error(self, str(e))

    def _gen_package(self):
        try:
            path = self._svc.generate_package_report()
            show_info(self, f"Package Popularity Report exported!\n\n{path}")
        except Exception as e:
            show_error(self, str(e))

    def _gen_cancellation(self):
        try:
            path = self._svc.generate_cancellation_report()
            show_info(self, f"Cancellation Report exported!\n\n{path}")
        except Exception as e:
            show_error(self, str(e))

    @staticmethod
    def _lighten(hex_color: str) -> str:
        try:
            r = min(255, int(hex_color[1:3], 16) + 30)
            g = min(255, int(hex_color[3:5], 16) + 30)
            b = min(255, int(hex_color[5:7], 16) + 30)
            return f"#{r:02x}{g:02x}{b:02x}"
        except Exception:
            return hex_color
