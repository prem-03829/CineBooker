import os
import psycopg2
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

def init_database():
    conn = psycopg2.connect(os.environ['DATABASE_URL'])
    cur = conn.cursor()
    
    cur.execute("DROP TABLE IF EXISTS booking CASCADE")
    cur.execute("DROP TABLE IF EXISTS show CASCADE")
    cur.execute("DROP TABLE IF EXISTS theatre CASCADE")
    cur.execute("DROP TABLE IF EXISTS movie CASCADE")
    cur.execute("DROP TABLE IF EXISTS customer CASCADE")
    
    cur.execute("""
        CREATE TABLE movie (
            movie_id SERIAL PRIMARY KEY,
            title VARCHAR(200) NOT NULL,
            genre VARCHAR(100),
            duration INTEGER,
            release_date DATE
        )
    """)
    
    cur.execute("""
        CREATE TABLE theatre (
            theatre_id SERIAL PRIMARY KEY,
            name VARCHAR(200) NOT NULL,
            location VARCHAR(300)
        )
    """)
    
    cur.execute("""
        CREATE TABLE show (
            show_id SERIAL PRIMARY KEY,
            movie_id INTEGER REFERENCES movie(movie_id),
            theatre_id INTEGER REFERENCES theatre(theatre_id),
            show_time TIMESTAMP,
            price DECIMAL(10, 2)
        )
    """)
    
    cur.execute("""
        CREATE TABLE customer (
            customer_id SERIAL PRIMARY KEY,
            name VARCHAR(200) NOT NULL,
            email VARCHAR(200) UNIQUE NOT NULL,
            password VARCHAR(300) NOT NULL
        )
    """)
    
    cur.execute("""
        CREATE TABLE booking (
            booking_id SERIAL PRIMARY KEY,
            customer_id INTEGER REFERENCES customer(customer_id),
            show_id INTEGER REFERENCES show(show_id),
            seats INTEGER NOT NULL,
            total_amount DECIMAL(10, 2),
            booking_date TIMESTAMP
        )
    """)
    
    movies = [
        ('Inception', 'Sci-Fi', 148, '2024-01-15'),
        ('The Dark Knight', 'Action', 152, '2024-02-20'),
        ('Interstellar', 'Sci-Fi', 169, '2024-03-10'),
        ('Avengers: Endgame', 'Action', 181, '2024-04-05'),
        ('The Shawshank Redemption', 'Drama', 142, '2024-05-12'),
        ('Pulp Fiction', 'Crime', 154, '2024-06-18'),
        ('The Matrix', 'Sci-Fi', 136, '2024-07-22'),
        ('Forrest Gump', 'Drama', 142, '2024-08-30')
    ]
    
    for movie in movies:
        cur.execute(
            "INSERT INTO movie (title, genre, duration, release_date) VALUES (%s, %s, %s, %s)",
            movie
        )
    
    theatres = [
        ('PVR Cinemas', 'Downtown Mall, City Center'),
        ('INOX Theatre', 'Phoenix Marketcity, West End'),
        ('Cinepolis', 'Nexus Mall, East Zone'),
        ('Carnival Cinemas', 'Forum Mall, South District')
    ]
    
    for theatre in theatres:
        cur.execute(
            "INSERT INTO theatre (name, location) VALUES (%s, %s)",
            theatre
        )
    
    base_time = datetime.now()
    show_times = []
    for day_offset in range(7):
        for hour in [10, 13, 16, 19, 22]:
            show_time = base_time + timedelta(days=day_offset, hours=hour - base_time.hour, 
                                             minutes=-base_time.minute, seconds=-base_time.second)
            show_times.append(show_time)
    
    movie_ids = list(range(1, 9))
    theatre_ids = list(range(1, 5))
    prices = [150, 200, 250, 300]
    
    for i, show_time in enumerate(show_times[:20]):
        movie_id = movie_ids[i % len(movie_ids)]
        theatre_id = theatre_ids[i % len(theatre_ids)]
        price = prices[i % len(prices)]
        
        cur.execute(
            "INSERT INTO show (movie_id, theatre_id, show_time, price) VALUES (%s, %s, %s, %s)",
            (movie_id, theatre_id, show_time, price)
        )
    
    admin_password = generate_password_hash('admin123')
    cur.execute(
        "INSERT INTO customer (name, email, password) VALUES (%s, %s, %s)",
        ('Admin User', 'admin@admin.com', admin_password)
    )
    
    test_password = generate_password_hash('test123')
    cur.execute(
        "INSERT INTO customer (name, email, password) VALUES (%s, %s, %s)",
        ('Test User', 'test@example.com', test_password)
    )
    
    for show_id in range(1, 11):
        customer_id = 2
        seats = (show_id % 3) + 1
        cur.execute("SELECT price FROM show WHERE show_id = %s", (show_id,))
        result = cur.fetchone()
        if result:
            price = result[0]
            total_amount = price * seats
            booking_date = base_time - timedelta(days=(10 - show_id))
            
            cur.execute(
                "INSERT INTO booking (customer_id, show_id, seats, total_amount, booking_date) VALUES (%s, %s, %s, %s, %s)",
                (customer_id, show_id, seats, total_amount, booking_date)
            )
    
    conn.commit()
    cur.close()
    conn.close()
    print("Database initialized successfully!")
    print("\nTest credentials:")
    print("Admin: admin@admin.com / admin123")
    print("User: test@example.com / test123")

if __name__ == '__main__':
    init_database()
