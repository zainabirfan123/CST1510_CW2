from app_model.records import CATEGORY_OPTIONS

CHART_TYPES = ("Bar", "Line", "Area")
DEFAULT_PREFERENCES = {
    "preferred_dataset": CATEGORY_OPTIONS[0],
    "dashboard_chart_type": CHART_TYPES[0],
}


def create_user_preferences_table(conn):
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_preferences (
            user_id             INTEGER PRIMARY KEY,
            preferred_dataset   TEXT NOT NULL DEFAULT 'IT',
            dashboard_chart_type TEXT NOT NULL DEFAULT 'Bar',
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    conn.commit()


def get_user_preferences(conn, user_id):
    cur = conn.cursor()
    cur.execute(
        "SELECT preferred_dataset, dashboard_chart_type "
        "FROM user_preferences WHERE user_id = ?",
        (user_id,),
    )
    row = cur.fetchone()
    if row is None:
        return DEFAULT_PREFERENCES.copy()
    return {
        "preferred_dataset": row[0],
        "dashboard_chart_type": row[1],
    }


def save_user_preferences(conn, user_id, preferred_dataset, dashboard_chart_type):
    if preferred_dataset not in CATEGORY_OPTIONS:
        raise ValueError(f"Unknown dataset category: {preferred_dataset}")
    if dashboard_chart_type not in CHART_TYPES:
        raise ValueError(f"Unknown chart type: {dashboard_chart_type}")

    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO user_preferences (
            user_id, preferred_dataset, dashboard_chart_type
        ) VALUES (?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            preferred_dataset = excluded.preferred_dataset,
            dashboard_chart_type = excluded.dashboard_chart_type
        """,
        (user_id, preferred_dataset, dashboard_chart_type),
    )
    conn.commit()
