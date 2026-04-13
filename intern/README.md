# Internship and Industrial Training Portal

A Flask-based web application for managing student internships and company placements.

## Features

### For Students
- Register and create a profile
- Upload resume and skills
- Browse internship opportunities
- Get skill-based recommendations
- Apply for internships
- Track application status
- Receive placement offers

### For Companies
- Register company profile
- Post internship opportunities
- View applications from students
- Filter candidates based on skills and CGPA
- Shortlist and select candidates
- Offer placements to selected interns

## Technology Stack

- **Backend**: Python Flask
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: HTML5, CSS3, JavaScript
- **Authentication**: Session-based authentication

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation Steps

1. Navigate to the project directory:
```bash
cd internship_portal
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
```bash
# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Run the application:
```bash
python app.py
```

6. Open your browser and visit:
```
http://localhost:5000
```

## Default Login Credentials

The system comes pre-populated with sample companies for testing:

### Company Accounts
| Company | Email | Password |
|---------|-------|----------|
| Infosys | hr@infosys.com | company123 |
| Wipro | careers@wipro.com | company123 |
| Siemens | recruitment@siemens.com | company123 |
| TCS | careers@tcs.com | company123 |
| Google | careers@google.com | company123 |

### Student Accounts
Students need to register through the registration page.

## Database Schema

### Users
- Stores authentication information for both students and companies

### Students
- Profile information including skills, education, and resume

### Companies
- Company profile with industry, location, and description

### Internships
- Internship postings with requirements, duration, and vacancies

### Applications
- Student applications with status tracking and match scores

### Placements
- Records of successful placements

## Project Structure

```
internship_portal/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── student_dashboard.html
│   ├── student_profile.html
│   ├── company_dashboard.html
│   ├── company_profile.html
│   ├── post_internship.html
│   ├── internships.html
│   ├── internship_detail.html
│   ├── apply.html
│   ├── view_applications.html
│   ├── resume_filter.html
│   ├── 404.html
│   └── 500.html
├── static/               # Static files
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
└── uploads/              # Resume uploads directory
```

## Key Features Explained

### Skill Matching Algorithm
The system calculates a match score between student skills and internship requirements:
- Compares student skills with required skills
- Calculates percentage match
- Highlights matched and missing skills

### Resume Filtering
Companies can filter candidates based on:
- Minimum skill match percentage
- Minimum CGPA requirement

### Application Workflow
1. Student applies for internship
2. System calculates match score
3. Company reviews applications
4. Company updates status (Shortlisted → Interviewed → Selected/Rejected)
5. Selected students get placement records

## License

This project is for educational purposes.
