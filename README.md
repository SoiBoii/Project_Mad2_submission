# Vehicle Parking App - V2

A comprehensive multi-user parking management system built with Flask, Vue.js, and modern web technologies.

## 🚀 Project Overview

This is a full-stack parking management application that allows administrators to manage parking lots and users to book/release parking spots. The system features role-based access control, real-time statistics, automated reports, and a modern responsive UI.

## 🏗️ Architecture

- **Backend**: Flask (Python) with SQLAlchemy ORM
- **Frontend**: Vue.js 3 via CDN with Composition API (no build tools required)
- **Database**: SQLite with programmatic creation
- **Caching**: Redis for performance optimization
- **Task Queue**: Celery for background jobs
- **Authentication**: JWT tokens with refresh mechanism
- **UI Framework**: Bootstrap 5 with Bootstrap Icons
- **Charts**: Chart.js for data visualization

**Note**: The frontend uses Vue.js 3 via CDN for simplicity and easy deployment. No Node.js, npm, or build tools (like Vite) are required.

## 📋 Features

### 🔐 Authentication & Authorization
- JWT-based authentication with access and refresh tokens
- Role-based access control (Admin/User)
- Automatic token refresh for expired sessions
- Secure password hashing with Werkzeug
- Session management with localStorage

### 👨‍💼 Admin Features
- **Dashboard**: Real-time statistics with interactive charts
- **Lot Management**: Create, edit, delete parking lots
- **User Management**: View all registered users
- **Spot Monitoring**: Real-time spot occupancy tracking
- **Analytics**: Bar charts for lot occupancy, doughnut charts for summary

### 👤 User Features
- **Dashboard**: Personal statistics and recent activity
- **Parking Search**: Browse and book available parking spots
- **Reservation Management**: View booking history and release spots
- **Data Export**: Download parking history as CSV
- **Cost Tracking**: Automatic parking cost calculation

### 🔧 System Features
- **Real-time Updates**: Live data refresh without page reload
- **Responsive Design**: Mobile-friendly interface
- **Form Validation**: Client and server-side validation
- **Error Handling**: Comprehensive error messages and notifications
- **Caching**: Redis-backed caching for improved performance
- **Background Jobs**: Celery tasks for reports and exports

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.10+
- Redis server
- Git

### 1. Clone the Repository
```bash
git clone https://github.com/SoiBoii/vehicle-parking-app.git
cd vehicle-parking-app
```

### 2. Create Virtual Environment
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Install and Start Redis
```bash
# macOS (using Homebrew)
brew install redis
brew services start redis

# Ubuntu/Debian
sudo apt-get install redis-server
sudo systemctl start redis

# Windows (using Chocolatey)
choco install redis-64
redis-server
```

### 5. Environment Configuration (Optional)
Create a `.env` file in the project root for custom configuration:
```env
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-here
DATABASE_PATH=instance/app.sqlite
REDIS_URL=redis://localhost:6379/0
CACHE_DEFAULT_TIMEOUT=300
ADMIN_DEFAULT_USERNAME=admin
ADMIN_DEFAULT_PASSWORD=admin123
ADMIN_DEFAULT_EMAIL=admin@example.com
MAIL_SENDER=noreply@example.com
MAIL_RECIPIENT_FALLBACK=user@example.com
```

### 6. Run the Application

#### Start Flask Server
```bash
# Method 1: Using Flask CLI (Recommended)
export FLASK_APP=backend.app:create_app
flask run -p 5050 --debug

# Method 2: Direct Python execution
python -m backend.app
```

#### Start Celery Workers (Optional - for background jobs)

**Prerequisites:**
- Redis must be running (checked automatically)
- Virtual environment activated

**Method 1: Using Helper Scripts (Recommended)**
```bash
# Start Celery Worker
./start_celery_worker.sh

# OR Start Celery Beat (Scheduler) in separate terminal
./start_celery_beat.sh

# OR Use the main helper script
./start_celery.sh worker      # Start worker only
./start_celery.sh beat        # Start beat only
./start_celery.sh both        # Start both in background
```

**Method 2: Manual Commands**
```bash
# Activate virtual environment first
source .venv/bin/activate

# Terminal 1 - Celery Worker (for processing tasks)
celery -A backend.celery_app.celery_app worker --loglevel=INFO

# Terminal 2 - Celery Beat (for scheduled jobs)
celery -A backend.celery_app.celery_app beat --loglevel=INFO
```

**What Each Component Does:**
- **Celery Worker**: Processes async tasks like CSV exports
- **Celery Beat**: Runs scheduled tasks (daily reminders, monthly reports)

**Note:** If Celery is not running, CSV exports will work synchronously as a fallback.

### 7. Access the Application
- **Frontend**: http://localhost:5050/static/index.html
- **API Health**: http://localhost:5050/api/health
- **Admin Login**: username: `admin`, password: `admin123`

## 📁 Project Structure

