import tkinter as tk
from tkinter import ttk
BG = "#121212"
CARD = "#252525"
ACCENT = "#00C896"
ACCENT2 = "#00A87A"
TEXT = "#FFFFFF"
TEXT2 = "#BDBDBD"
SIDEBAR = "#1E1E1E"
BORDER = "#333333"
DANGER = "#F44336"
WARNING = "#FFC107"
SUCCESS = "#4CAF50"
INFO = "#2196F3"


def make_page_header(parent, title: str, subtitle: str = "") -> tk.Frame:
    hdr = tk.Frame(parent, bg=BG)
    hdr.pack(fill="x", padx=28, pady=(24, 4))
    tk.Label(hdr, text=title, font=("Segoe UI", 20, "bold"), bg=BG, fg=TEXT).pack(side="left")
    if subtitle:
        tk.Label(hdr, text=subtitle, font=("Segoe UI", 10), bg=BG, fg=TEXT2).pack(side="left", padx=16, pady=6)
    tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=28, pady=(4, 12))
    return hdr


def make_toolbar(parent, search_var: tk.StringVar, search_cmd,
                 add_cmd=None, add_label="➕ Add New",
                 extra_widgets=None) -> tk.Frame:
    bar = tk.Frame(parent, bg=BG)
    bar.pack(fill="x", padx=28, pady=(0, 12))
    search_frame = tk.Frame(bar, bg=SIDEBAR, padx=8, pady=6)
    search_frame.pack(side="left")
    tk.Label(search_frame, text="🔍", font=("Segoe UI", 11), bg=SIDEBAR, fg=TEXT2).pack(side="left")
    entry = tk.Entry(search_frame, textvariable=search_var, font=("Segoe UI", 10),
                     bg=SIDEBAR, fg=TEXT, insertbackground=TEXT, relief="flat", width=28)
    entry.pack(side="left", padx=6)
    entry.bind("<Return>", lambda e: search_cmd())
    entry.bind("<KeyRelease>", lambda e: search_cmd())
    if extra_widgets:
        for w in extra_widgets:
            w.pack(side="left", padx=6)
    if add_cmd:
        tk.Button(bar, text=add_label, font=("Segoe UI", 10, "bold"),
                  bg=ACCENT, fg="#000000", relief="flat", cursor="hand2",
                  padx=14, pady=7, command=add_cmd).pack(side="right")
    return bar


