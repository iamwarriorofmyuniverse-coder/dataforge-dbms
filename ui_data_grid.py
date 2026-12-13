# ui_data_grid.py - Interactive Data Grid & Table Viewer
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import csv
from theme import FONTS, apply_theme_to_ttk

class RecordDialog(tk.Toplevel):
    def __init__(self, parent, theme, columns_meta, existing_row=None, on_save=None):
        super().__init__(parent)
        self.theme = theme
        self.columns_meta = columns_meta
        self.existing_row = existing_row
        self.on_save = on_save
        self.is_edit = existing_row is not None
        self.title("Edit Record" if self.is_edit else "Insert New Record")
        self.geometry("560x520")
        self.minsize(450, 350)
        self.transient(parent)
        self.grab_set()
        self.configure(bg=theme['bg_main'])
        self.entries = {}
        self.null_vars = {}
        self._build_ui()
        self.center_window()

    def center_window(self):
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (w // 2)
        y = (self.winfo_screenheight() // 2) - (h // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        header_frame = tk.Frame(self, bg=self.theme['bg_card'], padx=16, pady=12)
        header_frame.pack(fill='x')
        title_text = "Edit Record Data" if self.is_edit else "Insert New Record"
        subtitle_text = "Modify column values below." if self.is_edit else "Fill in the fields to create a new database row."
        lbl_title = tk.Label(header_frame, text=title_text, font=FONTS['title'], bg=self.theme['bg_card'], fg=self.theme['fg_highlight'])
        lbl_title.pack(anchor='w')
        lbl_sub = tk.Label(header_frame, text=subtitle_text, font=FONTS['small'], bg=self.theme['bg_card'], fg=self.theme['fg_muted'])
        lbl_sub.pack(anchor='w', pady=(2, 0))
        container = tk.Frame(self, bg=self.theme['bg_main'])
        container.pack(fill='both', expand=True, padx=16, pady=12)
        canvas = tk.Canvas(container, bg=self.theme['bg_main'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient='vertical', command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=self.theme['bg_main'])
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas_window = canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        def _on_canvas_configure(event): canvas.itemconfig(canvas_window, width=event.width)
        canvas.bind("<Configure>", _on_canvas_configure)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        for i, col in enumerate(self.columns_meta):
            col_name = col['name']
            col_type = col.get('type', 'TEXT')
            is_pk = col.get('pk', False)
            notnull = col.get('notnull', False)
            dflt = col.get('dflt_value', None)
            row_card = tk.Frame(scroll_frame, bg=self.theme['bg_card'], padx=10, pady=8, highlightbackground=self.theme['border'], highlightthickness=1)
            row_card.pack(fill='x', pady=4)
            top_row = tk.Frame(row_card, bg=self.theme['bg_card'])
            top_row.pack(fill='x', pady=(0, 4))
            lbl_name = tk.Label(top_row, text=col_name, font=FONTS['body_bold'], bg=self.theme['bg_card'], fg=self.theme['fg_highlight'])
            lbl_name.pack(side='left')
            type_pill = tk.Label(top_row, text=f" {col_type} ", font=FONTS['small'], bg=self.theme['bg_input'], fg=self.theme['accent'])
            type_pill.pack(side='left', padx=6)
            if is_pk:
                pk_pill = tk.Label(top_row, text=" [PK] ", font=FONTS['small_bold'], bg=self.theme['warning'], fg='#11111b')
                pk_pill.pack(side='left', padx=2)
            if notnull:
                nn_pill = tk.Label(top_row, text=" [NN] ", font=FONTS['small'], bg=self.theme['danger'], fg='#ffffff')
                nn_pill.pack(side='left', padx=2)
            input_row = tk.Frame(row_card, bg=self.theme['bg_card'])
            input_row.pack(fill='x')
            val_var = tk.StringVar()
            null_var = tk.BooleanVar(value=False)
            curr_val = None
            if self.is_edit and self.existing_row is not None:
                if isinstance(self.existing_row, dict):
                    curr_val = self.existing_row.get(col_name)
                elif isinstance(self.existing_row, (list, tuple)) and i < len(self.existing_row):
                    curr_val = self.existing_row[i]
            elif dflt is not None:
                curr_val = str(dflt)
            if curr_val is None and self.is_edit:
                null_var.set(True)
            elif curr_val is not None:
                val_var.set(str(curr_val))
            entry = tk.Entry(input_row, textvariable=val_var, font=FONTS['body'], bg=self.theme['bg_input'], fg=self.theme['fg_main'], insertbackground=self.theme['fg_highlight'], relief='flat', highlightbackground=self.theme['border'], highlightthickness=1)
            entry.pack(side='left', fill='x', expand=True, ipady=3)
            self.entries[col_name] = (val_var, entry, col)
            self.null_vars[col_name] = null_var
            def _toggle_null(n_var=null_var, ent=entry, v_var=val_var):
                if n_var.get():
                    ent.config(state='disabled')
                else:
                    ent.config(state='normal')
            null_cb = tk.Checkbutton(input_row, text="NULL", variable=null_var, command=_toggle_null, font=FONTS['small'], bg=self.theme['bg_card'], fg=self.theme['fg_muted'], activebackground=self.theme['bg_card'], activeforeground=self.theme['accent'], selectcolor=self.theme['bg_input'])
            null_cb.pack(side='right', padx=(8, 0))
            _toggle_null()

        footer_frame = tk.Frame(self, bg=self.theme['bg_card'], padx=16, pady=10)
        footer_frame.pack(fill='x', side='bottom')
        btn_cancel = tk.Button(footer_frame, text="Cancel", font=FONTS['body_bold'], bg=self.theme['bg_input'], fg=self.theme['fg_main'], activebackground=self.theme['bg_hover'], activeforeground=self.theme['fg_highlight'], relief='flat', padx=14, pady=5, cursor='hand2', command=self.destroy)
        btn_cancel.pack(side='right', padx=(6, 0))
        save_btn_text = "Save Changes" if self.is_edit else "Insert Record"
        btn_save = tk.Button(footer_frame, text=save_btn_text, font=FONTS['body_bold'], bg=self.theme['accent'], fg=self.theme['accent_fg'], activebackground=self.theme['accent_hover'], activeforeground=self.theme['accent_fg'], relief='flat', padx=16, pady=5, cursor='hand2', command=self._on_submit)
        btn_save.pack(side='right')

    def _on_submit(self):
        record_data = {}
        for col_name, (val_var, entry, meta) in self.entries.items():
            if self.null_vars[col_name].get():
                if meta.get('notnull') and not meta.get('pk'):
                    messagebox.showerror("Validation Error", f"Column '{col_name}' cannot be NULL (NOT NULL constraint).", parent=self)
                    return
                record_data[col_name] = None
            else:
                raw_val = val_var.get()
                col_type = (meta.get('type') or 'TEXT').upper()
                if raw_val == '' and meta.get('pk') and not self.is_edit:
                    continue
                if raw_val == '' and not meta.get('notnull'):
                    record_data[col_name] = None
                else:
                    if 'INT' in col_type:
                        try:
                            record_data[col_name] = int(raw_val)
                        except ValueError:
                            messagebox.showerror("Type Error", f"Column '{col_name}' must be an INTEGER.", parent=self)
                            return
                    elif 'REAL' in col_type or 'FLOAT' in col_type or 'DOUBLE' in col_type:
                        try:
                            record_data[col_name] = float(raw_val)
                        except ValueError:
                            messagebox.showerror("Type Error", f"Column '{col_name}' must be a REAL / Numeric number.", parent=self)
                            return
                    else:
                        record_data[col_name] = raw_val
        if self.on_save:
            success = self.on_save(record_data)
            if success:
                self.destroy()

class DataGridFrame(ttk.Frame):
    def __init__(self, parent, db_manager, theme='dark', on_status_msg=None, on_schema_changed=None, on_data_change_callback=None, **kwargs):
        super().__init__(parent)
        from theme import get_theme
        self.db = db_manager
        self.theme = get_theme(theme) if isinstance(theme, str) else theme
        self.on_status_msg = on_status_msg
        self.on_schema_changed = on_schema_changed or on_data_change_callback
        self.on_data_change_callback = on_data_change_callback or on_schema_changed
        self.current_table = None
        self.current_columns = []
        self.current_page = 1
        self.page_size = 50
        self.total_rows = 0
        self.sort_col = None
        self.sort_asc = True
        self.filter_text = ""
        self._build_ui()

    def set_theme(self, theme):
        from theme import get_theme
        self.theme = get_theme(theme) if isinstance(theme, str) else theme
        self._apply_theme()

    def apply_theme(self, theme):
        self.set_theme(theme)

    def _build_ui(self):
        self.top_bar = tk.Frame(self, bg=self.theme['bg_card'], padx=12, pady=8)
        self.top_bar.pack(fill='x', side='top')
        self.lbl_table_name = tk.Label(self.top_bar, text="No Table Selected", font=FONTS['subtitle'], bg=self.theme['bg_card'], fg=self.theme['accent'])
        self.lbl_table_name.pack(side='left', padx=(0, 8))
        self.lbl_row_count = tk.Label(self.top_bar, text="0 records", font=FONTS['small'], bg=self.theme['bg_input'], fg=self.theme['fg_muted'], padx=8, pady=2)
        self.lbl_row_count.pack(side='left')
        self.btn_next = tk.Button(self.top_bar, text=">", font=FONTS['small_bold'], bg=self.theme['bg_input'], fg=self.theme['fg_main'], relief='flat', padx=6, pady=2, cursor='hand2', command=self._next_page)
        self.btn_next.pack(side='right', padx=(2, 0))
        self.lbl_page_info = tk.Label(self.top_bar, text="Page 1 / 1", font=FONTS['small'], bg=self.theme['bg_card'], fg=self.theme['fg_main'])
        self.lbl_page_info.pack(side='right', padx=6)
        self.btn_prev = tk.Button(self.top_bar, text="<", font=FONTS['small_bold'], bg=self.theme['bg_input'], fg=self.theme['fg_main'], relief='flat', padx=6, pady=2, cursor='hand2', command=self._prev_page)
        self.btn_prev.pack(side='right', padx=(0, 2))
        self.page_size_var = tk.StringVar(value="50")
        self.cb_page_size = ttk.Combobox(self.top_bar, textvariable=self.page_size_var, values=["25", "50", "100", "250", "500"], width=5, state='readonly')
        self.cb_page_size.bind("<<ComboboxSelected>>", self._on_page_size_changed)
        self.cb_page_size.pack(side='right', padx=(8, 12))
        lbl_rows_per = tk.Label(self.top_bar, text="Rows:", font=FONTS['small'], bg=self.theme['bg_card'], fg=self.theme['fg_muted'])
        lbl_rows_per.pack(side='right', padx=(0, 2))
        self.btn_clear_search = tk.Button(self.top_bar, text="X", font=FONTS['small'], bg=self.theme['bg_input'], fg=self.theme['fg_muted'], relief='flat', padx=4, pady=1, cursor='hand2', command=self._clear_search)
        self.btn_clear_search.pack(side='right', padx=(0, 6))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self._on_search())
        self.search_entry = tk.Entry(self.top_bar, textvariable=self.search_var, font=FONTS['small'], bg=self.theme['bg_input'], fg=self.theme['fg_main'], insertbackground=self.theme['fg_highlight'], relief='flat', highlightbackground=self.theme['border'], highlightthickness=1, width=18)
        self.search_entry.pack(side='right', ipady=2, padx=(2, 0))
        lbl_search = tk.Label(self.top_bar, text="Filter:", font=FONTS['small'], bg=self.theme['bg_card'], fg=self.theme['fg_muted'])
        lbl_search.pack(side='right', padx=(0, 4))

        self.action_bar = tk.Frame(self, bg=self.theme['bg_main'], padx=12, pady=6)
        self.action_bar.pack(fill='x', side='top')
        self.btn_insert = tk.Button(self.action_bar, text="+ Insert Row", font=FONTS['small_bold'], bg=self.theme['accent'], fg=self.theme['accent_fg'], activebackground=self.theme['accent_hover'], activeforeground=self.theme['accent_fg'], relief='flat', padx=10, pady=3, cursor='hand2', command=self._open_insert_dialog)
        self.btn_insert.pack(side='left', padx=(0, 6))
        self.btn_edit = tk.Button(self.action_bar, text="Edit Row", font=FONTS['small_bold'], bg=self.theme['bg_card'], fg=self.theme['fg_main'], relief='flat', padx=10, pady=3, cursor='hand2', command=self._open_edit_dialog)
        self.btn_edit.pack(side='left', padx=(0, 6))
        self.btn_delete = tk.Button(self.action_bar, text="Delete Row(s)", font=FONTS['small_bold'], bg=self.theme['bg_card'], fg=self.theme['danger'], relief='flat', padx=10, pady=3, cursor='hand2', command=self._delete_selected_rows)
        self.btn_delete.pack(side='left', padx=(0, 6))
        self.btn_refresh = tk.Button(self.action_bar, text="Refresh", font=FONTS['small'], bg=self.theme['bg_card'], fg=self.theme['fg_main'], relief='flat', padx=8, pady=3, cursor='hand2', command=self.refresh_data)
        self.btn_refresh.pack(side='left', padx=(0, 6))
        self.btn_export_csv = tk.Button(self.action_bar, text="Export CSV", font=FONTS['small'], bg=self.theme['bg_card'], fg=self.theme['fg_main'], relief='flat', padx=8, pady=3, cursor='hand2', command=self._export_csv)
        self.btn_export_csv.pack(side='right', padx=(4, 0))
        self.btn_export_json = tk.Button(self.action_bar, text="Export JSON", font=FONTS['small'], bg=self.theme['bg_card'], fg=self.theme['fg_main'], relief='flat', padx=8, pady=3, cursor='hand2', command=self._export_json)
        self.btn_export_json.pack(side='right', padx=(4, 0))
        self.btn_import_csv = tk.Button(self.action_bar, text="Import CSV", font=FONTS['small'], bg=self.theme['bg_card'], fg=self.theme['fg_main'], relief='flat', padx=8, pady=3, cursor='hand2', command=self._import_csv)
        self.btn_import_csv.pack(side='right', padx=(4, 0))

        tree_container = tk.Frame(self, bg=self.theme['bg_main'])
        tree_container.pack(fill='both', expand=True, padx=12, pady=(0, 8))
        self.tree = ttk.Treeview(tree_container, selectmode='extended', show='headings')
        self.vsb = ttk.Scrollbar(tree_container, orient='vertical', command=self.tree.yview)
        self.hsb = ttk.Scrollbar(tree_container, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=self.vsb.set, xscrollcommand=self.hsb.set)
        self.tree.grid(row=0, column=0, sticky='nsew')
        self.vsb.grid(row=0, column=1, sticky='ns')
        self.hsb.grid(row=1, column=0, sticky='ew')
        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)
        self.tree.bind("<Double-1>", lambda e: self._open_edit_dialog())
        self.tree.bind("<Button-3>", self._show_context_menu)
        self.context_menu = tk.Menu(self, tearoff=0, bg=self.theme['bg_card'], fg=self.theme['fg_main'])
        self.context_menu.add_command(label="Edit Row", command=self._open_edit_dialog)
        self.context_menu.add_command(label="Delete Row(s)", command=self._delete_selected_rows)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Copy Cell Value", command=self._copy_cell)
        self.context_menu.add_command(label="Copy Row as JSON", command=self._copy_row_json)
        self.context_menu.add_command(label="Copy Row as CSV", command=self._copy_row_csv)

    def _apply_theme(self):
        self.top_bar.configure(bg=self.theme['bg_card'])
        self.lbl_table_name.configure(bg=self.theme['bg_card'], fg=self.theme['accent'])
        self.lbl_row_count.configure(bg=self.theme['bg_input'], fg=self.theme['fg_muted'])
        self.lbl_page_info.configure(bg=self.theme['bg_card'], fg=self.theme['fg_main'])
        self.action_bar.configure(bg=self.theme['bg_main'])
        self.btn_insert.configure(bg=self.theme['accent'], fg=self.theme['accent_fg'], activebackground=self.theme['accent_hover'])
        for btn in [self.btn_prev, self.btn_next, self.btn_clear_search]:
            btn.configure(bg=self.theme['bg_input'], fg=self.theme['fg_main'])
        for btn in [self.btn_edit, self.btn_refresh, self.btn_export_csv, self.btn_export_json, self.btn_import_csv]:
            btn.configure(bg=self.theme['bg_card'], fg=self.theme['fg_main'])
        self.btn_delete.configure(bg=self.theme['bg_card'], fg=self.theme['danger'])
        self.search_entry.configure(bg=self.theme['bg_input'], fg=self.theme['fg_main'], insertbackground=self.theme['fg_highlight'], highlightbackground=self.theme['border'])

    def load_table(self, table_name):
        self.current_table = table_name
        self.current_page = 1
        self.sort_col = None
        self.sort_asc = True
        self.search_var.set('')
        self.lbl_table_name.config(text=f"Table: {table_name}")
        self.refresh_data()

    def load_table_data(self, table_name):
        self.load_table(table_name)

    def refresh_tables(self):
        if self.current_table:
            self.refresh_data()
        else:
            tables = self.db.get_tables()
            if tables:
                self.load_table(tables[0])
            else:
                self._clear_grid()
                self.lbl_table_name.config(text="No Table Selected")
                self.lbl_row_count.config(text="0 records")

    def refresh_data(self):
        if not self.current_table or not self.db.is_connected():
            self._clear_grid()
            self.lbl_table_name.config(text="No Table Selected")
            self.lbl_row_count.config(text="0 records")
            return

        offset = (self.current_page - 1) * self.page_size
        col_names, rows, total_count = self.db.get_table_data(
            self.current_table,
            limit=self.page_size,
            offset=offset,
            sort_col=self.sort_col,
            sort_asc=self.sort_asc,
            filter_text=self.filter_text
        )
        self.current_columns = col_names
        self.total_rows = total_count
        self.tree["columns"] = col_names
        for col in col_names:
            sort_indicator = ""
            if self.sort_col == col:
                sort_indicator = " (ASC)" if self.sort_asc else " (DESC)"
            self.tree.heading(col, text=f"{col}{sort_indicator}", command=lambda c=col: self._on_header_click(c))
            self.tree.column(col, width=120, minwidth=60, anchor='w')
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            formatted_vals = ["NULL" if v is None else str(v) for v in row]
            self.tree.insert("", "end", values=formatted_vals)
        total_pages = max(1, (self.total_rows + self.page_size - 1) // self.page_size)
        if self.current_page > total_pages:
            self.current_page = total_pages
        self.lbl_page_info.config(text=f"Page {self.current_page} / {total_pages}")
        self.lbl_row_count.config(text=f"{self.total_rows} records")

    def _clear_grid(self):
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = []

    def _on_header_click(self, column):
        if self.sort_col == column:
            self.sort_asc = not self.sort_asc
        else:
            self.sort_col = column
            self.sort_asc = True
        self.refresh_data()

    def _on_search(self):
        self.filter_text = self.search_var.get()
        self.current_page = 1
        self.refresh_data()

    def _clear_search(self):
        self.search_var.set('')

    def _prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.refresh_data()

    def _next_page(self):
        total_pages = max(1, (self.total_rows + self.page_size - 1) // self.page_size)
        if self.current_page < total_pages:
            self.current_page += 1
            self.refresh_data()

    def _on_page_size_changed(self, event=None):
        try:
            self.page_size = int(self.page_size_var.get())
            self.current_page = 1
            self.refresh_data()
        except ValueError:
            pass

    def _open_insert_dialog(self):
        if not self.current_table:
            messagebox.showwarning("No Table", "Please select a table from the explorer first.", parent=self)
            return
        cols_meta = self.db.get_table_columns(self.current_table)
        def save_handler(data):
            success, msg = self.db.insert_row(self.current_table, data)
            if success:
                if self.on_status_msg:
                    self.on_status_msg(msg)
                self.refresh_data()
                if self.on_schema_changed:
                    self.on_schema_changed()
                return True
            else:
                messagebox.showerror("Insert Error", msg, parent=self)
                return False
        RecordDialog(self, self.theme, cols_meta, on_save=save_handler)

    def _open_edit_dialog(self):
        if not self.current_table:
            return
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select Row", "Please select a row in the table to edit.", parent=self)
            return
        item = self.tree.item(selected[0])
        row_values = item['values']
        cols_meta = self.db.get_table_columns(self.current_table)
        pk_cols = [c for c in cols_meta if c['pk']]
        if not pk_cols:
            pk_cols = cols_meta
        pk_conditions = {}
        for c in pk_cols:
            c_name = c['name']
            if c_name in self.current_columns:
                idx = self.current_columns.index(c_name)
                val = row_values[idx]
                pk_conditions[c_name] = None if val == "NULL" else val

        def save_handler(data):
            success, msg = self.db.update_row(self.current_table, pairs_cond=pk_conditions, new_data=data)
            if success:
                if self.on_status_msg:
                    self.on_status_msg(msg)
                self.refresh_data()
                return True
            else:
                messagebox.showerror("Update Error", msg, parent=self)
                return False

        existing_data = {}
        for i, c_name in enumerate(self.current_columns):
            val = row_values[i]
            existing_data[c_name] = None if val == "NULL" else val
        RecordDialog(self, self.theme, cols_meta, existing_row=existing_data, on_save=save_handler)

    def _delete_selected_rows(self):
        if not self.current_table:
            return
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select Row", "Please select one or more rows to delete.", parent=self)
            return
        count = len(selected)
        if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to permanently delete {count} selected row(s)?", parent=self):
            return
        cols_meta = self.db.get_table_columns(self.current_table)
        pk_cols = [c for c in cols_meta if c['pk']] or cols_meta
        pk_records = []
        for s in selected:
            row_values = self.tree.item(s)['values']
            cond = {}
            for c in pk_cols:
                c_name = c['name']
                if c_name in self.current_columns:
                    idx = self.current_columns.index(c_name)
                    val = row_values[idx]
                    cond[c_name] = None if val == "NULL" else val
            pk_records.append(cond)
        success, msg = self.db.delete_rows(self.current_table, pk_records)
        if success:
            if self.on_status_msg:
                self.on_status_msg(msg)
            self.refresh_data()
            if self.on_schema_changed:
                self.on_schema_changed()
        else:
            messagebox.showerror("Delete Error", msg, parent=self)

    def _show_context_menu(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            if item not in self.tree.selection():
                self.tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)

    def _copy_cell(self):
        selected = self.tree.selection()
        if not selected:
            return
        vals = self.tree.item(selected[0])['values']
        if vals:
            self.clipboard_clear()
            self.clipboard_append(str(vals[0]))

    def _copy_row_json(self):
        selected = self.tree.selection()
        if not selected:
            return
        vals = self.tree.item(selected[0])['values']
        d = dict(zip(self.current_columns, vals))
        self.clipboard_clear()
        self.clipboard_append(json.dumps(d, indent=2))

    def _copy_row_csv(self):
        selected = self.tree.selection()
        if not selected:
            return
        vals = self.tree.item(selected[0])['values']
        self.clipboard_clear()
        self.clipboard_append(",".join([f'"{v}"' for v in vals]))

    def _export_csv(self):
        if not self.current_table:
            return
        path = filedialog.asksaveasfilename(
            title="Export Table as CSV",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"{self.current_table}.csv"
        )
        if path:
            success, msg = self.db.export_to_csv(self.current_table, path)
            if success:
                messagebox.showinfo("Export Success", msg, parent=self)
            else:
                messagebox.showerror("Export Failed", msg, parent=self)

    def _export_json(self):
        if not self.current_table:
            return
        path = filedialog.asksaveasfilename(
            title="Export Table as JSON",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile=f"{self.current_table}.json"
        )
        if path:
            success, msg = self.db.export_to_json(self.current_table, path)
            if success:
                messagebox.showinfo("Export Success", msg, parent=self.winfo_toplevel())
            else:
                messagebox.showerror("Export Failed", msg, parent=self.winfo_toplevel())

    def _import_csv(self):
        if not self.current_table:
            return
        path = filedialog.askopenfilename(
            title="Import CSV into Table",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if path:
            success, msg = self.db.import_from_csv(path, self.current_table)
            if success:
                messagebox.showinfo("Import Success", msg, parent=self.winfo_toplevel())
                self.refresh_data()
                if self.on_schema_changed:
                    self.on_schema_changed()
            else:
                messagebox.showerror("Import Failed", msg, parent=self.winfo_toplevel())

DataGridTab = DataGridFrame

