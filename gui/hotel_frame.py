import tkinter as tk
from tkinter import ttk
from gui.widgets import (make_page_header, make_table, show_popup_form,
                         show_confirm, show_info, show_error)
from utils.helpers import Helpers
BG = "#121212"
CARD = "#252525"
ACCENT = "#00C896"
TEXT = "#FFFFFF"
TEXT2 = "#BDBDBD"
DANGER = "#F44336"


class HotelFrame(tk.Frame):
    def __init__(self, parent, hotel_svc):
        super().__init__(parent, bg=BG)
        self._svc = hotel_svc
        self._search_var = tk.StringVar()
        self._tree = None
        self._selected_id = None
        self._build()
        self.refresh()

    def _build(self):
        make_page_header(self, "🏨  Hotel Management",
                         "Manage hotel listings and room availability.")
        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", padx=28, pady=(0, 12))
        sf = tk.Frame(bar, bg="#1E1E1E", padx=8, pady=6)
        sf.pack(side="left")
        tk.Label(sf, text="🔍", font=("Segoe UI", 11), bg="#1E1E1E", fg=TEXT2).pack(side="left")
        e = tk.Entry(sf, textvariable=self._search_var, font=("Segoe UI", 10),
                     bg="#1E1E1E", fg=TEXT, insertbackground=TEXT, relief="flat", width=26)
        e.pack(side="left", padx=6)
        e.bind("<KeyRelease>", lambda ev: self.refresh())
        tk.Button(bar, text="➕  Add Hotel", font=("Segoe UI", 10, "bold"),
                  bg=ACCENT, fg="#000000", relief="flat", cursor="hand2",
                  padx=14, pady=7, command=self._open_add_form).pack(side="right")
        tk.Button(bar, text="✏️  Edit", font=("Segoe UI", 10),
                  bg="#333333", fg=TEXT2, relief="flat", cursor="hand2",
                  padx=12, pady=7, command=self._open_edit_form).pack(side="right", padx=6)
        tk.Button(bar, text="🗑️  Delete", font=("Segoe UI", 10),
                  bg=DANGER, fg=TEXT, relief="flat", cursor="hand2",
                  padx=12, pady=7, command=self._delete).pack(side="right", padx=6)
        cols = ("hotel_id", "hotel_name", "location", "star_rating",
                "price_per_night", "total_rooms", "available_rooms",
                "room_types", "amenities")
        widths = {"hotel_id": 90, "hotel_name": 180, "location": 120,
                  "star_rating": 80, "price_per_night": 110, "total_rooms": 90,
                  "available_rooms": 110, "room_types": 160, "amenities": 200}
        _, self._tree = make_table(self, cols, widths, height=20)
        self._tree.bind("<<TreeviewSelect>>", lambda e: self._on_select())

    def refresh(self):
        search = self._search_var.get().strip()
        rows = self._svc.get_all(search)
        self._tree.delete(*self._tree.get_children())
        for i, row in enumerate(rows):
            avail = row["available_rooms"]
            avail_color = Helpers.get_status_color("Active" if avail > 0 else "Inactive")
            tag = "even" if i % 2 == 0 else "odd"
            stars = "⭐" * row["star_rating"]
            self._tree.insert("", "end", iid=row["hotel_id"], tags=(tag,), values=(
                row["hotel_id"],
                row["hotel_name"],
                row["location"],
                stars,
                Helpers.format_currency(row["price_per_night"]),
                row["total_rooms"],
                f"{avail} / {row['total_rooms']}",
                Helpers.truncate(row["room_types"] or "", 22),
                Helpers.truncate(row["amenities"] or "", 30),
            ))

    def _on_select(self):
        sel = self._tree.selection()
        self._selected_id = sel[0] if sel else None

    def _fields(self):
        return [
            ("hotel_name",      "Hotel Name *",      "entry",    {}),
            ("location",        "Location *",        "entry",    {}),
            ("star_rating",     "Star Rating",       "combobox", {"values": ["1", "2", "3", "4", "5"]}),
            ("price_per_night", "Price/Night (₹) *", "entry",    {}),
            ("total_rooms",     "Total Rooms",       "entry",    {}),
            ("available_rooms", "Available Rooms",   "entry",    {}),
            ("room_types",      "Room Types",        "entry",    {}),
            ("amenities",       "Amenities",         "entry",    {}),
            ("contact_email",   "Contact Email",     "entry",    {}),
            ("contact_phone",   "Contact Phone",     "entry",    {}),
        ]

    def _open_add_form(self):
        show_popup_form(self, "Add New Hotel", self._fields(), self._submit_add, "Add Hotel", height=580)

    def _submit_add(self, data, popup):
        try:
            hid = self._svc.add(data)
            show_info(self, f"Hotel added! ID: {hid}")
            popup.destroy()
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _open_edit_form(self):
        if not self._selected_id:
            show_error(self, "Please select a hotel to edit.")
            return
        try:
            row = self._svc.get_by_id(self._selected_id)
        except Exception as e:
            show_error(self, str(e))
            return
        show_popup_form(self, "Edit Hotel", self._fields(), self._submit_edit,
                        "Update Hotel", prefill=dict(row), height=580)

    def _submit_edit(self, data, popup):
        try:
            self._svc.update(self._selected_id, data)
            show_info(self, "Hotel updated!")
            popup.destroy()
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _delete(self):
        if not self._selected_id:
            show_error(self, "Select a hotel first.")
            return
        if not show_confirm(self, "Delete this hotel?"):
            return
        try:
            self._svc.delete(self._selected_id)
            show_info(self, "Hotel deleted.")
            self._selected_id = None
            self.refresh()
        except Exception as e:
            show_error(self, str(e))