def make_table(parent, columns: list, col_widths: dict = None,
               height: int = 18) -> tuple:
    container = tk.Frame(parent, bg=CARD)
    container.pack(fill="both", expand=True, padx=28, pady=(0, 16))
    tree_frame = tk.Frame(container, bg=CARD)
    tree_frame.pack(fill="both", expand=True)
    scrollbar_y = ttk.Scrollbar(tree_frame, orient="vertical")
    scrollbar_x = ttk.Scrollbar(tree_frame, orient="horizontal")
    tree = ttk.Treeview(tree_frame, columns=columns, show="headings",
                        height=height, yscrollcommand=scrollbar_y.set,
                        xscrollcommand=scrollbar_x.set)
    scrollbar_y.config(command=tree.yview)
    scrollbar_x.config(command=tree.xview)
    scrollbar_y.pack(side="right", fill="y")
    scrollbar_x.pack(side="bottom", fill="x")
    tree.pack(fill="both", expand=True)
    for col in columns:
        label = col.replace("_", " ").title()
        width = (col_widths or {}).get(col, 120)
        tree.heading(col, text=label)
        tree.column(col, width=width, anchor="center", minwidth=60)
    tree.tag_configure("odd",  background="#252525")
    tree.tag_configure("even", background="#2A2A2A")
    tree.bind("<MouseWheel>", lambda e: tree.yview_scroll(-1*(e.delta//120), "units"))
    return container, tree


def show_popup_form(parent, title: str, fields: list,
                    on_submit, submit_label="Save",
                    prefill: dict = None, width=500, height=None) -> tk.Toplevel:
    top = tk.Toplevel(parent)
    top.title(title)
    top.configure(bg=CARD)
    top.resizable(False, False)
    top.grab_set()
    top.update_idletasks()
    px = parent.winfo_rootx() + (parent.winfo_width() - width) // 2
    py = parent.winfo_rooty() + 50
    top.geometry(f"{width}x{height or (len(fields)*56 + 100)}+{px}+{py}")
    header = tk.Frame(top, bg=ACCENT, height=44)
    header.pack(fill="x")
    header.pack_propagate(False)
    tk.Label(header, text=title, font=("Segoe UI", 12, "bold"),
             bg=ACCENT, fg="#000000").pack(side="left", padx=18)
    form = tk.Frame(top, bg=CARD)
    form.pack(fill="both", expand=True, padx=20, pady=12)
    vars_map = {}
    for i, field_def in enumerate(fields):
        key, label, wtype, *opts = field_def
        options = opts[0] if opts else {}
        tk.Label(form, text=label + ":", font=("Segoe UI", 9),
                 bg=CARD, fg=TEXT2).grid(row=i, column=0, sticky="w", pady=4, padx=(0, 10))
        prefill_val = (prefill or {}).get(key, "")
        if wtype == "entry":
            var = tk.StringVar(value=str(prefill_val) if prefill_val is not None else "")
            entry = tk.Entry(form, textvariable=var, font=("Segoe UI", 10),
                             bg=SIDEBAR, fg=TEXT, insertbackground=TEXT,
                             relief="flat", width=32,
                             show=options.get("show", ""))
            entry.grid(row=i, column=1, sticky="ew", pady=4)
            vars_map[key] = var
        elif wtype == "combobox":
            var = tk.StringVar(value=str(prefill_val) if prefill_val is not None else "")
            cb = ttk.Combobox(form, textvariable=var, state="readonly",
                              values=options.get("values", []), width=30,
                              font=("Segoe UI", 10))
            cb.grid(row=i, column=1, sticky="ew", pady=4)
            vars_map[key] = var
        elif wtype == "text":
            text_widget = tk.Text(form, font=("Segoe UI", 10), bg=SIDEBAR, fg=TEXT,
                                  insertbackground=TEXT, relief="flat",
                                  height=options.get("height", 3), width=32)
            if prefill_val:
                text_widget.insert("1.0", str(prefill_val))
            text_widget.grid(row=i, column=1, sticky="ew", pady=4)
            vars_map[key] = text_widget
        elif wtype == "check":
            var = tk.IntVar(value=int(prefill_val) if prefill_val else 0)
            tk.Checkbutton(form, variable=var, bg=CARD, fg=TEXT,
                           selectcolor=SIDEBAR, activebackground=CARD,
                           activeforeground=TEXT).grid(row=i, column=1, sticky="w", pady=4)
            vars_map[key] = var
        form.columnconfigure(1, weight=1)
    btn_frame = tk.Frame(top, bg=CARD)
    btn_frame.pack(fill="x", padx=20, pady=(4, 14))

    def collect_and_submit():
        collected = {}
        for k, v in vars_map.items():
            if isinstance(v, tk.Text):
                collected[k] = v.get("1.0", "end-1c").strip()
            else:
                collected[k] = v.get()
        on_submit(collected, top)
    tk.Button(btn_frame, text=submit_label, font=("Segoe UI", 10, "bold"),
              bg=ACCENT, fg="#000000", relief="flat", cursor="hand2",
              padx=18, pady=7, command=collect_and_submit).pack(side="right", padx=4)
    tk.Button(btn_frame, text="Cancel", font=("Segoe UI", 10),
              bg="#333333", fg=TEXT2, relief="flat", cursor="hand2",
              padx=14, pady=7, command=top.destroy).pack(side="right", padx=4)
    return top


def show_confirm(parent, message: str, title: str = "Confirm") -> bool:
    from tkinter import messagebox
    return messagebox.askyesno(title, message, parent=parent)


def show_info(parent, message: str, title: str = "Info"):
    from tkinter import messagebox
    messagebox.showinfo(title, message, parent=parent)


def show_error(parent, message: str, title: str = "Error"):
    from tkinter import messagebox
    messagebox.showerror(title, message, parent=parent)


def status_badge(parent, status: str) -> tk.Label:
    from utils.helpers import Helpers
    color = Helpers.get_status_color(status)
    return tk.Label(parent, text=f"  {status}  ", font=("Segoe UI", 9, "bold"),
                    bg=color, fg="#000000" if status in ("Confirmed", "Active", "Completed", "Scheduled") else TEXT)
