"""
DataForge DBMS Studio - Automated Test Suite
"""

import unittest
import os
import tkinter as tk
from tkinter import ttk

from db_manager import DatabaseManager
from sample_data import create_sample_database, SAMPLES
from theme import get_theme, setup_custom_styles, THEMES
from ui_data_grid import DataGridFrame
from ui_sql_studio import SqlStudioFrame
from ui_schema_designer import SchemaDesigner
from ui_er_diagram import ERDiagram
from ui_analytics import AnalyticsTab
from main import DataForgeApp


class TestDatabaseManager(unittest.TestCase):
    def setUp(self):
        self.db = DatabaseManager()
        success, _ = self.db.connect(":memory:")
        self.assertTrue(success)

    def tearDown(self):
        self.db.close()

    def test_crud_and_schema(self):
        sql = """
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL,
            age INTEGER DEFAULT 18
        );
        """
        ok, _, _ = self.db.execute_script(sql)
        self.assertTrue(ok)

        tables = self.db.get_tables()
        self.assertIn("users", tables)

        cols = self.db.get_table_columns("users")
        self.assertEqual(len(cols), 4)
        self.assertEqual(cols[0]["name"], "id")
        self.assertTrue(cols[0]["pk"])

        # Insert
        ok, msg = self.db.insert_row("users", {"username": "alice", "email": "alice@example.com", "age": 25})
        self.assertTrue(ok)

        # Query
        ok, cols, rows, rowcount, elapsed, msg = self.db.execute_query("SELECT * FROM users;")
        self.assertTrue(ok)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][1], "alice")

        # Update
        ok, msg = self.db.update_row("users", {"id": 1}, {"age": 26})
        self.assertTrue(ok)

        # Delete
        ok, msg = self.db.delete_row("users", {"id": 1})
        self.assertTrue(ok)
        self.assertEqual(self.db.get_table_row_count("users"), 0)

    def test_diagnostics(self):
        integ = self.db.integrity_check()
        self.assertEqual(integ["status"], "ok")

        fk = self.db.foreign_key_check()
        self.assertEqual(fk["status"], "ok")

        ok, _ = self.db.vacuum()
        self.assertTrue(ok)

        ok, _ = self.db.analyze()
        self.assertTrue(ok)

        ok, _ = self.db.reindex()
        self.assertTrue(ok)


class TestSampleDatabases(unittest.TestCase):
    def test_all_samples(self):
        for sample_key in ["university", "ecommerce", "hospital"]:
            db_path, err = create_sample_database(sample_key)
            self.assertIsNone(err, f"Error creating {sample_key}: {err}")
            self.assertTrue(os.path.exists(db_path))

            mgr = DatabaseManager()
            ok, _ = mgr.connect(db_path)
            self.assertTrue(ok)

            stats = mgr.get_database_stats()
            tables = stats.get("tables", [])
            self.assertTrue(len(tables) >= 3, f"Sample {sample_key} should have >=3 tables")
            self.assertTrue(stats.get("total_records", 0) > 0)

            mgr.close()


class TestUIModules(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.db = DatabaseManager()
        self.db.connect(":memory:")

    def tearDown(self):
        self.db.close()
        self.root.destroy()

    def test_all_tabs_instantiation(self):
        notebook = ttk.Notebook(self.root)

        tab_grid = DataGridFrame(notebook, self.db, get_theme("dark"))
        tab_sql = SqlStudioFrame(notebook, self.db, get_theme("dark"))
        tab_designer = SchemaDesigner(notebook, self.db, theme_name="dark")
        tab_er = ERDiagram(notebook, self.db, theme_name="dark")
        tab_analytics = AnalyticsTab(notebook, self.db, theme_name="dark")

        # Test theme switching on all tabs
        tab_grid.set_theme(get_theme("light"))
        tab_sql.set_theme(get_theme("light"))
        tab_designer.apply_theme("light")
        tab_er.apply_theme("light")
        tab_analytics.apply_theme("light")


class TestFullAppIntegration(unittest.TestCase):
    def test_app_lifecycle(self):
        app = DataForgeApp()
        app.withdraw()

        # Test sample database loading
        app.load_sample("university")
        self.assertTrue(app.db.is_connected())
        self.assertIn("students", app.db.get_tables())

        # Test treeview selection and grid display
        app.tab_grid.load_table("students")
        self.assertEqual(app.tab_grid.current_table, "students")

        # Test query execution in SQL Studio
        app.tab_sql.editor.set_sql("SELECT * FROM departments;")
        app.tab_sql.run_query()

        # Test Analytics refresh
        app.tab_analytics.refresh_metrics()

        # Test ER Diagram refresh
        app.tab_er.refresh_diagram()

        # Test Theme Toggle
        app.toggle_theme()
        self.assertEqual(app.current_theme, "light")
        app.toggle_theme()
        self.assertEqual(app.current_theme, "dark")

        # Close
        app.db.close()
        app.destroy()


if __name__ == "__main__":
    unittest.main(verbosity=2)
