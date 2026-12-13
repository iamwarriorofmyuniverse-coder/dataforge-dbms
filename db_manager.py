# db_manager.py
import sqlite3
import os
import time
import csv
import json
from typing import List, Dict, Any, Tuple, Optional

class DatabaseManager:
    def __init__(self):
        self.db_path = None
        self.conn = None
        self.is_memory = False

    def connect(self, db_path=':memory:'):
        try:
            self.close()
            self.db_path = db_path
            self.is_memory = (db_path == ':memory:')
            self.conn = sqlite3.connect(db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
            self.conn.execute('PRAGMA foreign_keys = ON;')
            name = ':memory: (In-Memory)' if self.is_memory else os.path.basename(db_path)
            return True, 'Connected successfully to ' + name
        except Exception as e:
            self.conn = None
            self.db_path = None
            return False, str(e)

    def close(self):
        if self.conn:
            try:
                self.conn.close()
            except Exception:
                pass
            self.conn = None
            self.db_path = None
    def disconnect(self):
        self.close()

    @property
    def is_connected(self):
        class _IsConnected(int):
            def __call__(self):
                return bool(self)
        return _IsConnected(1 if self.conn is not None else 0)

    def get_db_name(self):
        if not self.is_connected():
            return 'No Database'
        if self.is_memory:
            return ':memory: (In-Memory)'
        return os.path.basename(self.db_path)

    def get_db_size_bytes(self):
        if self.is_connected() and not self.is_memory and self.db_path and os.path.exists(self.db_path):
            return os.path.getsize(self.db_path)
        return 0

    def get_tables(self):
        if not self.is_connected():
            return []
        cursor = self.conn.cursor()
        cursor.execute('SELECT name FROM sqlite_master WHERE type="table" AND name NOT LIKE "sqlite_%" ORDER BY name ASC;')
        return [row[0] for row in cursor.fetchall()]

    def get_views(self):
        if not self.is_connected():
            return []
        cursor = self.conn.cursor()
        cursor.execute('SELECT name FROM sqlite_master WHERE type="view" ORDER BY name ASC;')
        return [row[0] for row in cursor.fetchall()]

    def get_indexes(self):
        if not self.is_connected():
            return []
        cursor = self.conn.cursor()
        cursor.execute('SELECT name, tbl_name, sql FROM sqlite_master WHERE type="index" AND name NOT LIKE "sqlite_%" ORDER BY name ASC;')
        return [{'name': row[0], 'table': row[1], 'sql': row[2]} for row in cursor.fetchall()]

    def get_triggers(self):
        if not self.is_connected():
            return []
        cursor = self.conn.cursor()
        cursor.execute('SELECT name, tbl_name, sql FROM sqlite_master WHERE type="trigger" ORDER BY name ASC;')
        return [{'name': row[0], 'table': row[1], 'sql': row[2]} for row in cursor.fetchall()]

    def get_table_columns(self, table_name):
        if not self.is_connected():
            return []
        cursor = self.conn.cursor()
        sanitized = table_name.replace('"', '""')
        cursor.execute('PRAGMA table_info("' + sanitized + '");')
        cols = []
        for r in cursor.fetchall():
            cols.append({
                'cid': r[0],
                'name': r[1],
                'type': r[2] or 'TEXT',
                'notnull': bool(r[3]),
                'dflt_value': r[4],
                'pk': bool(r[5]),
                'pk_order': r[5]
            })
        return cols

    def get_table_foreign_keys(self, table_name):
        if not self.is_connected():
            return []
        cursor = self.conn.cursor()
        sanitized = table_name.replace('"', '""')
        cursor.execute('PRAGMA foreign_key_list("' + sanitized + '");')
        fks = []
        for r in cursor.fetchall():
            fks.append({
                'id': r[0],
                'seq': r[1],
                'table': r[2],
                'from': r[3],
                'to': r[4],
                'on_update': r[5],
                'on_delete': r[6],
                'match': r[7]
            })
        return fks

    def get_table_ddl(self, table_name):
        if not self.is_connected():
            return ''
        cursor = self.conn.cursor()
        cursor.execute('SELECT sql FROM sqlite_master WHERE name = ? AND (type="table" OR type="view");', (table_name,))
        row = cursor.fetchone()
        return row[0] if row and row[0] else ''

    def get_table_row_count(self, table_name):
        if not self.is_connected():
            return 0
        try:
            cursor = self.conn.cursor()
            sanitized = table_name.replace('"', '""')
            cursor.execute('SELECT COUNT(*) FROM "' + sanitized + '";')
            row = cursor.fetchone()
            return row[0] if row else 0
        except Exception:
            return 0

    def get_table_data(self, table_name, limit=50, offset=0, sort_col=None, sort_asc=True, filter_text=None):
        if not self.is_connected():
            return [], [], 0
        cursor = self.conn.cursor()
        cols_meta = self.get_table_columns(table_name)
        col_names = [c['name'] for c in cols_meta]
        if not col_names:
            return [], [], 0
        sanitized_table = table_name.replace('"', '""')
        where_clause = ''
        params = []
        if filter_text and filter_text.strip():
            term = '%' + filter_text.strip() + '%'
            conditions = ['CAST("' + c.replace('"', '""') + '" AS TEXT) LIKE ?' for c in col_names]
            where_clause = ' WHERE ' + ' OR '.join(conditions)
            params.extend([term] * len(col_names))
        count_sql = 'SELECT COUNT(*) FROM "' + sanitized_table + '"' + where_clause + ';'
        cursor.execute(count_sql, params)
        total_count = cursor.fetchone()[0]
        order_clause = ''
        if sort_col and sort_col in col_names:
            direction = 'ASC' if sort_asc else 'DESC'
            order_clause = ' ORDER BY "' + sort_col.replace('"', '""') + '" ' + direction
        limit_clause = (' LIMIT ' + str(limit) + ' OFFSET ' + str(offset)) if limit > 0 else ''
        query_sql = 'SELECT * FROM "' + sanitized_table + '"' + where_clause + order_clause + limit_clause + ';'
        cursor.execute(query_sql, params)
        rows = [list(r) for r in cursor.fetchall()]
        return col_names, rows, total_count

    def insert_row(self, table_name, data):
        if not self.is_connected():
            return False, 'Database not connected'
        try:
            sanitized_table = table_name.replace('"', '""')
            cols = list(data.keys())
            if not cols:
                return False, 'No columns provided'
            col_list = ', '.join(['"' + c.replace('"', '""') + '"' for c in cols])
            placeholders = ', '.join(['?'] * len(cols))
            values = [data[c] for c in cols]
            sql = 'INSERT INTO "' + sanitized_table + '" (' + col_list + ') VALUES (' + placeholders + ');'
            cursor = self.conn.cursor()
            cursor.execute(sql, values)
            self.conn.commit()
            return True, 'Record inserted successfully. (Row ID: ' + str(cursor.lastrowid) + ')'
        except Exception as e:
            self.conn.rollback()
            return False, str(e)

    def update_row(self, table_name, pk_conditions, new_data):
        if not self.is_connected():
            return False, 'Database not connected'
        try:
            sanitized_table = table_name.replace('"', '""')
            set_clauses = ['"' + c.replace('"', '""') + '" = ?' for c in new_data.keys()]
            where_clauses = ['"' + k.replace('"', '""') + '" = ?' for k in pk_conditions.keys()]
            if not set_clauses or not where_clauses:
                return False, 'Invalid update parameters'
            sql = 'UPDATE "' + sanitized_table + '" SET ' + ', '.join(set_clauses) + ' WHERE ' + ' AND '.join(where_clauses) + ';'
            values = list(new_data.values()) + list(pk_conditions.values())
            cursor = self.conn.cursor()
            cursor.execute(sql, values)
            self.conn.commit()
            return True, 'Updated ' + str(cursor.rowcount) + ' record(s) successfully.'
        except Exception as e:
            self.conn.rollback()
            return False, str(e)

    def delete_rows(self, table_name, pk_records):
        if not self.is_connected():
            return False, 'Database not connected'
        try:
            sanitized_table = table_name.replace('"', '""')
            total_deleted = 0
            cursor = self.conn.cursor()
            for pk_cond in pk_records:
                where_clauses = ['"' + k.replace('"', '""') + '" = ?' for k in pk_cond.keys()]
                sql = 'DELETE FROM "' + sanitized_table + '" WHERE ' + ' AND '.join(where_clauses) + ';'
                cursor.execute(sql, list(pk_cond.values()))
                total_deleted += cursor.rowcount
            self.conn.commit()
            return True, 'Successfully deleted ' + str(total_deleted) + ' record(s).'
        except Exception as e:
            self.conn.rollback()
            return False, str(e)

    def delete_row(self, table_name, pk_condition):
        return self.delete_rows(table_name, [pk_condition])

    def truncate_table(self, table_name):
        if not self.is_connected():
            return False, 'Database not connected'
        try:
            sanitized_table = table_name.replace('"', '""')
            cursor = self.conn.cursor()
            cursor.execute('DELETE FROM "' + sanitized_table + '";')
            try:
                cursor.execute('DELETE FROM sqlite_sequence WHERE name = ?;', (table_name,))
            except Exception:
                pass
            self.conn.commit()
            return True, 'Table "' + table_name + '" truncated successfully.'
        except Exception as e:
            self.conn.rollback()
            return False, str(e)

    def drop_table(self, table_name):
        if not self.is_connected():
            return False, 'Database not connected'
        try:
            sanitized_table = table_name.replace('"', '""')
            cursor = self.conn.cursor()
            cursor.execute('DROP TABLE IF EXISTS "' + sanitized_table + '";')
            self.conn.commit()
            return True, 'Table "' + table_name + '" dropped successfully.'
        except Exception as e:
            self.conn.rollback()
            return False, str(e)

    def execute_query(self, sql, params=None):
        if not self.is_connected():
            return False, [], [], 0, 0.0, 'Database not connected'
        start_time = time.perf_counter()
        try:
            cursor = self.conn.cursor()
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            if cursor.description:
                col_names = [col[0] for col in cursor.description]
                rows = [list(r) for r in cursor.fetchall()]
                rowcount = len(rows)
                msg = 'Query executed: ' + str(rowcount) + ' row(s) returned (' + '%.2f' % elapsed_ms + ' ms)'
                return True, col_names, rows, rowcount, elapsed_ms, msg
            else:
                self.conn.commit()
                rowcount = cursor.rowcount
                msg = 'Statement executed: ' + str(rowcount) + ' row(s) affected (' + '%.2f' % elapsed_ms + ' ms)'
                return True, [], [], rowcount, elapsed_ms, msg
        except Exception as e:
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            try:
                self.conn.rollback()
            except Exception:
                pass
            return False, [], [], 0, elapsed_ms, str(e)

    def execute_script(self, sql_script):
        if not self.is_connected():
            return False, 0.0, 'Database not connected'
        start_time = time.perf_counter()
        try:
            cursor = self.conn.cursor()
            cursor.executescript(sql_script)
            self.conn.commit()
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            return True, elapsed_ms, 'Script executed successfully in ' + '%.2f' % elapsed_ms + ' ms'
        except Exception as e:
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            try:
                self.conn.rollback()
            except Exception:
                pass
            return False, elapsed_ms, str(e)

    def export_to_csv(self, table_or_query, filepath, is_query=False):
        if not self.is_connected():
            return False, 'Database not connected'
        try:
            if is_query:
                sql = table_or_query
            else:
                sanitized = table_or_query.replace('"', '""')
                sql = 'SELECT * FROM "' + sanitized + '";'
            cursor = self.conn.cursor()
            cursor.execute(sql)
            col_names = [d[0] for d in cursor.description]
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(col_names)
                for row in cursor:
                    writer.writerow(list(row))
            return True, 'Exported successfully to ' + os.path.basename(filepath)
        except Exception as e:
            return False, str(e)

    def export_to_json(self, table_or_query, filepath, is_query=False):
        if not self.is_connected():
            return False, 'Database not connected'
        try:
            if is_query:
                sql = table_or_query
            else:
                sanitized = table_or_query.replace('"', '""')
                sql = 'SELECT * FROM "' + sanitized + '";'
            cursor = self.conn.cursor()
            cursor.execute(sql)
            col_names = [d[0] for d in cursor.description]
            data = []
            for row in cursor:
                data.append(dict(zip(col_names, list(row))))
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str)
            return True, 'Exported successfully to ' + os.path.basename(filepath)
        except Exception as e:
            return False, str(e)

    def export_to_sql_dump(self, filepath):
        if not self.is_connected():
            return False, 'Database not connected'
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                for line in self.conn.iterdump():
                    f.write(line + '\n')
            return True, 'SQL Dump saved to ' + os.path.basename(filepath)
        except Exception as e:
            return False, str(e)

    def import_from_csv(self, filepath, table_name, create_if_missing=True):
        if not self.is_connected():
            return False, 'Database not connected'
        try:
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)
                headers = next(reader, None)
                if not headers:
                    return False, 'CSV file is empty'
                rows = [row for row in reader if row]
            sanitized_table = table_name.replace('"', '""')
            tables = self.get_tables()
            cursor = self.conn.cursor()
            if table_name not in tables and create_if_missing:
                col_defs = ', '.join(['"' + h.strip().replace('"', '""') + '" TEXT' for h in headers])
                cursor.execute('CREATE TABLE "' + sanitized_table + '" (' + col_defs + ');')
            col_list = ', '.join(['"' + h.strip().replace('"', '""') + '"' for h in headers])
            placeholders = ', '.join(['?'] * len(headers))
            insert_sql = 'INSERT INTO "' + sanitized_table + '" (' + col_list + ') VALUES (' + placeholders + ');'
            cursor.executemany(insert_sql, rows)
            self.conn.commit()
            return True, 'Imported ' + str(len(rows)) + ' records into "' + table_name + '" from ' + os.path.basename(filepath)
        except Exception as e:
            self.conn.rollback()
            return False, str(e)

    def get_database_stats(self):
        if not self.is_connected():
            return {}
        tables = self.get_tables()
        views = self.get_views()
        indexes = self.get_indexes()
        triggers = self.get_triggers()
        table_counts = {}
        table_list = []
        total_records = 0
        for t in tables:
            cnt = self.get_table_row_count(t)
            table_counts[t] = cnt
            table_list.append({'name': t, 'rows': cnt})
            total_records += cnt

        page_count = 0
        page_size = 4096
        integrity_status = 'Unknown'
        try:
            cursor = self.conn.cursor()
            cursor.execute('PRAGMA page_count;')
            row = cursor.fetchone()
            if row:
                page_count = row[0]
            cursor.execute('PRAGMA page_size;')
            row = cursor.fetchone()
            if row:
                page_size = row[0]
            cursor.execute('PRAGMA integrity_check;')
            integrity_res = cursor.fetchone()
            integrity_status = integrity_res[0] if integrity_res else 'Unknown'
        except Exception:
            pass

        size_bytes = self.get_db_size_bytes()
        if size_bytes == 0 and page_count > 0:
            size_bytes = page_count * page_size

        return {
            'db_name': self.get_db_name(),
            'db_path': self.db_path,
            'is_memory': self.is_memory,
            'file_size_bytes': size_bytes,
            'db_size_bytes': size_bytes,
            'page_count': page_count,
            'page_size': page_size,
            'total_tables': len(tables),
            'total_views': len(views),
            'total_indexes': len(indexes),
            'total_triggers': len(triggers),
            'total_records': total_records,
            'tables': table_list,
            'table_counts': table_counts,
            'integrity_status': integrity_status
        }

    def get_table_stats(self):
        if not self.is_connected():
            return []
        tables = self.get_tables()
        return [{'name': t, 'rows': self.get_table_row_count(t)} for t in tables]

    def integrity_check(self):
        if not self.is_connected():
            return {'status': 'error', 'errors': ['Not connected']}
        try:
            cursor = self.conn.cursor()
            cursor.execute('PRAGMA integrity_check;')
            rows = cursor.fetchall()
            if rows and len(rows) == 1 and rows[0][0] == 'ok':
                return {'status': 'ok', 'errors': []}
            return {'status': 'error', 'errors': [r[0] for r in rows]}
        except Exception as e:
            return {'status': 'error', 'errors': [str(e)]}

    def foreign_key_check(self):
        if not self.is_connected():
            return {'status': 'error', 'violations': []}
        try:
            cursor = self.conn.cursor()
            cursor.execute('PRAGMA foreign_key_check;')
            rows = cursor.fetchall()
            if not rows:
                return {'status': 'ok', 'violations': []}
            violations = []
            for r in rows:
                violations.append({
                    'table': r[0],
                    'rowid': r[1],
                    'target_table': r[2],
                    'fkid': r[3] if len(r) > 3 else 0
                })
            return {'status': 'violations_found', 'violations': violations}
        except Exception as e:
            return {'status': 'error', 'violations': [], 'error': str(e)}

    def vacuum(self):
        if not self.is_connected():
            return False, 'Not connected'
        try:
            self.conn.execute('VACUUM;')
            return True, 'VACUUM completed successfully'
        except Exception as e:
            return False, str(e)

    def analyze(self):
        if not self.is_connected():
            return False, 'Not connected'
        try:
            self.conn.execute('ANALYZE;')
            return True, 'ANALYZE completed successfully'
        except Exception as e:
            return False, str(e)

    def reindex(self):
        if not self.is_connected():
            return False, 'Not connected'
        try:
            self.conn.execute('REINDEX;')
            return True, 'REINDEX completed successfully'
        except Exception as e:
            return False, str(e)

    def wal_checkpoint(self):
        if not self.is_connected():
            return False, 'Not connected'
        try:
            self.conn.execute('PRAGMA wal_checkpoint(TRUNCATE);')
            return True, 'WAL checkpoint completed'
        except Exception as e:
            return False, str(e)

    def get_schema_relationships(self):
        if not self.is_connected():
            return {'nodes': [], 'edges': []}
        tables = self.get_tables()
        nodes = []
        edges = []
        for t in tables:
            cols = self.get_table_columns(t)
            fks = self.get_table_foreign_keys(t)
            nodes.append({
                'name': t,
                'columns': cols,
                'row_count': self.get_table_row_count(t)
            })
            for fk in fks:
                edges.append({
                    'from_table': t,
                    'from_column': fk['from'],
                    'to_table': fk['table'],
                    'to_column': fk['to'],
                    'on_delete': fk['on_delete'],
                    'on_update': fk['on_update']
                })
        return {'nodes': nodes, 'edges': edges}
