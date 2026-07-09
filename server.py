import sqlite3
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("sql-data-server")

import os
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "customer_data.db")

def get_connection():
    return sqlite3.connect(DB_PATH)

@mcp.tool()
def list_tables() -> str:
    """List all tables available in the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    conn.close()
    return ", ".join(tables) if tables else "No tables found."

@mcp.tool()
def describe_table(table_name: str) -> str:
    """Show the column names and data types for a given table."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()
    conn.close()
    if not columns:
        return f"Table '{table_name}' not found."
    return "\n".join([f"{col[1]} ({col[2]})" for col in columns])

@mcp.tool()
def run_query(sql: str) -> str:
    """Run a read-only SQL SELECT query against the database and return the results."""
    if not sql.strip().lower().startswith("select"):
        return "Only SELECT queries are allowed for safety."
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(sql)
        rows = cursor.fetchall()
        columns = [d[0] for d in cursor.description]
        conn.close()
        if not rows:
            return "Query ran successfully but returned no rows."
        lines = [", ".join(columns)]
        for row in rows:
            lines.append(", ".join(str(v) for v in row))
        return "\n".join(lines)
    except Exception as e:
        conn.close()
        return f"Error running query: {e}"

if __name__ == "__main__":
    mcp.run()