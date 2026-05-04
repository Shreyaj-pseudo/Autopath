# Configuration settings for the autopath application

import os

# Define the base directory for the project
WATCH_FOLDER = os.path.expanduser("~/Downloads")
PROFILE_PATH = "data/profile.json"
UNDO_LOG_PATH = "data/undo_log.json"
ACTIVITY_LOG_PATH = "data/activity_log.json"
CONFIDENCE_THRESHOLD = 0.75
QUARANTINE_FOLDER = os.path.join(os.path.expanduser("~"), "AutoPath_Quarantine")
MAX_TEXT_CHARS = 3000 
# Other configuration settings can be added here as needed
# For example, you can define logging levels, API keys, etc.