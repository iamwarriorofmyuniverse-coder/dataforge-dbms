# ui_sql_studio.py - SQL Query Studio
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import re
import time
import json
import csv
from theme import FONTS

SQL_KEYWORDS = [
    'SELECT', 'FROM', 'WHERE', 'INSERT', 'INTO', 'VALUES',
    'UPDATE', 'SET', 'DELETE', 'CREATE', 'TABLE', 'VIEW',
    'INDEX', 'TRIGGER', 'DROP', 'ALTER', 'JOIN', 'INNER',
    'LEFT', 'RIGHT', 'OUTER', 'CROSS', 'ON', 'AS', 'ORDER',
    'BY', 'GROUP', 'HAVING', 'LIMIT', 'OFFSET', 'UNION',
    'ALL', 'DISTINCT', 'AND', 'OR', 'NOT', 'IN',
    'IS', 'NULL', 'LIKE', 'GLOB', 'BETWEEN', 'EXISTS',
    'CASE', 'WHEN', 'THEN', 'ELSE', 'END', 'PRIMARY',
    'KEY', 'FOREIGN', 'REFERENCES', 'AUTOINCREMENT',
    'UNIQUE', 'CHECK', 'DEFAULT', 'TRANSACTION', 'BEGIN',
    'COMMIT', 'ROLLBACK', 'PRAGMA', 'VACUUM', 'EXPLAIN'
]

SQL_FUNCTIONS = [
    'COUNT', 'SUM', 'AVG', 'MIN', 'MAX', 'TOTAL',
    'UPPER', 'LOWER', 'LENGTH', 'SUBSTR', 'TRIM',
    'ROUND', 'ABS', 'RANDOM', 'COALESCE', 'IFNULL',
    'DATE', 'TIME', 'DATETIME', 'STRFTIME', 'CAST',
    'GROUP_CONCAT', 'INSTR', 'REPLACE'
]

SQL_TYPES = [
    'INTEGER', 'TEXT', 'REAL', 'BLOB', 'NUMERIC',
    'VARCHAR', 'BOOLEAN', 'DATETIME', 'FLOAT', 'DOUBLE'
]

SQL_TEMPLATES = {
    'SELECT All': 'SELECT * FROM {table} LIMIT 100;',
    'SELECT Filtered': 'SELECT * FROM {table}\nWHERE 1=1\nORDER BY 1 ASC\nLIMIT 50;',
    'INNER JOIN': 'SELECT t1.*, t2.*\nFROM table1 t1\nINNER JOIN table2 t2 ON t1.id = t2.foreign_id;',
    'GROUP BY & Count': 'SELECT category, COUNT(*) AS total_count\nFROM {table}\nGROUP BY category\nHAVING COUNT(*) > 1\nORDER BY total_count DESC;',
    'INSERT Record': "INSERT INTO {table} (col1, col2)\nVALUES ('value1', 100);",
    'UPDATE Record': "UPDATE {table}\nSET col1 = 'new_value'\nWHERE id = 1;",
    'DELETE Record': 'DELETE FROM {table}\nWHERE id = 1;',
    'CREATE Table': '''CREATE TABLE new_table (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);''',
    'CREATE View': 'CREATE VIEW v_custom_view AS\nSELECT * FROM {table};',
    'Transaction': 'BEGIN TRANSACTION;\n\n-- Your SQL statements here\n\nCOMMIT;'
}

