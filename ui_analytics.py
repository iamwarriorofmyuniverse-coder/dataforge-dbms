"""
DataForge DBMS Studio - Database Analytics and Diagnostics Module
Provides storage metrics, table record distribution visualization,
integrity checks, foreign key checks, and database maintenance operations.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import time
from datetime import datetime
from theme import get_theme, THEMES


class AnalyticsTab(ttk.Frame):
    """Analytics and Diagnostics Dashboard Tab"""

    def __init__(self, parent, db_manager, theme_name="dark"):
        super().__init__(parent)
        self.db = db_manager
        self.theme_name = theme_name
        self.colors = get_theme(theme_name)

        self._setup_ui()

    def _setup_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # Header toolbar
        header_frame = ttk.Frame(self, style="Surface.TFrame", padding=12)
        header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        header_frame.columnconfigure(0, weight=1)

        title_lbl = ttk.Label(
            header_frame,
            text="📊  Database Analytics and Health Diagnostics",
            font=("Segoe UI", 13, "bold"),
            foreground=self.colors["accent"]
        )
        title_lbl.grid(row=0, column=0, sticky="w")

        btn_box = ttk.Frame(header_frame, style="Surface.TFrame")
        btn_box.grid(row=0, column=1, sticky="e")

        self.last_refresh_lbl = ttk.Label(
            btn_box,
            text="Last updated: --",
            font=("Segoe UI", 8),
            foreground=self.colors["subtext"]
        )
        self.last_refresh_lbl.pack(side=tk.LEFT, padx=10)

        refresh_btn = ttk.Button(
            btn_box,
            text="🔄 Refresh Metrics",
            style="Accent.TButton",
            command=self.refresh_metrics
        )
        refresh_btn.pack(side=tk.LEFT, padx=3)

        export_report_btn = ttk.Button(
            btn_box,
            text="📑 Export Diagnostic Report",
            command=self.export_diagnostic_report
        )
        export_report_btn.pack(side=tk.LEFT, padx=3)

        # Main Paned content
        content_paned = ttk.PanedWindow(self, orient=tk.VERTICAL)
        content_paned.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)

        # Top section: Metric Cards
        top_frame = ttk.Frame(content_paned, style="TFrame")
        content_paned.add(top_frame, weight=1)

        top_frame.columnconfigure(0, weight=1)
        top_frame.rowconfigure(1, weight=1)

        # Metric Cards Container
        cards_frame = ttk.Frame(top_frame, style="TFrame")
        cards_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        for col in range(6):
            cards_frame.columnconfigure(col, weight=1)

        self.cards = {}
        metric_configs = [
            ("tables", "📋 Tables", "0", self.colors["accent"]),
            ("views", "👁 Views", "0", self.colors["accent_secondary"]),
            ("indexes", "⚡ Indexes", "0", self.colors["cyan"]),
            ("triggers", "🎷 Triggers", "0", self.colors["warning"]),
            ("records", "📊 Total Records", "0", self.colors["success"]),
            ("db_size", "💾 DB Size", "0 KB", self.colors["magenta"]),
        ]

        for col_idx, (key, title, default_val, color) in enumerate(metric_configs):
            card = self._create_metric_card(cards_frame, title, default_val, color)
            card.grid(row=0, column=col_idx, padx=4, sticky="nsew")
            self.cards[key] = card

        # Middle split: Visual Distribution Chart (Left) + Diagnostics and Maintenance (Right)
        mid_paned = ttk.PanedWindow(top_frame, orient=tk.HORIZONTAL)
        mid_paned.grid(row=1, column=0, sticky="nsew")

        # Left: Chart Frame
        chart_frame = ttk.LabelFrame(mid_paned, text=" 📊 Table Record Distribution ", padding=10)
        mid_paned.add(chart_frame, weight=3)

        chart_frame.columnconfigure(0, weight=1)
        chart_frame.rowconfigure(0, weight=1)

        self.chart_canvas = tk.Canvas(
            chart_frame,
            bg=self.colors["bg_surface"],
            highlightthickness=0
        )
        self.chart_canvas.grid(row=0, column=0, sticky="nsew")
        self.chart_canvas.bind("<Configure>", lambda e: self._draw_chart())

        # Right: Maintenance & Operations
        maint_frame = ttk.LabelFrame(mid_paned, text=" 🛠 Database Health and Maintenance ", padding=10)
        mid_paned.add(maint_frame, weight=2)

        maint_frame.columnconfigure(0, weight=1)

        # Health quick actions
        ttk.Label(
            maint_frame,
            text="Integrity and Validation",
            font=("Segoe UI", 9, "bold"),
            foreground=self.colors["accent"]
        ).pack(anchor="w", pady=(0, 4))

        action_grid1 = ttk.Frame(maint_frame)
        action_grid1.pack(fill=tk.X, pady=(0, 10))
        action_grid1.columnconfigure(0, weight=1)
        action_grid1.columnconfigure(1, weight=1)

        ttk.Button(
            action_grid1,
            text="🛡 Integrity Check",
            command=self.run_integrity_check
        ).grid(row=0, column=0, padx=2, pady=2, sticky="ew")

        ttk.Button(
            action_grid1,
            text="🔗 FK Constraint Check",
            command=self.run_fk_check
        ).grid(row=0, column=1, padx=2, pady=2, sticky="ew")

        ttk.Separator(maint_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=6)

        ttk.Label(
            maint_frame,
            text="Optimization and Storage",
            font=("Segoe UI", 9, "bold"),
            foreground=self.colors["accent"]
        ).pack(anchor="w", pady=(0, 4))

        action_grid2 = ttk.Frame(maint_frame)
        action_grid2.pack(fill=tk.X, pady=(0, 10))
        action_grid2.columnconfigure(0, weight=1)
        action_grid2.columnconfigure(1, weight=1)

        ttk.Button(
            action_grid2,
            text="🧹 VACUUM (Defrag)",
            command=self.run_vacuum
        ).grid(row=0, column=0, padx=2, pady=2, sticky="ew")

        ttk.Button(
            action_grid2,
            text="📈 ANALYZE (Stats)",
            command=self.run_analyze
        ).grid(row=0, column=1, padx=2, pady=2, sticky="ew")

        ttk.Button(
            action_grid2,
            text="⚡ REINDEX (Rebuild)",
            command=self.run_reindex
        ).grid(row=1, column=0, padx=2, pady=2, sticky="ew")

        ttk.Button(
            action_grid2,
            text="💾 WAL Checkpoint",
            command=self.run_checkpoint
        ).grid(row=1, column=1, padx=2, pady=2, sticky="ew")

        # Diagnostics Log Section (Bottom Paned)
        log_frame = ttk.LabelFrame(content_paned, text=" 📜 Diagnostics and Execution Log ", padding=8)
        content_paned.add(log_frame, weight=1)

        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)

        self.log_text = tk.Text(
            log_frame,
            wrap=tk.WORD,
            bg=self.colors["bg_surface"],
            fg=self.colors["fg_primary"],
            insertbackground=self.colors["accent"],
            font=("Consolas", 9),
            height=6,
            relief=tk.FLAT,
            padx=8,
            pady=8
        )
        self.log_text.grid(row=0, column=0, sticky="nsew")

        log_sb = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        log_sb.grid(row=0, column=1, sticky="ns")
        self.log_text.config(yscrollcommand=log_sb.set)

        # Log Text Tags
        self.log_text.tag_config("SUCCESS", foreground=self.colors["success"], font=("Consolas", 9, "bold"))
        self.log_text.tag_config("WARNING", foreground=self.colors["warning"], font=("Consolas", 9, "bold"))
        self.log_text.tag_config("ERROR", foreground=self.colors["error"], font=("Consolas", 9, "bold"))
        self.log_text.tag_config("INFO", foreground=self.colors["cyan"], font=("Consolas", 9, "bold"))
        self.log_text.tag_config("TIME", foreground=self.colors["subtext"])

        log_btn_bar = ttk.Frame(log_frame)
        log_btn_bar.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(4, 0))

        ttk.Button(
            log_btn_bar,
            text="Clear Log",
            style="Small.TButton",
            command=self.clear_log
        ).pack(side=tk.RIGHT)

        self._cached_table_stats = []

    def _create_metric_card(self, parent, title, value, color_accent):
        card = tk.Frame(
            parent,
            bg=self.colors["bg_surface"],
            highlightbackground=self.colors["border"],
            highlightthickness=1,
            padx=10,
            pady=8
        )
        card.columnconfigure(0, weight=1)

        title_lbl = tk.Label(
            card,
            text=title,
            bg=self.colors["bg_surface"],
            fg=self.colors["subtext"],
            font=("Segoe UI", 8, "bold"),
            anchor="w"
        )
        title_lbl.pack(anchor="w")

        val_lbl = tk.Label(
            card,
            text=value,
            bg=self.colors["bg_surface"],
            fg=color_accent,
            font=("Segoe UI", 15, "bold"),
            anchor="w"
        )
        val_lbl.pack(anchor="w", pady=(2, 0))

        card._val_lbl = val_lbl
        return card

    def log_message(self, level, message):
        """Append a timestamped message to the diagnostics log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] ", "TIME")
        self.log_text.insert(tk.END, f"[{level}] ", level)
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)

    def clear_log(self):
        self.log_text.delete("1.0", tk.END)

    def refresh_metrics(self):
        """Introspect database and update all dashboard metrics"""
        if not self.db.is_connected:
            self._reset_cards()
            return

        try:
            stats = self.db.get_database_stats()
            self._cached_table_stats = stats.get("tables", [])

            num_tables = len(self._cached_table_stats)
            num_views = len(self.db.get_views())
            num_indexes = len(self.db.get_indexes())
            num_triggers = len(self.db.get_triggers())
            total_records = stats.get("total_records", 0)

            db_size_bytes = stats.get("db_size_bytes", 0)
            if db_size_bytes < 1024:
                size_str = f"{db_size_bytes} B"
            elif db_size_bytes < 1024 * 1024:
                size_str = f"{db_size_bytes / 1024:.1f} KB"
            else:
                size_str = f"{db_size_bytes / (1024 * 1024):.2f} MB"

            page_count = stats.get("page_count", 0)
            page_size = stats.get("page_size", 4096)

            self.cards["tables"]._val_lbl.config(text=str(num_tables))
            self.cards["views"]._val_lbl.config(text=str(num_views))
            self.cards["indexes"]._val_lbl.config(text=str(num_indexes))
            self.cards["triggers"]._val_lbl.config(text=str(num_triggers))
            self.cards["records"]._val_lbl.config(text=f"{total_records:,}")
            self.cards["db_size"]._val_lbl.config(text=size_str)

            now_str = datetime.now().strftime("%I:%M:%S %p")
            self.last_refresh_lbl.config(text=f"Last updated: {now_str}")

            self._draw_chart()
            self.log_message("INFO", f"Metrics updated: {num_tables} tables, {total_records} records, {size_str} total size ({page_count} pages @ {page_size}B).")

        except Exception as e:
            self.log_message("ERROR", f"Failed to refresh metrics: {e}")

    def _reset_cards(self):
        for k in self.cards:
            self.cards[k]._val_lbl.config(text="--")
        self.chart_canvas.delete("all")
        self.last_refresh_lbl.config(text="Disconnected")

    def _draw_chart(self):
        """Draw horizontal bar chart of record count per table"""
        self.chart_canvas.delete("all")
        width = self.chart_canvas.winfo_width()
        height = self.chart_canvas.winfo_height()

        if width < 50 or height < 50 or not self._cached_table_stats:
            self.chart_canvas.create_text(
                width / 2, height / 2,
                text="No table data available\n(Load a database or click Refresh)",
                fill=self.colors["subtext"],
                font=("Segoe UI", 10),
                justify=tk.CENTER
            )
            return

        tables = self._cached_table_stats
        num_tables = len(tables)
        max_rows = max([t["rows"] for t in tables] + [1])

        bar_colors = [
            self.colors["accent"],
            self.colors["accent_secondary"],
            self.colors["cyan"],
            self.colors["success"],
            self.colors["warning"],
            self.colors["magenta"],
        ]

        left_margin = 130
        right_margin = 80
        top_margin = 25
        bottom_margin = 25

        available_width = max(50, width - left_margin - right_margin)
        available_height = max(50, height - top_margin - bottom_margin)

        bar_slot_height = available_height / num_tables
        bar_height = min(24, bar_slot_height * 0.65)

        for i, tbl_info in enumerate(tables):
            name = tbl_info["name"]
            rows = tbl_info["rows"]
            ratio = rows / max_rows if max_rows > 0 else 0
            bar_w = max(4, ratio * available_width)

            center_y = top_margin + (i * bar_slot_height) + (bar_slot_height / 2)
            y1 = center_y - (bar_height / 2)
            y2 = center_y + (bar_height / 2)
            x1 = left_margin
            x2 = left_margin + bar_w

            color = bar_colors[i % len(bar_colors)]

            display_name = name if len(name) <= 14 else name[:12] + ".."
            self.chart_canvas.create_text(
                left_margin - 10, center_y,
                text=display_name,
                fill=self.colors["fg_primary"],
                font=("Segoe UI", 8, "bold"),
                anchor="e"
            )

            self.chart_canvas.create_rectangle(
                x1, y1, left_margin + available_width, y2,
                fill=self.colors["bg_input"],
                outline=""
            )

            self.chart_canvas.create_rectangle(
                x1, y1, x2, y2,
                fill=color,
                outline="",
                tags=(f"bar_{i}", "bar")
            )

            self.chart_canvas.create_text(
                x2 + 8, center_y,
                text=f"{rows:,} rows",
                fill=self.colors["subtext"],
                font=("Segoe UI", 8),
                anchor="w"
            )

    # ================= Maintenance Operations =================

    def run_integrity_check(self):
        if not self.db.is_connected:
            messagebox.showwarning("Warning", "No database connected.")
            return

        self.log_message("INFO", "Running PRAGMA integrity_check...")
        start_t = time.time()
        res = self.db.integrity_check()
        elapsed = (time.time() - start_t) * 1000

        if res.get("status") == "ok":
            msg = f"Integrity Check PASSED in {elapsed:.1f} ms. No corruption detected."
            self.log_message("SUCCESS", msg)
            messagebox.showinfo("Integrity Check", f"✅ {msg}")
        else:
            errors = res.get("errors", [])
            err_msg = "\n".join(errors)
            self.log_message("ERROR", f"Integrity Check FAILED: {err_msg}")
            messagebox.showerror("Integrity Check Failed", f"❌ Issues detected:\n{err_msg}")

    def run_fk_check(self):
        if not self.db.is_connected:
            messagebox.showwarning("Warning", "No database connected.")
            return

        self.log_message("INFO", "Running PRAGMA foreign_key_check...")
        res = self.db.foreign_key_check()

        if res.get("status") == "ok":
            self.log_message("SUCCESS", "Foreign Key Check PASSED. All FK constraints valid.")
            messagebox.showinfo("FK Check", "✅ All Foreign Key constraints are intact and valid!")
        else:
            violations = res.get("violations", [])
            msg = f"Found {len(violations)} foreign key violations."
            self.log_message("WARNING", msg)
            details = "\n".join([f"Table: {v.get('table')}, RowID: {v.get('rowid')}, Target: {v.get('target_table')}" for v in violations[:10]])
            messagebox.showwarning("FK Check", f"⚠ {msg}\n\n{details}")

    def run_vacuum(self):
        if not self.db.is_connected:
            messagebox.showwarning("Warning", "No database connected.")
            return

        if not messagebox.askyesno("Confirm VACUUM", "VACUUM will rebuild the entire database file to reclaim unused space and defragment.\nProceed?"):
            return

        self.log_message("INFO", "Executing VACUUM maintenance...")
        start_t = time.time()
        success, msg = self.db.vacuum()
        elapsed = (time.time() - start_t) * 1000

        if success:
            self.log_message("SUCCESS", f"VACUUM completed successfully in {elapsed:.1f} ms.")
            self.refresh_metrics()
            messagebox.showinfo("VACUUM", f"✅ VACUUM finished in {elapsed:.1f} ms.\nStorage optimized!")
        else:
            self.log_message("ERROR", f"VACUUM failed: {msg}")
            messagebox.showerror("VACUUM Failed", msg)

    def run_analyze(self):
        if not self.db.is_connected:
            messagebox.showwarning("Warning", "No database connected.")
            return

        self.log_message("INFO", "Executing ANALYZE to refresh query optimizer statistics...")
        start_t = time.time()
        success, msg = self.db.analyze()
        elapsed = (time.time() - start_t) * 1000

        if success:
            self.log_message("SUCCESS", f"ANALYZE completed in {elapsed:.1f} ms. Query planner stats updated.")
            self.refresh_metrics()
            messagebox.showinfo("ANALYZE", f"✅ Query planner statistics updated in {elapsed:.1f} ms.")
        else:
            self.log_message("ERROR", f"ANALYZE failed: {msg}")
            messagebox.showerror("ANALYZE Failed", msg)

    def run_reindex(self):
        if not self.db.is_connected:
            messagebox.showwarning("Warning", "No database connected.")
            return

        self.log_message("INFO", "Executing REINDEX to rebuild all database indexes...")
        start_t = time.time()
        success, msg = self.db.reindex()
        elapsed = (time.time() - start_t) * 1000

        if success:
            self.log_message("SUCCESS", f"REINDEX completed in {elapsed:.1f} ms. Indexes rebuilt.")
            self.refresh_metrics()
            messagebox.showinfo("REINDEX", f"✅ All indexes rebuilt successfully in {elapsed:.1f} ms.")
        else:
            self.log_message("ERROR", f"REINDEX failed: {msg}")
            messagebox.showerror("REINDEX Failed", msg)

    def run_checkpoint(self):
        if not self.db.is_connected:
            messagebox.showwarning("Warning", "No database connected.")
            return

        self.log_message("INFO", "Executing WAL checkpoint (PRAGMA wal_checkpoint(TRUNCATE))...")
        try:
            res = self.db.execute_query("PRAGMA wal_checkpoint(TRUNCATE);")
            self.log_message("SUCCESS", "WAL checkpoint completed.")
            self.refresh_metrics()
            messagebox.showinfo("Checkpoint", "✅ WAL checkpoint executed successfully.")
        except Exception as e:
            self.log_message("ERROR", f"Checkpoint failed: {e}")
            messagebox.showerror("Checkpoint Failed", str(e))

    def export_diagnostic_report(self):
        """Export comprehensive diagnostic markdown/text report"""
        if not self.db.is_connected:
            messagebox.showwarning("Warning", "No database connected.")
            return

        file_path = filedialog.asksaveasfilename(
            title="Export Diagnostic Report",
            defaultextension=".md",
            filetypes=[("Markdown (*.md)", "*.md"), ("Text Files (*.txt)", "*.txt"), ("All Files", "*.*")]
        )
        if not file_path:
            return

        try:
            stats = self.db.get_database_stats()
            tables = stats.get("tables", [])
            views = self.db.get_views()
            indexes = self.db.get_indexes()
            triggers = self.db.get_triggers()
            integ = self.db.integrity_check()
            fk_res = self.db.foreign_key_check()

            report = [
                f"# DataForge DBMS Studio - Diagnostic Report",
                f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                f"Database: `{self.db.db_path}`",
                "",
                "## 1. Storage and Size Summary",
                f"- **Total Tables:** {len(tables)}",
                f"- **Total Views:** {len(views)}",
                f"- **Total Indexes:** {len(indexes)}",
                f"- **Total Triggers:** {len(triggers)}",
                f"- **Total Records:** {stats.get('total_records', 0):,}",
                f"- **Database Size:** {stats.get('db_size_bytes', 0):,} bytes",
                f"- **Page Count:** {stats.get('page_count', 0)} (Page size: {stats.get('page_size', 4096)} bytes)",
                "",
                "## 2. Table Record Breakdown",
                "| Table Name | Record Count |",
                "| :--- | :--- |"
            ]

            for t in tables:
                report.append(f"| `{t['name']}` | {t['rows']:,} |")

            report.extend([
                "",
                "## 3. Database Health and Integrity",
                f"- **Integrity Status:** `{integ.get('status', 'unknown')}`",
                f"- **FK Constraints Status:** `{fk_res.get('status', 'unknown')}`",
                "",
                "## 4. Diagnostics Log",
                "```",
                self.log_text.get("1.0", tk.END).strip(),
                "```"
            ])

            with open(file_path, "w", encoding="utf-8") as f:
                f.write("\n".join(report))

            self.log_message("SUCCESS", f"Diagnostic report exported to {file_path}")
            messagebox.showinfo("Export Successful", f"✅ Diagnostic report saved to:\n{file_path}")

        except Exception as e:
            self.log_message("ERROR", f"Failed to export report: {e}")
            messagebox.showerror("Export Failed", str(e))

    def apply_theme(self, theme_name):
        """Update colors dynamically when theme changes"""
        self.theme_name = theme_name
        self.colors = get_theme(theme_name)

        self.log_text.config(
            bg=self.colors["bg_surface"],
            fg=self.colors["fg_primary"],
            insertbackground=self.colors["accent"]
        )
        self.log_text.tag_config("SUCCESS", foreground=self.colors["success"])
        self.log_text.tag_config("WARNING", foreground=self.colors["warning"])
        self.log_text.tag_config("ERROR", foreground=self.colors["error"])
        self.log_text.tag_config("INFO", foreground=self.colors["cyan"])
        self.log_text.tag_config("TIME", foreground=self.colors["subtext"])

        for card in self.cards.values():
            card.config(bg=self.colors["bg_surface"], highlightbackground=self.colors["border"])
            for child in card.winfo_children():
                if isinstance(child, tk.Label):
                    child.config(bg=self.colors["bg_surface"])

        self.chart_canvas.config(bg=self.colors["bg_surface"])
        self._draw_chart()
