import os
import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('SESSION_SECRET', 'your-secret-key-here')

def get_db_connection():
    conn = psycopg2.connect(os.environ['DATABASE_URL'])
    return conn

@app.route('/')
def home():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("""
        SELECT m.*, COUNT(b.booking_id) as booking_count
        FROM movie m
        LEFT JOIN show s ON m.movie_id = s.movie_id
        LEFT JOIN booking b ON s.show_id = b.show_id
        WHERE m.release_date <= CURRENT_DATE
        GROUP BY m.movie_id
        ORDER BY booking_count DESC
        LIMIT 6
    """)
    featured_movies = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('home.html', movies=featured_movies)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        
        if not name or not email or not password:
            flash('All fields are required!', 'danger')
            return redirect(url_for('register'))
        
        hashed_password = generate_password_hash(password)
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        try:
            cur.execute(
                "INSERT INTO customer (name, email, password) VALUES (%s, %s, %s)",
                (name, email, hashed_password)
            )
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except psycopg2.IntegrityError:
            conn.rollback()
            flash('Email already exists!', 'danger')
        finally:
            cur.close()
            conn.close()
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT * FROM customer WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['customer_id']
            session['user_name'] = user['name']
            session['user_email'] = user['email']
            flash('Login successful!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Invalid email or password!', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

@app.route('/movies')
def movies():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM movie ORDER BY release_date DESC")
    all_movies = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('movies.html', movies=all_movies)

@app.route('/shows/<int:movie_id>')
def shows(movie_id):
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("SELECT * FROM movie WHERE movie_id = %s", (movie_id,))
    movie = cur.fetchone()
    
    cur.execute("""
        SELECT s.*, t.name as theatre_name, t.location, m.title as movie_title
        FROM show s
        JOIN theatre t ON s.theatre_id = t.theatre_id
        JOIN movie m ON s.movie_id = m.movie_id
        WHERE s.movie_id = %s AND s.show_time >= CURRENT_TIMESTAMP
        ORDER BY s.show_time
    """, (movie_id,))
    show_list = cur.fetchall()
    
    cur.close()
    conn.close()
    return render_template('shows.html', movie=movie, shows=show_list)

@app.route('/book/<int:show_id>', methods=['GET', 'POST'])
def book(show_id):
    if 'user_id' not in session:
        flash('Please login to book tickets!', 'warning')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        seats = int(request.form['seats'])
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("SELECT price FROM show WHERE show_id = %s", (show_id,))
        show = cur.fetchone()
        
        if not show:
            flash('Show not found!', 'danger')
            cur.close()
            conn.close()
            return redirect(url_for('home'))
        
        total_amount = show['price'] * seats
        
        cur.execute(
            """INSERT INTO booking (customer_id, show_id, seats, total_amount, booking_date)
               VALUES (%s, %s, %s, %s, %s)""",
            (session['user_id'], show_id, seats, total_amount, datetime.now())
        )
        conn.commit()
        cur.close()
        conn.close()
        
        flash(f'Booking successful! Total amount: ₹{total_amount}', 'success')
        return redirect(url_for('home'))
    
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("""
        SELECT s.*, t.name as theatre_name, t.location, m.title, m.genre, m.duration
        FROM show s
        JOIN theatre t ON s.theatre_id = t.theatre_id
        JOIN movie m ON s.movie_id = m.movie_id
        WHERE s.show_id = %s
    """, (show_id,))
    show = cur.fetchone()
    cur.close()
    conn.close()
    
    return render_template('book.html', show=show)

@app.route('/admin')
def admin():
    if 'user_email' not in session or not session['user_email'].endswith('@admin.com'):
        flash('Admin access only!', 'danger')
        return redirect(url_for('home'))
    
    return render_template('admin.html')

@app.route('/admin/reports/max-bookings')
def report_max_bookings():
    if 'user_email' not in session or not session['user_email'].endswith('@admin.com'):
        flash('Admin access only!', 'danger')
        return redirect(url_for('home'))
    
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("""
        SELECT m.movie_id, m.title, m.genre, COUNT(b.booking_id) as total_bookings,
               SUM(b.seats) as total_seats_booked, SUM(b.total_amount) as total_revenue
        FROM movie m
        LEFT JOIN show s ON m.movie_id = s.movie_id
        LEFT JOIN booking b ON s.show_id = b.show_id
        GROUP BY m.movie_id, m.title, m.genre
        ORDER BY total_bookings DESC
    """)
    movies = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template('report_max_bookings.html', movies=movies)

@app.route('/admin/reports/revenue-per-theatre')
def report_revenue_theatre():
    if 'user_email' not in session or not session['user_email'].endswith('@admin.com'):
        flash('Admin access only!', 'danger')
        return redirect(url_for('home'))
    
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("""
        SELECT t.theatre_id, t.name, t.location,
               COUNT(b.booking_id) as total_bookings,
               SUM(b.total_amount) as total_revenue,
               SUM(b.seats) as total_seats_sold
        FROM theatre t
        LEFT JOIN show s ON t.theatre_id = s.theatre_id
        LEFT JOIN booking b ON s.show_id = b.show_id
        GROUP BY t.theatre_id, t.name, t.location
        ORDER BY total_revenue DESC NULLS LAST
    """)
    theatres = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template('report_revenue_theatre.html', theatres=theatres)

@app.route('/admin/reports/upcoming-shows')
def report_upcoming_shows():
    if 'user_email' not in session or not session['user_email'].endswith('@admin.com'):
        flash('Admin access only!', 'danger')
        return redirect(url_for('home'))
    
    movie_id = request.args.get('movie_id', type=int)
    
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("SELECT * FROM movie ORDER BY title")
    all_movies = cur.fetchall()
    
    shows = []
    selected_movie = None
    if movie_id:
        cur.execute("SELECT * FROM movie WHERE movie_id = %s", (movie_id,))
        selected_movie = cur.fetchone()
        
        cur.execute("""
            SELECT s.*, t.name as theatre_name, t.location, m.title as movie_title
            FROM show s
            JOIN theatre t ON s.theatre_id = t.theatre_id
            JOIN movie m ON s.movie_id = m.movie_id
            WHERE s.movie_id = %s AND s.show_time >= CURRENT_TIMESTAMP
            ORDER BY s.show_time
        """, (movie_id,))
        shows = cur.fetchall()
    
    cur.close()
    conn.close()
    
    return render_template('report_upcoming_shows.html', 
                         movies=all_movies, 
                         shows=shows, 
                         selected_movie=selected_movie)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
