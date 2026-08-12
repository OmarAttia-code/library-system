import sqlite3

def init_db():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. BOOKS Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS BOOKS (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            isbn TEXT UNIQUE NOT NULL,
            is_available INTEGER DEFAULT 1
        )
    ''')

    # 2. MEMBERS Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS MEMBERS (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            join_date DATE DEFAULT CURRENT_DATE
        )
    ''')

    # 3. LOANS Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS LOANS (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            member_id INTEGER NOT NULL,
            loan_date DATE DEFAULT CURRENT_DATE,
            due_date DATE NOT NULL,
            return_date DATE,
            fine_amount REAL DEFAULT 0.0,
            FOREIGN KEY (book_id) REFERENCES BOOKS (id) ON DELETE CASCADE, 
            FOREIGN KEY (member_id) REFERENCES MEMBERS (id) ON DELETE CASCADE
        )
    ''')#cascade for data integrity
    

    conn.commit()
    conn.close()
    print("library.db created and tables initialized successfully!") #intial test

if __name__ == "__main__":
    init_db()