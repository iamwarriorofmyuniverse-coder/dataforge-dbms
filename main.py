"""
DataForge DBMS Studio - Main Application Entry Point
Professional Desktop Database Management System GUI in Python & Tkinter.
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3

from theme import get_theme, setup_custom_styles, THEMES
from db_manager import DatabaseManager
from sample_data import create_sample_database, SAMPLES
from ui_data_grid import DataGridTab
from ui_sql_studio import SQLStudioTab
from ui_schema_designer import SchemaDesignerTab
from ui_er_diagram import ERDiagramTab
from ui_analytics import AnalyticsTab


class DataForgeApp(tk.Tk):
    """DataForge DBMS Studio Main Application Window"""

    VERSION = "1.0.0 Pro"

    def __init__(self):
        super().__init__()
        self.title(f"DataForge DBMS Studio v{self.VERSION} - Professional Database Management System")
        self.geometry("1300x820")
        self.minsize(1050, 650)

        # State
        self.current_theme = "dark"
        self.colors = get_theme(self.current_theme)
        self.db = DatabaseManager()

        # Configure root window background
        self.configure(bg=self.colors["bg_app"])

        # Setup TTK Styles
        setup_custom_styles(self, self.current_theme)

        # Build UI
        self._build_menu()
        self._build_toolbar()
        self._build_main_layout()
        self._build_status_bar()

        # Keyboard shortcuts
        self._bind_shortcuts()

        # Auto-load University sample DB on initial startup for instant usability
        self.after(200, lambda: self.load_sample("university"))

    def _build_menu(self):
        menubar = tk.Menu(self)

        # File Menu
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="+ New Database...", accelerator="Ctrl+N", command=self.new_database)
        file_menu.add_command(label="📂 Open Database...", accelerator="Ctrl+O", command=self.open_database)
        file_menu.add_command(label="⚡ In-Memory Database", accelerator="Ctrl+M", command=self.open_memory_database)
        file_menu.add_separator()
        file_menu.add_command(label="💾 Export SQL Dump...", accelerator="Ctrl+E", command=self.export_sql_dump)
        file_menu.add_command(label="❌ Close Database", command=self.close_database)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", accelerator="Alt+F4", command=self.destroy)
        menubar.add_cascade(label="File", menu=file_menu)

        # Sample Databases Menu
        sample_menu = tk.Menu(menubar, tearoff=0)
        sample_menu.add_command(label="🎓 University Management System", command=lambda: self.load_sample("university"))
        sample_menu.add_command(label="🛒 E-Commerce & Retail Store", command=lambda: self.load_sample("ecommerce"))
        sample_menu.add_command(label="🏵 Hospital Healthcare System", command=lambda: self.load_sample("hospital"))
        menubar.add_cascade(label="Sample Databases", menu=sample_menu)

        # Tools Menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        tools_menu.add_command(label="🛡 Run Integrity Check", command=self._tool_integrity)
        tools_menu.add_command(label="🔗 Run FK Constraint Check", command=self._tool_fk_check)
        tools_menu.add_separator()
        tools_menu.add_command(label="🧹 Optimize Database (VACUUM)", command=self._tool_vacuum)
        tools_menu.add_command(label="📈 Update Optimizer Stats (ANALYZE)", command=self._tool_analyze)
        tools_menu.add_command(label="⚡ Rebuild Indexes (REINDEX)", command=self._tool_reindex)
        menubar.add_cascade(label="Tools", menu=tools_menu)

        # View Menu
        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_command(label="🌓 Toggle Dark/Light Theme", accelerator="Ctrl+T", command=self.toggle_theme)
        view_menu.add_command(label="🔄 Refresh Schema Explorer", accelerator="F5", command=self.refresh_all)
        view_menu.add_separator()
        view_menu.add_command(label="Go to Data Grid", accelerator="Ctrl+1", command=lambda: self.notebook.select(0))
        view_menu.add_command(label="Go to SQL Studio", accelerator="Ctrl+2", command=lambda: self.notebook.select(1))
        view_menu.add_command(label="Go to Schema Designer", accelerator="Ctrl+3", command=lambda: self.notebook.select(2))
        view_menu.add_command(label="Go to ER Diagram", accelerator="Ctrl+4", command=lambda: self.notebook.select(3))
        view_menu.add_command(label="Go to Analytics", accelerator="Ctrl+5", command=lambda: self.notebook.select(4))
        menubar.add_cascade(label="View", menu=view_menu)

        # Help Menu
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="⌈️ Keyboard Shortcuts", command=self.show_shortcuts_dialog)
        help_menu.add_command(label="📖 SQL Syntax Guide", command=self.show_sql_guide)
        help_menu.add_separator()
        help_menu.add_command(label="ℹ️ About DataForge", command=self.show_about_dialog)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.config(menu=menubar)

    def _build_toolbar(self):
        toolbar = ttk.Frame(self, style="Surface.TFrame", padding=6)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=8, pady=(8, 4))

        # Quick action buttons
        ttk.Button(toolbar, text="📂 Open DB", command=self.open_database).pack(side=tk.LEFT, padx=3)
        ttk.Button(toolbar, text="+ New DB", command=self.new_database).pack(side=tk.LEFT, padx=3)
        ttk.Button(toolbar, text="⚡ In-Memory", command=self.open_memory_database).pack(side=tk.LEFT, padx=3)

        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=6, pady=2)

        # Samples dropdown
        ttk.Label(toolbar, text="Samples:", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=(4, 2))
        self.sample_var = tk.StringVar(value="Select Sample...")
        sample_cb = ttk.Combobox(
            toolbar,
            textvariable=self.sample_var,
            values=["University System", "E-Commerce Store", "Hospital Healthcare"],
            state="readonly",
            width=18
        )
        sample_cb.pack(side=tk.LEFT, padx=2)
        sample_cb.bind("<<ComboboxSelected>>", self._on_sample_selected)

        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=6, pady=2)

        ttk.Button(toolbar, text="💾 Dump SQL", command=self.export_sql_dump).pack(side=tk.LEFT, padx=3)
        ttk.Button(toolbar, text="🔄 Refresh All", command=self.refresh_all).pack(side=tk.LEFT, padx=3)

        # Right side: Theme toggle and Active DB badge
        self.theme_btn = ttk.Button(toolbar, text="🌙 Dark Mode", style="Accent.TButton", command=self.toggle_theme)
        self.theme_btn.pack(side=tk.RIGHT, padx=4)

        self.db_badge = tk.Label(
            toolbar,
            text="🔴 Disconnected",
            bg=self.colors["bg_surface"],
            fg=self.colors["error"],
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=3,
            relief=tk.FLAT
        )
        self.db_badge.pack(side=tk.RIGHT, padx=8)

    def _build_main_layout(self):
        # Master PanedWindow (Horizontal: Left Explorer | Right Tabs)
        self.master_paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        self.master_paned.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        # Left Sidebar: Object Explorer
        sidebar_frame = ttk.Frame(self.master_paned, style="TFrame", padding=6)
        self.master_paned.add(sidebar_frame, weight=1)

        sidebar_frame.columnconfigure(0, weight=1)
        sidebar_frame.rowconfigure(2, weight=1)

        # Sidebar Header
        sb_header = ttk.Frame(sidebar_frame, style="Surface.TFrame", padding=8)
        sb_header.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        sb_header.columnconfigure(0, weight=1)

        ttk.Label(
            sb_header,
            text="🗄 Database Explorer",
            font=("Segoe UI", 10, "bold"),
            foreground=self.colors["accent"]
        ).grid(row=0, column=0, sticky="w")

        # Search Filter in Sidebar
        search_box = ttk.Frame(sidebar_frame)
        search_box.grid(row=1, column=0, sticky="ew", pady=(0, 6))
        search_box.columnconfigure(0, weight=1)

        self.explorer_search_var = tk.StringVar()
        self.explorer_search_var.trace_add("write", lambda *args: self._filter_explorer_tree())
        search_ent = ttk.Entry(search_box, textvariable=self.explorer_search_var)
        search_ent.grid(row=0, column=0, sticky="ew")

        # Treeview for Database Objects
        tree_container = ttk.Frame(sidebar_frame)
        tree_container.grid(row=2, column=0, sticky="nsew")
        tree_container.columnconfigure(0, weight=1)
        tree_container.rowconfigure(0, weight=1)

        self.explorer_tree = ttk.Treeview(tree_container, selectmode="browse", show="tree")
        self.explorer_tree.grid(row=0, column=0, sticky="nsew")

        tree_sb = ttk.Scrollbar(tree_container, orient=tk.VERTICAL, command=self.explorer_tree.yview)
        tree_sb.grid(row=0, column=1, sticky="ns")
        self.explorer_tree.config(yscrollcommand=tree_sb.set)

        self.explorer_tree.bind("<Double-1>", self._on_tree_double_click)
        self.explorer_tree.bind("<Button-3>", self._show_tree_context_menu)

        # Quick DB Info panel at sidebar bottom
        self.info_panel = tk.Frame(
            sidebar_frame,
            bg=self.colors["bg_surface"],
            highlightbackground=self.colors["border"],
            highlightthickness=1,
            padx=8,
            pady=6
        )
        self.info_panel.grid(row=3, column=0, sticky="ew", pady=(6, 0))

        self.info_lbl1 = tk.Label(self.info_panel, text="No database open", bg=self.colors["bg_surface"], fg=self.colors["fg_primary"], font=("Segoe UI", 8, "bold"), anchor="w")
        self.info_lbl1.pack(fill=tk.X)

        self.info_lbl2 = tk.Label(self.info_panel, text=f"SQLite v{sqlite3.sqlite_version}", bg=self.colors["bg_surface"], fg=self.colors["subtext"], font=("Segoe UI", 8), anchor="w")
        self.info_lbl2.pack(fill=tk.X)

        # Right Area: Notebook Tabs
        self.notebook = ttk.Notebook(self.master_paned)
        self.master_paned.add(self.notebook, weight=5)

        # Instantiate Tabs
        self.tab_grid = DataGridTab(self.notebook, self.db, self.current_theme, on_data_change_callback=self._on_table_data_altered)
        self.tab_sql = SQLStudioTab(self.notebook, self.db, self.current_theme, on_query_executed_callback=self._on_sql_executed)
        self.tab_designer = SchemaDesignerTab(self.notebook, self.db, self.current_theme, on_table_created_callback=self.refresh_all)
        self.tab_er = ERDiagramTab(self.notebook, self.db, self.current_theme, on_table_selected_callback=self._open_table_in_grid)
        self.tab_analytics = AnalyticsTab(self.notebook, self.db, self.current_theme)

        # Add tabs with emoji icons
        self.notebook.add(self.tab_grid, text=" 🗃 Data Grid ")
        self.notebook.add(self.tab_sql, text=" ⚡ SQL Studio ")
        self.notebook.add(self.tab_designer, text=" 🛠 Schema Designer ")
        self.notebook.add(self.tab_er, text=" 📐 ER Diagram ")
        self.notebook.add(self.tab_analytics, text=" 📊 Analytics & Health ")

        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

        # Build Sidebar Context Menu
        self._build_tree_context_menu()

    def _build_status_bar(self):
        status_bar = tk.Frame(
            self,
            bg=self.colors["bg_surface"],
            highlightbackground=self.colors["border"],
            highlightthickness=1,
            padx=10,
            pady=4
        )
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        self.status_msg = tk.Label(
            status_bar,
            text="Ready",
            bg=self.colors["bg_surface"],
            fg=self.colors["fg_primary"],
            font=("Segoe UI", 9)
        )
        self.status_msg.pack(side=tk.LEFT)

        # Right status labels
        self.status_version = tk.Label(
            status_bar,
            text=f"DataForge v{self.VERSION}",
            bg=self.colors["bg_surface"],
            fg=self.colors["subtext"],
            font=("Segoe UI", 8)
        )
        self.status_version.pack(side=tk.RIGHT, padx=10)

        self.status_theme = tk.Label(
            status_bar,
            text=f"Theme: {self.current_theme.capitalize()}",
            bg=self.colors["bg_surface"],
            fg=self.colors["subtext"],
            font=("Segoe UI", 8)
        )
        self.status_theme.pack(side=tk.RIGHT, padx=10)

        self.status_benchmark = tk.Label(
            status_bar,
            text="Latency: --",
            bg=self.colors["bg_surface"],
            fg=self.colors["accent"],
            font=("Segoe UI", 8, "bold")
        )
        self.status_benchmark.pack(side=tk.RIGHT, padx=10)

    def set_status(self, msg, latency_ms=None):
        self.status_msg.config(text=msg)
        if latency_ms is not None:
            self.status_benchmark.config(text=f"Latency: {latency_ms:.1f} ms")

    def _bind_shortcuts(self):
        self.bind("<Control-n>", lambda e: self.new_database())
        self.bind("<Control-o>", lambda e: self.open_database())
        self.bind("<Control-m>", lambda e: self.open_memory_database())
        self.bind("<Control-e>", lambda e: self.export_sql_dump())
        self.bind("<Control-t>", lambda e: self.toggle_theme())
        self.bind("<F5>", lambda e: self.refresh_all())
        self.bind("<Control-Key-1>", lambda e: self.notebook.select(0))
        self.bind("<Control-Key-2>", lambda e: self.notebook.select(1))
        self.bind("<Control-Key-3>", lambda e: self.notebook.select(2))
        self.bind("<Control-Key-4>", lambda e: self.notebook.select(3))
        self.bind("<Control-Key-5>", lambda e: self.notebook.select(4))

    def _build_tree_context_menu(self):
        self.tree_menu = tk.Menu(self, tearoff=0)
        self.tree_menu.add_command(label="🗃 Browse Data", command=self._ctx_browse_data)
        self.tree_menu.add_command(label="🛠 Design Schema", command=self._ctx_design_schema)
        self.tree_menu.add_command(label="⚡ Query Table (SELECT * )", command=self._ctx_query_table)
        self.tree_menu.add_command(label="📊 Count Records", command=self._ctx_count_table)
        self.tree_menu.add_separator()
        self.tree_menu.add_command(label="📋 Copy Object Name", command=self._ctx_copy_name)
        self.tree_menu.add_command(label="🗑 Drop Object", command=self._ctx_drop_object)

    # ================= Database Management =================

    def open_database(self, filepath=None):
        if not filepath:
            filepath = filedialog.askopenfilename(
                title="Open SQLite Database",
                filetypes=[("SQLite Databases (*.db;*.sqlite;*.sqlite3;*.db3)", "*.db;*.sqlite;*.sqlite3;*.db3"), ("All Files", "*.*")]
            )
        if not filepath:
            return

        success, msg = self.db.connect(filepath)
        if success:
            self._on_database_opened()
        else:
            messagebox.showerror("Connection Error", f"Failed to connect to database:\n{msg}")

    def new_database(self):
        filepath = filedialog.asksaveasfilename(
            title="Create New SQLite Database",
            defaultextension=".db",
            filetypes=[("SQLite Database (*.db)", "*.db"), ("All Files", "*.*")]
        )
        if not filepath:
            return

        if os.path.exists(filepath):
            try:
                os.remove(filepath)
            except Exception:
                pass

        success, msg = self.db.connect(filepath)
        if success:
            self._on_database_opened()
            self.set_status(f"Created and connected to new database: {os.path.basename(filepath)}")
            self.notebook.select(2)
        else:
            messagebox.showerror("Error", f"Failed to create database:\n{msg}")

    def open_memory_database(self):
        success, msg = self.db.connect(":memory:")
        if success:
            self._on_database_opened()
            self.set_status("Connected to In-Memory SQLite database (:memory:)")
        else:
            messagebox.showerror("Error", f"Failed to open in-memory database:\n{msg}")

    def close_database(self):
        self.db.disconnect()
        self.explorer_tree.delete(*self.explorer_tree.get_children())
        self.db_badge.config(text="🔴 Disconnected", fg=self.colors["error"])
        self.info_lbl1.config(text="No database open")
        self.info_lbl2.config(text="SQLite v3.x")
        self.set_status("Database closed.")
        self.tab_grid.refresh_tables()
        self.tab_analytics._reset_cards()
        self.tab_er.render_diagram()

    def load_sample(self, sample_key):
        """Create sample database in temporary scratch and connect"""
        self.set_status(f"Generating and loading {sample_key} sample database...")
        db_path, err = create_sample_database(sample_key)
        if err:
            messagebox.showerror("Sample Load Error", f"Could not create sample database:\n{err}")
            return

        success, msg = self.db.connect(db_path)
        if success:
            self._on_database_opened()
            sample_name = SAMPLES.get(sample_key, {}).get("name", sample_key)
            self.set_status(f"Loaded sample database: {sample_name}")
            self.tab_grid.refresh_tables()
            tables = self.db.get_tables()
            if tables:
                self.tab_grid.load_table_data(tables[0])
        else:
            messagebox.showerror("Connection Error", msg)

    def _on_sample_selected(self, event=None):
        val = self.sample_var.get()
        if "University" in val:
            self.load_sample("university")
        elif "E-Commerce" in val:
            self.load_sample("ecommerce")
        elif "Hospital" in val:
            self.load_sample("hospital")

    def _on_database_opened(self):
        db_name = os.path.basename(self.db.db_path) if self.db.db_path != ":memory:" else "⚡ in-memory"
        self.db_badge.config(text=f"🟢 {db_name}", fg=self.colors["success"])
        self.info_lbl1.config(text=db_name)

        stats = self.db.get_database_stats()
        tables = stats.get("tables", [])
        total_recs = stats.get("total_records", 0)
        self.info_lbl2.config(text=f"{len(tables)} tables, {total_recs:,} records")

        self.refresh_all()
        self.set_status(f"Connected: {self.db.db_path} ({len(tables)} tables, {total_recs:,} records)")

    def export_sql_dump(self):
        if not self.db.is_connected:
            messagebox.showwarning("Warning", "No database connected.")
            return

        filepath = filedialog.asksaveasfilename(
            title="Export SQL Dump",
            defaultextension=".sql",
            filetypes=[("SQL Files (*.sql)", "*.sql"), ("Text Files (*.txt)", "*.txt"), ("All Files", "*.*")]
        )
        if not filepath:
            return

        success, msg = self.db.export_sql_dump(filepath)
        if success:
            messagebox.showinfo("Export Successful", f"✅ Database schema and data dumped to:\n{filepath}")
            self.set_status(f"Exported SQL dump to {os.path.basename(filepath)}")
        else:
            messagebox.showerror("Export Failed", msg)

    # ================= Explorer Tree & Navigation =================

    def refresh_all(self):
        """Refresh object tree and active tabs"""
        self._populate_explorer_tree()
        self.tab_grid.refresh_tables()

        current_tab = self.notebook.index(self.notebook.select())
        if current_tab == 3:
            self.tab_er.render_diagram()
        elif current_tab == 4:
            self.tab_analytics.refresh_metrics()

    def _populate_explorer_tree(self):
        self.explorer_tree.delete(*self.explorer_tree.get_children())
        if not self.db.is_connected:
            return

        db_name = os.path.basename(self.db.db_path) if self.db.db_path != ":memory:" else ":memory:"
        root_node = self.explorer_tree.insert("", tk.END, text=f"🗄 {db_name}", open=True, tags=("root",))

        # Tables Section
        tables = self.db.get_tables()
        stats = {s["name"]: s["rows"] for s in self.db.get_database_stats().get("tables", [])}

        tbl_node = self.explorer_tree.insert(root_node, tk.END, text=f"📁 Tables ({len(tables)})", open=True, tags=("cat_table",))
        for tbl in tables:
            rows = stats.get(tbl, 0)
            self.explorer_tree.insert(tbl_node, tk.END, text=f"📋 {tbl}  ({rows:,})", values=("table", tbl), tags=("table",))

        # Views Section
        views = self.db.get_views()
        view_node = self.explorer_tree.insert(root_node, tk.END, text=f"📁 Views ({len(views)})", open=True, tags=("cat_view",))
        for v in views:
            self.explorer_tree.insert(view_node, tk.END, text=f"👁 {v}", values=("view", v), tags=("view",))

        # Indexes Section
        indexes = self.db.get_indexes()
        idx_node = self.explorer_tree.insert(root_node, tk.END, text=f"📁 Indexes ({len(indexes)})", open=False, tags=("cat_index",))
        for idx in indexes:
            self.explorer_tree.insert(idx_node, tk.END, text=f"⚡ {idx['name']}  ({idx.get('tbl_name', '')})", values=("index", idx["name"]), tags=("index",))

        # Triggers Section
        triggers = self.db.get_triggers()
        trig_node = self.explorer_tree.insert(root_node, tk.END, text=f"📁 Triggers ({len(triggers)})", open=False, tags=("cat_trigger",))
        for tr in triggers:
            self.explorer_tree.insert(trig_node, tk.END, text=f"🎷 {tr.get('name', '')}  ({tr.get('tbl_name', '')})", values=("trigger", tr.get("name", "")), tags=("trigger",))

    def _filter_explorer_tree(self):
        query = self.explorer_search_var.get().strip().lower()
        if not query:
            self._populate_explorer_tree()
            return

        self._populate_explorer_tree()
        for cat in self.explorer_tree.get_children(""):
            for section in self.explorer_tree.get_children(cat):
                has_match = False
                for item in self.explorer_tree.get_children(section):
                    item_text = self.explorer_tree.item(item, "text").lower()
                    if query in item_text:
                        has_match = True
                    else:
                        self.explorer_tree.detach(item)
                if has_match:
                    self.explorer_tree.item(section, open=True)

    def _on_tree_double_click(self, event):
        item = self.explorer_tree.focus()
        if not item:
            return
        vals = self.explorer_tree.item(item, "values")
        if not vals:
            return
        obj_type, obj_name = vals[0], vals[1]
        if obj_type == "table":
            self._open_table_in_grid(obj_name)
        elif obj_type == "view":
            self._open_table_in_grid(obj_name)

    def _show_tree_context_menu(self, event):
        item = self.explorer_tree.identify_row(event.y)
        if item:
            self.explorer_tree.selection_set(item)
            self.tree_menu.post(event.x_root, event.y_root)

    def _get_selected_tree_object(self):
        item = self.explorer_tree.focus()
        if not item:
            return None, None
        vals = self.explorer_tree.item(item, "values")
        if not vals:
            return None, None
        return vals[0], vals[1]

    def _open_table_in_grid(self, table_name):
        self.notebook.select(0)
        self.tab_grid.table_var.set(table_name)
        self.tab_grid.load_table_data(table_name)

    def _ctx_browse_data(self):
        obj_type, obj_name = self._get_selected_tree_object()
        if obj_name and obj_type in ("table", "view"):
            self._open_table_in_grid(obj_name)

    def _ctx_design_schema(self):
        obj_type, obj_name = self._get_selected_tree_object()
        if obj_name and obj_type == "table":
            self.notebook.select(2)
            self.tab_designer.tbl_name_var.set(f"{obj_name}_copy")

    def _ctx_query_table(self):
        obj_type, obj_name = self._get_selected_tree_object()
        if obj_name:
            self.notebook.select(1)
            query = f"SELECT * FROM `{obj_name}` LIMIT 100;\n"
            self.tab_sql.editor.delete("1.0", tk.END)
            self.tab_sql.editor.insert("1.0", query)
            self.tab_sql.run_query()

    def _ctx_count_table(self):
        obj_type, obj_name = self._get_selected_tree_object()
        if obj_name and obj_type in ("table", "view"):
            count = self.db.get_table_row_count(obj_name)
            messagebox.showinfo("Record Count", f"Table `{obj_name}` currently contains {count:,} records.")

    def _ctx_copy_name(self):
        obj_type, obj_name = self._get_selected_tree_object()
        if obj_name:
            self.clipboard_clear()
            self.clipboard_append(obj_name)
            self.set_status(f"Copied '{obj_name}' to clipboard.")

    def _ctx_drop_object(self):
        obj_type, obj_name = self._get_selected_tree_object()
        if not obj_name:
            return

        if not messagebox.askyesno("Confirm Drop", f"Are you sure you want to DROP {obj_type.upper()} `{obj_name}`?\nThis action cannot be undone."):
            return

        try:
            if obj_type == "table":
                self.db.execute_script(f"DROP TABLE `{obj_name}`;")
            elif obj_type == "view":
                self.db.execute_script(f"DROP VIEW `{obj_name}`;")
            elif obj_type == "index":
                self.db.execute_script(f"DROP INDEX `{obj_name}`;")
            elif obj_type == "trigger":
                self.db.execute_script(f"DROP TRIGGER `{obj_name}`;")

            self.refresh_all()
            self.set_status(f"Dropped {obj_type} `{obj_name}`")
            messagebox.showinfo("Success", f"✅ {obj_type.capitalize()} `{obj_name}` was dropped.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to drop {obj_type}:\n{e}")

    # ================= Callback & Tab Sync =================

    def _on_tab_changed(self, event=None):
        current_tab = self.notebook.index(self.notebook.select())
        if current_tab == 3:
            self.tab_er.render_diagram()
        elif current_tab == 4:
            self.tab_analytics.refresh_metrics()

    def _on_table_data_altered(self):
        stats = self.db.get_database_stats()
        tables = stats.get("tables", [])
        total_recs = stats.get("total_records", 0)
        self.info_lbl2.config(text=f"{len(tables)} tables, {total_recs:,} records")
        self._populate_explorer_tree()

    def _on_sql_executed(self, query_str, elapsed_ms):
        self.set_status("SQL Query executed successfully", elapsed_ms)
        upper_q = query_str.strip().upper()
        if any(upper_q.startswith(kw) for kw in ("CREATE", "DROP", "ALTER", "INSERT", "UPDATE", "DELETE", "VACUUM")):
            self.refresh_all()

    # ================= Tool Wrappers =================

    def _tool_integrity(self):
        self.notebook.select(4)
        self.tab_analytics.run_integrity_check()

    def _tool_fk_check(self):
        self.notebook.select(4)
        self.tab_analytics.run_fk_check()

    def _tool_vacuum(self):
        self.notebook.select(4)
        self.tab_analytics.run_vacuum()

    def _tool_analyze(self):
        self.notebook.select(4)
        self.tab_analytics.run_analyze()

    def _tool_reindex(self):
        self.notebook.select(4)
        self.tab_analytics.run_reindex()

    # ================= Theme & Dialogs =================

    def toggle_theme(self):
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        self.colors = get_theme(self.current_theme)

        self.configure(bg=self.colors["bg_app"])
        setup_custom_styles(self, self.current_theme)

        self.theme_btn.config(text="☀️ Light Mode" if self.current_theme == "light" else "🌙 Dark Mode")
        self.status_theme.config(text=f"Theme: {self.current_theme.capitalize()}", bg=self.colors["bg_surface"], fg=self.colors["subtext"])
        self.status_msg.config(bg=self.colors["bg_surface"], fg=self.colors["fg_primary"])
        self.status_version.config(bg=self.colors["bg_surface"], fg=self.colors["subtext"])
        self.status_benchmark.config(bg=self.colors["bg_surface"], fg=self.colors["accent"])

        self.info_panel.config(bg=self.colors["bg_surface"], highlightbackground=self.colors["border"])
        self.info_lbl1.config(bg=self.colors["bg_surface"], fg=self.colors["fg_primary"])
        self.info_lbl2.config(bg=self.colors["bg_surface"], fg=self.colors["subtext"])

        self.tab_grid.apply_theme(self.current_theme)
        self.tab_sql.apply_theme(self.current_theme)
        self.tab_designer.apply_theme(self.current_theme)
        self.tab_er.apply_theme(self.current_theme)
        self.tab_analytics.apply_theme(self.current_theme)

        self.set_status(f"Switched theme to {self.current_theme.capitalize()} Mode")

    def show_shortcuts_dialog(self):
        shortcuts = """
