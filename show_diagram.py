# show_diagram.py - Show detailed database schema with data
import sqlite3
import os
from datetime import datetime

# ============= CONFIGURATION =============
db_path = 'instance/blog.db'  # Use this if database is in instance folder


# ============= HELPER FUNCTIONS =============

def check_database():
    """Check if database exists and is accessible"""
    if os.path.exists(db_path):
        print(f"✅ Found database: {db_path}")
        return True
    else:
        print(f"❌ Database not found at: {db_path}")
        print(f"   Current directory: {os.getcwd()}")
        print("\n   Looking for:")
        print(f"   - {db_path}")
        print("   - ./blog.db")
        print("   - ./instance/blog.db")
        return False

def get_table_count(cursor, table_name):
    """Get the number of rows in a table"""
    try:
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        return cursor.fetchone()[0]
    except:
        return 0

def get_sample_data(cursor, table_name, limit=3):
    """Get sample data from a table"""
    try:
        cursor.execute(f"SELECT * FROM {table_name} LIMIT {limit}")
        return cursor.fetchall()
    except:
        return []

def get_column_names(cursor, table_name):
    """Get column names for a table"""
    try:
        cursor.execute(f"PRAGMA table_info({table_name})")
        return [col[1] for col in cursor.fetchall()]
    except:
        return []

def print_separator(char='=', length=70):
    """Print a separator line"""
    print(char * length)

# ============= MAIN FUNCTION =============

