import tkinter as tk
from tkinter import ttk, filedialog
from gui.widgets import make_page_header, show_info, show_error, show_confirm
import os
BG = "#121212"
CARD = "#252525"
ACCENT = "#00C896"
TEXT = "#FFFFFF"
TEXT2 = "#BDBDBD"
WARNING = "#FFC107"
DANGER = "#F44336"
INFO_C = "#2196F3"
SUCCESS = "#4CAF50"


class SettingsFrame(tk.Frame):
    def __init__(self, parent, db, file_handler):
        super().__init__(parent, bg=BG)
        self._db = db
        self._fh = file_handler
        self._build()

    def _build(self):
        make_page_header(self, "⚙️  Settings & Backup",
                         "Manage backups, restore data, and system settings.")
        canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        sb = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        sf = tk.Frame(canvas, bg=BG)
        sf.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=sf, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)
        canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))
        self._make_section(sf, "System Information", [
            ("Application", "Tour & Travel Management System"),
            ("Version",     "1.0.0"),
            ("Database",    "SQLite3  (travel_management.db)"),
            ("Python",      "3.12+"),
            ("Framework",   "Tkinter + ttk"),
            ("Author",      "TravelPro Systems"),
        ])
        tk.Label(sf, text="Data Backup & Restore",
                 font=("Segoe UI", 14, "bold"), bg=BG, fg=TEXT).pack(anchor="w", padx=28, pady=(18, 6))
        backup_cards = [
            ("📦  Full Backup",         "#1B5E20",
             "Export all data (Customers, Packages, Bookings, Hotels, Payments) to JSON.",   self._full_backup),
            ("👥  Export Customers",    "#1565C0", "Export customer list to JSON file.",
             self._export_customers),
            ("📋  Export Bookings",     "#4A148C", "Export all bookings to JSON file.",
             self._export_bookings),
            ("📂  Import Backup",       "#E65100",
             "Restore data from a previously exported JSON backup file.",                    self._import_backup),
        ]
        for label, color, desc, cmd in backup_cards:
            self._make_action_card(sf, label, color, desc, cmd)
        tk.Label(sf, text="Existing Backup Files",
                 font=("Segoe UI", 14, "bold"), bg=BG, fg=TEXT).pack(anchor="w", padx=28, pady=(18, 6))
        list_frame = tk.Frame(sf, bg=CARD)
        list_frame.pack(fill="x", padx=28, pady=(0, 10))
        self._backup_list = tk.Listbox(list_frame, font=("Segoe UI", 9),
                                       bg=CARD, fg=TEXT2, selectbackground=ACCENT,
                                       selectforeground="#000000", relief="flat",
                                       height=6, activestyle="none")
        self._backup_list.pack(fill="x", padx=14, pady=10)
        tk.Button(sf, text="🔄  Refresh List", font=("Segoe UI", 9),
                  bg="#333333", fg=TEXT2, relief="flat", padx=12, pady=5,
                  command=self._refresh_backup_list).pack(padx=28, anchor="w", pady=(0, 6))
        self._refresh_backup_list()
        tk.Label(sf, text="Database Statistics",
                 font=("Segoe UI", 14, "bold"), bg=BG, fg=TEXT).pack(anchor="w", padx=28, pady=(18, 6))
        stats_frame = tk.Frame(sf, bg=CARD, padx=20, pady=16)
        stats_frame.pack(fill="x", padx=28, pady=(0, 24))
        self._stats_lbl = tk.Label(stats_frame, text="Loading...",
                                   font=("Segoe UI", 10), bg=CARD, fg=TEXT2, justify="left")
        self._stats_lbl.pack(anchor="w")
        tk.Button(sf, text="🔄  Refresh Stats", font=("Segoe UI", 9),
                  bg="#333333", fg=TEXT2, relief="flat", padx=12, pady=5,
                  command=self._refresh_stats).pack(padx=28, anchor="w", pady=(0, 24))
        self._refresh_stats()

    def _make_section(self, parent, title, rows):
        tk.Label(parent, text=title, font=("Segoe UI", 14, "bold"), bg=BG, fg=TEXT).pack(
            anchor="w", padx=28, pady=(8, 6))
        frame = tk.Frame(parent, bg=CARD, padx=20, pady=14)
        frame.pack(fill="x", padx=28, pady=(0, 12))
        for label, value in rows:
            row = tk.Frame(frame, bg=CARD)
            row.pack(fill="x", pady=4)
            tk.Label(row, text=f"{label}:", font=("Segoe UI", 9, "bold"),
                     bg=CARD, fg=TEXT2, width=18, anchor="w").pack(side="left")
            tk.Label(row, text=value, font=("Segoe UI", 9),
                     bg=CARD, fg=TEXT).pack(side="left", padx=8)

    def _make_action_card(self, parent, label, color, desc, cmd):
        card = tk.Frame(parent, bg=CARD)
        card.pack(fill="x", padx=28, pady=5)
        left_bar = tk.Frame(card, bg=color, width=6)
        left_bar.pack(side="left", fill="y")
        left_bar.pack_propagate(False)
        content = tk.Frame(card, bg=CARD, padx=16, pady=12)
        content.pack(side="left", fill="both", expand=True)
        tk.Label(content, text=label, font=("Segoe UI", 11, "bold"), bg=CARD, fg=TEXT).pack(anchor="w")
        tk.Label(content, text=desc,  font=("Segoe UI", 9),           bg=CARD, fg=TEXT2).pack(anchor="w")
        btn_frame = tk.Frame(card, bg=CARD, padx=14)
        btn_frame.pack(side="right", fill="y")
        tk.Button(btn_frame, text="Execute", font=("Segoe UI", 9, "bold"),
                  bg=color, fg=TEXT, relief="flat", cursor="hand2",
                  padx=12, pady=6, command=cmd).pack(pady=12)

    def _full_backup(self):
        try:
            path = self._fh.export_full_backup()
            show_info(self, f"Full backup created!\n\n{path}")
            self._refresh_backup_list()
        except Exception as e:
            show_error(self, str(e))

    def _export_customers(self):
        try:
            path = self._fh.export_customers()
            show_info(self, f"Customer data exported!\n\n{path}")
            self._refresh_backup_list()
        except Exception as e:
            show_error(self, str(e))

    def _export_bookings(self):
        try:
            path = self._fh.export_bookings()
            show_info(self, f"Booking data exported!\n\n{path}")
            self._refresh_backup_list()
        except Exception as e:
            show_error(self, str(e))

    def _import_backup(self):
        filepath = filedialog.askopenfilename(
            title="Select Backup File",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )
        if not filepath:
            return
        if not show_confirm(self, f"Import from:\n{filepath}\n\nExisting records will not be overwritten."):
            return
        try:
            summary = self._fh.import_backup(filepath)
            msg = "Import completed!\n\n"
            for k, v in summary.items():
                msg += f"  {k.title()}: {v} new records imported\n"
            show_info(self, msg)
        except Exception as e:
            show_error(self, str(e))

    def _refresh_backup_list(self):
        self._backup_list.delete(0, "end")
        backups = self._fh.list_backups()
        if backups:
            for path in backups:
                size = os.path.getsize(path)
                self._backup_list.insert("end", f"  {os.path.basename(path)}  ({size:,} bytes)")
        else:
            self._backup_list.insert("end", "  No backup files found.")

    def _refresh_stats(self):
        try:
            stats = self._db.get_dashboard_stats()
            text = (
                f"  Customers   : {stats.get('total_customers', 0)}\n"
                f"  Packages    : {stats.get('total_packages', 0)}\n"
                f"  Bookings    : {stats.get('total_bookings', 0)}\n"
                f"  Hotels      : {stats.get('total_hotels', 0)}\n"
                f"  Transports  : {stats.get('total_transports', 0)}\n"
                f"  Revenue     : {stats.get('total_revenue', 0):,.2f} ₹"
            )
            self._stats_lbl.config(text=text)
        except Exception as e:
            self._stats_lbl.config(text=f"Error: {e}")
