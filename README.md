# autopath Project

## Overview
The `autopath` project is designed to facilitate the monitoring, scanning, and classification of files and user activities. It provides a user-friendly dashboard for interaction and utilizes JSON files for data storage.

## Directory Structure
```
autopath
├── data
│   ├── profile.json
│   ├── undo_log.json
│   └── activity_log.json
├── main.py
├── watcher.py
├── scanner.py
├── classifier.py
├── file_engine.py
├── dashboard.py
├── config.py
└── requirements.txt
```

## File Descriptions

- **data/profile.json**: Stores user profile information in JSON format.
- **data/undo_log.json**: Maintains a log of actions that can be undone, stored in JSON format.
- **data/activity_log.json**: Records user activities in JSON format for tracking purposes.
- **main.py**: Entry point for the application, initializing and orchestrating main functionality.
- **watcher.py**: Contains the `Watcher` class to monitor file changes and trigger actions.
- **scanner.py**: Includes the `Scanner` class to scan files or directories for specific patterns or data.
- **classifier.py**: Defines the `Classifier` class to categorize data based on criteria or models.
- **file_engine.py**: Provides utility functions for file handling, including reading and writing.
- **dashboard.py**: Contains the `Dashboard` class to manage the user interface and display information.
- **config.py**: Holds configuration settings for the application, such as file paths and parameters.
- **requirements.txt**: Lists dependencies required for the project, specifying packages and versions.

## Setup Instructions
1. Clone the repository to your local machine.
2. Navigate to the project directory.
3. Install the required dependencies using:
   ```
   pip install -r requirements.txt
   ```

## Usage
Run the application by executing the `main.py` file:
```
python main.py
```

## Contributing
Contributions are welcome! Please submit a pull request or open an issue for any enhancements or bug fixes.

## License
This project is licensed under the MIT License. See the LICENSE file for details.