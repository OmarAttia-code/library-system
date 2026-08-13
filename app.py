import sqlite3
from datetime import date, timedelta
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('library.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/books')
def list_books():
    query = request.args.get('query', '').strip()
    conn = get_db_connection()
    
    if query:
        books = conn.execute('''
            SELECT * FROM BOOKS 
            WHERE title LIKE ? OR author LIKE ? OR isbn LIKE ?
        ''', (f'%{query}%', f'%{query}%', f'%{query}%')).fetchall()
    else:
        books = conn.execute('SELECT * FROM BOOKS').fetchall()
        
    conn.close()
    return render_template('books.html', books=books, query=query)

@app.route('/books/add', methods=['POST'])
def add_book():
    title = request.form.get('title')
    author = request.form.get('author')
    isbn = request.form.get('isbn')

    if title and author and isbn:
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO BOOKS (title, author, isbn) VALUES (?, ?, ?)',
                         (title, author, isbn))
            conn.commit()
        except sqlite3.IntegrityError:
            pass
        finally:
            conn.close()

    return redirect(url_for('list_books'))

@app.route('/books/delete/<int:id>', methods=['POST'])
def delete_book(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM BOOKS WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('list_books'))

@app.route('/books/edit/<int:id>', methods=['GET', 'POST'])
def edit_book(id):
    conn = get_db_connection()
    
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        isbn = request.form['isbn']
        is_available = 1 if request.form.get('is_available') else 0
        
        conn.execute('''
            UPDATE BOOKS 
            SET title = ?, author = ?, isbn = ?, is_available = ? 
            WHERE id = ?
        ''', (title, author, isbn, is_available, id))
        conn.commit()
        conn.close()
        return redirect(url_for('list_books'))
    
    book = conn.execute('SELECT * FROM BOOKS WHERE id = ?', (id,)).fetchone()
    conn.close()
    return render_template('edit_book.html', book=book)

@app.route('/members')
def list_members():
    query = request.args.get('query', '').strip()
    conn = get_db_connection()
    
    if query:
        members = conn.execute('''
            SELECT * FROM MEMBERS 
            WHERE name LIKE ? OR email LIKE ? OR phone LIKE ?
        ''', (f'%{query}%', f'%{query}%', f'%{query}%')).fetchall()
    else:
        members = conn.execute('SELECT * FROM MEMBERS').fetchall()
        
    conn.close()
    return render_template('members.html', members=members, query=query)

@app.route('/members/add', methods=['POST'])
def add_member():
    name = request.form.get('name')
    email = request.form.get('email')
    phone = request.form.get('phone')

    if name and email:
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO MEMBERS (name, email, phone) VALUES (?, ?, ?)',
                         (name, email, phone))
            conn.commit()
        except sqlite3.IntegrityError:
            pass
        finally:
            conn.close()

    return redirect(url_for('list_members'))

@app.route('/members/delete/<int:id>', methods=['POST'])
def delete_member(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM MEMBERS WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('list_members'))

@app.route('/members/edit/<int:id>', methods=['GET', 'POST'])
def edit_member(id):
    conn = get_db_connection()
    
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        
        conn.execute('''
            UPDATE MEMBERS 
            SET name = ?, email = ?, phone = ? 
            WHERE id = ?
        ''', (name, email, phone, id))
        conn.commit()
        conn.close()
        return redirect(url_for('list_members'))
    
    member = conn.execute('SELECT * FROM MEMBERS WHERE id = ?', (id,)).fetchone()
    conn.close()
    return render_template('edit_member.html', member=member)

@app.route('/loans')
def list_loans():
    conn = get_db_connection()
    
    loans = conn.execute('''
        SELECT LOANS.id, BOOKS.title, MEMBERS.name, LOANS.loan_date, LOANS.due_date, LOANS.return_date 
        FROM LOANS
        JOIN BOOKS ON LOANS.book_id = BOOKS.id
        JOIN MEMBERS ON LOANS.member_id = MEMBERS.id
    ''').fetchall()
    
    available_books = conn.execute('SELECT * FROM BOOKS WHERE is_available = 1').fetchall()
    members = conn.execute('SELECT * FROM MEMBERS').fetchall()
    
    conn.close()
    return render_template('loans.html', loans=loans, books=available_books, members=members)

@app.route('/loans/add', methods=['POST'])
def add_loan():
    book_id = request.form.get('book_id')
    member_id = request.form.get('member_id')
    
    if book_id and member_id:
        loan_date = date.today()
        due_date = loan_date + timedelta(days=14)
        
        conn = get_db_connection()
        conn.execute('INSERT INTO LOANS (book_id, member_id, loan_date, due_date) VALUES (?, ?, ?, ?)',
                     (book_id, member_id, loan_date, due_date))
        conn.execute('UPDATE BOOKS SET is_available = 0 WHERE id = ?', (book_id,))
        conn.commit()
        conn.close()
        
    return redirect(url_for('list_loans'))

@app.route('/loans/return/<int:id>', methods=['POST'])
def return_loan(id):
    conn = get_db_connection()
    loan = conn.execute('SELECT book_id FROM LOANS WHERE id = ?', (id,)).fetchone()
    
    if loan:
        return_date = date.today()
        conn.execute('UPDATE LOANS SET return_date = ? WHERE id = ?', (return_date, id))
        conn.execute('UPDATE BOOKS SET is_available = 1 WHERE id = ?', (loan['book_id'],))
        conn.commit()
        
    conn.close()
    return redirect(url_for('list_loans'))

@app.route('/reports')
def reports():
    conn = get_db_connection()
    
    total_books = conn.execute('SELECT COUNT(*) FROM BOOKS').fetchone()[0]
    total_members = conn.execute('SELECT COUNT(*) FROM MEMBERS').fetchone()[0]
    active_loans = conn.execute('SELECT COUNT(*) FROM LOANS WHERE return_date IS NULL').fetchone()[0]
    
    most_borrowed = conn.execute('''
        SELECT BOOKS.title, COUNT(LOANS.book_id) as borrow_count 
        FROM LOANS 
        JOIN BOOKS ON LOANS.book_id = BOOKS.id 
        GROUP BY LOANS.book_id 
        ORDER BY borrow_count DESC 
        LIMIT 5
    ''').fetchall()

    loans = conn.execute('''
        SELECT LOANS.id, BOOKS.title, MEMBERS.name, LOANS.loan_date, LOANS.due_date, LOANS.return_date 
        FROM LOANS
        JOIN BOOKS ON LOANS.book_id = BOOKS.id
        JOIN MEMBERS ON LOANS.member_id = MEMBERS.id
    ''').fetchall()
    
    overdue_loans = []
    today = date.today()
    
    for loan in loans:
        due_date = date.fromisoformat(loan['due_date'])
        
        if loan['return_date']:
            end_date = date.fromisoformat(loan['return_date'])
        else:
            end_date = today
            
        if end_date > due_date:
            days_late = (end_date - due_date).days
            fine = days_late * 5 
            
            loan_dict = dict(loan)
            loan_dict['days_late'] = days_late
            loan_dict['fine'] = fine
            overdue_loans.append(loan_dict)
            
    conn.close()
    return render_template('reports.html', overdue_loans=overdue_loans, total_books=total_books, total_members=total_members, active_loans=active_loans, most_borrowed=most_borrowed)

if __name__ == '__main__':
    app.run(debug=True, port=5001)