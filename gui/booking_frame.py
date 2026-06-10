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
WARNING = "#FFC107"
SUCCESS = "#4CAF50"
INFO_C = "#2196F3"


class BookingFrame(tk.Frame):
    def __init__(self, parent, booking_svc, customer_svc, package_svc, hotel_svc, transport_svc):
        super().__init__(parent, bg=BG)
        self._svc = booking_svc
        self._csvc = customer_svc
        self._psvc = package_svc
        self._hsvc = hotel_svc
        self._tsvc = transport_svc
        self._search_var = tk.StringVar()
        self._status_var = tk.StringVar(value="")
        self._tree = None
        self._selected_id = None
        self._build()
        self.refresh()

    def _build(self):
        make_page_header(self, "📋  Booking Management",
                         "Create, confirm, cancel, and track all bookings.")
        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", padx=28, pady=(0, 12))
        sf = tk.Frame(bar, bg="#1E1E1E", padx=8, pady=6)
        sf.pack(side="left")
        tk.Label(sf, text="🔍", font=("Segoe UI", 11), bg="#1E1E1E", fg=TEXT2).pack(side="left")
        e = tk.Entry(sf, textvariable=self._search_var, font=("Segoe UI", 10),
                     bg="#1E1E1E", fg=TEXT, insertbackground=TEXT, relief="flat", width=22)
        e.pack(side="left", padx=6)
        e.bind("<KeyRelease>", lambda ev: self.refresh())
        tk.Label(bar, text="Status:", font=("Segoe UI", 9), bg=BG, fg=TEXT2).pack(side="left", padx=(14, 4))
        status_opts = self._svc.get_status_options()
        ttk.Combobox(bar, textvariable=self._status_var, values=status_opts,
                     state="readonly", width=12, font=("Segoe UI", 9)).pack(side="left")
        self._status_var.trace_add("write", lambda *a: self.refresh())
        tk.Button(bar, text="➕  New Booking", font=("Segoe UI", 10, "bold"),
                  bg=ACCENT, fg="#000000", relief="flat", cursor="hand2",
                  padx=14, pady=7, command=self._open_add_form).pack(side="right")
        tk.Button(bar, text="✅  Confirm", font=("Segoe UI", 10),
                  bg=SUCCESS, fg="#000000", relief="flat", cursor="hand2",
                  padx=10, pady=7, command=self._confirm).pack(side="right", padx=4)
        tk.Button(bar, text="❌  Cancel", font=("Segoe UI", 10),
                  bg=DANGER, fg=TEXT, relief="flat", cursor="hand2",
                  padx=10, pady=7, command=self._cancel).pack(side="right", padx=4)
        tk.Button(bar, text="🏁  Complete", font=("Segoe UI", 10),
                  bg=INFO_C, fg=TEXT, relief="flat", cursor="hand2",
                  padx=10, pady=7, command=self._complete).pack(side="right", padx=4)
        tk.Button(bar, text="✏️  Edit", font=("Segoe UI", 10),
                  bg="#333333", fg=TEXT2, relief="flat", cursor="hand2",
                  padx=10, pady=7, command=self._open_edit_form).pack(side="right", padx=4)
        tk.Button(bar, text="🗑️  Delete", font=("Segoe UI", 10),
                  bg="#4A0000", fg=TEXT, relief="flat", cursor="hand2",
                  padx=10, pady=7, command=self._delete).pack(side="right", padx=4)
        cols = ("booking_id", "customer_name", "package_name", "hotel_name",
                "transport_type", "travel_date", "return_date",
                "num_persons", "total_amount", "status")
        widths = {"booking_id": 100, "customer_name": 140, "package_name": 150,
                  "hotel_name": 130, "transport_type": 100, "travel_date": 110,
                  "return_date": 110, "num_persons": 70, "total_amount": 110, "status": 100}
        _, self._tree = make_table(self, cols, widths, height=20)
        self._tree.bind("<<TreeviewSelect>>", lambda e: self._on_select())

    def refresh(self):
        search = self._search_var.get().strip()
        status = self._status_var.get()
        rows = self._svc.get_all(search, status)
        self._tree.delete(*self._tree.get_children())
        for i, row in enumerate(rows):
            s = row["status"]
            color = Helpers.get_status_color(s)
            tag = "even" if i % 2 == 0 else "odd"
            self._tree.insert("", "end", iid=row["booking_id"], tags=(tag, s), values=(
                row["booking_id"],
                Helpers.truncate(row["customer_name"] or "—", 20),
                Helpers.truncate(row["package_name"] or "—", 22),
                Helpers.truncate(row["hotel_name"] or "—", 18),
                row["transport_type"] or "—",
                row["travel_date"],
                row["return_date"] or "—",
                row["num_persons"],
                Helpers.format_currency(row["total_amount"]),
                s,
            ))
            self._tree.tag_configure(s, foreground=color)

    def _on_select(self):
        sel = self._tree.selection()
        self._selected_id = sel[0] if sel else None

    def _get_customer_options(self):
        rows = self._csvc.get_all()
        return [f"{r['customer_id']} — {r['name']}" for r in rows]

    def _get_package_options(self):
        rows = self._psvc.get_all()
        return ["(none)"] + [f"{r['package_id']} — {r['package_name']}" for r in rows]

    def _get_hotel_options(self):
        rows = self._hsvc.get_all()
        return ["(none)"] + [f"{r['hotel_id']} — {r['hotel_name']}" for r in rows]

    def _get_transport_options(self):
        rows = self._tsvc.get_all()
        return ["(none)"] + [f"{r['transport_id']} — {r['transport_type']} ({r['operator']})" for r in rows]

    def _open_add_form(self):
        top = tk.Toplevel(self)
        top.title("New Booking")
        top.configure(bg=CARD)
        top.geometry("580x660")
        top.grab_set()
        tk.Frame(top, bg=ACCENT, height=44).pack(fill="x")
        tk.Label(top, text="  ➕  Create New Booking", font=("Segoe UI", 12, "bold"),
                 bg=ACCENT, fg="#000000").place(x=10, y=10)
        frm = tk.Frame(top, bg=CARD, padx=24, pady=12)
        frm.pack(fill="both", expand=True)

        def row_entry(r, label, var):
            tk.Label(frm, text=label+":", font=("Segoe UI", 9), bg=CARD, fg=TEXT2,
                     width=20, anchor="w").grid(row=r, column=0, sticky="w", pady=6)
            tk.Entry(frm, textvariable=var, font=("Segoe UI", 10), bg="#1E1E1E",
                     fg=TEXT, insertbackground=TEXT, relief="flat", width=34).grid(row=r, column=1, sticky="ew", pady=6)

        def row_combo(r, label, var, values):
            tk.Label(frm, text=label+":", font=("Segoe UI", 9), bg=CARD, fg=TEXT2,
                     width=20, anchor="w").grid(row=r, column=0, sticky="w", pady=6)
            ttk.Combobox(frm, textvariable=var, values=values, state="readonly",
                         width=33, font=("Segoe UI", 9)).grid(row=r, column=1, sticky="ew", pady=6)
        frm.columnconfigure(1, weight=1)
        customer_var = tk.StringVar()
        package_var = tk.StringVar()
        hotel_var = tk.StringVar()
        transport_var = tk.StringVar()
        travel_var = tk.StringVar()
        return_var = tk.StringVar()
        persons_var = tk.StringVar(value="1")
        amount_var = tk.StringVar()
        status_var = tk.StringVar(value="Pending")
        notes_var = tk.StringVar()
        row_combo(0, "Customer *",      customer_var,  self._get_customer_options())
        row_combo(1, "Package",         package_var,   self._get_package_options())
        row_combo(2, "Hotel",           hotel_var,     self._get_hotel_options())
        row_combo(3, "Transport",       transport_var, self._get_transport_options())
        row_entry(4, "Travel Date *",   travel_var)
        row_entry(5, "Return Date",     return_var)
        row_entry(6, "No. of Persons",  persons_var)
        row_entry(7, "Total Amount ₹ *", amount_var)
        row_combo(8, "Status",          status_var,    ["Pending", "Confirmed"])
        row_entry(9, "Notes",           notes_var)
        tk.Label(frm, text="Date format: YYYY-MM-DD", font=("Segoe UI", 8),
                 bg=CARD, fg="#555555").grid(row=10, column=1, sticky="w")

        def submit():
            def extract_id(val, none_label="(none)"):
                if not val or val.startswith(none_label):
                    return None
                return val.split(" — ")[0].strip()
            data = {
                "customer_id":  extract_id(customer_var.get()),
                "package_id":   extract_id(package_var.get()),
                "hotel_id":     extract_id(hotel_var.get()),
                "transport_id": extract_id(transport_var.get()),
                "travel_date":  travel_var.get(),
                "return_date":  return_var.get(),
                "num_persons":  persons_var.get(),
                "total_amount": amount_var.get(),
                "status":       status_var.get(),
                "notes":        notes_var.get(),
            }
            try:
                bid = self._svc.create(data)
                show_info(self, f"Booking created! ID: {bid}")
                top.destroy()
                self.refresh()
            except Exception as ex:
                show_error(self, str(ex))
        btns = tk.Frame(top, bg=CARD)
        btns.pack(fill="x", padx=24, pady=(4, 14))
        tk.Button(btns, text="Create Booking", font=("Segoe UI", 10, "bold"),
                  bg=ACCENT, fg="#000000", relief="flat", padx=18, pady=7,
                  command=submit).pack(side="right", padx=4)
        tk.Button(btns, text="Cancel", font=("Segoe UI", 10),
                  bg="#333333", fg=TEXT2, relief="flat", padx=12, pady=7,
                  command=top.destroy).pack(side="right")

    def _open_edit_form(self):
        if not self._selected_id:
            show_error(self, "Please select a booking to edit.")
            return
        try:
            row = self._svc.get_by_id(self._selected_id)
        except Exception as e:
            show_error(self, str(e))
            return
        fields = [
            ("travel_date",  "Travel Date *",  "entry", {}),
            ("return_date",  "Return Date",    "entry", {}),
            ("num_persons",  "No. of Persons", "entry", {}),
            ("total_amount", "Total Amount ₹", "entry", {}),
            ("status",       "Status",         "combobox",
             {"values": ["Pending", "Confirmed", "Cancelled", "Completed", "On Hold"]}),
            ("notes",        "Notes",          "entry", {}),
        ]
        prefill = dict(row)
        show_popup_form(self, "Edit Booking", fields, self._submit_edit,
                        "Update Booking", prefill=prefill)

    def _submit_edit(self, data, popup):
        try:
            row = self._svc.get_by_id(self._selected_id)
            data["customer_id"] = row["customer_id"]
            self._svc.update(self._selected_id, data)
            show_info(self, "Booking updated!")
            popup.destroy()
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _confirm(self):
        if not self._selected_id:
            show_error(self, "Select a booking first.")
            return
        try:
            self._svc.confirm(self._selected_id)
            show_info(self, "Booking confirmed!")
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _cancel(self):
        if not self._selected_id:
            show_error(self, "Select a booking first.")
            return
        if not show_confirm(self, "Cancel this booking?"):
            return
        try:
            self._svc.cancel(self._selected_id)
            show_info(self, "Booking cancelled.")
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _complete(self):
        if not self._selected_id:
            show_error(self, "Select a booking first.")
            return
        try:
            self._svc.complete(self._selected_id)
            show_info(self, "Booking marked as Completed!")
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _delete(self):
        if not self._selected_id:
            show_error(self, "Select a booking first.")
            return
        if not show_confirm(self, "Permanently delete this booking?"):
            return
        try:
            self._svc.delete(self._selected_id)
            show_info(self, "Booking deleted.")
            self._selected_id = None
            self.refresh()
        except Exception as e:
            show_error(self, str(e))
