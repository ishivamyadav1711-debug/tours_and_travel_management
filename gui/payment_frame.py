import tkinter as tk
from tkinter import ttk
from gui.widgets import (make_page_header, make_table, show_popup_form,
                         show_confirm, show_info, show_error)
from utils.helpers import Helpers
from models.payment import Payment
BG = "#121212"
CARD = "#252525"
ACCENT = "#00C896"
TEXT = "#FFFFFF"
TEXT2 = "#BDBDBD"
DANGER = "#F44336"
WARNING = "#FFC107"
SUCCESS = "#4CAF50"


class PaymentFrame(tk.Frame):
    def __init__(self, parent, payment_svc, booking_svc):
        super().__init__(parent, bg=BG)
        self._svc = payment_svc
        self._bsvc = booking_svc
        self._search_var = tk.StringVar()
        self._tree = None
        self._selected_id = None
        self._build()
        self.refresh()

    def _build(self):
        make_page_header(self, "💳  Payment Management",
                         "Process payments, issue refunds, and generate invoices.")
        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", padx=28, pady=(0, 12))
        sf = tk.Frame(bar, bg="#1E1E1E", padx=8, pady=6)
        sf.pack(side="left")
        tk.Label(sf, text="🔍", font=("Segoe UI", 11), bg="#1E1E1E", fg=TEXT2).pack(side="left")
        e = tk.Entry(sf, textvariable=self._search_var, font=("Segoe UI", 10),
                     bg="#1E1E1E", fg=TEXT, insertbackground=TEXT, relief="flat", width=26)
        e.pack(side="left", padx=6)
        e.bind("<KeyRelease>", lambda ev: self.refresh())
        tk.Button(bar, text="💳  Process Payment", font=("Segoe UI", 10, "bold"),
                  bg=ACCENT, fg="#000000", relief="flat", cursor="hand2",
                  padx=14, pady=7, command=self._open_payment_form).pack(side="right")
        tk.Button(bar, text="🔄  Refund", font=("Segoe UI", 10),
                  bg=WARNING, fg="#000000", relief="flat", cursor="hand2",
                  padx=12, pady=7, command=self._open_refund_form).pack(side="right", padx=6)
        tk.Button(bar, text="🧾  Invoice", font=("Segoe UI", 10),
                  bg=SUCCESS, fg="#000000", relief="flat", cursor="hand2",
                  padx=12, pady=7, command=self._view_invoice).pack(side="right", padx=6)
        tk.Button(bar, text="🗑️  Delete", font=("Segoe UI", 10),
                  bg=DANGER, fg=TEXT, relief="flat", cursor="hand2",
                  padx=12, pady=7, command=self._delete).pack(side="right", padx=6)
        rev_frame = tk.Frame(self, bg="#1A1A1A", padx=18, pady=8)
        rev_frame.pack(fill="x", padx=28, pady=(0, 12))
        self._rev_lbl = tk.Label(rev_frame, text="Loading revenue...",
                                 font=("Segoe UI", 11, "bold"), bg="#1A1A1A", fg=ACCENT)
        self._rev_lbl.pack(side="left")
        cols = ("payment_id", "customer_name", "booking_id", "amount",
                "discount_amount", "tax_amount", "net_amount",
                "payment_method", "payment_status", "payment_date", "refund_amount")
        widths = {"payment_id": 90, "customer_name": 140, "booking_id": 100,
                  "amount": 100, "discount_amount": 100, "tax_amount": 90,
                  "net_amount": 110, "payment_method": 110, "payment_status": 110,
                  "payment_date": 130, "refund_amount": 100}
        _, self._tree = make_table(self, cols, widths, height=18)
        self._tree.bind("<<TreeviewSelect>>", lambda e: self._on_select())

    def refresh(self):
        search = self._search_var.get().strip()
        rows = self._svc.get_all(search)
        self._tree.delete(*self._tree.get_children())
        for i, row in enumerate(rows):
            status = row["payment_status"]
            color = Helpers.get_status_color(status)
            tag = "even" if i % 2 == 0 else "odd"
            self._tree.insert("", "end", iid=row["payment_id"], tags=(tag, status), values=(
                row["payment_id"],
                Helpers.truncate(row["customer_name"] or "—", 20),
                row["booking_id"],
                Helpers.format_currency(row["amount"]),
                Helpers.format_currency(row["discount_amount"] or 0),
                Helpers.format_currency(row["tax_amount"] or 0),
                Helpers.format_currency(row["net_amount"]),
                row["payment_method"],
                status,
                str(row["payment_date"] or "")[:16],
                Helpers.format_currency(row["refund_amount"] or 0),
            ))
            self._tree.tag_configure(status, foreground=color)
        rev = self._svc.get_total_revenue()
        self._rev_lbl.config(text=f"💰  Total Revenue Collected: {Helpers.format_currency(rev)}")

    def _on_select(self):
        sel = self._tree.selection()
        self._selected_id = sel[0] if sel else None

    def _open_payment_form(self):
        top = tk.Toplevel(self)
        top.title("Process Payment")
        top.configure(bg=CARD)
        top.geometry("520x560")
        top.grab_set()
        hdr = tk.Frame(top, bg=ACCENT, height=44)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="  💳  Process New Payment", font=("Segoe UI", 12, "bold"),
                 bg=ACCENT, fg="#000000").pack(side="left", padx=14, pady=10)
        frm = tk.Frame(top, bg=CARD, padx=22, pady=14)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)
        booking_id_var = tk.StringVar()
        amount_var = tk.StringVar()
        discount_var = tk.StringVar(value="0")
        method_var = tk.StringVar(value="Cash")
        notes_var = tk.StringVar()
        calc_lbl = None

        def make_row(r, lbl, var, widget="entry", values=None):
            tk.Label(frm, text=lbl+":", font=("Segoe UI", 9), bg=CARD, fg=TEXT2,
                     width=22, anchor="w").grid(row=r, column=0, sticky="w", pady=6)
            if widget == "entry":
                tk.Entry(frm, textvariable=var, font=("Segoe UI", 10), bg="#1E1E1E",
                         fg=TEXT, insertbackground=TEXT, relief="flat",
                         width=32).grid(row=r, column=1, sticky="ew", pady=6)
            elif widget == "combo":
                ttk.Combobox(frm, textvariable=var, values=values or [], state="readonly",
                             width=30, font=("Segoe UI", 9)).grid(row=r, column=1, sticky="ew", pady=6)
        make_row(0, "Booking ID *",      booking_id_var)
        make_row(1, "Amount (₹) *",      amount_var)
        make_row(2, "Discount (₹)",      discount_var)
        make_row(3, "Payment Method",    method_var, "combo", Payment.METHODS)
        make_row(4, "Notes",             notes_var)
        calc_frame = tk.Frame(frm, bg="#1A1A1A", padx=14, pady=10)
        calc_frame.grid(row=5, column=0, columnspan=2, sticky="ew", pady=10)
        self._calc_lbl = tk.Label(calc_frame, text="Enter booking ID and amount to preview.",
                                  font=("Segoe UI", 9), bg="#1A1A1A", fg=TEXT2, justify="left")
        self._calc_lbl.pack(anchor="w")

        def preview():
            try:
                amt = float(amount_var.get() or 0)
                disc = float(discount_var.get() or 0)
                tax = round((amt - disc) * 0.09, 2)
                net = round(amt - disc + tax, 2)
                self._calc_lbl.config(
                    text=(f"  Amount   : {Helpers.format_currency(amt)}\n"
                          f"  Discount : -{Helpers.format_currency(disc)}\n"
                          f"  Tax (9%) : +{Helpers.format_currency(tax)}\n"
                          f"  ───────────────────────\n"
                          f"  NET TOTAL: {Helpers.format_currency(net)}"),
                    font=("Courier New", 9), fg=ACCENT
                )
            except Exception:
                pass
        amount_var.trace_add("write", lambda *a: preview())
        discount_var.trace_add("write", lambda *a: preview())

        def submit():
            data = {
                "booking_id": booking_id_var.get().strip(),
                "amount": amount_var.get(),
                "discount_amount": discount_var.get() or "0",
                "payment_method": method_var.get(),
                "notes": notes_var.get(),
            }
            try:
                pid = self._svc.process(data)
                show_info(self, f"Payment processed! ID: {pid}")
                top.destroy()
                self.refresh()
            except Exception as ex:
                show_error(self, str(ex))
        btns = tk.Frame(top, bg=CARD)
        btns.pack(fill="x", padx=22, pady=(4, 14))
        tk.Button(btns, text="Process Payment", font=("Segoe UI", 10, "bold"),
                  bg=ACCENT, fg="#000000", relief="flat", padx=18, pady=7,
                  command=submit).pack(side="right", padx=4)
        tk.Button(btns, text="Cancel", font=("Segoe UI", 10), bg="#333333", fg=TEXT2,
                  relief="flat", padx=12, pady=7, command=top.destroy).pack(side="right")

    def _open_refund_form(self):
        if not self._selected_id:
            show_error(self, "Select a payment to refund.")
            return
        fields = [("refund_amount", "Refund Amount (₹)", "entry", {})]
        show_popup_form(self, "Process Refund", fields, self._submit_refund, "Refund")

    def _submit_refund(self, data, popup):
        try:
            amt = float(data["refund_amount"])
            self._svc.refund(self._selected_id, amt)
            show_info(self, f"Refund of {Helpers.format_currency(amt)} processed.")
            popup.destroy()
            self.refresh()
        except Exception as e:
            show_error(self, str(e))

    def _view_invoice(self):
        if not self._selected_id:
            show_error(self, "Select a payment to view invoice.")
            return
        try:
            invoice = self._svc.generate_invoice(self._selected_id)
        except Exception as e:
            show_error(self, str(e))
            return
        top = tk.Toplevel(self)
        top.title("Invoice")
        top.configure(bg=CARD)
        top.geometry("480x380")
        top.grab_set()
        tk.Label(top, text="🧾  Payment Invoice", font=("Segoe UI", 13, "bold"),
                 bg=CARD, fg=ACCENT).pack(pady=12)
        text = tk.Text(top, font=("Courier New", 10), bg="#1A1A1A", fg=TEXT,
                       relief="flat", padx=14, pady=10)
        text.pack(fill="both", expand=True, padx=14, pady=(0, 12))
        text.insert("1.0", invoice)
        text.config(state="disabled")

    def _delete(self):
        if not self._selected_id:
            show_error(self, "Select a payment first.")
            return
        if not show_confirm(self, "Delete this payment record?"):
            return
        try:
            self._svc.delete(self._selected_id)
            show_info(self, "Payment deleted.")
            self._selected_id = None
            self.refresh()
        except Exception as e:
            show_error(self, str(e))
