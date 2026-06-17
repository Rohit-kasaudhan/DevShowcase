# DevShowcase: Student Project Showcase Hub 🚀

A modern, full-stack Flask application where student developers can publish their side projects, build their portfolios, explore classmates' creations, and interact via Likes and Bookmarks.

Designed with a premium dark-themed, glassmorphic UI using HTML5, Vanilla CSS, and Vanilla JavaScript.

---

## 🌟 Key Features

- 👤 **Student Auth System**: Secure user registration and login with encrypted password storage.
- 📁 **Project Media Uploads**: Supports uploading custom cover images and demo video showcases.
- 🔗 **GitHub & Demo Integration**: Embed source code links and live preview URLs directly.
- ⚡ **Asynchronous Likes & Bookmarks**: Dynamic toggling powered by custom Vanilla JS APIs (Fetch) without page reloads.
- 🔍 **Search & Tag Discovery**: Instant global search across descriptions, skills, and tags, with tag filters and sorting options (Newest vs. Most Liked).
- 🖥️ **Creator Dashboards**: Personalized profiles displaying student project lists, saved bookmarks, and aggregation metrics (e.g., total likes).
- ❓ **Community Help Hub**: Share development issues or request coding guidance, search questions by category, and reply publicly with threaded discussion.
- 💬 **Global Community Chatroom**: A public room for active student developers to chat in real-time, showing online member rosters and basic message delete moderation.
- 🔔 **Instant Notifications**: Receive immediate warning/alert badges on your navbar when other users reply to your help requests.
- ℹ️ **About the Developer Page**: Dedicated portal featuring Rohit Kasaudhan (CSE student developer), core vision/mission statements, skill metrics, and contact portals.
- 📱 **Responsive Design**: Mobile-friendly, fluid grids, and collapse drawer navigation.

---

## 🛠️ Tech Stack

- **Backend**: Python, Flask, Flask-SQLAlchemy (ORM), Flask-Login (Sessions)
- **Database**: SQLite (Default out-of-the-box SQL database), MySQL (Supported via env var)
- **Frontend**: HTML5, Vanilla CSS (CSS variables, flexbox, CSS grids), Vanilla JavaScript (AJAX/Fetch)

---

## 📂 Folder Structure

```text
/
├── app/
│   ├── __init__.py           # Application Factory, last_seen hooks, migrations
│   ├── config.py             # App configurations (file paths, sizes, extensions)
│   ├── models.py             # Models (User, Project, Like, Bookmark, HelpRequest, HelpReply, ChatMessage, Notification)
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py           # Register, login, and logout endpoints
│   │   ├── main.py           # Homepage, search, user profiles, dashboard, about developer
│   │   └── community.py      # Help Hub channels, global chat, user notification read states
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css     # Responsive, glassmorphic custom dark theme styles
│   │   ├── js/
│   │   │   └── main.js       # UI menus, flash dismiss timeouts, like/bookmark Fetch calls
│   │   └── uploads/          # Directory where project images/videos are stored
│   └── templates/            # Jinja2 templates
│       ├── base.html         # Base layout structure with alerts and navbar badges
│       ├── register.html     # Registration form page
│       ├── login.html        # Login page
│       ├── index.html        # Explore feed & search homepage
│       ├── dashboard.html    # Student management dashboard
│       ├── profile.html      # Public student bio/portfolio
│       ├── about.html        # Developer bio, contact forms, visit link (Rohit Kasaudhan)
│       ├── notifications.html# Unread notifications feeds list
│       ├── project_detail.html# Detailed project views
│       ├── create_project.html# Upload new project page
│       ├── edit_project.html # Edit project details
│       └── community/
│           ├── help_index.html # Community Help Requests gallery
│           ├── create_help.html# Submit new help ticket
│           ├── help_detail.html# Threaded discussion & replies form
│           └── chat.html      # Global community chatroom viewport
├── run.py                    # Flask development server runner
├── requirements.txt          # Python dependencies
├── schema.sql                # MySQL initialization script (optional fallback)
└── README.md                 # Project documentation
```

---

## 🚀 Setup & Installation

### 1. Clone & Set Up Directory
Create your workspace directory and move inside:
```bash
git clone <repository-url> dev-showcase
cd dev-showcase
```

### 2. Create Virtual Environment
Create and activate a python virtual environment:
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
Install all required libraries specified in requirements:
```bash
pip install -r requirements.txt
```

### 4. Database Configuration (SQLite)
By default, the application is pre-configured to use **SQLite** (a self-contained, serverless SQL database). 

Upon starting the server for the first time, Flask will automatically create a local SQLite database at `instance/showcase.db` and generate all tables. **No manual SQL installation or configuration is needed for local development.**

#### Optional: Configuring MySQL (For Production)
If you prefer to use MySQL:
1. Log in to your MySQL server and run the script inside [schema.sql](file:///C:/Users/KIIT0001/desktop/intensive_AI_D1/agy-cli-projects/schema.sql) to create the schema and tables:
   ```bash
   mysql -u root -p < schema.sql
   ```
2. Create a `.env` file in the root directory of the project and specify your MySQL connection string:
   ```ini
   SECRET_KEY=your-custom-production-key
   DATABASE_URL=mysql+pymysql://<db_username>:<db_password>@<db_host>:<db_port>/student_showcase
   ```

### 5. Run the Application
Start the local Flask server:
```bash
python run.py
```
Open your browser and navigate to: `http://127.0.0.1:5000`

---

## ⚠️ Important Upload Limits

- **Image Formats**: `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp` (Max 10MB)
- **Video Formats**: `.mp4`, `.webm`, `.ogg`, `.mov` (Max 40MB)
- **Global Payload Limit**: 50MB (controlled in `app/config.py` via `MAX_CONTENT_LENGTH`)

---

## 🔒 Production Readiness

- Change the default `SECRET_KEY` in your `.env` or system environment variable before deploying.
- In production, disable debug mode (`FLASK_DEBUG=False`).
- Use a production WSGI server (e.g. `gunicorn` for Linux or `waitress` for Windows):
  ```bash
  pip install gunicorn
  gunicorn run:app
  ```