```
Project_Mad2/
├── backend/
│   ├── __init__.py
│   ├── app.py                 # Flask application factory
│   ├── config.py              # Configuration management
│   ├── extensions.py          # Flask extensions initialization
│   ├── models.py              # SQLAlchemy models
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py            # Authentication endpoints
│   │   ├── admin.py           # Admin management endpoints
│   │   ├── user.py            # User operations endpoints
│   │   └── utils.py           # Utility functions
│   ├── celery_app.py          # Celery configuration
│   └── tasks.py               # Background tasks
├── frontend/
│   └── index.html             # Vue.js SPA application
├── instance/
│   ├── app.sqlite             # SQLite database (auto-created)
│   └── exports/               # CSV export files
├── requirements.txt           # Python dependencies
├── .gitignore                 # Git ignore rules
└── README.md                  # This file
```

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/refresh` - Token refresh
- `GET /api/auth/me` - Get current user profile

### Admin Endpoints
- `GET /api/admin/users` - List all users
- `GET /api/admin/lots` - List all parking lots
- `POST /api/admin/lots` - Create new parking lot
- `PUT /api/admin/lots/{id}` - Update parking lot
- `DELETE /api/admin/lots/{id}` - Delete parking lot
- `GET /api/admin/lots/{id}/spots` - Get lot spot details
- `GET /api/admin/stats` - Get admin statistics

### User Endpoints
- `GET /api/user/lots` - List available parking lots
- `POST /api/user/book` - Book a parking spot
- `POST /api/user/release` - Release a parking spot
- `GET /api/user/reservations` - Get user reservations
- `GET /api/user/stats` - Get user statistics
- `POST /api/user/export` - Trigger CSV export
- `GET /api/user/export/{task_id}` - Download exported CSV

### System Endpoints
- `GET /api/health` - Health check

## 🗄️ Database Schema

### Users Table
- `id` (Primary Key)
- `username` (Unique)
- `email` (Unique)
- `password_hash`
- `role` (admin/user)
- `created_at`

### Parking Lots Table
- `id` (Primary Key)
- `prime_location_name`
- `price_per_hour`
- `address`
- `pin_code`
- `number_of_spots`
- `created_at`

### Parking Spots Table
- `id` (Primary Key)
- `lot_id` (Foreign Key)
- `status` (A=Available, O=Occupied)

### Reservations Table
- `id` (Primary Key)
- `spot_id` (Foreign Key)
- `user_id` (Foreign Key)
- `start_time`
- `end_time`
- `parking_cost`
- `remarks`

## 🎯 User Roles & Permissions

### Admin (Superuser)
- Create, edit, delete parking lots
- View all users and their information
- Monitor spot occupancy in real-time
- Access comprehensive analytics and charts
- Manage system-wide statistics

### User (Regular User)
- Register and login to the system
- Browse available parking lots
- Book parking spots (automatic assignment)
- Release occupied spots
- View personal booking history
- Export booking data as CSV
- Access personal statistics

## 🔄 Background Jobs

### Daily Reminders
- **Schedule**: Daily at configured time
- **Purpose**: Send reminders to users about available parking
- **Implementation**: Celery task with Redis broker

### Monthly Reports
- **Schedule**: First day of every month
- **Purpose**: Generate and send activity reports
- **Content**: Booking statistics, most used lots, spending summary

### CSV Export
- **Trigger**: User-initiated
- **Purpose**: Generate downloadable CSV of user's parking history
- **Features**: Async processing with progress tracking

## 🎨 Frontend Features

### Vue.js 3 Composition API
- Reactive state management
- Component-based architecture
- Modern JavaScript features
- TypeScript-ready structure

### UI Components
- **Navigation**: Role-based tab navigation
- **Forms**: Validated input forms with error handling
- **Modals**: Bootstrap modals for detailed views
- **Charts**: Interactive Chart.js visualizations
- **Notifications**: Toast notification system
- **Tables**: Responsive data tables
- **Cards**: Information display cards

### Responsive Design
- Mobile-first approach
- Bootstrap 5 grid system
- Adaptive layouts for all screen sizes
- Touch-friendly interface

## 🔧 Configuration Options

### Environment Variables
- `SECRET_KEY`: Flask secret key for sessions
- `JWT_SECRET_KEY`: JWT token signing key
- `DATABASE_PATH`: SQLite database file path
- `REDIS_URL`: Redis connection URL
- `CACHE_DEFAULT_TIMEOUT`: Default cache timeout in seconds
- `ADMIN_DEFAULT_*`: Default admin account settings

### Flask Configuration
- Debug mode for development
- CORS enabled for frontend communication
- SQLAlchemy database configuration
- JWT token expiration settings
- Redis cache configuration

## 🚀 Deployment

### Development
```bash
# Start all services
redis-server &
celery -A backend.celery_app.celery_app worker --loglevel=INFO &
celery -A backend.celery_app.celery_app beat --loglevel=INFO &
flask run -p 5050 --debug
```

### Production Considerations
- Use production WSGI server (Gunicorn)
- Configure reverse proxy (Nginx)
- Set up SSL certificates
- Use production Redis instance
- Configure proper logging
- Set up monitoring and health checks

## 🧪 Testing

### Automated Verification Script
The project includes a comprehensive verification script that tests all functionalities:

```bash
# Run verification script
source .venv/bin/activate
python verify_app.py

