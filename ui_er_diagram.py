# -*- coding: utf-8 -*-
"""
Interactive Entity-Relationship (ER) Diagram Visualizer
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import math
from theme import FONTS, get_theme

CARD_WIDTH = 220
HEADER_HEIGHT = 32
ROW_HEIGHT = 20
PADDING = 8

class ERDiagram(ttk.Frame):
    def __init__(self, parent, db_manager, theme_name='dark', on_table_selected=None, on_table_selected_callback=None, **kwargs):
        super().__init__(parent)
        self.db = db_manager
        if callable(theme_name):
            on_table_selected = theme_name
            theme_name = 'dark'
        self.on_table_selected = on_table_selected or on_table_selected_callback
        self.theme_name = theme_name if isinstance(theme_name, str) else 'dark'

        self.nodes = {}  # table_name -> {'x', 'y', 'w', 'h', 'cols', 'rows', 'tag'}
        self.edges = []  # [{'from_table', 'from_col', 'to_table', 'to_col'}]
        self.zoom_level = 1.0
        self._drag_data = {'x': 0, 'y': 0, 'item': None, 'node': None}

        self._build_ui()
        self.refresh_diagram()

    def _build_ui(self):
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, padx=12, pady=(10, 6))

        title = ttk.Label(toolbar, text="Entity-Relationship (ER) Schema Diagram", font=FONTS['heading'])
        title.pack(side=tk.LEFT)

        btn_frame = ttk.Frame(toolbar)
        btn_frame.pack(side=tk.RIGHT)

        self.btn_refresh = ttk.Button(btn_frame, text="⟳ Refresh", command=self.refresh_diagram)
        self.btn_refresh.pack(side=tk.LEFT, padx=3)

        self.btn_layout = ttk.Button(btn_frame, text="⚱ Auto Arrange", command=self.auto_arrange)
        self.btn_layout.pack(side=tk.LEFT, padx=3)

        self.btn_zin = ttk.Button(btn_frame, text="+", width=3, command=lambda: self._apply_zoom(1.15))
        self.btn_zin.pack(side=tk.LEFT, padx=2)

        self.btn_zout = ttk.Button(btn_frame, text="-", width=3, command=lambda: self._apply_zoom(0.85))
        self.btn_zout.pack(side=tk.LEFT, padx=2)

        self.btn_fit = ttk.Button(btn_frame, text="100%", command=self.reset_view)
        self.btn_fit.pack(side=tk.LEFT, padx=3)

        self.btn_export = ttk.Button(btn_frame, text="💾 Export PS", command=self.export_diagram)
        self.btn_export.pack(side=tk.LEFT, padx=3)

        # Canvas Container
        canvas_cont = ttk.Frame(self)
        canvas_cont.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 10))

        self.canvas = tk.Canvas(canvas_cont, bg="#1e1e2e", highlightthickness=0)
        sb_v = ttk.Scrollbar(canvas_cont, orient=tk.VERTICAL, command=self.canvas.yview)
        sb_h = ttk.Scrollbar(canvas_cont, orient=tk.HORIZONTAL, command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=sb_v.set, xscrollcommand=sb_h.set)

        self.canvas.grid(row=0, column=0, sticky='nsew')
        sb_v.grid(row=0, column=1, sticky='ns')
        sb_h.grid(row=1, column=0, sticky='ew')
        canvas_cont.rowconfigure(0, weight=1)
        canvas_cont.columnconfigure(0, weight=1)

        # Bind events for pan & zoom
        self.canvas.bind('<MouseWheel>', self._on_mousewheel)
        self.canvas.bind('<Button-4>', lambda e: self._apply_zoom(1.1, e.x, e.y))
        self.canvas.bind('<Button-5>', lambda e: self._apply_zoom(0.9, e.x, e.y))
        self.canvas.bind('<Button-2>', lambda e: self.canvas.scan_mark(e.x, e.y))
        self.canvas.bind('<B2-Motion>', lambda e: self.canvas.scan_dragto(e.x, e.y, gain=1))
        self.canvas.bind('<Button-3>', lambda e: self.canvas.scan_mark(e.x, e.y))
        self.canvas.bind('<B3-Motion>', lambda e: self.canvas.scan_dragto(e.x, e.y, gain=1))

    def refresh_diagram(self):
        self.canvas.delete("all")
        self.nodes.clear()
        self.edges.clear()

        tables = self.db.get_tables()
        if not tables:
            theme = get_theme(self.theme_name)
            self.canvas.create_text(
                400, 250,
                text="No tables found in database.\nCreate tables using Schema Designer or load a Sample Database.",
                fill=theme.get('text_muted', theme.get('subtext', '#a6adc8')),
                font=FONTS['subheading'],
                justify=tk.CENTER
            )
            return

        # Build node data
        stats = self.db.get_table_stats()
        row_counts = {s['name']: s['rows'] for s in stats}
        schema_rels = self.db.get_schema_relationships()

        fk_map = {}  # (table, col) -> true
        fks = schema_rels.get('foreign_keys', schema_rels.get('edges', []))
        for r in fks:
            from_col = r.get('from_col', r.get('from_column'))
            to_col = r.get('to_col', r.get('to_column'))
            edge_entry = {
                'from_table': r.get('from_table'),
                'from_col': from_col,
                'to_table': r.get('to_table'),
                'to_col': to_col
            }
            fk_map[(r['from_table'], from_col)] = True
            self.edges.append(edge_entry)

        # Calculate grid layout coordinates
        cols_per_row = max(1, math.ceil(math.sqrt(len(tables))) + 1)
        x_spacing = 300
        y_spacing = 260
        start_x = 50
        start_y = 50

        for i, tbl in enumerate(tables):
            columns = self.db.get_table_columns(tbl)
            height = HEADER_HEIGHT + (len(columns) * ROW_HEIGHT) + (PADDING * 2)

            grid_r = i // cols_per_row
            grid_c = i % cols_per_row

            pos_x = start_x + (grid_c * x_spacing)
            pos_y = start_y + (grid_r * y_spacing)

            self.nodes[tbl] = {
                'x': pos_x,
                'y': pos_y,
                'w': CARD_WIDTH,
                'h': height,
                'cols': columns,
                'rows': row_counts.get(tbl, 0),
                'tag': f"node_{tbl}"
            }

        self._draw_all()

    def _draw_all(self):
        self.canvas.delete("all")
        theme = get_theme(self.theme_name)
        colors = theme if isinstance(theme, dict) else getattr(theme, 'colors', theme)

        # Draw Connector Edges first (so they appear under cards)
        self._draw_edges(colors)

        # Draw Table Cards
        for tbl_name, node in self.nodes.items():
            self._draw_table_node(tbl_name, node, colors)

        # Update scroll region
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _draw_table_node(self, tbl_name, node, colors):
        x, y, w, h = node['x'], node['y'], node['w'], node['h']
        tag = node['tag']

        # Card Shadow / Bounding Box
        self.canvas.create_rectangle(
            x+2, y+2, x+w+2, y+h+2,
            fill="#11111b" if self.theme_name == 'dark' else "#dce0e8",
            outline="", tags=(tag, "shadow")
        )

        # Main Card Body
        self.canvas.create_rectangle(
            x, y, x+w, y+h,
            fill=colors.get('bg_surface', colors.get('bg_card', '#24273a')),
            outline=colors.get('border', '#45475a'),
            width=1,
            tags=(tag, "card_body", f"card_{tbl_name}")
        )

        # Header Bar
        hdr_color = colors.get('bg_header', colors.get('bg_sidebar', '#181825'))
        self.canvas.create_rectangle(
            x, y, x+w, y+HEADER_HEIGHT,
            fill=hdr_color,
            outline=colors.get('border', '#45475a'),
            width=1,
            tags=(tag, "header", f"hdr_{tbl_name}")
        )

        # Table Icon & Name
        self.canvas.create_text(
            x + 10, y + (HEADER_HEIGHT // 2),
            text=f"📋 {tbl_name}",
            fill=colors['accent'],
            font=FONTS['subheading'],
            anchor=tk.W,
            tags=(tag, "header_text")
        )

        # Row Count Pill Badge
        row_str = f"{node['rows']} r"
        self.canvas.create_text(
            x + w - 10, y + (HEADER_HEIGHT // 2),
            text=row_str,
            fill=colors['text_muted'],
            font=FONTS['caption'],
            anchor=tk.E,
            tags=(tag, "header_text")
        )

        # Column Listing
        cur_y = y + HEADER_HEIGHT + PADDING
        for col in node['cols']:
            c_name = col['name']
            c_type = col['type']
            is_pk = bool(col.get('pk'))
            is_fk = any(e['from_table'] == tbl_name and e['from_col'] == c_name for e in self.edges)

            # Badge (PK or FK)
            badge_x = x + 10
            if is_pk:
                self.canvas.create_text(badge_x, cur_y, text="PK", fill=colors.get('warning', '#f9e2af'), font=FONTS['code_small'], anchor=tk.W, tags=(tag,))
                badge_x += 22
            elif is_fk:
                self.canvas.create_text(badge_x, cur_y, text="FK", fill=colors.get('info', colors.get('accent', '#89b4fa')), font=FONTS['code_small'], anchor=tk.W, tags=(tag,))
                badge_x += 22
            else:
                self.canvas.create_text(badge_x, cur_y, text="  ", fill=colors.get('text_muted', '#a6adc8'), font=FONTS['code_small'], anchor=tk.W, tags=(tag,))
                badge_x += 22

            # Column Name
            fg_col = colors.get('text', colors.get('fg_primary', '#cdd6f4')) if not is_pk else colors.get('warning', '#f9e2af')
            self.canvas.create_text(
                badge_x, cur_y,
                text=c_name,
                fill=fg_col,
                font=FONTS['code_small'],
                anchor=tk.W,
                tags=(tag, "column_text")
            )

            # Column Type
            self.canvas.create_text(
                x + w - 10, cur_y,
                text=c_type.lower(),
                fill=colors.get('text_muted', '#a6adc8'),
                font=FONTS['caption'],
                anchor=tk.E,
                tags=(tag, "column_type")
            )

            cur_y += ROW_HEIGHT

        # Bind drag events to this table node
        self.canvas.tag_bind(tag, '<Button-1>', lambda e, t=tbl_name: self._on_node_press(e, t))
        self.canvas.tag_bind(tag, '<B1-Motion>', self._on_node_drag)
        self.canvas.tag_bind(tag, '<ButtonRelease-1>', self._on_node_release)

    def _draw_edges(self, colors):
        for edge in self.edges:
            src_tbl = edge['from_table']
            src_col = edge['from_col']
            dst_tbl = edge['to_table']
            dst_col = edge['to_col']

            if src_tbl not in self.nodes or dst_tbl not in self.nodes:
                continue

            n1 = self.nodes[src_tbl]
            n2 = self.nodes[dst_tbl]

            # Find Y ofset for specific columns
            src_col_idx = next((i for i, c in enumerate(n1['cols']) if c['name'] == src_col), 0)
            dst_col_idx = next((i for i, c in enumerate(n2['cols']) if c['name'] == dst_col), 0)

            y1 = n1['y'] + HEADER_HEIGHT + PADDING + (src_col_idx * ROW_HEIGHT) + (ROW_HEIGHT // 2)
            y2 = n2['y'] + HEADER_HEIGHT + PADDING + (dst_col_idx * ROW_HEIGHT) + (ROW_HEIGHT // 2)

            # Determine whether to exit from left or right side
            if n1['x'] + n1['w'] < n2['x']:
                x1 = n1['x'] + n1['w']
                x2 = n2['x']
                cx1 = x1 + 40
                cx2 = x2 - 40
            elif n1['x'] > n2['x'] + n2['w']:
                x1 = n1['x']
                x2 = n2['x'] + n2['w']
                cx1 = x1 - 40
                cx2 = x2 + 40
            else:
                x1 = n1['x'] + n1['w']
                x2 = n2['x'] + n2['w']
                cx1 = x1 + 40
                cx2 = x2 + 40

            # Draw smooth Bezier connector
            line_col = colors['accent']
            self.canvas.create_line(
                x1, y1, cx1, y1, cx2, y2, x2, y2,
                smooth=True,
                width=2,
                fill=line_col,
                arrow=tk.LAST,
                arrowshape=(10, 12, 5),
                tags=("edge", f"edge_{src_tbl}", f"edge_{dst_tbl}")
            )

            # Connection Dot at source
            self.canvas.create_oval(
                x1-3, y1-3, x1+3, y1+3,
                fill=line_col, outline="",
                tags=("edge", f"edge_{src_tbl}")
            )

    def _on_node_press(self, event, tbl_name):
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)
        self._drag_data = {
            'x': canvas_x,
            'y': canvas_y,
            'table': tbl_name
        }
        # Raise this node to top
        tag = self.nodes[tbl_name]['tag']
        self.canvas.tag_raise(tag)

    def _on_node_drag(self, event):
        tbl_name = self._drag_data.get('table')
        if not tbl_name or tbl_name not in self.nodes:
            return

        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)

        dx = canvas_x - self._drag_data['x']
        dy = canvas_y - self._drag_data['y']

        self.nodes[tbl_name]['x'] += dx
        self.nodes[tbl_name]['y'] += dy

        tag = self.nodes[tbl_name]['tag']
        self.canvas.move(tag, dx, dy)

        self._drag_data['x'] = canvas_x
        self._drag_data['y'] = canvas_y

        # Redraw affected connection lines
        self.canvas.delete("edge")
        theme = get_theme(self.theme_name)
        self._draw_edges(theme.colors)
        self.canvas.tag_lower("edge")
        self.canvas.tag_lower("shadow")

    def _on_node_release(self, event):
        self._drag_data = {'x': 0, 'y': 0, 'table': None}
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_mousewheel(self, event):
        if event.delta > 0:
            self._apply_zoom(1.1, event.x, event.y)
        else:
            self._apply_zoom(0.9, event.x, event.y)

    def _apply_zoom(self, factor, center_x=None, center_y=None):
        new_zoom = self.zoom_level * factor
        if new_zoom < 0.3 or new_zoom > 3.0:
            return

        if center_x is None:
            center_x = self.canvas.winfo_width() // 2
            center_y = self.canvas.winfo_height() // 2

        cx = self.canvas.canvasx(center_x)
        cy = self.canvas.canvasy(center_y)

        self.canvas.scale("all", cx, cy, factor, factor)
        self.zoom_level = new_zoom

        # Scale node stored coords
        for n in self.nodes.values():
            n['x'] = cx + (n['x'] - cx) * factor
            n['y'] = cy + (n['y'] - cy) * factor
            n['w'] *= factor
            n['h'] *= factor

        self.btn_fit.configure(text=f"{int(self.zoom_level * 100)}%")
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def reset_view(self):
        self.zoom_level = 1.0
        self.btn_fit.configure(text="100%")
        self.refresh_diagram()

    def auto_arrange(self):
        tables = list(self.nodes.keys())
        if not tables:
            return

        num = len(tables)
        if num <= 5:
            # Circular arrangement for small schemas
            center_x, center_y = 380, 260
            radius = 200
            for i, tbl in enumerate(tables):
                angle = (2 * math.pi * i) / num
                self.nodes[tbl]['x'] = center_x + int(radius * math.cos(angle)) - (CARD_WIDTH // 2)
                self.nodes[tbl]['y'] = center_y + int(radius * math.sin(angle)) - (self.nodes[tbl]['h'] // 2)
        else:
            # Grid arrangement
            cols = max(1, math.ceil(math.sqrt(num)))
            for i, tbl in enumerate(tables):
                r = i // cols
                c = i % cols
                self.nodes[tbl]['x'] = 60 + (c * 310)
                self.nodes[tbl]['y'] = 60 + (r * 270)

        self._draw_all()

    def export_diagram(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".ps",
            filetypes=[("PostScript File", "*.ps"), ("All Files", "*.*")],
            title="Export ER Diagram"
        )
        if filepath:
            try:
                self.canvas.postscript(file=filepath, colormode='color')
                messagebox.showinfo("Exported", f"Diagram exported to:\n{filepath}", parent=self)
            except Exception as ex:
                messagebox.showerror("Export Failed", str(ex), parent=self)

    def apply_theme(self, theme_name):
        self.theme_name = theme_name
        theme = get_theme(theme_name)
        colors = theme if isinstance(theme, dict) else theme.colors
        self.canvas.configure(bg=colors.get('bg_app', colors.get('bg_main', '#1e1e2e')))
        self._draw_all()

    def render_diagram(self):
        self.refresh_diagram()

ERDiagramTab = ERDiagram

