# Project Structure

This project follows the submission structure as required:

```
Project_Mad2_submission/
├── frontend/
│   └── src/
│       ├── components/
│       │   ├── AuthComponent.vue      # Authentication component
│       │   └── ParkingLotComponent.vue # Parking lot display component
│       └── index.html                  # Main HTML file
├── backend/
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── admin.py                   # Admin routes
│   │   ├── auth.py                    # Authentication routes
│   │   ├── user.py                    # User routes
│   │   └── utils.py                   # Utility functions
│   ├── models/
│   │   ├── __init__.py
│   │   └── models.py                  # Database models
│   ├── __init__.py
│   ├── app.py                         # Flask application factory
│   ├── config.py                      # Configuration
│   ├── extensions.py                  # Flask extensions
│   ├── email_service.py               # Email service
│   └── scheduler.py                   # Scheduled jobs
├── requirements.txt                   # Python dependencies
└── README.md                          # Project documentation
```

## Notes

- All imports have been updated to work with the new structure
- Models are located in `backend/models/models.py`
- Routes are in `backend/routes/`
- Vue components are in `frontend/src/components/`
- Main HTML file is in `frontend/src/index.html`

## Running the Project

1. Navigate to the project directory
2. Create virtual environment: `python3 -m venv .venv`
3. Activate: `source .venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Start Redis: `redis-server`
6. Run the app: `python3 -m backend.app`


