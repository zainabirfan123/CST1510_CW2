import pandas as pd

TABLE = "records"
CATEGORY_COLUMN = "_category"
CATEGORY_OPTIONS = ("IT", "Cybersecurity", "AI & DS")


def load_csv(conn, csv_path):
    """Copy a CSV file into the records table (replacing what was there). Returns the number of rows."""
    df = pd.read_csv(csv_path)
    df.to_sql(TABLE, conn, if_exists="replace", index=False)
    return len(df)


def load_category_csv_files(conn, csv_files):
    """Load named category CSV files into one table with a category column."""
    tables = []
    for category, csv_path in csv_files.items():
        df = pd.read_csv(csv_path)
        df[CATEGORY_COLUMN] = category
        tables.append(df)

    combined = pd.concat(tables, ignore_index=True)
    combined.to_sql(TABLE, conn, if_exists="replace", index=False)
    return len(combined)


def get_columns(conn, category=None):
    """The column names of the records table."""
    cur = conn.cursor()
    cur.execute("SELECT name FROM pragma_table_info(?)", (TABLE,))
    table_columns = [row[0] for row in cur.fetchall()]
    if category and CATEGORY_COLUMN in table_columns:
        df = pd.read_sql(
            f"SELECT * FROM {TABLE} WHERE {CATEGORY_COLUMN} = ?",
            conn,
            params=(category,),
        )
        df = df.dropna(axis=1, how="all")
        return [column for column in df.columns if column != CATEGORY_COLUMN]

    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {TABLE} LIMIT 0")
    return [column[0] for column in cur.description if column[0] != CATEGORY_COLUMN]


def get_all_records(conn, category=None):
    """Every row, optionally filtered to one sidebar category."""
    columns = get_columns(conn, category)
    cur = conn.cursor()
    cur.execute("SELECT name FROM pragma_table_info(?)", (TABLE,))
    table_columns = [row[0] for row in cur.fetchall()]
    selected_columns = ", ".join(f'"{column}"' for column in columns)
    if category and CATEGORY_COLUMN in table_columns:
        return pd.read_sql(
            f"SELECT rowid AS row_id, {selected_columns} FROM {TABLE} WHERE {CATEGORY_COLUMN} = ?",
            conn,
            params=(category,),
        )
    return pd.read_sql(
        f"SELECT rowid AS row_id, {selected_columns} FROM {TABLE}",
        conn,
    )


def count_records(conn, category=None):
    cur = conn.cursor()
    cur.execute("SELECT name FROM pragma_table_info(?)", (TABLE,))
    table_columns = [row[0] for row in cur.fetchall()]
    if category and CATEGORY_COLUMN in table_columns:
        cur.execute(f"SELECT COUNT(*) FROM {TABLE} WHERE {CATEGORY_COLUMN} = ?", (category,))
    else:
        cur.execute(f"SELECT COUNT(*) FROM {TABLE}")
    return cur.fetchone()[0]


def _check_column(conn, column, category=None):
    """A ? can protect a value but not a column NAME, so names are checked against the real list."""
    if column == CATEGORY_COLUMN:
        return
    if column not in get_columns(conn, category):
        raise ValueError(f"Unknown column: {column}")


def search_records(conn, column, text, category=None):
    """Rows where a column contains some text."""
    _check_column(conn, column, category)
    if category:
        cur = conn.cursor()
        cur.execute("SELECT name FROM pragma_table_info(?)", (TABLE,))
        table_columns = [row[0] for row in cur.fetchall()]
        if CATEGORY_COLUMN in table_columns:
            sql = f"SELECT rowid AS row_id, * FROM {TABLE} WHERE {CATEGORY_COLUMN} = ? AND {column} LIKE ?"
            return pd.read_sql(sql, conn, params=(category, f"%{text}%"))
    sql = f"SELECT rowid AS row_id, * FROM {TABLE} WHERE {column} LIKE ?"
    return pd.read_sql(sql, conn, params=(f"%{text}%",))


def add_record(conn, values, category=None):
    """INSERT one row. 'values' is a dictionary {column: value}."""
    values = dict(values)
    if category:
        values[CATEGORY_COLUMN] = category
    for column in values:
        _check_column(conn, column)
    names = ", ".join(values)
    marks = ", ".join("?" for _ in values)
    cur = conn.cursor()
    cur.execute(f"INSERT INTO {TABLE} ({names}) VALUES ({marks})", tuple(values.values()))
    conn.commit()


def update_record(conn, row_id, column, value):
    """UPDATE one value in one row. Returns how many rows changed (0 if the row_id does not exist)."""
    _check_column(conn, column)
    cur = conn.cursor()
    cur.execute(f"UPDATE {TABLE} SET {column} = ? WHERE rowid = ?", (value, row_id))
    conn.commit()
    return cur.rowcount


def delete_record(conn, row_id):
    """DELETE one row. Returns how many rows were deleted."""
    cur = conn.cursor()
    cur.execute(f"DELETE FROM {TABLE} WHERE rowid = ?", (row_id,))
    conn.commit()
    return cur.rowcount