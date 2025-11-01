# CineBook – Movie Ticket Booking System

A comprehensive movie ticket booking system built with Flask, PostgreSQL, and Bootstrap for a DBMS mini project.

## Features

### User Features
- **User Registration & Login**: Secure authentication with password hashing
- **Browse Movies**: View all available movies with details
- **Show Listings**: See all available shows for a selected movie
- **Ticket Booking**: Book tickets for any show with seat selection
- **Dark/Light Mode Toggle**: Switch between dark and light themes with persistent preference
- **Responsive Design**: Mobile-friendly interface using Bootstrap 5

### Admin Features
- **Admin Dashboard**: Centralized access to reports and analytics
- **Three Analytical Reports**:
  1. Movies with Maximum Bookings
  2. Revenue per Theatre
  3. Upcoming Shows by Movie

## Technology Stack

- **Backend**: Python 3.11, Flask
- **Database**: PostgreSQL (via Replit)
- **Frontend**: HTML5, CSS3, JavaScript
- **UI Framework**: Bootstrap 5
- **Icons**: Font Awesome 6
- **Security**: Werkzeug (password hashing)

## Database Schema

### Tables

1. **MOVIE**
   - movie_id (Primary Key)
   - titlea
   - genre
   - duration
   - release_date

2. **THEATRE**
   - theatre_id (Primary Key)
   - name
   - location

3. **SHOW**
   - show_id (Primary Key)
   - movie_id (Foreign Key)
   - theatre_id (Foreign Key)
   - show_time
   - price

4. **CUSTOMER**
   - customer_id (Primary Key)
   - name
   - email (Unique)
   - password (Hashed)

5. **BOOKING**
   - booking_id (Primary Key)
   - customer_id (Foreign Key)
   - show_id (Foreign Key)
   - seats
   - total_amount
   - booking_date

## Setup Instructions

### 1. Initialize Database

Run the database initialization script to create tables and populate sample data:

```bash
python init_db.py
```

This will:
- Create all necessary tables
- Insert sample movies (8 movies)
- Insert sample theatres (4 theatres)
- Insert sample shows (20 shows)
- Create test user accounts
- Generate sample booking data

### 2. Run the Application

Start the Flask development server:

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## Test Credentials

### Admin Account
- **Email**: admin@admin.com
- **Password**: admin123
- **Access**: Full admin dashboard and reports

### Regular User Account
- **Email**: test@example.com
- **Password**: test123
- **Access**: Standard user features (browse, book tickets)

## Project Structure

```
.
├── app.py                      # Main Flask application
├── init_db.py                  # Database initialization script
├── templates/                  # HTML templates
│   ├── base.html              # Base template with navigation
│   ├── home.html              # Home page
│   ├── register.html          # User registration
│   ├── login.html             # User login
│   ├── movies.html            # All movies listing
│   ├── shows.html             # Show details for a movie
│   ├── book.html              # Ticket booking page
│   ├── admin.html             # Admin dashboard
│   ├── report_max_bookings.html       # Report 1
│   ├── report_revenue_theatre.html    # Report 2
│   └── report_upcoming_shows.html     # Report 3
├── static/
│   ├── css/
│   │   └── style.css          # Custom styling
│   └── js/
│       └── script.js          # JavaScript functionality
└── README.md                  # This file
```

## Routes

### Public Routes
- `/` - Home page with featured movies
- `/register` - User registration
- `/login` - User login
- `/logout` - User logout
- `/movies` - List all movies
- `/shows/<movie_id>` - Show details for a movie

### Protected Routes (Login Required)
- `/book/<show_id>` - Book tickets for a show

### Admin Routes (Admin Access Only)
- `/admin` - Admin dashboard
- `/admin/reports/max-bookings` - Movies with maximum bookings
- `/admin/reports/revenue-per-theatre` - Revenue analysis per theatre
- `/admin/reports/upcoming-shows` - Upcoming shows by movie

## Reports

### 1. Movies with Maximum Bookings
**SQL Query:**
```sql
SELECT m.movie_id, m.title, m.genre, 
       COUNT(b.booking_id) as total_bookings,
       SUM(b.seats) as total_seats_booked, 
       SUM(b.total_amount) as total_revenue
FROM movie m
LEFT JOIN show s ON m.movie_id = s.movie_id
LEFT JOIN booking b ON s.show_id = b.show_id
GROUP BY m.movie_id, m.title, m.genre
ORDER BY total_bookings DESC
```

### 2. Revenue per Theatre
**SQL Query:**
```sql
SELECT t.theatre_id, t.name, t.location,
       COUNT(b.booking_id) as total_bookings,
       SUM(b.total_amount) as total_revenue,
       SUM(b.seats) as total_seats_sold
FROM theatre t
LEFT JOIN show s ON t.theatre_id = s.theatre_id
LEFT JOIN booking b ON s.show_id = b.show_id
GROUP BY t.theatre_id, t.name, t.location
ORDER BY total_revenue DESC NULLS LAST
```

### 3. Upcoming Shows by Movie
**SQL Query:**
```sql
SELECT s.*, t.name as theatre_name, t.location, m.title as movie_title
FROM show s
JOIN theatre t ON s.theatre_id = t.theatre_id
JOIN movie m ON s.movie_id = m.movie_id
WHERE s.movie_id = ? AND s.show_time >= CURRENT_TIMESTAMP
ORDER BY s.show_time
```

## Security Features

- **Password Hashing**: All passwords are hashed using Werkzeug's security module
- **Session Management**: Secure session handling with Flask sessions
- **Admin Authorization**: Routes protected with admin email verification
- **SQL Injection Prevention**: Parameterized queries using psycopg2
- **Input Validation**: Form validation on both client and server side

## Sample Data

The `init_db.py` script includes:
- **8 Movies**: Popular titles across different genres
- **4 Theatres**: Various locations
- **20 Shows**: Mix of times and prices
- **2 Users**: Admin and test user
- **10 Bookings**: Sample booking history

## Development Notes

- The application runs on Flask's development server (not for production)
- Debug mode is enabled for easier development
- All database connections use environment variables
- Bootstrap CDN is used for styling
- Font Awesome CDN is used for icons

## Future Enhancements

- Seat map visualization
- Booking history for users
- Email confirmation for bookings
- Payment gateway integration
- Movie poster uploads
- Rating and review system
- Theatre seat management
- Admin CRUD operations
- Booking cancellation
- Advanced search and filters

## License

This is an academic project for DBMS coursework.

## Contributors

DBMS Mini Project - CineBook Team
