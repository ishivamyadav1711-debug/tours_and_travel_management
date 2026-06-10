import tkinter as tk
from tkinter import ttk
from gui.widgets import (make_page_header, make_table, show_popup_form,
                         show_confirm, show_info, show_error)
from utils.helpers import Helpers
from models.tour_package import TourPackage
BG = "#121212"
CARD = "#252525"
ACCENT = "#00C896"
TEXT = "#FFFFFF"
TEXT2 = "#BDBDBD"
DANGER = "#F44336"
WARNING = "#FFC107"
INFO_C = "#2196F3"
SUCCESS = "#4CAF50"


class PackageFrame(tk.Frame):
    def __init__(self, parent, package_svc):
        super().__init__(parent, bg=BG)
        self._svc = package_svc
        self._search_var = tk.StringVar()
        self._filter_var = tk.StringVar(value="All")
        self._tree = None
        self._selected_id = None
        self._build()
        self.refresh()

    def _build(self):
        make_page_header(self, "🌍  Tour Package Management",
                         "Create, manage, and track all travel packages.")
        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", padx=28, pady=(0, 12))
        sf = tk.Frame(bar, bg="#1E1E1E", padx=8, pady=6)
        sf.pack(side="left")
        tk.Label(sf, text="🔍", font=("Segoe UI", 11), bg="#1E1E1E", fg=TEXT2).pack(side="left")
        e = tk.Entry(sf, textvariable=self._search_var, font=("Segoe UI", 10),
                     bg="#1E1E1E", fg=TEXT, insertbackground=TEXT, relief="flat", width=24)
        e.pack(side="left", padx=6)
        e.bind("<KeyRelease>", lambda ev: self.refresh())
        tk.Label(bar, text="Category:", font=("Segoe UI", 9), bg=BG, fg=TEXT2).pack(side="left", padx=(14, 4))
        cats = ["All"] + TourPackage.CATEGORIES
        cat_cb = ttk.Combobox(bar, textvariable=self._filter_var, values=cats,
                              state="readonly", width=14, font=("Segoe UI", 9))
        cat_cb.pack(side="left")
        cat_cb.bind("<<ComboboxSelected>>", lambda e: self.refresh())
        tk.Button(bar, text="➕  Add Package", font=("Segoe UI", 10, "bold"),
                  bg=ACCENT, fg="#000000", relief="flat", cursor="hand2",
                  padx=14, pady=7, command=self._open_add_form).pack(side="right")
        tk.Button(bar, text="💰  Fare Calc", font=("Segoe UI", 10),
                  bg=WARNING, fg="#000000", relief="flat", cursor="hand2",
                  padx=12, pady=7, command=self._fare_calculator).pack(side="right", padx=6)
        tk.Button(bar, text="✏️  Edit", font=("Segoe UI", 10),
                  bg="#333333", fg=TEXT2, relief="flat", cursor="hand2",
                  padx=12, pady=7, command=self._open_edit_form).pack(side="right", padx=6)
        tk.Button(bar, text="🗑️  Delete", font=("Segoe UI", 10),
                  bg=DANGER, fg=TEXT, relief="flat", cursor="hand2",
                  padx=12, pady=7, command=self._delete).pack(side="right", padx=6)
        cols = ("package_id", "package_name", "destination", "category",
                "duration_days", "price", "discount_pct", "seats_left",
                "seasonal", "status")
        widths = {"package_id": 90, "package_name": 180, "destination": 150,
                  "category": 110, "duration_days": 80, "price": 100,
                  "discount_pct": 80, "seats_left": 80, "seasonal": 80, "status": 90}
        _, self._tree = make_table(self, cols, widths, height=20)
        self._tree.bind("<<TreeviewSelect>>", self._on_select)

    def refresh(self):
        search = self._search_var.get().strip()
        cat = self._filter_var.get()
        rows = self._svc.get_all(search)
        self._tree.delete(*self._tree.get_children())
        for i, row in enumerate(rows):
            if cat != "All" and row["category"] != cat:
                continue
            status = "Active" if row["is_active"] else "Inactive"
            color = Helpers.get_status_color(status)
            seats_left = (row["max_capacity"] or 20) - (row["current_bookings"] or 0)
            tag = "even" if i % 2 == 0 else "odd"
            self._tree.insert("", "end", iid=row["package_id"], tags=(tag, status), values=(
                row["package_id"],
                row["package_name"],
                row["destination"],
                row["category"],
                f"{row['duration_days']} days",
                Helpers.format_currency(row["price"]),
                f"{row['discount_pct'] or 0:.0f}%",
                seats_left,
                "✅ Yes" if row["seasonal_offer"] else "No",
                status,
            ))
            self._tree.tag_configure(status, foreground=color)

    def _on_select(self, e):
        sel = self._tree.selection()
        self._selected_id = sel[0] if sel else None

    def _get_fields(self, prefill=None):
        return [
            ("package_name", "Package Name",     "entry",    {}),
            ("destination",  "Destination",      "entry",    {}),
            ("description",  "Description",      "text",     {"height": 2}),
            ("category",     "Category",         "combobox", {"values": TourPackage.CATEGORIES}),
            ("duration_days", "Duration (Days)",  "entry",    {}),
            ("price",        "Price (₹)",        "entry",    {}),
            ("max_capacity", "Max Capacity",     "entry",    {}),
            ("inclusions",   "Inclusions",       "entry",    {}),
            ("discount_pct", "Discount %",       "entry",    {}),
            ("seasonal_offer", "Seasonal Offer",  "check",    {}),
            ("is_active",    "Active",           "check",    {}),
        ]

    def _open_add_form(self):
        show_popup_form(self, "Add New Package", self._get_fields(),
                        self._submit_add, "Add Package", height=600)

    def _submit_add(self, data, popup):
        try:
            pid = self._svc.add(data)
            show_info(self, f"Package added! ID: {pid}")
            popup.destroy()
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _open_edit_form(self):
        if not self._selected_id:
            show_error(self, "Please select a package to edit.")
            return
        try:
            row = self._svc.get_by_id(self._selected_id)
        except Exception as e:
            show_error(self, str(e))
            return
        show_popup_form(self, "Edit Package", self._get_fields(),
                        self._submit_edit, "Update Package",
                        prefill=dict(row), height=600)

    def _submit_edit(self, data, popup):
        try:
            self._svc.update(self._selected_id, data)
            show_info(self, "Package updated successfully!")
            popup.destroy()
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _delete(self):
        if not self._selected_id:
            show_error(self, "Please select a package to delete.")
            return
        if not show_confirm(self, f"Delete package '{self._selected_id}'? This cannot be undone."):
            return
        try:
            self._svc.delete(self._selected_id)
            show_info(self, "Package deleted.")
            self._selected_id = None
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _fare_calculator(self):
        if not self._selected_id:
            show_error(self, "Please select a package first.")
            return
        top = tk.Toplevel(self)
        top.title("💰 Fare Calculator")
        top.configure(bg=CARD)
        top.geometry("420x340")
        top.grab_set()
        tk.Frame(top, bg=ACCENT, height=40).pack(fill="x")
        tk.Label(top, text="Fare Calculator", font=("Segoe UI", 13, "bold"),
                 bg=CARD, fg=TEXT).pack(pady=14)
        frm = tk.Frame(top, bg=CARD, padx=24)
        frm.pack(fill="x")
        persons_var = tk.StringVar(value="2")
        extra_disc_var = tk.StringVar(value="0")
        for label, var in [("Number of Persons:", persons_var), ("Extra Discount %:", extra_disc_var)]:
            row = tk.Frame(frm, bg=CARD)
            row.pack(fill="x", pady=6)
            tk.Label(row, text=label, font=("Segoe UI", 10), bg=CARD, fg=TEXT2, width=22, anchor="w").pack(side="left")
            tk.Entry(row, textvariable=var, font=("Segoe UI", 10), bg="#1E1E1E", fg=TEXT,
                     insertbackground=TEXT, relief="flat", width=12).pack(side="left", padx=8)
        result_frame = tk.Frame(top, bg="#1A1A1A", padx=20, pady=14)
        result_frame.pack(fill="x", padx=24, pady=12)
        result_lbl = tk.Label(result_frame, text="Click Calculate to see fare breakdown.",
                              font=("Segoe UI", 10), bg="#1A1A1A", fg=TEXT2, justify="left")
        result_lbl.pack(anchor="w")

        def calculate():
            try:
                n = int(persons_var.get())
                d = float(extra_disc_var.get())
                fare = self._svc.calculate_fare(self._selected_id, n, d)
                result_lbl.config(
                    text=(
                        f"Base Price       : {Helpers.format_currency(fare['base_price'])}\n"
                        f"Discount ({fare['discount_pct']:.0f}%)  : -{Helpers.format_currency(fare['discount_amount'])}\n"
                        f"Tax (GST 9%)     : +{Helpers.format_currency(fare['tax_amount'])}\n"
                        f"────────────────────────────────\n"
                        f"Grand Total      : {Helpers.format_currency(fare['grand_total'])}\n"
                        f"  ({n} person(s))"
                    ),
                    font=("Courier New", 10), fg=ACCENT
                )
            except Exception as ex:
                result_lbl.config(text=str(ex), fg=DANGER)
        tk.Button(top, text="Calculate", font=("Segoe UI", 10, "bold"),
                  bg=ACCENT, fg="#000000", relief="flat", padx=18, pady=7,
                  command=calculate).pack(pady=4)