⌈️ Keyboard Shortcuts Guide:
------------------------------------------
  Ctrl + N : Create New Database
  Ctrl + O : Open Existing Database
  Ctrl + M : Open In-Memory Database
  Ctrl + E : Export SQL Database Dump
  Ctrl + T : Toggle Dark / Light Theme
  F5       : Refresh Schema Explorer & Tabs

Navigation Shortcuts:
  Ctrl + 1 : Switch to Data Grid Tab
  Ctrl + 2 : Switch to SQL Studio Tab
  Ctrl + 3 : Switch to Schema Designer Tab
  Ctrl + 4 : Switch to ER Diagram Tab
  Ctrl + 5 : Switch to Analytics & Diagnostics Tab

SQL Studio:
  Ctrl + Enter : Execute Query / Script
  Ctrl + F     : Find / Replace in SQL
"""
        messagebox.showinfo("Keyboard Shortcuts", shortcuts.strip())

    def show_sql_guide(self):
        guide = """
📖 SQLite SQL Quick Reference:
------------------------------------------
1. Querying:
   SELECT col1, col2 FROM table WHERE col1 = 'val' ORDER BY col1 DESC LIMIT 50;

2. Aggregations & Joins:
   SELECT d.name, COUNT(e.id), AVG(e.salary)
   FROM departments d
   JOIN employees e ON d.id = e.dept_id
   GROUP BY d.name
   HAVING COUNT(e.id) > 2;

