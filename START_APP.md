# How to Start the Submission App

## Quick Start Guide

### Step 1: Navigate to Submission Folder
```bash
cd /Users/saithejas/Desktop/Project_Mad2_submission
```

### Step 2: Check Redis Status
```bash
# Check if Redis is running
redis-cli ping

# If not running, start Redis (macOS)
redis-server --daemonize yes

# Or start Redis in foreground
redis-server
```

### Step 3: Activate Virtual Environment
```bash
source venv/bin/activate
```

### Step 4: Start the Flask Application
```bash
# Method 1: Direct Python execution (Recommended)
python3 -m backend.app

# Method 2: Using Flask CLI
export FLASK_APP=backend.app:create_app
flask run -p 5050 --debug
```

### Step 5: Access the Application
- **Frontend**: http://localhost:5050/static/index.html
- **API Health Check**: http://localhost:5050/api/health
- **Admin Login**: 
  - Username: `admin`
  - Password: `admin123`

---

## Complete Start Sequence (All in One)

```bash
# 1. Navigate to submission folder
cd /Users/saithejas/Desktop/Project_Mad2_submission

# 2. Start Redis (if not running)
redis-cli ping || redis-server --daemonize yes

# 3. Activate virtual environment
source venv/bin/activate

# 4. Start the app
python3 -m backend.app
```

---

## Optional: Start MailHog (for Email Testing)

```bash
# Install MailHog (if not installed)
brew install mailhog

# Start MailHog
mailhog

# Access MailHog web UI at: http://localhost:8025
```

---

## Stop the Application

### Stop Flask App
```bash
# Kill by process name
pkill -f "backend.app"

# Or kill by port
lsof -ti:5050 | xargs kill -9
```

### Stop Redis (if needed)
```bash
pkill redis-server
```

---

## Troubleshooting

### Port Already in Use
```bash
# Check what's using port 5050
lsof -i:5050

# Kill the process
lsof -ti:5050 | xargs kill -9
```

### Redis Connection Error
```bash
# Start Redis
redis-server --daemonize yes

# Verify Redis is running
redis-cli ping
```

### Virtual Environment Issues
```bash
# If venv doesn't work, recreate it
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## Notes

- The app runs on **port 5050** (not 5000) to avoid macOS AirPlay Receiver conflicts
- Redis is **required** for caching
- MailHog is **optional** - emails will fail gracefully if not running
- The virtual environment is already set up in the submission folder
- Always activate the virtual environment before running the app

