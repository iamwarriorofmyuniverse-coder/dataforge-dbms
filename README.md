# DataForge DBMS Studio

A desktop SQLite Database Management System (DBMS) GUI built with Python and Tkinter, featuring dark/light themes, interactive CRUD editing, SQL execution, visual schema design, ER diagram visualization, and database diagnostics.

## Features

- **Database Connection & Samples (`db_manager.py`, `sample_data.py`)**: Open existing `.db` files, create new SQLite databases, run in-memory (`:memory:`) sessions, or generate built-in sample databases:
  - University Management System (`sample_university.db`)
  - E-Commerce & Retail Store (`sample_ecommerce.db`)
  - Hospital Healthcare System (`sample_hospital.db`)
- **Data Grid (`ui_data_grid.py`)**: Browse table rows and insert, edit, or delete records with modal record forms.
- **SQL Query Studio (`ui_sql_studio.py`)**: Execute SQL queries and scripts with keyword/function syntax support, timing metrics, and tabular results.
- **Visual Schema Designer (`ui_schema_designer.py`)**: Build tables visually with SQLite data types (`INTEGER`, `TEXT`, `REAL`, `BLOB`, `NUMERIC`, `VARCHAR`, `BOOLEAN`, `DATETIME`, `DATE`, `DECIMAL`) and constraints.
- **Interactive ER Diagram (`ui_er_diagram.py`)**: Render table cards and foreign-key relationships on an interactive canvas with zoom and drag support.
- **Analytics & Diagnostics (`ui_analytics.py`)**: View storage metrics and table record distributions, and run SQLite maintenance tools (`PRAGMA integrity_check`, `PRAGMA foreign_key_check`, `VACUUM`, `ANALYZE`, `REINDEX`, SQL dump export).
- **Theme Engine (`theme.py`)**: Switch between dark and light UI themes (`Ctrl+T`).

## Project Structure

```text
dataforge_dbms/
├── main.py                # Application entrypoint and main window
├── db_manager.py          # SQLite connection, schema introspection, CRUD, diagnostics
├── sample_data.py         # Sample database schemas and seed data generators
├── theme.py               # Dark/light Tkinter/TTK theme definitions
├── ui_data_grid.py        # Interactive table browser and record editor dialogs
├── ui_sql_studio.py       # SQL editor and query execution tab
├── ui_schema_designer.py  # Visual table builder tab
├── ui_er_diagram.py       # Canvas-based ER diagram visualizer
├── ui_analytics.py        # Storage metrics and diagnostics dashboard
├── test_suite.py          # Unittest suite for DB manager, samples, and UI tabs
└── run.bat                # Windows launcher
```

## Quick Start

Uses Python's standard library (`tkinter`, `sqlite3`, `unittest`) with no external package dependencies required.

```bash
python main.py
```

Or on Windows:

```cmd
run.bat
```

## Running Tests

```bash
python test_suite.py
```
