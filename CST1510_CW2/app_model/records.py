import pandas as pd

TABLE = "records"
CATEGORY_COLUMN = "_category"
CATEGORY_OPTIONS = ("IT", "Cybersecurity", "AI & DS")


class RecordManager:
    """Load and manage dataset records using a database connection."""

    def __init__(self, conn):
        self.conn = conn

    def load_csv(self, csv_path):
        """Copy a CSV file into the records table, replacing its contents."""
        df = pd.read_csv(csv_path)
        df.to_sql(TABLE, self.conn, if_exists="replace", index=False)
        return len(df)

    def load_category_csv_files(self, csv_files):
        """Load named category CSV files into one table with a category column."""
        tables = []
        for category, csv_path in csv_files.items():
            df = pd.read_csv(csv_path)
            df[CATEGORY_COLUMN] = category
            tables.append(df)

        combined = pd.concat(tables, ignore_index=True)
        combined.to_sql(TABLE, self.conn, if_exists="replace", index=False)
        return len(combined)

    def get_columns(self, category=None):
        """Return the record columns, optionally scoped to a category."""
        cur = self.conn.cursor()
        cur.execute("SELECT name FROM pragma_table_info(?)", (TABLE,))
        table_columns = [row[0] for row in cur.fetchall()]
        if category and CATEGORY_COLUMN in table_columns:
            df = pd.read_sql(
                f"SELECT * FROM {TABLE} WHERE {CATEGORY_COLUMN} = ?",
                self.conn,
                params=(category,),
            )
            df = df.dropna(axis=1, how="all")
            return [column for column in df.columns if column != CATEGORY_COLUMN]

        cur = self.conn.cursor()
        cur.execute(f"SELECT * FROM {TABLE} LIMIT 0")
        return [column[0] for column in cur.description if column[0] != CATEGORY_COLUMN]

    def get_all_records(self, category=None):
        """Return every row, optionally filtered to one sidebar category."""
        columns = self.get_columns(category)
        cur = self.conn.cursor()
        cur.execute("SELECT name FROM pragma_table_info(?)", (TABLE,))
        table_columns = [row[0] for row in cur.fetchall()]
        selected_columns = ", ".join(f'"{column}"' for column in columns)
        if category and CATEGORY_COLUMN in table_columns:
            return pd.read_sql(
                f"SELECT rowid AS row_id, {selected_columns} FROM {TABLE} WHERE {CATEGORY_COLUMN} = ?",
                self.conn,
                params=(category,),
            )
        return pd.read_sql(
            f"SELECT rowid AS row_id, {selected_columns} FROM {TABLE}",
            self.conn,
        )

    def count_records(self, category=None):
        cur = self.conn.cursor()
        cur.execute("SELECT name FROM pragma_table_info(?)", (TABLE,))
        table_columns = [row[0] for row in cur.fetchall()]
        if category and CATEGORY_COLUMN in table_columns:
            cur.execute(
                f"SELECT COUNT(*) FROM {TABLE} WHERE {CATEGORY_COLUMN} = ?",
                (category,),
            )
        else:
            cur.execute(f"SELECT COUNT(*) FROM {TABLE}")
        return cur.fetchone()[0]

    def _check_column(self, column, category=None):
        """Check column names because SQL parameters cannot bind identifiers."""
        if column == CATEGORY_COLUMN:
            return
        if column not in self.get_columns(category):
            raise ValueError(f"Unknown column: {column}")

    def search_records(self, column, text, category=None):
        """Find rows where a column contains the supplied text."""
        self._check_column(column, category)
        if category:
            cur = self.conn.cursor()
            cur.execute("SELECT name FROM pragma_table_info(?)", (TABLE,))
            table_columns = [row[0] for row in cur.fetchall()]
            if CATEGORY_COLUMN in table_columns:
                sql = (
                    f"SELECT rowid AS row_id, * FROM {TABLE} "
                    f"WHERE {CATEGORY_COLUMN} = ? AND {column} LIKE ?"
                )
                return pd.read_sql(
                    sql,
                    self.conn,
                    params=(category, f"%{text}%"),
                )
        sql = f"SELECT rowid AS row_id, * FROM {TABLE} WHERE {column} LIKE ?"
        return pd.read_sql(sql, self.conn, params=(f"%{text}%",))

    def add_record(self, values, category=None):
        """Insert one row from a dictionary of column names and values."""
        values = dict(values)
        if category:
            values[CATEGORY_COLUMN] = category
        for column in values:
            self._check_column(column)
        names = ", ".join(values)
        marks = ", ".join("?" for _ in values)
        cur = self.conn.cursor()
        cur.execute(
            f"INSERT INTO {TABLE} ({names}) VALUES ({marks})",
            tuple(values.values()),
        )
        self.conn.commit()

    def update_record(self, row_id, column, value):
        """Update one value and return the number of affected rows."""
        self._check_column(column)
        cur = self.conn.cursor()
        cur.execute(
            f"UPDATE {TABLE} SET {column} = ? WHERE rowid = ?",
            (value, row_id),
        )
        self.conn.commit()
        return cur.rowcount

    def delete_record(self, row_id):
        """Delete one row and return the number of affected rows."""
        cur = self.conn.cursor()
        cur.execute(f"DELETE FROM {TABLE} WHERE rowid = ?", (row_id,))
        self.conn.commit()
        return cur.rowcount


def load_csv(conn, csv_path):
    return RecordManager(conn).load_csv(csv_path)


def load_category_csv_files(conn, csv_files):
    return RecordManager(conn).load_category_csv_files(csv_files)


def get_columns(conn, category=None):
    return RecordManager(conn).get_columns(category)


def get_all_records(conn, category=None):
    return RecordManager(conn).get_all_records(category)


def count_records(conn, category=None):
    return RecordManager(conn).count_records(category)


def search_records(conn, column, text, category=None):
    return RecordManager(conn).search_records(column, text, category)


def add_record(conn, values, category=None):
    return RecordManager(conn).add_record(values, category)


def update_record(conn, row_id, column, value):
    return RecordManager(conn).update_record(row_id, column, value)


def delete_record(conn, row_id):
    return RecordManager(conn).delete_record(row_id)
