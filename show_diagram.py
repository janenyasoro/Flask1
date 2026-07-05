# show_diagram.py - Show database schema
import sqlite3

conn = sqlite3.connect('blog.db')
cursor = conn.cursor()

# Show all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

print("\n📊 DATABASE TABLES")
print("=" * 50)

for table in tables:
    table_name = table[0]
    print(f"\n📋 Table: {table_name}")
    print("-" * 40)
    
    # Get table schema
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()
    
    print("Columns:")
    for col in columns:
        pk = "🔑 PK" if col[5] else ""
        print(f"  • {col[1]} ({col[2]}) {pk}")
    
    # Get foreign keys
    cursor.execute(f"PRAGMA foreign_key_list({table_name})")
    fks = cursor.fetchall()
    if fks:
        print("\nForeign Keys:")
        for fk in fks:
            print(f"  • {fk[3]} → {fk[2]}.{fk[4]}")

conn.close()

print("\n" + "=" * 50)
print("✅ Database diagram displayed above")