# -*- coding: utf-8 -*-
"""
Visual Schema Designer & Table Builder Module
"""
import tkinter as tk
from tkinter import ttk, messagebox
import re
from theme import THEMES, FONTS, get_theme

DATA_TYPES = [
    'INTEGER', 'TEXT', 'REAL', 'BLOB', 'NUMERIC',
    'VARCHAR(100)', 'VARCHAR(255)', 'BOOLEAN', 'DATETIME', 'DATE', 'DECIMAL(10,2)'
]

class SchemaDesigner(ttk.Frame):
    def __init__(self, parent, db_manager, theme_name='dark', on_table_created=None, on_table_created_callback=None, **kwargs):
        super().__init__(parent)
        self.db = db_manager
        if callable(theme_name):
            on_table_created = theme_name
            theme_name = 'dark'
        self.on_table_created = on_table_created or on_table_created_callback
        self.theme_name = theme_name if isinstance(theme_name, str) else 'dark'
        self.columns_data = []
        self._selected_col_idx = None

        self._build_ui()
        self.apply_theme(self.theme_name)

    def _build_ui(self):
        top_bar = ttk.Frame(self)
        top_bar.pack(fill=tk.X, padx=12, pady=(10, 6))

        title_lbl = ttk.Label(top_bar, text="Visual Schema Designer & Table Builder", font=FONTS['heading'])
        title_lbl.pack(side=tk.LEFT)

        tmpl_frame = ttk.Frame(top_bar)
        tmpl_frame.pack(side=tk.RIGHT)
        ttk.Label(tmpl_frame, text="Load Template:", font=FONTS['caption']).pack(side=tk.LEFT, padx=(0, 4))
        self.tmpl_var = tk.StringVar(value="-- Select --")
        tmpl_cb = ttk.Combobox(tmpl_frame, textvariable=self.tmpl_var, state="readonly", width=18,
                                values=["-- Select --", "User Accounts", "Products & Inventory", "Orders & Sales", "Audit Log"])
        tmpl_cb.pack(side=tk.LEFT, padx=(0, 6))
        tmpl_cb.bind("<<ComboboxSelected>>", self._load_template)

        paned = ttk.Panedwindow(self, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)

        left_frame = ttk.Frame(paned)
        right_frame = ttk.Frame(paned)
        paned.add(left_frame, weight=3)
        paned.add(right_frame, weight=2)

        tbl_box = ttk.LabelFrame(left_frame, text=" Table Configuration ", padding=10)
        tbl_box.pack(fill=tk.X, pady=(0, 8))

        row1 = ttk.Frame(tbl_box)
        row1.pack(fill=tk.X)
        ttk.Label(row1, text="Table Name:", font=FONTS['subheading']).pack(side=tk.LEFT, padx=(0, 8))
        self.table_name_var = tk.StringVar()
        self.table_name_var.trace_add("write", lambda *args: self._update_ddl())
        self.tbl_name_entry = ttk.Entry(row1, textvariable=self.table_name_var, font=FONTS['code_medium'], width=28)
        self.tbl_name_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        self.if_not_exists_var = tk.BooleanVar(value=True)
        self.if_not_exists_var.trace_add("write", lambda *args: self._update_ddl())
        chk_ne = ttk.Checkbutton(row1, text="IF NOT EXISTS", variable=self.if_not_exists_var)
        chk_ne.pack(side=tk.LEFT)

        col_box = ttk.LabelFrame(left_frame, text=" Column Definition ", padding=10)
        col_box.pack(fill=tk.X, pady=(0, 8))

        c_row1 = ttk.Frame(col_box)
        c_row1.pack(fill=tk.X, pady=(0, 6))

        ttk.Label(c_row1, text="Name:", font=FONTS['caption']).grid(row=0, column=0, sticky='w', padx=(0, 4))
        self.col_name_var = tk.StringVar()
        self.col_name_entry = ttk.Entry(c_row1, textvariable=self.col_name_var, font=FONTS['code_small'], width=18)
        self.col_name_entry.grid(row=0, column=1, sticky='ew', padx=(0, 10))

        ttk.Label(c_row1, text="Type:", font=FONTS['caption']).grid(row=0, column=2, sticky='w', padx=(0, 4))
        self.col_type_var = tk.StringVar(value="INTEGER")
        self.col_type_cb = ttk.Combobox(c_row1, textvariable=self.col_type_var, values=DATA_TYPES, width=15)
        self.col_type_cb.grid(row=0, column=3, sticky='ew', padx=(0, 10))

        ttk.Label(c_row1, text="Default:", font=FONTS['caption']).grid(row=0, column=4, sticky='w', padx=(0, 4))
        self.col_default_var = tk.StringVar()
        self.col_default_entry = ttk.Entry(c_row1, textvariable=self.col_default_var, font=FONTS['code_small'], width=14)
        self.col_default_entry.grid(row=0, column=5, sticky='ew')
        c_row1.columnconfigure(1, weight=2)
        c_row1.columnconfigure(3, weight=2)
        c_row1.columnconfigure(5, weight=2)

        c_row2 = ttk.Frame(col_box)
        c_row2.pack(fill=tk.X, pady=(0, 6))

        self.col_pk_var = tk.BooleanVar(value=False)
        self.col_ai_var = tk.BooleanVar(value=False)
        self.col_nn_var = tk.BooleanVar(value=False)
        self.col_uq_var = tk.BooleanVar(value=False)

        ttk.Checkbutton(c_row2, text="Primary Key (PK)", variable=self.col_pk_var, command=self._on_pk_toggle).pack(side=tk.LEFT, padx=(0, 8))
        self.chk_ai = ttk.Checkbutton(c_row2, text="Auto-Inc (AI)", variable=self.col_ai_var)
        self.chk_ai.pack(side=tk.LEFT, padx=(0, 8))
        ttk.Checkbutton(c_row2, text="Not Null (NN)", variable=self.col_nn_var).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Checkbutton(c_row2, text="Unique (UQ)", variable=self.col_uq_var).pack(side=tk.LEFT, padx=(0, 8))

        c_row3 = ttk.Frame(col_box)
        c_row3.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(c_row3, text="FK Reference (e.g. users(id)): ", font=FONTS['caption']).pack(side=tk.LEFT)
        self.col_fk_var = tk.StringVar()
        self.col_fk_entry = ttk.Entry(c_row3, textvariable=self.col_fk_var, font=FONTS['code_small'], width=28)
        self.col_fk_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        c_actions = ttk.Frame(col_box)
        c_actions.pack(fill=tk.X)

        self.btn_add_col = ttk.Button(c_actions, text="+ Add Column", command=self._add_or_update_column)
        self.btn_add_col.pack(side=tk.LEFT, padx=(0, 6))

        self.btn_clear_form = ttk.Button(c_actions, text="Clear Form", command=self._clear_col_form)
        self.btn_clear_form.pack(side=tk.LEFT, padx=(0, 6))

        self.btn_del_col = ttk.Button(c_actions, text="Delete Column", command=self._delete_column)
        self.btn_del_col.pack(side=tk.RIGHT, padx=(4, 0))

        self.btn_down_col = ttk.Button(c_actions, text="Move Down", command=lambda: self._move_column(1))
        self.btn_down_col.pack(side=tk.RIGHT, padx=(4, 0))

        self.btn_up_col = ttk.Button(c_actions, text="Move Up", command=lambda: self._move_column(-1))
        self.btn_up_col.pack(side=tk.RIGHT, padx=(4, 0))

        tree_frame = ttk.LabelFrame(left_frame, text=" Defined Columns ", padding=6)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        cols = ('idx', 'name', 'type', 'pk', 'ai', 'nn', 'uq', 'default', 'fk')
        self.col_tree = ttk.Treeview(tree_frame, columns=cols, show='headings', selectmode='browse')
        self.col_tree.heading('idx', text='#')
        self.col_tree.heading('name', text='Name')
        self.col_tree.heading('type', text='Type')
        self.col_tree.heading('pk', text='PK')
        self.col_tree.heading('ai', text='AI')
        self.col_tree.heading('nn', text='NN')
        self.col_tree.heading('uq', text='UQ')
        self.col_tree.heading('default', text='Default')
        self.col_tree.heading('fk', text='FK Ref')

        self.col_tree.column('idx', width=35, anchor='center')
        self.col_tree.column('name', width=120, anchor='w')
        self.col_tree.column('type', width=100, anchor='w')
        self.col_tree.column('pk', width=45, anchor='center')
        self.col_tree.column('ai', width=45, anchor='center')
        self.col_tree.column('nn', width=45, anchor='center')
        self.col_tree.column('uq', width=45, anchor='center')
        self.col_tree.column('default', width=80, anchor='w')
        self.col_tree.column('fk', width=140, anchor='w')

        sb_v = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.col_tree.yview)
        self.col_tree.configure(yscrollcommand=sb_v.set)
        self.col_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb_v.pack(side=tk.RIGHT, fill=tk.Y)

        self.col_tree.bind('<<TreeviewSelect>>', self._on_column_selected)
        self.col_tree.bind('<Double-1>', self._on_column_double_click)

        ddl_box = ttk.LabelFrame(right_frame, text=" Generated SQL DDL Preview ", padding=10)
        ddl_box.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        self.ddl_text = tk.Text(ddl_box, wrap=tk.NONE, font=FONTS['code_medium'], height=14)
        ddl_sb_v = ttk.Scrollbar(ddl_box, orient=tk.VERTICAL, command=self.ddl_text.yview)
        ddl_sb_h = ttk.Scrollbar(ddl_box, orient=tk.HORIZONTAL, command=self.ddl_text.xview)
        self.ddl_text.configure(yscrollcommand=ddl_sb_v.set, xscrollcommand=ddl_sb_h.set)

        self.ddl_text.grid(row=0, column=0, sticky='nsew')
        ddl_sb_v.grid(row=0, column=1, sticky='ns')
        ddl_sb_h.grid(row=1, column=0, sticky='ew')
        ddl_box.rowconfigure(0, weight=1)
        ddl_box.columnconfigure(0, weight=1)

        ddl_actions = ttk.Frame(right_frame)
        ddl_actions.pack(fill=tk.X, pady=(0, 10))

        self.btn_copy_ddl = ttk.Button(ddl_actions, text="Copy DDL", command=self._copy_ddl)
        self.btn_copy_ddl.pack(side=tk.LEFT, padx=(0, 6))

        self.btn_reset_all = ttk.Button(ddl_actions, text="Reset Designer", command=self.reset_all)
        self.btn_reset_all.pack(side=tk.LEFT, padx=(0, 6))

        self.btn_exec_create = ttk.Button(ddl_actions, text="Execute CREATE TABLE", style="Accent.TButton", command=self._execute_create_table)
        self.btn_exec_create.pack(side=tk.RIGHT)

        idx_box = ttk.LabelFrame(right_frame, text=" Quick Index Creator ", padding=10)
        idx_box.pack(fill=tk.X)

        i_row1 = ttk.Frame(idx_box)
        i_row1.pack(fill=tk.X, pady=(0, 4))
        ttk.Label(i_row1, text="Index Name:", font=FONTS['caption']).grid(row=0, column=0, sticky='w')
        self.idx_name_var = tk.StringVar()
        self.idx_name_entry = ttk.Entry(i_row1, textvariable=self.idx_name_var, font=FONTS['code_small'])
        self.idx_name_entry.grid(row=0, column=1, sticky='ew', padx=(6, 0))
        i_row1.columnconfigure(1, weight=1)

        i_row2 = ttk.Frame(idx_box)
        i_row2.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(i_row2, text="Target Table:", font=FONTS['caption']).grid(row=0, column=0, sticky='w')
        self.idx_tbl_var = tk.StringVar()
        self.idx_tbl_cb = ttk.Combobox(i_row2, textvariable=self.idx_tbl_var, state="readonly")
        self.idx_tbl_cb.grid(row=0, column=1, sticky='ew', padx=(6, 0))
        self.idx_tbl_cb.bind('<<ComboboxSelected>>', self._on_idx_table_selected)
        i_row2.columnconfigure(1, weight=1)

        i_row3 = ttk.Frame(idx_box)
        i_row3.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(i_row3, text="Columns (csv):", font=FONTS['caption']).grid(row=0, column=0, sticky='w')
        self.idx_cols_var = tk.StringVar()
        self.idx_cols_entry = ttk.Entry(i_row3, textvariable=self.idx_cols_var, font=FONTS['code_small'])
        self.idx_cols_entry.grid(row=0, column=1, sticky='ew', padx=(6, 0))
        i_row3.columnconfigure(1, weight=1)

        i_row4 = ttk.Frame(idx_box)
        i_row4.pack(fill=tk.X)
        self.idx_unique_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(i_row4, text="UNIQUE Index", variable=self.idx_unique_var).pack(side=tk.LEFT)
        self.btn_create_idx = ttk.Button(i_row4, text="Create Index", command=self._execute_create_index)
        self.btn_create_idx.pack(side=tk.RIGHT)

    def refresh_tables(self):
        tables = self.db.get_tables()
        self.idx_tbl_cb['values'] = tables
        if tables and not self.idx_tbl_var.get():
            self.idx_tbl_var.set(tables[0])
            self._on_idx_table_selected()

    def _on_idx_table_selected(self, event=None):
        tbl = self.idx_tbl_var.get()
        if tbl:
            cols = [c['name'] for c in self.db.get_table_columns(tbl)]
            if cols:
                self.idx_cols_var.set(cols[0])
                self.idx_name_var.set(f"idx_{tbl}_{cols[0]}")

    def _on_pk_toggle(self):
        if self.col_pk_var.get():
            self.col_nn_var.set(True)
            if self.col_type_var.get() == 'INTEGER':
                self.col_ai_var.set(True)
        else:
            self.col_ai_var.set(False)

    def _add_or_update_column(self):
        name = self.col_name_var.get().strip()
        if not name:
            messagebox.showwarning("Validation Error", "Please provide a column name.", parent=self)
            self.col_name_entry.focus_set()
            return

        if not re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', name):
            messagebox.showwarning("Invalid Name", "Column name must contain only letters, numbers, and underscores.", parent=self)
            return

        col_dict = {
            'name': name,
            'type': self.col_type_var.get().strip().upper(),
            'pk': self.col_pk_var.get(),
            'ai': self.col_ai_var.get(),
            'nn': self.col_nn_var.get(),
            'uq': self.col_uq_var.get(),
            'default': self.col_default_var.get().strip(),
            'fk': self.col_fk_var.get().strip()
        }

        if self._selected_col_idx is None:
            if any(c['name'].lower() == name.lower() for c in self.columns_data):
                messagebox.showwarning("Duplicate Column", f"Column '{name}' already exists in table definition.", parent=self)
                return
            self.columns_data.append(col_dict)
        else:
            other_cols = [c['name'].lower() for i, c in enumerate(self.columns_data) if i != self._selected_col_idx]
            if name.lower() in other_cols:
                messagebox.showwarning("Duplicate Column", f"Column '{name}' already exists in table definition.", parent=self)
                return
            self.columns_data[self._selected_col_idx] = col_dict

        self._refresh_columns_tree()
        self._clear_col_form()
        self._update_ddl()

    def _refresh_columns_tree(self):
        self.col_tree.delete(*self.col_tree.get_children())
        for idx, col in enumerate(self.columns_data, start=1):
            self.col_tree.insert('', tk.END, iid=str(idx-1), values=(
                idx,
                col['name'],
                col['type'],
                "✓" if col['pk'] else "",
                "✓" if col['ai'] else "",
                "✓" if col['nn'] else "",
                "✓" if col['uq'] else "",
                col['default'],
                col['fk']
            ))

    def _on_column_selected(self, event=None):
        sel = self.col_tree.selection()
        if not sel:
            return
        idx = int(sel[0])
        self._selected_col_idx = idx
        col = self.columns_data[idx]

        self.col_name_var.set(col['name'])
        self.col_type_var.set(col['type'])
        self.col_pk_var.set(col['pk'])
        self.col_ai_var.set(col['ai'])
        self.col_nn_var.set(col_nn_var.get() or col['nn'])
        self.col_uq_var.set(col['uq'])
        self.col_default_var.set(col['default'])
        self.col_fk_var.set(col['fk'])
        self.btn_add_col.configure(text="Update Column")

    def _on_column_double_click(self, event=None):
        self._on_column_selected()

    def _clear_col_form(self):
        self._selected_col_idx = None
        self.col_name_var.set("")
        self.col_type_var.set("INTEGER")
        self.col_pk_var.set(False)
        self.col_ai_var.set(False)
        self.col_nn_var.set(False)
        self.col_uq_var.set(False)
        self.col_default_var.set("")
        self.col_fk_var.set("")
        self.btn_add_col.configure(text="+ Add Column")
        self.col_name_entry.focus_set()

    def _delete_column(self):
        sel = self.col_tree.selection()
        if not sel:
            messagebox.showinfo("Select Column", "Please select a column to delete.", parent=self)
            return
        idx = int(sel[0])
        del self.columns_data[idx]
        self._refresh_columns_tree()
        self._clear_col_form()
        self._update_ddl()

    def _move_column(self, direction):
        sel = self.col_tree.selection()
        if not sel:
            return
        idx = int(sel[0])
        new_idx = idx + direction
        if 0 <= new_idx < len(self.columns_data):
            self.columns_data[idx], self.columns_data[new_idx] = self.columns_data[new_idx], self.columns_data[idx]
            self._refresh_columns_tree()
            self.col_tree.selection_set(str(new_idx))
            self._update_ddl()

    def generate_ddl(self):
        tbl_name = self.table_name_var.get().strip()
        if not tbl_name:
            tbl_name = "unnamed_table"

        ine = "IF NOT EXISTS " if self.if_not_exists_var.get() else ""
        lines = [f"CREATE TABLE {ine}{tbl_name} ("]

        col_defs = []
        fk_defs = []

        for col in self.columns_data:
            parts = [f"    {col['name']} {col['type']}"]
            if col['pk']:
                if col['ai'] and col['type'] == 'INTEGER':
                    parts.append("PRIMARY KEY AUTOINCREMENT")
                else:
                    parts.append("PRIMARY KEY")
            if col['nn'] and not (col['pk'] and col['ai']):
                parts.append("NOT NULL")
            if col['uq'] and not col['pk']:
                parts.append("UNIQUE")
            if col['default']:
                def_val = col['default']
                if not (def_val.replace('.', '', 1).isdigit() or def_val.upper() in ('NULL', 'CURRENT_TIMESTAMP', 'CURRENT_TIME', 'CURRENT_DATE', 'TRUE', 'FALSE') or def_val.startswith("'")):
                    def_val = f"'{def_val}'"
                parts.append(f"DEFAULT {def_val}")

            col_defs.append(" ".join(parts))

            if col['fk']:
                fk_defs.append(f"    FOREIGN KEY ({col['name']}) REFERENCES {col['fk']}")

        all_entries = col_defs + fk_defs
        if not all_entries:
            lines.append("    -- Add columns to view DDL")
        else:
            lines.append(",\n".join(all_entries))

        lines.append(");")
        return "\n".join(lines)

    def _update_ddl(self):
        ddl = self.generate_ddl()
        self.ddl_text.delete("1.0", tk.END)
        self.ddl_text.insert("1.0", ddl)

    def _copy_ddl(self):
        ddl = self.ddl_text.get("1.0", tk.END).strip()
        if ddl:
            self.clipboard_clear()
            self.clipboard_append(ddl)
            messagebox.showinfo("Copied", "DDL SQL copied to clipboard!", parent=self)

    def _execute_create_table(self):
        tbl_name = self.table_name_var.get().strip()
        if not tbl_name:
            messagebox.showerror("Error", "Please specify a Table Name.", parent=self)
            self.tbl_name_entry.focus_set()
            return
        if not self.columns_data:
            messagebox.showerror("Error", "Table must have at least one column.", parent=self)
            return

        ddl = self.generate_ddl()
        ok, elapsed_ms, msg = self.db.execute_script(ddl)
        if ok:
            messagebox.showinfo("Success", f"Table '{tbl_name}' created successfully!", parent=self)
            if self.on_table_created:
                self.on_table_created(tbl_name)
            self.refresh_tables()
        else:
            messagebox.showerror("Execution Error", f"Failed to create table:\n{msg}", parent=self)

    def _execute_create_index(self):
        idx_name = self.idx_name_var.get().strip()
        tbl_name = self.idx_tbl_var.get().strip()
        cols = self.idx_cols_var.get().strip()

        if not idx_name or not tbl_name or not cols:
            messagebox.showwarning("Input Missing", "Please fill in Index Name, Table, and Columns.", parent=self)
            return

        uq_clause = "UNIQUE " if self.idx_unique_var.get() else ""
        sql = f"CREATE {uq_clause}INDEX IF NOT EXISTS {idx_name} ON {tbl_name} ({cols});"

        ok, elapsed_ms, msg = self.db.execute_script(sql)
        if ok:
            messagebox.showinfo("Success", f"Index '{idx_name}' created successfully!", parent=self)
            if self.on_table_created:
                self.on_table_created(tbl_name)
        else:
            messagebox.showerror("Index Error", f"Failed to create index:\n{msg}", parent=self)

    def _load_template(self, event=None):
        choice = self.tmpl_var.get()
        if choice == "User Accounts":
            self.table_name_var.set("user_accounts")
            self.columns_data = [
                {'name': 'user_id', 'type': 'INTEGER', 'pk': True, 'ai': True, 'nn': True, 'uq': True, 'default': '', 'fk': ''},
                {'name': 'username', 'type': 'VARCHAR(100)', 'pk': False, 'ai': False, 'nn': True, 'uq': True, 'default': '', 'fk': ''},
                {'name': 'email', 'type': 'VARCHAR(255)', 'pk': False, 'ai': False, 'nn': True, 'uq': True, 'default': '', 'fk': ''},
                {'name': 'password_hash', 'type': 'VARCHAR(255)', 'pk': False, 'ai': False, 'nn': True, 'uq': False, 'default': '', 'fk': ''},
                {'name': 'is_active', 'type': 'BOOLEAN', 'pk': False, 'ai': False, 'nn': True, 'uq': False, 'default': '1', 'fk': ''},
                {'name': 'created_at', 'type': 'DATETIME', 'pk': False, 'ai': False, 'nn': True, 'uq': False, 'default': 'CURRENT_TIMESTAMP', 'fk': ''}
            ]
        elif choice == "Products & Inventory":
            self.table_name_var.set("products")
            self.columns_data = [
                {'name': 'product_id', 'type': 'INTEGER', 'pk': True, 'ai': True, 'nn': True, 'uq': True, 'default': '', 'fk': ''},
                {'name': 'sku', 'type': 'VARCHAR(50)', 'pk': False, 'ai': False, 'nn': True, 'uq': True, 'default': '', 'fk': ''},
                {'name': 'name', 'type': 'VARCHAR(200)', 'pk': False, 'ai': False, 'nn': True, 'uq': False, 'default': '', 'fk': ''},
                {'name': 'category', 'type': 'VARCHAR(100)', 'pk': False, 'ai': False, 'nn': False, 'uq': False, 'default': '', 'fk': ''},
                {'name': 'price', 'type': 'DECIMAL(10,2)', 'pk': False, 'ai': False, 'nn': True, 'uq': False, 'default': '0.00', 'fk': ''},
                {'name': 'stock_qty', 'type': 'INTEGER', 'pk': False, 'ai': False, 'nn': True, 'uq': False, 'default': '0', 'fk': ''}
            ]
        elif choice == "Orders & Sales":
            self.table_name_var.set("orders")
            self.columns_data = [
                {'name': 'order_id', 'type': 'INTEGER', 'pk': True, 'ai': True, 'nn': True, 'uq': True, 'default': '', 'fk': ''},
                {'name': 'customer_id', 'type': 'INTEGER', 'pk': False, 'ai': False, 'nn': True, 'uq': False, 'default': '', 'fk': 'customers(customer_id)'},
                {'name': 'order_date', 'type': 'DATETIME', 'pk': False, 'ai': False, 'nn': True, 'uq': False, 'default': 'CURRENT_TIMESTAMP', 'fk': ''},
                {'name': 'total_amount', 'type': 'DECIMAL(10,2)', 'pk': False, 'ai': False, 'nn': True, 'uq': False, 'default': '0.00', 'fk': ''},
                {'name': 'status', 'type': 'VARCHAR(50)', 'pk': False, 'ai': False, 'nn': True, 'uq': False, 'default': 'Pending', 'fk': ''}
            ]
        elif choice == "Audit Log":
            self.table_name_var.set("audit_logs")
            self.columns_data = [
                {'name': 'log_id', 'type': 'INTEGER', 'pk': True, 'ai': True, 'nn': True, 'uq': True, 'default': '', 'fk': ''},
                {'name': 'action_type', 'type': 'VARCHAR(50)', 'pk': False, 'ai': False, 'nn': True, 'uq': False, 'default': '', 'fk': ''},
                {'name': 'target_table', 'type': 'VARCHAR(100)', 'pk': False, 'ai': False, 'nn': True, 'uq': False, 'default': '', 'fk': ''},
                {'name': 'user_name', 'type': 'VARCHAR(100)', 'pk': False, 'ai': False, 'nn': False, 'uq': False, 'default': '', 'fk': ''},
                {'name': 'details', 'type': 'TEXT', 'pk': False, 'ai': False, 'nn': False, 'uq': False, 'default': '', 'fk': ''},
                {'name': 'timestamp', 'type': 'DATETIME', 'pk': False, 'ai': False, 'nn': True, 'uq': False, 'default': 'CURRENT_TIMESTAMP', 'fk': ''}
            ]

        self._refresh_columns_tree()
        self._clear_col_form()
        self._update_ddl()

    def reset_all(self):
        self.table_name_var.set("")
        self.columns_data = []
        self._refresh_columns_tree()
        self._clear_col_form()
        self._update_ddl()
        self.tmpl_var.set("-- Select --")

    def apply_theme(self, theme_name):
        self.theme_name = theme_name
        theme = get_theme(theme_name)
        colors = theme if isinstance(theme, dict) else theme.colors

        self.ddl_text.configure(
            bg=colors.get('code_bg', '#11111b'),
            fg=colors.get('code_fg', '#f5e0dc'),
            insertbackground=colors.get('code_cursor', colors.get('accent', '#89b4fa')),
            selectbackground=colors.get('tree_select_bg', colors.get('bg_selected', '#45475a')),
            selectforeground=colors.get('tree_select_fg', colors.get('fg_highlight', '#ffffff'))
        )

SchemaDesignerTab = SchemaDesigner