def generate_diagram():
    """Generate a detailed database diagram with data"""
    
    print("\n" + "=" * 70)
    print("📊 DATABASE SCHEMA DIAGRAM")
    print("=" * 70)
    
    # Check if database exists
    if not check_database():
        print("\n💡 To create the database, run:")
        print("   python3 seed.py")
        return
    
    # Connect to database
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        print(f"✅ Connected to database successfully!\n")
    except Exception as e:
        print(f"❌ Error connecting to database: {e}")
        return
    
    # Get all tables (excluding sqlite internal tables)
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    tables = cursor.fetchall()
    
    if not tables:
        print("❌ No tables found in the database!")
        print("   The database file exists but has no tables.")
        print("   Run 'python3 seed.py' to create tables.")
        conn.close()
        return
    
    print(f"📋 Found {len(tables)} table(s)\n")
    
    # ========== TABLE DETAILS ==========
    for table in tables:
        table_name = table[0]
        row_count = get_table_count(cursor, table_name)
        
        print("-" * 70)
        print(f"\n📋 TABLE: {table_name.upper()}")
        print("-" * 70)
        print(f"📊 Total Rows: {row_count}")
        
        # Get column information
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        
        print("\n📝 Columns:")
        print("┌─────────────┬──────────────┬──────────┬────────────┐")
        print("│ Column Name │ Type         │ Nullable │ Primary Key │")
        print("├─────────────┼──────────────┼──────────┼────────────┤")
        
        for col in columns:
            col_name = col[1][:11].ljust(11)
            col_type = col[2][:12].ljust(12)
            nullable = "YES" if col[3] else "NO"
            pk = "🔑 YES" if col[5] else "   NO"
            print(f"│ {col_name} │ {col_type} │ {nullable}    │ {pk} │")
        
        print("└─────────────┴──────────────┴──────────┴────────────┘")
        
        # Foreign keys
        try:
            cursor.execute(f"PRAGMA foreign_key_list({table_name})")
            fks = cursor.fetchall()
            if fks:
                print("\n🔗 Foreign Keys:")
                for fk in fks:
                    print(f"  • {fk[3]} → {fk[2]}.{fk[4]}")
        except:
            pass
        
        # Sample data
        if row_count > 0:
            print(f"\n📄 Sample Data (showing up to 3 rows):")
            columns = get_column_names(cursor, table_name)
            sample_data = get_sample_data(cursor, table_name, 3)
            
            if sample_data and columns:
                # Print header
                header = "│ "
                for col in columns[:5]:  # Show first 5 columns
                    header += f"{col[:15].ljust(15)} │ "
                print("┌" + "─" * (len(header) - 2) + "┐")
                print(header)
                print("├" + "─" * (len(header) - 2) + "┤")
                
                # Print data
                for row in sample_data:
                    row_str = "│ "
                    for i, val in enumerate(row[:5]):
                        if val is None:
                            val = "NULL"
                        elif isinstance(val, str):
                            val = val[:13]
                        row_str += f"{str(val)[:15].ljust(15)} │ "
                    print(row_str)
                print("└" + "─" * (len(header) - 2) + "┘")
        else:
            print("\n📄 Sample Data: (Table is empty)")
        
        print("-" * 70)
    
    # ========== RELATIONSHIP DIAGRAM ==========
    print("\n" + "=" * 70)
    print("🔗 RELATIONSHIP DIAGRAM")
    print("=" * 70)
    
    # Get all table names for relationship detection
    tables_list = [table[0] for table in tables]
    
    if 'user' in tables_list and 'post' in tables_list:
        print("""
    ┌─────────────────┐         ┌─────────────────┐
    │      user       │         │      post       │
    ├─────────────────┤         ├─────────────────┤
    │ id (PK)         │◄────────│ id (PK)         │
    │ username (UK)   │         │ title           │
    │ password        │         │ content         │
    │ name            │         │ published       │
    │ role            │         │ created_at      │
    │ created_at      │         │ user_id (FK)    │
    └─────────────────┘         └─────────────────┘
    
    RELATIONSHIP: user (1) ──── (Many) post
    """)
    else:
        print("\n📋 Tables found:")
        for table in tables_list:
            print(f"  • {table}")
    
    # ========== STATISTICS ==========
    print("\n" + "=" * 70)
    print("📊 DATABASE STATISTICS")
    print("=" * 70)
    
    total_rows = 0
    for table in tables:
        table_name = table[0]
        count = get_table_count(cursor, table_name)
        total_rows += count
        print(f"  • {table_name}: {count} rows")
    
    print(f"\n  📌 Total rows across all tables: {total_rows}")
    print(f"  📌 Total tables: {len(tables)}")
    
    # ========== TABLE SCHEMA SUMMARY ==========
    print("\n" + "=" * 70)
    print("📝 TABLE SCHEMA SUMMARY")
    print("=" * 70)
    
    for table in tables:
        table_name = table[0]
        try:
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            col_names = [col[1] for col in columns]
            print(f"  • {table_name}: {', '.join(col_names)}")
        except:
            print(f"  • {table_name}: Unable to get schema")
    
    # ========== RECENT DATA ==========
    print("\n" + "=" * 70)
    print("🆕 RECENT ENTRIES")
    print("=" * 70)
    
    if 'user' in tables_list:
        print("\n👤 Recent Users (last 3):")
        try:
            cursor.execute("SELECT id, username, name, role, created_at FROM user ORDER BY created_at DESC LIMIT 3")
            users = cursor.fetchall()
            if users:
                for user in users:
                    created = user[4][:16] if user[4] else 'N/A'
                    print(f"  • ID: {user[0]}, @{user[1]}, {user[2]}, Role: {user[3]}, Joined: {created}")
            else:
                print("  No users found")
        except Exception as e:
            print(f"  Error: {e}")
    
    if 'post' in tables_list:
        print("\n📝 Recent Posts (last 3):")
        try:
            cursor.execute("SELECT id, title, published, created_at FROM post ORDER BY created_at DESC LIMIT 3")
            posts = cursor.fetchall()
            if posts:
                for post in posts:
                    status = "✅ Published" if post[2] else "📝 Draft"
                    created = post[3][:16] if post[3] else 'N/A'
                    print(f"  • ID: {post[0]}, '{post[1][:30]}', {status}, Created: {created}")
            else:
                print("  No posts found")
        except Exception as e:
            print(f"  Error: {e}")
    
    # ========== FOREIGN KEY RELATIONSHIPS ==========
    print("\n" + "=" * 70)
    print("🔗 FOREIGN KEY RELATIONSHIPS")
    print("=" * 70)
    
    has_fks = False
    for table in tables:
        table_name = table[0]
        try:
            cursor.execute(f"PRAGMA foreign_key_list({table_name})")
            fks = cursor.fetchall()
            if fks:
                has_fks = True
                print(f"\n  📌 {table_name}:")
                for fk in fks:
                    print(f"    • {fk[3]} → {fk[2]}.{fk[4]}")
        except:
            pass
    
    if not has_fks:
        print("  No foreign key relationships found.")
    
    # ========== TABLE SIZES ==========
    print("\n" + "=" * 70)
    print("💾 TABLE SIZES (Approximate)")
    print("=" * 70)
    
    for table in tables:
        table_name = table[0]
        try:
            # Get approximate size by calculating total character length
            cursor.execute(f"SELECT SUM(length({col[1]})) FROM {table_name}")
            size = cursor.fetchone()[0]
            if size and size > 0:
                print(f"  • {table_name}: ~{size:,} bytes")
            else:
                print(f"  • {table_name}: 0 bytes")
        except:
            print(f"  • {table_name}: Unable to calculate size")
    
    # ========== SQL CREATE STATEMENTS ==========
    print("\n" + "=" * 70)
    print("📝 SQL CREATE STATEMENTS")
    print("=" * 70)
    
    for table in tables:
        table_name = table[0]
        try:
            cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table_name}'")
            sql = cursor.fetchone()
            if sql and sql[0]:
                print(f"\n  -- {table_name}")
                print(f"  {sql[0]}")
            else:
                print(f"\n  -- {table_name}: No SQL statement found")
        except Exception as e:
            print(f"\n  -- {table_name}: Error getting SQL - {e}")
    
    # ========== DATABASE INFO ==========
    print("\n" + "=" * 70)
    print("ℹ️ DATABASE INFORMATION")
    print("=" * 70)
    
    # Get database size
    try:
        db_size = os.path.getsize(db_path)
        if db_size < 1024:
            size_str = f"{db_size} bytes"
        elif db_size < 1024 * 1024:
            size_str = f"{db_size / 1024:.2f} KB"
        else:
            size_str = f"{db_size / (1024 * 1024):.2f} MB"
        print(f"  • Database size: {size_str}")
    except:
        print(f"  • Database size: Unable to determine")
    
    print(f"  • Database path: {db_path}")
    print(f"  • Tables: {len(tables)}")
    
    # Close connection
    conn.close()
    
    print("\n" + "=" * 70)
    print("✅ DATABASE DIAGRAM COMPLETE!")
    print("=" * 70)

# ============= RUN THE SCRIPT =============

if __name__ == '__main__':
    generate_diagram()