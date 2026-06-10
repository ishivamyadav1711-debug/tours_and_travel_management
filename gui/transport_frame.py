import tkinter as tk
from tkinter import ttk
from gui.widgets import (make_page_header, make_table, show_popup_form,
                         show_confirm, show_info, show_error)
from utils.helpers import Helpers
from models.transport import Transport
BG = "#121212"
CARD = "#252525"
ACCENT = "#00C896"
TEXT = "#FFFFFF"
TEXT2 = "#BDBDBD"
DANGER = "#F44336"


class TransportFrame(tk.Frame):
    def __init__(self, parent, transport_svc):
        super().__init__(parent, bg=BG)
        self._svc = transport_svc
        self._search_var = tk.StringVar()
        self._type_var = tk.StringVar(value="All")
        self._tree = None
        self._selected_id = None
        self._build()
        self.refresh()

    def _build(self):
        make_page_header(self, "🚌  Transportation Management",
                         "Manage flights, trains, buses, and cabs.")
        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", padx=28, pady=(0, 12))
        sf = tk.Frame(bar, bg="#1E1E1E", padx=8, pady=6)
        sf.pack(side="left")
        tk.Label(sf, text="🔍", font=("Segoe UI", 11), bg="#1E1E1E", fg=TEXT2).pack(side="left")
        e = tk.Entry(sf, textvariable=self._search_var, font=("Segoe UI", 10),
                     bg="#1E1E1E", fg=TEXT, insertbackground=TEXT, relief="flat", width=22)
        e.pack(side="left", padx=6)
        e.bind("<KeyRelease>", lambda ev: self.refresh())
        tk.Label(bar, text="Type:", font=("Segoe UI", 9), bg=BG, fg=TEXT2).pack(side="left", padx=(14, 4))
        types = ["All"] + Transport.TYPES
        type_cb = ttk.Combobox(bar, textvariable=self._type_var, values=types,
                               state="readonly", width=12, font=("Segoe UI", 9))
        type_cb.pack(side="left")
        type_cb.bind("<<ComboboxSelected>>", lambda e: self.refresh())
        tk.Button(bar, text="➕  Add Transport", font=("Segoe UI", 10, "bold"),
                  bg=ACCENT, fg="#000000", relief="flat", cursor="hand2",
                  padx=14, pady=7, command=self._open_add_form).pack(side="right")
        tk.Button(bar, text="✏️  Edit", font=("Segoe UI", 10),
                  bg="#333333", fg=TEXT2, relief="flat", cursor="hand2",
                  padx=12, pady=7, command=self._open_edit_form).pack(side="right", padx=6)
        tk.Button(bar, text="🗑️  Delete", font=("Segoe UI", 10),
                  bg=DANGER, fg=TEXT, relief="flat", cursor="hand2",
                  padx=12, pady=7, command=self._delete).pack(side="right", padx=6)
        cols = ("transport_id", "type_icon", "transport_type", "operator",
                "route", "departure_time", "arrival_time",
                "price", "available_seats", "vehicle_no")
        widths = {"transport_id": 90, "type_icon": 50, "transport_type": 90, "operator": 130,
                  "route": 180, "departure_time": 100, "arrival_time": 100,
                  "price": 100, "available_seats": 110, "vehicle_no": 110}
        _, self._tree = make_table(self, cols, widths, height=20)
        self._tree.bind("<<TreeviewSelect>>", lambda e: self._on_select())

    def refresh(self):
        search = self._search_var.get().strip()
        type_f = self._type_var.get()
        rows = self._svc.get_all(search)
        self._tree.delete(*self._tree.get_children())
        icons = {"Flight": "✈", "Train": "🚂", "Bus": "🚌", "Cab": "🚕", "Ship": "🚢"}
        for i, row in enumerate(rows):
            if type_f != "All" and row["transport_type"] != type_f:
                continue
            tag = "even" if i % 2 == 0 else "odd"
            avail = row["available_seats"]
            avail_color = Helpers.get_status_color("Active" if avail > 0 else "Inactive")
            self._tree.insert("", "end", iid=row["transport_id"], tags=(tag,), values=(
                row["transport_id"],
                icons.get(row["transport_type"], "🚗"),
                row["transport_type"],
                row["operator"],
                f"{row['route_from']} → {row['route_to']}",
                row["departure_time"] or "—",
                row["arrival_time"] or "—",
                Helpers.format_currency(row["price"]),
                f"{avail} / {row['total_seats']}",
                row["vehicle_no"] or "—",
            ))

    def _on_select(self):
        sel = self._tree.selection()
        self._selected_id = sel[0] if sel else None

    def _fields(self):
        return [
            ("transport_type",  "Transport Type *", "combobox", {"values": Transport.TYPES}),
            ("operator",        "Operator *",        "entry",    {}),
            ("route_from",      "From (Origin) *",   "entry",    {}),
            ("route_to",        "To (Destination)*", "entry",    {}),
            ("departure_time",  "Departure Time",    "entry",    {}),
            ("arrival_time",    "Arrival Time",      "entry",    {}),
            ("price",           "Price (₹) *",       "entry",    {}),
            ("total_seats",     "Total Seats",       "entry",    {}),
            ("available_seats", "Available Seats",   "entry",    {}),
            ("vehicle_no",      "Vehicle/Flight No", "entry",    {}),
        ]

    def _open_add_form(self):
        show_popup_form(self, "Add New Transport", self._fields(), self._submit_add,
                        "Add Transport", height=600)

    def _submit_add(self, data, popup):
        try:
            tid = self._svc.add(data)
            show_info(self, f"Transport added! ID: {tid}")
            popup.destroy()
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _open_edit_form(self):
        if not self._selected_id:
            show_error(self, "Select a transport to edit.")
            return
        try:
            row = self._svc.get_by_id(self._selected_id)
        except Exception as e:
            show_error(self, str(e))
            return
        show_popup_form(self, "Edit Transport", self._fields(), self._submit_edit,
                        "Update Transport", prefill=dict(row), height=600)

    def _submit_edit(self, data, popup):
        try:
            self._svc.update(self._selected_id, data)
            show_info(self, "Transport updated!")
            popup.destroy()
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _delete(self):
        if not self._selected_id:
            show_error(self, "Select a transport first.")
            return
        if not show_confirm(self, "Delete this transport?"):
            return
        try:
            self._svc.delete(self._selected_id)
            show_info(self, "Transport deleted.")
            self._selected_id = None
            self.refresh()
        except Exception as e:
            show_error(self, str(e))
