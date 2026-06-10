import tkinter as tk
from tkinter import ttk
from gui.widgets import (make_page_header, make_table, show_popup_form,
                         show_confirm, show_info, show_error)
from utils.helpers import Helpers
from models.schedule import TravelSchedule
BG = "#121212"
CARD = "#252525"
ACCENT = "#00C896"
TEXT = "#FFFFFF"
TEXT2 = "#BDBDBD"
DANGER = "#F44336"


class ScheduleFrame(tk.Frame):
    def __init__(self, parent, schedule_svc):
        super().__init__(parent, bg=BG)
        self._svc = schedule_svc
        self._search_var = tk.StringVar()
        self._tree = None
        self._selected_id = None
        self._build()
        self.refresh()

    def _build(self):
        make_page_header(self, "📅  Travel Schedule Management",
                         "Manage itineraries, departure tracking, and guides.")
        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", padx=28, pady=(0, 12))
        sf = tk.Frame(bar, bg="#1E1E1E", padx=8, pady=6)
        sf.pack(side="left")
        tk.Label(sf, text="🔍", font=("Segoe UI", 11), bg="#1E1E1E", fg=TEXT2).pack(side="left")
        e = tk.Entry(sf, textvariable=self._search_var, font=("Segoe UI", 10),
                     bg="#1E1E1E", fg=TEXT, insertbackground=TEXT, relief="flat", width=26)
        e.pack(side="left", padx=6)
        e.bind("<KeyRelease>", lambda ev: self.refresh())
        tk.Button(bar, text="➕  Add Schedule", font=("Segoe UI", 10, "bold"),
                  bg=ACCENT, fg="#000000", relief="flat", cursor="hand2",
                  padx=14, pady=7, command=self._open_add_form).pack(side="right")
        tk.Button(bar, text="🔄  Update Status", font=("Segoe UI", 10),
                  bg="#1565C0", fg=TEXT, relief="flat", cursor="hand2",
                  padx=12, pady=7, command=self._update_status).pack(side="right", padx=6)
        tk.Button(bar, text="✏️  Edit", font=("Segoe UI", 10),
                  bg="#333333", fg=TEXT2, relief="flat", cursor="hand2",
                  padx=12, pady=7, command=self._open_edit_form).pack(side="right", padx=6)
        tk.Button(bar, text="🗑️  Delete", font=("Segoe UI", 10),
                  bg=DANGER, fg=TEXT, relief="flat", cursor="hand2",
                  padx=12, pady=7, command=self._delete).pack(side="right", padx=6)
        cols = ("schedule_id", "booking_id", "customer_name", "itinerary_title",
                "departure_date", "departure_from", "arrival_at",
                "return_date", "guide_name", "status")
        widths = {"schedule_id": 90, "booking_id": 100, "customer_name": 140,
                  "itinerary_title": 180, "departure_date": 110, "departure_from": 110,
                  "arrival_at": 110, "return_date": 110, "guide_name": 120, "status": 100}
        _, self._tree = make_table(self, cols, widths, height=20)
        self._tree.bind("<<TreeviewSelect>>", lambda e: self._on_select())

    def refresh(self):
        search = self._search_var.get().strip()
        rows = self._svc.get_all(search)
        self._tree.delete(*self._tree.get_children())
        for i, row in enumerate(rows):
            status = row["status"]
            color = Helpers.get_status_color(status)
            tag = "even" if i % 2 == 0 else "odd"
            self._tree.insert("", "end", iid=row["schedule_id"], tags=(tag, status), values=(
                row["schedule_id"],
                row["booking_id"],
                Helpers.truncate(row["customer_name"] or "—", 20),
                Helpers.truncate(row["itinerary_title"], 28),
                row["departure_date"],
                row["departure_from"],
                row["arrival_at"] or "—",
                row["return_date"] or "—",
                row["guide_name"] or "—",
                status,
            ))
            self._tree.tag_configure(status, foreground=color)

    def _on_select(self):
        sel = self._tree.selection()
        self._selected_id = sel[0] if sel else None

    def _fields(self, prefill=None):
        return [
            ("booking_id",      "Booking ID *",      "entry",    {}),
            ("itinerary_title", "Itinerary Title *", "entry",    {}),
            ("departure_date",  "Departure Date *",  "entry",    {}),
            ("departure_from",  "Departing From *",  "entry",    {}),
            ("arrival_date",    "Arrival Date",      "entry",    {}),
            ("arrival_at",      "Arriving At",       "entry",    {}),
            ("return_date",     "Return Date",       "entry",    {}),
            ("guide_name",      "Guide Name",        "entry",    {}),
            ("guide_contact",   "Guide Contact",     "entry",    {}),
            ("activities",      "Activities",        "text",     {"height": 3}),
            ("status",          "Status",            "combobox", {"values": TravelSchedule.STATUSES}),
            ("notes",           "Notes",             "entry",    {}),
        ]

    def _open_add_form(self):
        show_popup_form(self, "Add Schedule / Itinerary", self._fields(),
                        self._submit_add, "Add Schedule", height=680)

    def _submit_add(self, data, popup):
        try:
            sid = self._svc.add(data)
            show_info(self, f"Schedule added! ID: {sid}")
            popup.destroy()
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _open_edit_form(self):
        if not self._selected_id:
            show_error(self, "Select a schedule to edit.")
            return
        try:
            row = self._svc.get_by_id(self._selected_id)
        except Exception as e:
            show_error(self, str(e))
            return
        show_popup_form(self, "Edit Schedule", self._fields(), self._submit_edit,
                        "Update Schedule", prefill=dict(row), height=680)

    def _submit_edit(self, data, popup):
        try:
            self._svc.update(self._selected_id, data)
            show_info(self, "Schedule updated!")
            popup.destroy()
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _update_status(self):
        if not self._selected_id:
            show_error(self, "Select a schedule first.")
            return
        fields = [("status", "New Status", "combobox", {"values": TravelSchedule.STATUSES})]
        show_popup_form(self, "Update Status", fields, self._submit_status_update, "Update")

    def _submit_status_update(self, data, popup):
        try:
            self._svc.update_status(self._selected_id, data["status"])
            show_info(self, "Status updated!")
            popup.destroy()
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _delete(self):
        if not self._selected_id:
            show_error(self, "Select a schedule first.")
            return
        if not show_confirm(self, "Delete this schedule?"):
            return
        try:
            self._svc.delete(self._selected_id)
            show_info(self, "Schedule deleted.")
            self._selected_id = None
            self.refresh()
        except Exception as e:
            show_error(self, str(e))
