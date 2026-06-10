import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
BG = "#121212"
SIDEBAR = "#1E1E1E"
CARD = "#252525"
ACCENT = "#00C896"
ACCENT2 = "#00A87A"
TEXT = "#FFFFFF"
TEXT2 = "#BDBDBD"
TEXT3 = "#808080"
DANGER = "#F44336"
WARNING = "#FFC107"
SUCCESS = "#4CAF50"
INFO = "#2196F3"
BORDER = "#333333"
HOVER = "#2A2A2A"
NAV_WIDTH = 220


class TravelApp(tk.Tk):
    def __init__(self, db, services: dict):
        super().__init__()
        self._db = db
        self._services = services
        self.title("✈  Tour & Travel Management System")
        self.geometry("1280x800")
        self.minsize(1200, 750)
        self.configure(bg=BG)
        self.resizable(True, True)
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 1280) // 2
        y = (self.winfo_screenheight() - 800) // 2
        self.geometry(f"1280x800+{x}+{y}")
        self._apply_styles()
        self._build_sidebar()
        self._build_content_area()
        self._pages: dict = {}
        self._active_btn = None
        self._navigate("dashboard")
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _apply_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", background=BG, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("TFrame",       background=BG)
        style.configure("Card.TFrame",  background=CARD)
        style.configure("Sidebar.TFrame", background=SIDEBAR)
        style.configure("TLabel",       background=BG,   foreground=TEXT, font=("Segoe UI", 10))
        style.configure("Card.TLabel",  background=CARD, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("Header.TLabel", background=BG,  foreground=TEXT, font=("Segoe UI", 18, "bold"))
        style.configure("Sub.TLabel",   background=BG,   foreground=TEXT2, font=("Segoe UI", 10))
        style.configure("Accent.TLabel", background=CARD, foreground=ACCENT, font=("Segoe UI", 22, "bold"))
        style.configure("Stat.TLabel",  background=CARD, foreground=TEXT2, font=("Segoe UI", 9))
        style.configure("Accent.TButton", background=ACCENT, foreground="#000000",
                        font=("Segoe UI", 10, "bold"), relief="flat", borderwidth=0, padding=(12, 7))
        style.map("Accent.TButton",
                  background=[("active", ACCENT2), ("pressed", ACCENT2)],
                  foreground=[("active", "#000000")])
        style.configure("Danger.TButton", background=DANGER, foreground=TEXT,
                        font=("Segoe UI", 10), relief="flat", borderwidth=0, padding=(10, 6))
        style.map("Danger.TButton", background=[("active", "#C62828")])
        style.configure("Warn.TButton", background=WARNING, foreground="#000000",
                        font=("Segoe UI", 10), relief="flat", borderwidth=0, padding=(10, 6))
        style.map("Warn.TButton", background=[("active", "#F9A825")])
        style.configure("Ghost.TButton", background=CARD, foreground=TEXT2,
                        font=("Segoe UI", 10), relief="flat", borderwidth=0, padding=(10, 6))
        style.map("Ghost.TButton", background=[("active", HOVER)])
        style.configure("TEntry", fieldbackground="#1E1E1E", foreground=TEXT,
                        insertcolor=TEXT, bordercolor=BORDER, relief="flat")
        style.configure("TCombobox", fieldbackground="#1E1E1E", foreground=TEXT,
                        selectbackground=ACCENT, selectforeground="#000000")
        style.map("TCombobox",
                  fieldbackground=[("readonly", "#1E1E1E")],
                  foreground=[("readonly", TEXT)])
        style.configure("Treeview", background=CARD, foreground=TEXT,
                        fieldbackground=CARD, rowheight=32, borderwidth=0,
                        font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#1A1A1A", foreground=ACCENT,
                        font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Treeview",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", "#000000")])
        style.configure("TScrollbar", background=CARD, troughcolor=BG,
                        borderwidth=0, arrowcolor=TEXT2)
        style.configure("TSeparator", background=BORDER)
        style.configure("TNotebook",      background=BG,   tabmargins=0)
        style.configure("TNotebook.Tab",  background=CARD, foreground=TEXT2,
                        font=("Segoe UI", 9), padding=(14, 6))
        style.map("TNotebook.Tab",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", "#000000")])

    def _build_sidebar(self):
        self._sidebar = tk.Frame(self, bg=SIDEBAR, width=NAV_WIDTH)
        self._sidebar.pack(side="left", fill="y")
        self._sidebar.pack_propagate(False)
        logo_frame = tk.Frame(self._sidebar, bg=SIDEBAR, height=90)
        logo_frame.pack(fill="x")
        logo_frame.pack_propagate(False)
        tk.Label(logo_frame, text="✈", font=("Segoe UI", 28), bg=SIDEBAR, fg=ACCENT).pack(pady=(18, 0))
        tk.Label(logo_frame, text="TravelPro", font=("Segoe UI", 13, "bold"),
                 bg=SIDEBAR, fg=TEXT).pack()
        tk.Frame(self._sidebar, bg=BORDER, height=1).pack(fill="x", padx=16, pady=8)
        self._nav_items = [
            ("Dashboard",        "🏠", "dashboard"),
            ("Customers",        "👥", "customers"),
            ("Tour Packages",    "🌍", "packages"),
            ("Bookings",         "📋", "bookings"),
            ("Hotels",           "🏨", "hotels"),
            ("Transportation",   "🚌", "transport"),
            ("Payments",         "💳", "payments"),
            ("Schedules",        "📅", "schedules"),
            ("Reports",          "📊", "reports"),
            ("Settings",         "⚙️", "settings"),
        ]
        self._nav_buttons = {}
        for label, icon, key in self._nav_items:
            btn = self._make_nav_btn(label, icon, key)
            self._nav_buttons[key] = btn
        tk.Frame(self._sidebar, bg=BORDER, height=1).pack(fill="x", padx=16, pady=(0, 8), side="bottom")
        tk.Label(self._sidebar, text="v1.0.0  |  TravelPro",
                 font=("Segoe UI", 8), bg=SIDEBAR, fg=TEXT3).pack(side="bottom", pady=4)

    def _make_nav_btn(self, label: str, icon: str, page_key: str) -> tk.Frame:
        frame = tk.Frame(self._sidebar, bg=SIDEBAR, cursor="hand2")
        frame.pack(fill="x", padx=10, pady=2)
        inner = tk.Frame(frame, bg=SIDEBAR, pady=8, padx=12)
        inner.pack(fill="x")
        tk.Label(inner, text=icon, font=("Segoe UI", 13), bg=SIDEBAR, fg=TEXT2, width=2).pack(side="left")
        lbl = tk.Label(inner, text=label, font=("Segoe UI", 10), bg=SIDEBAR, fg=TEXT2, anchor="w")
        lbl.pack(side="left", padx=8)

        def on_enter(e):
            if frame._is_active if hasattr(frame, "_is_active") else False:
                return
            frame.config(bg=HOVER)
            inner.config(bg=HOVER)
            for child in inner.winfo_children():
                child.config(bg=HOVER)

        def on_leave(e):
            if frame._is_active if hasattr(frame, "_is_active") else False:
                return
            frame.config(bg=SIDEBAR)
            inner.config(bg=SIDEBAR)
            for child in inner.winfo_children():
                child.config(bg=SIDEBAR)

        def on_click(e, k=page_key):
            self._navigate(k)
        frame.bind("<Enter>", on_enter)
        frame.bind("<Leave>", on_leave)
        frame.bind("<Button-1>", on_click)
        inner.bind("<Button-1>", on_click)
        for child in inner.winfo_children():
            child.bind("<Button-1>", on_click)
        frame._is_active = False
        frame._inner = inner
        frame._icon_lbl = inner.winfo_children()[0]
        frame._text_lbl = lbl
        return frame

    def _set_active_nav(self, key: str):
        for k, frame in self._nav_buttons.items():
            if k == key:
                frame.config(bg=ACCENT)
                frame._inner.config(bg=ACCENT)
                frame._icon_lbl.config(bg=ACCENT, fg="#000000")
                frame._text_lbl.config(bg=ACCENT, fg="#000000", font=("Segoe UI", 10, "bold"))
                frame._is_active = True
            else:
                frame.config(bg=SIDEBAR)
                frame._inner.config(bg=SIDEBAR)
                frame._icon_lbl.config(bg=SIDEBAR, fg=TEXT2)
                frame._text_lbl.config(bg=SIDEBAR, fg=TEXT2, font=("Segoe UI", 10))
                frame._is_active = False

    def _build_content_area(self):
        self._content = tk.Frame(self, bg=BG)
        self._content.pack(side="left", fill="both", expand=True)

    def _navigate(self, page_key: str):
        self._set_active_nav(page_key)
        for page in self._pages.values():
            page.pack_forget()
        if page_key not in self._pages:
            self._pages[page_key] = self._load_page(page_key)
        page = self._pages[page_key]
        page.pack(fill="both", expand=True)
        if hasattr(page, "refresh"):
            page.refresh()

    def _load_page(self, key: str) -> tk.Frame:
        svc = self._services
        db = self._db
        if key == "dashboard":
            from gui.dashboard_frame import DashboardFrame
            return DashboardFrame(self._content, db, lambda k: self._navigate(k))
        elif key == "customers":
            from gui.customer_frame import CustomerFrame
            return CustomerFrame(self._content, svc["customer"])
        elif key == "packages":
            from gui.package_frame import PackageFrame
            return PackageFrame(self._content, svc["package"])
        elif key == "bookings":
            from gui.booking_frame import BookingFrame
            return BookingFrame(self._content, svc["booking"], svc["customer"], svc["package"], svc["hotel"], svc["transport"])
        elif key == "hotels":
            from gui.hotel_frame import HotelFrame
            return HotelFrame(self._content, svc["hotel"])
        elif key == "transport":
            from gui.transport_frame import TransportFrame
            return TransportFrame(self._content, svc["transport"])
        elif key == "payments":
            from gui.payment_frame import PaymentFrame
            return PaymentFrame(self._content, svc["payment"], svc["booking"])
        elif key == "schedules":
            from gui.schedule_frame import ScheduleFrame
            return ScheduleFrame(self._content, svc["schedule"])
        elif key == "reports":
            from gui.reports_frame import ReportsFrame
            return ReportsFrame(self._content, svc["report"])
        elif key == "settings":
            from gui.settings_frame import SettingsFrame
            return SettingsFrame(self._content, db, svc["file_handler"])
        return tk.Frame(self._content, bg=BG)

    def _on_close(self):
        if messagebox.askyesno("Exit", "Are you sure you want to exit TravelPro?"):
            self.destroy()
            sys.exit(0)