class SQLTextWidget(tk.Frame):
    def __init__(self, parent, theme, on_run_query=None):
        super().__init__(parent, bg=theme.get('bg_main', '#1e1e2e'))
        self.theme = theme
        self.on_run_query = on_run_query
        self.line_numbers = tk.Text(self, width=4, padx=4, takefocus=0, border=0,
                                        bg=theme['bg_sidebar'], fg=theme['fg_muted'],
                                        state='disabled', font=FONTS['code'])
        self.line_numbers.pack(side='left', fill='y')
        self.text = tk.Text(self, wrap='none', undo=True, font=FONTS['code'],
                        bg=theme['code_bg'], fg=theme['code_fg'],
                        insertbackground=theme['fg_highlight'],
                        selectbackground=theme['bg_selected'],
                        borderwidth=0, highlightthickness=0)
        self.ysb = ttk.Scrollbar(self, orient='vertical', command=self._yscroll)
        self.xsb = ttk.Scrollbar(self, orient='horizontal', command=self.text.xview)
        self.text.configure(yscrollcommand=self._sync_scroll, xscrollcommand=self.xsb.set)
        self.ysb.pack(side='right', fill='y')
        self.xsb.pack(side='bottom', fill='x')
        self.text.pack(side='left', fill='both', expand=True)
        self._configure_tags()
        self._bind_events()

    def _configure_tags(self):
        self.text.tag_configure('syntax_keyword', foreground=self.theme['code_keyword'], font=FONTS['code_bold'])
        self.text.tag_configure('syntax_function', foreground=self.theme['code_function'], font=FONTS['code_bold'])
        self.text.tag_configure('syntax_type', foreground=self.theme['accent'], font=FONTS['code_bold'])
        self.text.tag_configure('syntax_string', foreground=self.theme['code_string'])
        self.theme['code_number']
        self.text.tag_configure('syntax_number', foreground=self.theme['code_number'])
        self.text.tag_configure('syntax_comment', foreground=self.theme['code_comment'])

    def _bind_events(self):
        self.text.bind('<KeyRelease>', self._on_key_release)
        self.text.bind('<Control-a>', self._select_all)
        self.text.bind('<Control-A>', self._select_all)
        self.text.bind('<F5>', lambda e: self.on_run_query() if self.on_run_query else None)
        self.text.bind('<Control-Return>', lambda e: self.on_run_query() if self.on_run_query else None)

    def _yscroll(self, *args):
        self.text.yview(*args)
        self.line_numbers.yview(*args)

    def _sync_scroll(self, *args):
        self.ysb.set(*args)
        self.line_numbers.yview_moveto(args[0])

    def _on_key_release(self, event=None):
        self.update_line_numbers()
        self.highlight_syntax()

    def update_line_numbers(self):
        self.line_numbers.config(state='normal')
        self.line_numbers.delete('1.0', 'end')
        num_lines = int(self.text.index('end-1c').split('.')[0])
        lines_str = '\n'.join(['%3d' % (i + 1) for i in range(num_lines)])
        self.line_numbers.insert('1.0', lines_str)
        self.line_numbers.config(state='disabled')

    def highlight_syntax(self):
        for tag in ['syntax_keyword', 'syntax_function', 'syntax_type', 'syntax_string', 'syntax_number', 'syntax_comment']:
            self.text.tag_remove(tag, '1.0', 'end')
        content = self.text.get('1.0', 'end-1c')
        if not content:
            return
        for match in re.finditer(r'--.*', content):
            self.text.tag_add('syntax_comment', '1.0+' + str(match.start()) + 'c', '1.0+' + str(match.end()) + 'c')
        for match in re.finditer(r"'[^']*'|\"[^\"]*\"", content):
            self.text.tag_add('syntax_string', '1.0+' + str(match.start()) + 'c', '1.0+' + str(match.end()) + 'c')
        for match in re.finditer(r'\b\d+(?:\.\d+)?\b', content):
            self.text.tag_add('syntax_number', '1.0+' + str(match.start()) + 'c', '1.0+' + str(match.end()) + 'c')
        for word in SQL_KEYWORDS:
            for match in re.finditer(r'\b' + word + r'\b', content, re.IGNORECASE):
                self.text.tag_add('syntax_keyword', '1.0+' + str(match.start()) + 'c', '1.0+' + str(match.end()) + 'c')
        for func in SQL_FUNCTIONS:
            for match in re.finditer(r'\b' + func + r'\b', content, re.IGNORECASE):
                self.text.tag_add('syntax_function', '1.0+' + str(match.start()) + 'c', '1.0+' + str(match.end()) + 'c')

    def _select_all(self, event=None):
        self.text.tag_add('sel', '1.0', 'end')
        return 'break'

    def get_text(self):
        return self.text.get('1.0', 'end-1c')

    def get_selected_text(self):
        try:
            return self.text.get('sel.first', 'sel.last')
        except tk.TclError:
            return None

    def set_text(self, text_content):
        self.text.delete('1.0', 'end')
        self.text.insert('1.0', text_content)
        self.update_line_numbers()
        self.highlight_syntax()

    def set_sql(self, sql):
        self.set_text(sql)

