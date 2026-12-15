from pathlib import Path

from app_model.db import connect_database
from app_model.records import count_records, load_category_csv_files
from app_model.schema import create_user_table
from app_model.users import migrate_users_file

DATA_FOLDER = Path(__file__).parent / "DATA"


if __name__ == "__main__":
    conn = connect_database()
    create_user_table(conn)

    category_csvs = {
        "IT": DATA_FOLDER / "it.csv",
        "Cybersecurity": DATA_FOLDER / "cybersecurity.csv",
        "AI & DS": DATA_FOLDER / "ai_ds.csv",
    }
    if all(csv_file.exists() for csv_file in category_csvs.values()):
        load_category_csv_files(conn, category_csvs)
        print(f"Loaded {count_records(conn)} rows into the records table.")
    else:
        print("Category CSV files not found in DATA.")

    moved = migrate_users_file(conn, DATA_FOLDER / "users.txt")
    print(f"Moved {moved} user(s) from users.txt into the users table.")
    conn.close()