import tkinter as tk
from tkinter import ttk
from utils.helpers import Helpers
BG = "#121212"
CARD = "#252525"
ACCENT = "#00C896"
TEXT = "#FFFFFF"
TEXT2 = "#BDBDBD"
SIDEBAR = "#1E1E1E"
DANGER = "#F44336"
WARNING = "#FFC107"
SUCCESS = "#4CAF50"
INFO = "#2196F3"


class DashboardFrame(tk.Frame):
    def __init__(self, parent, db, navigate_fn):
        super().__init__(parent, bg=BG)
        self._db = db
        self._navigate = navigate_fn
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=BG)
        hdr.pack(fill="x", padx=28, pady=(24, 8))
        tk.Label(hdr, text="Dashboard", font=("Segoe UI", 22, "bold"),
                 bg=BG, fg=TEXT).pack(side="left")
        tk.Label(hdr, text="Welcome back! Here's your travel business at a glance.",
                 font=("Segoe UI", 10), bg=BG, fg=TEXT2).pack(side="left", padx=16, pady=4)
        tk.Frame(self, bg="#333333", height=1).pack(fill="x", padx=28, pady=(0, 16))
        canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self._scroll_frame = tk.Frame(canvas, bg=BG)
        self._scroll_frame.bind("<Configure>",
                                lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self._scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)
        canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))
        self.refresh()

    def refresh(self):
        for w in self._scroll_frame.winfo_children():
            w.destroy()
        try:
            stats = self._db.get_dashboard_stats()
        except Exception:
            stats = {}
        cards1_frame = tk.Frame(self._scroll_frame, bg=BG)
        cards1_frame.pack(fill="x", padx=28, pady=(0, 16))
        stat_cards = [
            ("👥", "Total Customers",  str(stats.get("total_customers", 0)),  ACCENT,   "customers"),
            ("🌍", "Active Packages",  str(stats.get("total_packages", 0)),    INFO,     "packages"),
            ("📋", "Total Bookings",   str(stats.get("total_bookings", 0)),    WARNING,  "bookings"),
            ("💰", "Total Revenue",    Helpers.format_currency(stats.get("total_revenue", 0)), SUCCESS, "payments"),
        ]
        for i, (icon, label, value, color, nav) in enumerate(stat_cards):
            self._make_stat_card(cards1_frame, icon, label, value, color, nav, i)
        cards2_frame = tk.Frame(self._scroll_frame, bg=BG)
        cards2_frame.pack(fill="x", padx=28, pady=(0, 20))
        stat_cards2 = [
            ("✅", "Confirmed",  str(stats.get("confirmed", 0)),  SUCCESS),
            ("⏳", "Pending",   str(stats.get("pending", 0)),    WARNING),
            ("❌", "Cancelled", str(stats.get("cancelled", 0)),  DANGER),
            ("🏨", "Hotels",    str(stats.get("total_hotels", 0)), INFO),
            ("🚌", "Transports", str(stats.get("total_transports", 0)), ACCENT),
        ]
        for i, (icon, label, value, color) in enumerate(stat_cards2):
            card = self._make_mini_card(cards2_frame, icon, label, value, color)
            card.grid(row=0, column=i, padx=6, sticky="ew")
            cards2_frame.columnconfigure(i, weight=1)
        two_col = tk.Frame(self._scroll_frame, bg=BG)
        two_col.pack(fill="both", expand=True, padx=28, pady=(0, 24))
        two_col.columnconfigure(0, weight=3)
        two_col.columnconfigure(1, weight=2)
        self._build_recent_bookings(two_col, stats.get("recent_bookings", []))
        self._build_quick_actions(two_col)

    def _make_stat_card(self, parent, icon, label, value, color, nav_key, col):
        card = tk.Frame(parent, bg=CARD, cursor="hand2")
        card.grid(row=0, column=col, padx=6, sticky="ew")
        parent.columnconfigure(col, weight=1)
        inner = tk.Frame(card, bg=CARD, padx=20, pady=18)
        inner.pack(fill="both")
        top = tk.Frame(inner, bg=CARD)
        top.pack(fill="x")
        tk.Label(top, text=icon, font=("Segoe UI", 24), bg=CARD, fg=color).pack(side="left")
        accent_bar = tk.Frame(card, bg=color, height=3)
        accent_bar.place(relx=0, rely=0, relwidth=1)
        tk.Label(inner, text=value, font=("Segoe UI", 26, "bold"),
                 bg=CARD, fg=TEXT).pack(anchor="w", pady=(8, 2))
        tk.Label(inner, text=label, font=("Segoe UI", 10),
                 bg=CARD, fg=TEXT2).pack(anchor="w")

        def on_click(e, k=nav_key):
            self._navigate(k)

        def on_enter(e):
            card.config(bg="#2E2E2E")
            for w in card.winfo_children():
                try:
                    w.config(bg="#2E2E2E")
                except:
                    pass

        def on_leave(e):
            card.config(bg=CARD)
            for w in card.winfo_children():
                try:
                    w.config(bg=CARD)
                except:
                    pass
        card.bind("<Button-1>", on_click)
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)

    def _make_mini_card(self, parent, icon, label, value, color):
        card = tk.Frame(parent, bg=CARD, pady=12, padx=14)
        row = tk.Frame(card, bg=CARD)
        row.pack(fill="x")
        tk.Label(row, text=icon, font=("Segoe UI", 14), bg=CARD, fg=color).pack(side="left")
        tk.Label(row, text=value, font=("Segoe UI", 16, "bold"), bg=CARD, fg=TEXT).pack(side="left", padx=8)
        tk.Label(card, text=label, font=("Segoe UI", 9), bg=CARD, fg=TEXT2).pack(anchor="w")
        return card

    def _build_recent_bookings(self, parent, bookings):
        frame = tk.Frame(parent, bg=CARD)
        frame.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        tk.Label(frame, text="Recent Bookings", font=("Segoe UI", 13, "bold"),
                 bg=CARD, fg=TEXT).pack(anchor="w", padx=18, pady=(16, 8))
        cols = ("booking_id", "customer_name", "amount", "status", "date")
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=8)
        headers = [("Booking ID", 110), ("Customer", 160), ("Amount", 110), ("Status", 100), ("Date", 130)]
        for col, (heading, width) in zip(cols, headers):
            tree.heading(col, text=heading)
            tree.column(col, width=width, anchor="center")
        for bk in (bookings or []):
            status = bk["status"] if hasattr(bk, "__getitem__") else ""
            color = Helpers.get_status_color(status)
            tree.insert("", "end", values=(
                bk["booking_id"],
                Helpers.truncate(bk["customer_name"] or "", 22),
                Helpers.format_currency(bk["total_amount"] or 0),
                status,
                Helpers.format_date(str(bk["booking_date"] or "")[:10]),
            ), tags=(status,))
            tree.tag_configure(status, foreground=color)
        tree.pack(fill="both", expand=True, padx=12, pady=(0, 14))

    def _build_quick_actions(self, parent):
        frame = tk.Frame(parent, bg=CARD)
        frame.grid(row=0, column=1, sticky="nsew")
        tk.Label(frame, text="Quick Actions", font=("Segoe UI", 13, "bold"),
                 bg=CARD, fg=TEXT).pack(anchor="w", padx=18, pady=(16, 8))
        actions = [
            ("➕  New Booking",    "bookings", ACCENT,   "#000000"),
            ("👤  Add Customer",   "customers", "#1565C0", TEXT),
            ("🌍  Add Package",    "packages",  "#4A148C", TEXT),
            ("💳  Record Payment", "payments",  "#1B5E20", TEXT),
            ("📊  View Reports",   "reports",   "#E65100", TEXT),
            ("⚙️  Settings",       "settings",  "#37474F", TEXT),
        ]
        for label, nav_key, bg_color, fg_color in actions:
            btn = tk.Button(
                frame, text=label, font=("Segoe UI", 10), bg=bg_color, fg=fg_color,
                relief="flat", cursor="hand2", pady=9,
                command=lambda k=nav_key: self._navigate(k)
            )
            btn.pack(fill="x", padx=16, pady=4)
            btn.bind("<Enter>", lambda e, b=btn, c=bg_color: b.config(bg=self._lighten(c)))
            btn.bind("<Leave>", lambda e, b=btn, c=bg_color: b.config(bg=c))

    @staticmethod
    def _lighten(hex_color: str) -> str:
        try:
            r = int(hex_color[1:3], 16)
            g = int(hex_color[3:5], 16)
            b = int(hex_color[5:7], 16)
            r = min(255, r + 35)
            g = min(255, g + 35)
            b = min(255, b + 35)
            return f"#{r:02x}{g:02x}{b:02x}"
        except Exception:
            return hex_color