class SqlStudioFrame(ttk.Frame):
    def __init__(self, parent, db_manager, theme='dark', on_status_msg=None, on_schema_changed=None, on_query_executed_callback=None, **kwargs):
        super().__init__(parent)
        from theme import get_theme
        self.db = db_manager
        self.theme = get_theme(theme) if isinstance(theme, str) else theme
        self.on_status_msg = on_status_msg
        self.on_schema_changed = on_schema_changed
        self.on_query_executed_callback = on_query_executed_callback
        self.query_history = []
        self.current_result_cols = []
        self.current_result_rows = []
        self._build_ui()
        self.editor = self.sql_editor

    def set_theme(self, theme):
        from theme import get_theme
        self.theme = get_theme(theme) if isinstance(theme, str) else theme
        self._apply_theme()

    def apply_theme(self, theme):
        self.set_theme(theme)

    def _build_ui(self):
        self.toolbar = tk.Frame(self, bg=self.theme['bg_card'], padx=12, pady=6)
        self.toolbar.pack(fill='x', side='top')
        self.btn_run = tk.Button(self.toolbar, text="\u25b6 Run Query (F5)", font=FONTS['body_bold'],
                              bg=self.theme['accent'], fg=self.theme['accent_fg'],
                              activebackground=self.theme['accent_hover'],
                              activeforeground=self.theme['accent_fg'],
                              relief='flat', padx=12, pady=4, cursor='hand2',
                              command=self.run_query)
        self.btn_run.pack(side='left', padx=(0, 6))
        self.btn_run_sel = tk.Button(self.toolbar, text="Run Selected", font=FONTS['small_bold'],
                              bg=self.theme['bg_input'], fg=self.theme['fg_main'],
                              relief='flat', padx=8, pady=4, cursor='hand2',
                              command=self.run_selected_query)
        self.btn_run_sel.pack(side='left', padx=(0, 6))
        self.btn_format = tk.Button(self.toolbar, text="Format SQL", font=FONTS['small'],
                              bg=self.theme['bg_input'], fg=self.theme['fg_main'],
                              relief='flat', padx=8, pady=4, cursor='hand2',
                              command=self.format_sql)
        self.btn_format.pack(side='left', padx=(0, 6))
        self.btn_clear = tk.Button(self.toolbar, text="Clear", font=FONTS['small'],
                              bg=self.theme['bg_input'], fg=self.theme['fg_muted'],
                              relief='flat', padx=8, pady=4, cursor='hand2',
                              command=self.clear_editor)
        self.btn_clear.pack(side='left', padx=(0, 12))
        lbl_snip = tk.Label(self.toolbar, text="Snippets:", font=FONTS['small'],
                            bg=self.theme['bg_card'], fg=self.theme['fg_muted'])
        lbl_snip.pack(side='left', padx=(0, 4))
        self.snippet_var = tk.StringVar(value="-- Insert Snippet --")
        snippet_names = ["-- Insert Snippet --"] + list(SQL_TEMPLATES.keys())
        self.cb_snippets = ttk.Combobox(self.toolbar, textvariable=self.snippet_var,
                                        values=snippet_names, state='readonly', width=18)
        self.cb_snippets.bind("<<ComboboxSelected>>", self._on_snippet_selected)
        self.cb_snippets.pack(side='left')
        self.lbl_exec_time = tk.Label(self.toolbar, text="", font=FONTS['small_bold'],
                                bg=self.theme['bg_card'], fg=self.theme['success'])
        self.lbl_exec_time.pack(side='right', padx=8)

        self.paned = tk.PanedWindow(self, orient='vertical', sashwidth=4,
                                bg=self.theme['border'], relief='flat')
        self.paned.pack(fill='both', expand=True, padx=12, pady=(0, 8))

        editor_frame = tk.Frame(self.paned, bg=self.theme['code_bg'])
        self.sql_editor = SQLTextWidget(editor_frame, self.theme, on_run_query=self.run_query)
        self.sql_editor.pack(fill='both', expand=True)
        self.paned.add(editor_frame, height=220, minsize=100)

        self.results_notebook = ttk.Notebook(self.paned)
        self.paned.add(self.results_notebook, height=280, minsize=150)

        self.tab_results = tk.Frame(self.results_notebook, bg=self.theme['bg_main'])
        self.results_notebook.add(self.tab_results, text=" Query Results ")

        res_actions = tk.Frame(self.tab_results, bg=self.theme['bg_card'], padx=8, pady=4)
        res_actions.pack(fill='x', side='top')

        self.lbl_results_info = tk.Label(res_actions, text="No query executed yet.", font=FONTS['small'],
                                    bg=self.theme['bg_card'], fg=self.theme['fg_muted'])
        self.lbl_results_info.pack(side='left')

        btn_exp_csv = tk.Button(res_actions, text="Export CSV", font=FONTS['small'],
                                bg=self.theme['bg_input'], fg=self.theme['fg_main'],
                                relief='flat', padx=6, pady=2, cursor='hand2',
                                command=self._export_results_csv)
        btn_exp_csv.pack(side='right', padx=4)

        btn_exp_json = tk.Button(res_actions, text="Export JSON", font=FONTS['small'],
                                bg=self.theme['bg_input'], fg=self.theme['fg_main'],
                                relief='flat', padx=6, pady=2, cursor='hand2',
                                command=self._export_results_json)
        btn_exp_json.pack(side='right', padx=4)

        res_tree_frame = tk.Frame(self.tab_results, bg=self.theme['bg_main'])
        res_tree_frame.pack(fill='both', expand=True, padx=4, pady=4)

        self.res_tree = ttk.Treeview(res_tree_frame, selectmode='extended', show='headings')
        self.res_vsb = ttk.Scrollbar(res_tree_frame, orient='vertical', command=self.res_tree.yview)
        self.res_hsb = ttk.Scrollbar(res_tree_frame, orient='horizontal', command=self.res_tree.xview)
        self.res_tree.configure(yscrollcommand=self.res_vsb.set, xscrollcommand=self.res_hsb.set)

        self.res_tree.grid(row=0, column=0, sticky='nsew')
        self.res_vsb.grid(row=0, column=1, sticky='ns')
        self.res_hsb.grid(row=1, column=0, sticky='ew')
        res_tree_frame.grid_rowconfigure(0, weight=1)
        res_tree_frame.grid_columnconfigure(0, weight=1)

        # Tab 2: Console Messages
        self.tab_msg = tk.Frame(self.results_notebook, bg=self.theme['bg_main'])
        self.results_notebook.add(self.tab_msg, text=" Console Messages ")

        self.txt_msg = tk.Text(self.tab_msg, bg=self.theme['code_bg'], fg=self.theme['code_fg'],
                              font=FONTS['code'], state='disabled', relief='flat')
        self.txt_msg.pack(fill='both', expand=True, padx=6, pady=6)
        self.txt_msg.tag_configure('success', foreground=self.theme['success'])
        self.txt_msg.tag_configure('error', foreground=self.theme['danger'])

        # Tab 3: Query History
        self.tab_hist = tk.Frame(self.results_notebook, bg=self.theme['bg_main'])
        self.results_notebook.add(self.tab_hist, text=" Query History ")

        hist_tree_frame = tk.Frame(self.tab_hist, bg=self.theme['bg_main'])
        hist_tree_frame.pack(fill='both', expand=True, padx=4, pady=4)

        self.hist_tree = ttk.Treeview(hist_tree_frame, selectmode='browse',
                                    columns=('time', 'status', 'duration', 'sql'), show='headings')
        self.hist_tree.heading('time', text="Timestamp")
        self.hist_tree.heading('status', text="Status")
        self.hist_tree.heading('duration', text="Elapsed")
        self.hist_tree.heading('sql', text="SQL Query")

        self.hist_tree.column('time', width=100, anchor='w')
        self.hist_tree.column('status', width=80, anchor='w')
        self.hist_tree.column('duration', width=80, anchor='w')
        self.hist_tree.column('sql', width=400, anchor='w')

        hist_vsb = ttk.Scrollbar(hist_tree_frame, orient='vertical', command=self.hist_tree.yview)
        self.hist_tree.configure(yscrollcommand=hist_vsb.set)
        self.hist_tree.pack(side='left', fill='both', expand=True)
        hist_vsb.pack(side='right', fill='y')
        self.hist_tree.bind('<Double-1>', self._load_from_history)

    def _apply_theme(self):
        self.toolbar.configure(bg=self.theme['bg_card'])
        self.btn_run.configure(bg=self.theme['accent'], fg=self.theme['accent_fg'],
                                activebackground=self.theme['accent_hover'])
        for btn in [self.btn_run_sel, self.btn_format, self.btn_clear]:
            btn.configure(bg=self.theme['bg_input'], fg=self.theme['fg_main'])
        self.lbl_exec_time.configure(bg=self.theme['bg_card'], fg=self.theme['success'])
        self.sql_editor.line_numbers.configure(bg=self.theme['bg_sidebar'], fg=self.theme['fg_muted'])
        self.sql_editor.text.configure(bg=self.theme['code_bg'], fg=self.theme['code_fg'],
                                        insertbackground=self.theme['fg_highlight'],
                                        selectbackground=self.theme['bg_selected'])
        self.sql_editor._configure_tags()
        self.txt_msg.configure(bg=self.theme['code_bg'], fg=self.theme['code_fg'])
        self.txt_msg.tag_configure('success', foreground=self.theme['success'])
        self.txt_msg.tag_configure('error', foreground=self.theme['danger'])

    def run_query(self):
        sql = self.sql_editor.get_text().strip()
        if not sql:
            return
        self._execute_sql_string(sql)

    def run_selected_query(self):
        sel = self.sql_editor.get_selected_text()
        if sel and sel.strip():
            self._execute_sql_string(sel.strip())
        else:
            self.run_query()

    def _execute_sql_string(self, sql):
        if not self.db.is_connected():
            messagebox.showwarning("Not Connected", "Please connect to a database first.", parent=self)
            return
        cleaned = re.sub(r'--.*', '', sql).strip()
        statements = [stmt.strip() for stmt in cleaned.split(';') if stmt.strip()]
        timestamp = time.strftime('%H:%M:%S')
        success = False
        elapsed_ms = 0.0
        msg = ''
        if len(statements) <= 1:
            success, cols, rows, rowcount, elapsed_ms, msg = self.db.execute_query(sql)
            if success:
                self.current_result_cols = cols
                self.current_result_rows = rows
                self._display_results(cols, rows, rowcount, elapsed_ms)
                self._log_msg(f"[OK] {msg} ({elapsed_ms:.2f} ms)", success=True)
            else:
                self._log_msg(f"[ERROR] {msg}", success=False)
                self.results_notebook.select(1)
        else:
            success, elapsed_ms, msg = self.db.execute_script(sql)
            if success:
                self._log_msg(f"[OK] {msg}", success=True)
                self.lbl_results_info.config(text="Script executed.")
            else:
                self._log_msg(f"[ERROR] Script failed: {msg}", success=False)
                self.results_notebook.select(1)

        self.lbl_exec_time.config(text=f"{elapsed_ms:.2f} ms")
        if self.on_status_msg:
            self.on_status_msg(msg)
        if success and self.on_schema_changed:
            self.on_schema_changed()

        status_lbl = "OK" if success else "ERR"
        sql_oneline = re.sub(r'\s+', ' ', sql.strip())
        self.hist_tree.insert('', '0', values=(timestamp, status_lbl, f"{elapsed_ms:.1f} ms", sql_oneline))

    def _display_results(self, cols, rows, rowcount, elapsed_ms):
        self.res_tree.delete(*self.res_tree.get_children())
        if cols:
            self.res_tree["columns"] = cols
            for c in cols:
                self.res_tree.heading(c, text=c)
                self.res_tree.column(c, width=120, minwidth=60, anchor='w')
            for r in rows:
                fmt = ['NULL' if v is None else str(v) for v in r]
                self.res_tree.insert('', 'end', values=fmt)
            self.lbl_results_info.config(text=f"{rowcount} row(s) returned ({elapsed_ms:.2f} ms)")
            self.results_notebook.select(0)
        else:
            self.res_tree["columns"] = []
            self.lbl_results_info.config(text=f"Statement executed. {rowcount} row(s) affected.")

    def _log_msg(self, msg, success=True):
        self.txt_msg.config(state='normal')
        ts = time.strftime('%H:%M:%S')
        tag = 'success' if success else 'error'
        self.txt_msg.insert('end', f"[{ts}] ")
        self.txt_msg.insert('end', msg + '\n', tag)
        self.txt_msg.see('end')
        self.txt_msg.config(state='disabled')

    def _load_from_history(self, event=None):
        selected = self.hist_tree.selection()
        if not selected:
            return
        vals = self.hist_tree.item(selected[0])['values']
        if len(vals) >= 4:
            sql_text = vals[3]
            self.sql_editor.set_text(sql_text)

    def _on_snippet_selected(self, event=None):
        name = self.snippet_var.get()
        if name in SQL_TEMPLATES:
            curr_table = 'table_name'
            tables = self.db.get_tables() if self.db.is_connected() else []
            if tables:
                curr_table = tables[0]
            template = SQL_TEMPLATES[name]
            sql = template.replace('{table}', curr_table)
            self.sql_editor.set_text(sql)
            self.snippet_var.set('-- Insert Snippet --')

    def format_sql(self):
        sql = self.sql_editor.get_text()
        if not sql.strip():
            return
        for kw in SQL_KEYWORDS:
            sql = re.sub(r'\b' + kw + r'\b', kw, sql, flags=re.IGNORECASE)
        self.sql_editor.set_text(sql)

    def clear_editor(self):
        self.sql_editor.set_text('')

    def _export_results_csv(self):
        if not self.current_result_cols:
            messagebox.showinfo("No Data", "No query results to export.", parent=self)
            return
        path = filedialog.asksaveasfilename(
            title="Export Results as CSV",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if path:
            with open(path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(self.current_result_cols)
                writer.writerows(self.current_result_rows)
            messagebox.showinfo("Export Success", "Results exported successfully.", parent=self)

    def _export_results_json(self):
        if not self.current_result_cols:
            messagebox.showinfo("No Data", "No query results to export.", parent=self)
            return
        path = filedialog.asksaveasfilename(
            title="Export Results as JSON",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if path:
            data = [dict(zip(self.current_result_cols, r)) for r in self.current_result_rows]
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str)
            messagebox.showinfo("Export Success", "Results exported successfully.", parent=self)

SQLStudioTab = SqlStudioFrame