# Or with custom URL
python verify_app.py --url http://localhost:5050
```

**What it verifies:**
- ✅ Flask server availability
- ✅ Redis connection and caching
- ✅ Celery worker status
- ✅ Database connectivity
- ✅ User registration and authentication
- ✅ Admin login and token refresh
- ✅ Admin API endpoints (create/list lots, stats, users)
- ✅ User API endpoints (book/release spots, reservations, stats)
- ✅ CSV export functionality (sync and async)
- ✅ Redis caching effectiveness
- ✅ Celery tasks (daily reminders, monthly reports, CSV export)
- ✅ Database operations and relationships

**Output:**
- Color-coded terminal output with test results
- JSON results file: `verification_results.json`
- Summary report with passed/failed counts

### Manual Testing Checklist
- [ ] User registration and login
- [ ] Admin lot creation and management
- [ ] User parking spot booking
- [ ] Spot release and cost calculation
- [ ] CSV export functionality
- [ ] Chart rendering and data accuracy
- [ ] Responsive design on mobile devices
- [ ] Error handling and validation

### API Testing
Use tools like Postman or curl to test API endpoints:

```bash
# Test health endpoint
curl http://localhost:5050/api/health

# Test user registration
curl -X POST http://localhost:5050/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","email":"test@example.com","password":"password123"}'
```

## 🐛 Troubleshooting

### Common Issues

#### Port 5000 Already in Use
```bash
# Kill process using port 5000
lsof -ti :5000 | xargs kill -9

# Or use a different port
flask run -p 5050
```

#### Redis Connection Error
```bash
# Check if Redis is running
redis-cli ping

# Start Redis if not running
brew services start redis  # macOS
sudo systemctl start redis  # Linux
```

#### Database Issues
```bash
# Delete database to recreate
rm instance/app.sqlite

# Restart Flask to recreate database
flask run -p 5050
```

#### Celery Worker Issues
```bash
# Check if Redis is running first
redis-cli ping  # Should return "PONG"

# Check Celery worker status
source .venv/bin/activate
celery -A backend.celery_app.celery_app inspect active

# Check registered tasks
celery -A backend.celery_app.celery_app inspect registered

# Restart workers
pkill -f celery
./start_celery_worker.sh  # Or use manual command below

# Manual restart
source .venv/bin/activate
celery -A backend.celery_app.celery_app worker --loglevel=INFO
```

**Common Celery Issues:**
- **"No nodes replied"**: Worker not running, start with `./start_celery_worker.sh`
- **"Connection refused"**: Redis not running, start with `redis-server` or `brew services start redis`
- **"ImportError"**: Make sure virtual environment is activated
- **Tasks not executing**: Check worker logs for errors

## 📊 Performance Optimization

### Caching Strategy
- Redis caching for frequently accessed data
- API response caching with configurable timeouts
- Chart data caching for better performance

### Database Optimization
- Indexed foreign keys for faster queries
- Efficient relationship loading
- Query optimization for large datasets

### Frontend Optimization
- Vue.js reactive updates for minimal DOM manipulation
- Chart.js canvas rendering for smooth animations
- Bootstrap CDN for faster loading

## 🔒 Security Features

### Authentication Security
- JWT tokens with expiration
- Secure password hashing
- Token refresh mechanism
- Session management

### Input Validation
- Client-side form validation
- Server-side input sanitization
- XSS protection
- SQL injection prevention

### API Security
- Role-based access control
- Request validation
- Error message sanitization
- CORS configuration

## 📈 Monitoring & Logging

### Application Logs
- Flask debug logging in development
- Celery task logging
- Error tracking and reporting
- Performance metrics

### Health Checks
- API health endpoint
- Database connectivity checks
- Redis connection monitoring
- Service status indicators

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

### Code Style
- Follow PEP 8 for Python code
- Use meaningful variable names
- Add comments for complex logic
- Maintain consistent formatting

## 📄 License

This project is created for educational purposes as part of Modern Application Development II course requirements.

## 👥 Authors

- **Sai Thejas** - Full-stack development and implementation

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the API documentation
3. Test with the provided examples
4. Check server logs for error details

---

## 🎯 Project Requirements Fulfilled

✅ **Core Frameworks**: Flask, Vue.js, Bootstrap, SQLite, Redis, Celery  
✅ **Authentication**: JWT-based with role management  
✅ **Admin Features**: Lot management, user monitoring, analytics  
✅ **User Features**: Booking, releasing, history, export  
✅ **Background Jobs**: Daily reminders, monthly reports, CSV export  
✅ **Performance**: Redis caching, optimized queries  
✅ **UI/UX**: Responsive design, modern interface, charts  
✅ **Validation**: Frontend and backend validation  
✅ **Security**: Input sanitization, XSS protection  

This application fully satisfies all requirements specified in the Modern Application Development II project statement.