3. Inserting Data:
   INSERT INTO table (col1, col2) VALUES ('Val1', 100);

4. Updating Data:
   UPDATE table SET col1 = 'NewVal' WHERE id = 1;

5. Deleting Data:
   DELETE FROM table WHERE id = 1;

6. Maintenance:
   PRAGMA integrity_check;
   PRAGMA foreign_key_check;
   VACUUM;
   ANALYZE;
"""
        messagebox.showinfo("SQL Syntax Guide", guide.strip())

    def show_about_dialog(self):
        about_text = f"""
DataForge DBMS Studio
Version: {self.VERSION}

A professional, feature-packed Desktop Database Management System (DBMS) GUI
built in pure Python & Tkinter.

Features:
  Interactive Paginated Data Grid with Typed CRUD Modals
  Multi-tab SQL Studio with Syntax Highlighting & Benchmarking
  Visual GUI Table & Constraint Schema Designer
  Interactive Canvas ER Diagram with Draggable Nodes & Pan/Zoom
  Real-time Storage Analytics, Charts, & Integrity Diagnostics
  Preloaded Templates (University, E-Commerce, Hospital)

© 2026 DataForge Studio. Built with standard Python library.
"""
        messagebox.showinfo("About DataForge DBMS Studio", about_text.strip())


def main():
    app = DataForgeApp()
    app.mainloop()


if __name__ == "__main__":
    main()
