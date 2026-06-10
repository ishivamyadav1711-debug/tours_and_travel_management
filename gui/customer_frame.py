import tkinter as tk
from tkinter import ttk, messagebox
from gui.widgets import (make_page_header, make_toolbar, make_table,
                         show_popup_form, show_confirm, show_info, show_error)
from utils.helpers import Helpers
BG = "#121212"
CARD = "#252525"
ACCENT = "#00C896"
TEXT = "#FFFFFF"
TEXT2 = "#BDBDBD"
DANGER = "#F44336"
WARNING = "#FFC107"


class CustomerFrame(tk.Frame):
    def __init__(self, parent, customer_svc):
        super().__init__(parent, bg=BG)
        self._svc = customer_svc
        self._search_var = tk.StringVar()
        self._tree = None
        self._selected_id = None
        self._build()
        self.refresh()

    def _build(self):
        make_page_header(self, "👥  Customer Management",
                         "Add, update, search, and manage all customers.")
        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", padx=28, pady=(0, 12))
        search_frame = tk.Frame(bar, bg="#1E1E1E", padx=8, pady=6)
        search_frame.pack(side="left")
        tk.Label(search_frame, text="🔍", font=("Segoe UI", 11), bg="#1E1E1E", fg=TEXT2).pack(side="left")
        search_entry = tk.Entry(search_frame, textvariable=self._search_var, font=("Segoe UI", 10),
                                bg="#1E1E1E", fg=TEXT, insertbackground=TEXT, relief="flat", width=28)
        search_entry.pack(side="left", padx=6)
        search_entry.bind("<KeyRelease>", lambda e: self.refresh())
        tk.Button(bar, text="➕  Add Customer", font=("Segoe UI", 10, "bold"),
                  bg=ACCENT, fg="#000000", relief="flat", cursor="hand2",
                  padx=14, pady=7, command=self._open_add_form).pack(side="right")
        tk.Button(bar, text="📜  Booking History", font=("Segoe UI", 10),
                  bg="#1565C0", fg=TEXT, relief="flat", cursor="hand2",
                  padx=12, pady=7, command=self._view_booking_history).pack(side="right", padx=6)
        tk.Button(bar, text="✏️  Edit", font=("Segoe UI", 10),
                  bg="#333333", fg=TEXT2, relief="flat", cursor="hand2",
                  padx=12, pady=7, command=self._open_edit_form).pack(side="right", padx=6)
        tk.Button(bar, text="🗑️  Delete", font=("Segoe UI", 10),
                  bg=DANGER, fg=TEXT, relief="flat", cursor="hand2",
                  padx=12, pady=7, command=self._delete_customer).pack(side="right", padx=6)
        cols = ("customer_id", "name", "email", "mobile_number",
                "nationality", "address", "date_of_birth", "created_at")
        widths = {"customer_id": 100, "name": 160, "email": 200,
                  "mobile_number": 120, "nationality": 100,
                  "address": 180, "date_of_birth": 110, "created_at": 130}
        _, self._tree = make_table(self, cols, widths, height=20)
        self._tree.bind("<<TreeviewSelect>>", self._on_select)

    def refresh(self):
        search = self._search_var.get().strip()
        rows = self._svc.get_all(search)
        self._tree.delete(*self._tree.get_children())
        for i, row in enumerate(rows):
            tag = "even" if i % 2 == 0 else "odd"
            self._tree.insert("", "end", iid=row["customer_id"], tags=(tag,), values=(
                row["customer_id"], row["name"], row["email"],
                row["mobile_number"], row["nationality"] or "Indian",
                Helpers.truncate(row["address"] or "", 25),
                row["date_of_birth"] or "", str(row["created_at"] or "")[:10],
            ))

    def _on_select(self, event):
        sel = self._tree.selection()
        self._selected_id = sel[0] if sel else None

    def _open_add_form(self):
        fields = [
            ("name",          "Full Name",         "entry",    {}),
            ("email",         "Email Address",     "entry",    {}),
            ("mobile_number", "Mobile Number",     "entry",    {}),
            ("address",       "Address",           "entry",    {}),
            ("passport_no",   "Passport Number",   "entry",    {}),
            ("nationality",   "Nationality",       "combobox", {
             "values": ["Indian", "American", "British", "Australian", "Other"]}),
            ("date_of_birth", "Date of Birth",     "entry",    {}),
        ]
        show_popup_form(self, "Add New Customer", fields, self._submit_add, "Add Customer")

    def _submit_add(self, data: dict, popup):
        try:
            cid = self._svc.add(data)
            show_info(self, f"Customer added successfully!\nID: {cid}")
            popup.destroy()
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _open_edit_form(self):
        if not self._selected_id:
            show_error(self, "Please select a customer to edit.")
            return
        try:
            row = self._svc.get_by_id(self._selected_id)
        except Exception as e:
            show_error(self, str(e))
            return
        prefill = dict(row)
        fields = [
            ("name",          "Full Name",         "entry",    {}),
            ("email",         "Email Address",     "entry",    {}),
            ("mobile_number", "Mobile Number",     "entry",    {}),
            ("address",       "Address",           "entry",    {}),
            ("passport_no",   "Passport Number",   "entry",    {}),
            ("nationality",   "Nationality",       "combobox", {
             "values": ["Indian", "American", "British", "Australian", "Other"]}),
            ("date_of_birth", "Date of Birth",     "entry",    {}),
        ]
        show_popup_form(self, "Edit Customer", fields, self._submit_edit,
                        "Update Customer", prefill=prefill)

    def _submit_edit(self, data: dict, popup):
        try:
            self._svc.update(self._selected_id, data)
            show_info(self, "Customer updated successfully!")
            popup.destroy()
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _delete_customer(self):
        if not self._selected_id:
            show_error(self, "Please select a customer to delete.")
            return
        if not show_confirm(self, f"Delete customer '{self._selected_id}'?\nThis cannot be undone."):
            return
        try:
            self._svc.delete(self._selected_id)
            show_info(self, "Customer deleted successfully.")
            self._selected_id = None
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _view_booking_history(self):
        if not self._selected_id:
            show_error(self, "Please select a customer first.")
            return
        try:
            bookings = self._svc.get_booking_history(self._selected_id)
            cust = self._svc.get_by_id(self._selected_id)
        except Exception as e:
            show_error(self, str(e))
            return
        top = tk.Toplevel(self)
        top.title(f"Booking History — {cust['name']}")
        top.configure(bg=CARD)
        top.geometry("800x480")
        top.grab_set()
        tk.Label(top, text=f"📜  Booking History for {cust['name']}",
                 font=("Segoe UI", 13, "bold"), bg=CARD, fg=TEXT).pack(padx=18, pady=14, anchor="w")
        cols = ("booking_id", "package_name", "hotel_name", "travel_date",
                "return_date", "num_persons", "total_amount", "status")
        widths = {"booking_id": 100, "package_name": 140, "hotel_name": 130,
                  "travel_date": 110, "return_date": 110, "num_persons": 80,
                  "total_amount": 110, "status": 100}
        frame = tk.Frame(top, bg=CARD)
        frame.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        sb = ttk.Scrollbar(frame, orient="vertical")
        tree = ttk.Treeview(frame, columns=list(cols), show="headings",
                            height=14, yscrollcommand=sb.set)
        sb.config(command=tree.yview)
        sb.pack(side="right", fill="y")
        tree.pack(fill="both", expand=True)
        for col in cols:
            tree.heading(col, text=col.replace("_", " ").title())
            tree.column(col, width=widths.get(col, 120), anchor="center")
        for bk in bookings:
            color = Helpers.get_status_color(bk["status"])
            tree.insert("", "end", values=(
                bk["booking_id"],
                Helpers.truncate(bk["package_name"] or "—", 20),
                Helpers.truncate(bk["hotel_name"] or "—", 20),
                bk["travel_date"], bk["return_date"] or "—",
                bk["num_persons"],
                Helpers.format_currency(bk["total_amount"]),
                bk["status"],
            ), tags=(bk["status"],))
            tree.tag_configure(bk["status"], foreground=color)
        if not bookings:
            tree.insert("", "end", values=("No bookings found", "", "", "", "", "", "", ""))
