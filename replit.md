# Overview

This is a comprehensive dental clinic management system built with Flask, featuring patient management, appointment booking, billing, and Google Calendar integration. The system provides a bilingual interface (English/Arabic) with RTL support and includes authentication for staff members. The application enables clinic staff to manage patient records, schedule appointments, track visits, handle invoicing and payments, and view financial analytics.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
The frontend uses a traditional server-side rendered approach with Flask templates and Jinja2. Bootstrap 5 provides responsive UI components with custom CSS variables for consistent theming (primary: #0066CC, accent: #00CC99). The application supports bilingual functionality through Flask-Babel with automatic RTL layout switching for Arabic content. JavaScript handles client-side interactions including AJAX form submissions, patient lookup, appointment slot selection, and chart rendering with Chart.js.

## Backend Architecture  
The system follows a Flask blueprint pattern for modular organization:
- **Main blueprint** handles core functionality (booking, dashboard, patient management)
- **Auth blueprint** manages authentication and session handling
- **Database layer** uses SQLAlchemy ORM with SQLite for data persistence
- **Internationalization** implemented via Flask-Babel for English/Arabic support

## Authentication System
Simple session-based authentication with two approaches:
- Environment variable admin password for quick access
- Database user authentication with bcrypt password hashing
- Login required decorator protects administrative routes
- Session management for user state persistence

## Database Design
SQLAlchemy models represent core entities:
- **Patient**: Demographics and contact information with civil ID as unique identifier
- **Service**: Bilingual service catalog with pricing
- **Appointment**: Scheduling with Google Calendar integration support
- **Visit**: Medical visit records and doctor notes
- **Invoice/Payment**: Billing system with status tracking

## Calendar Integration
Google Calendar API integration through service account or OAuth:
- Automatic event creation for appointments
- Event synchronization with clinic calendar
- Support for event deletion and updates
- Configurable calendar ID via environment variables

# External Dependencies

## Core Framework Dependencies
- **Flask**: Web application framework
- **SQLAlchemy**: Database ORM and migrations
- **Flask-Babel**: Internationalization and localization
- **bcrypt**: Password hashing for security

## Frontend Libraries
- **Bootstrap 5**: UI framework via CDN
- **Chart.js**: Revenue analytics and data visualization
- **Font Awesome**: Icon library
- **Google Fonts**: Typography (Poppins for English, Cairo for Arabic)

## Google Services Integration
- **Google Calendar API**: Appointment synchronization
- **Google OAuth2**: Authentication for calendar access
- **Service Account**: Server-to-server calendar integration

## Database
- **SQLite**: Primary data storage with file-based database
- **better-sqlite3**: High-performance SQLite driver (referenced in requirements)

## Environment Configuration
- **ADMIN_PASSWORD**: Administrative access
- **GOOGLE_CLIENT_ID/SECRET**: OAuth credentials
- **GOOGLE_SERVICE_ACCOUNT_FILE**: Service account for calendar API
- **GOOGLE_CALENDAR_ID**: Target calendar for appointment sync
- **DATABASE_URL**: Database connection string
- **SESSION_SECRET**: Flask session encryption key