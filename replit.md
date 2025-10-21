# CineBook - Movie Ticket Booking System

## Overview

CineBook is a comprehensive movie ticket booking system designed as a DBMS mini project. The application allows users to browse movies, view available shows at different theaters, and book tickets with seat selection. It includes an admin dashboard with analytical reports for tracking bookings, revenue, and show schedules. The system demonstrates core database concepts including relational design, foreign key relationships, and complex SQL queries for reporting.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Application Framework
**Problem**: Need a lightweight, Python-based web framework for rapid development
**Solution**: Flask web framework with Jinja2 templating
**Rationale**: Flask provides simplicity and flexibility for a database-focused application without unnecessary complexity. Jinja2 templates enable clean separation of presentation logic.

### Authentication & Security
**Problem**: Secure user authentication and password storage
**Solution**: Werkzeug's password hashing (generate_password_hash, check_password_hash)
**Rationale**: Built-in password hashing provides secure credential storage without external dependencies. Session-based authentication tracks logged-in users.

### Database Architecture
**Problem**: Relational data management for movies, theaters, shows, and bookings
**Solution**: PostgreSQL with psycopg2 adapter
**Schema Design**:
- **MOVIE**: Stores movie catalog (title, genre, duration, release_date)
- **THEATRE**: Theater information (name, location)
- **SHOW**: Links movies to theaters with showtimes and pricing
- **CUSTOMER**: User accounts with hashed passwords
- **BOOKING**: Ticket purchases linking customers to shows

**Key Relationships**:
- SHOW references MOVIE and THEATRE (many-to-many relationship)
- BOOKING references CUSTOMER and SHOW
- Uses SERIAL primary keys for auto-incrementing IDs
- RealDictCursor for dictionary-based query results

**Rationale**: Normalized schema prevents data redundancy while maintaining referential integrity through foreign key constraints.

### Frontend Architecture
**Problem**: Responsive, user-friendly interface with theme customization
**Solution**: Bootstrap 5 with Font Awesome icons and Dark/Light Mode Toggle
**Components**:
- Base template with navigation and session management
- Template inheritance for consistent layout
- Mobile-responsive grid system
- JavaScript for form validation and UX enhancements
- Dark/Light mode toggle with localStorage persistence

**Dark Mode Implementation**:
- CSS custom properties (CSS variables) for dynamic theming
- Toggle button in navbar to switch between light and dark themes
- User preference stored in localStorage for persistence across sessions
- Smooth color transitions between themes
- High contrast ratios in both modes for accessibility
- Applies globally to all pages via base template inheritance

**Rationale**: Bootstrap provides production-ready components and responsive design without custom CSS development. Font Awesome adds visual clarity. The dark mode feature enhances user experience by allowing theme customization based on personal preference, with automatic persistence.

### User Role Management
**Problem**: Differentiate between regular users and administrators
**Solution**: Email-based role detection (emails ending with '@admin.com' get admin access)
**Implementation**: Session variables track user role; templates conditionally render admin features
**Rationale**: Simple role management suitable for educational project without complex permission systems

### Reporting & Analytics
**Problem**: Provide business insights to administrators
**Solution**: Three SQL-based analytical reports:
1. **Movies with Max Bookings**: Aggregates bookings per movie with revenue calculation
2. **Revenue per Theatre**: Totals revenue and seat sales by theater location
3. **Upcoming Shows**: Filtered view of future shows by selected movie

**Rationale**: Demonstrates SQL aggregation functions (COUNT, SUM), JOINs, and GROUP BY operations for business intelligence

### Session Management
**Problem**: Maintain user state across requests
**Solution**: Flask session with secret key stored in environment variables
**Rationale**: Server-side sessions provide security while environment-based configuration supports deployment flexibility

## External Dependencies

### Database Service
- **PostgreSQL**: Primary data store accessed via DATABASE_URL environment variable
- **psycopg2**: PostgreSQL adapter for Python with RealDictCursor for result formatting

### Frontend Libraries (CDN)
- **Bootstrap 5.3.0**: UI framework for responsive design
- **Font Awesome 6.4.0**: Icon library for visual elements

### Python Packages
- **Flask**: Web framework
- **Werkzeug**: Security utilities (included with Flask)
- **psycopg2**: PostgreSQL database adapter

### Environment Configuration
- **DATABASE_URL**: PostgreSQL connection string
- **SESSION_SECRET**: Flask session encryption key (defaults to 'your-secret-key-here')

### Initialization
- **init_db.py**: Database schema setup script that:
  - Drops existing tables (CASCADE)
  - Creates fresh schema
  - Seeds sample data for movies, theaters, shows, and test users
  - Pre-hashes admin and test user passwords