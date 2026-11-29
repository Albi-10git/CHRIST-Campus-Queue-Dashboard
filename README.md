# CHRIST Campus Service Queue & Waiting-Time Intelligence Dashboard

A Python-based campus queue management application developed using Streamlit for the MCA411-2 Component 3 assignment.

## Project Overview

The CHRIST Campus Service Queue & Waiting-Time Intelligence Dashboard is designed to simplify student service management across different campus departments.

Students can register for services, generate digital tokens, track their token status and view department-wise waiting queues.

Administrators can manage queues, call the next student, update token statuses, manage departments and service counters, and monitor service performance.

## Features

### Student Portal
- Student token registration
- Department-specific service selection
- Token tracking
- Public department-wise live queue
- Estimated waiting-time display

### Administrator
- Secure administrator login
- View department-wise tokens
- Call the next student
- Update token status
- Add departments
- Add and manage service counters

### Analytics and Reports
- Average waiting time by department
- Waiting-time distribution
- Daily service usage trends
- Peak student arrival hours
- Historical dataset download

## Technologies Used

- Python
- Streamlit
- Pandas
- NumPy
- Matplotlib
- SQLite
- CSV

## Project Structure

```text
Christ_Queue_Dashboard/
│
├── app.py
├── database.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── pages/
│   ├── 1_Student_Portal.py
│   ├── 2_Queue_Management.py
│   ├── 3_Waiting_Time_Monitor.py
│   ├── 4_Analytics_Reports.py
│   └── 5_Department_Settings.py
│
└── data/
    └── campus_queue_dataset.csv
```

The SQLite database is created automatically when the application starts.

## Installation and Execution

1. Clone or download this repository.
2. Open the project folder in VS Code.
3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Run the application:

```bash
streamlit run app.py
```

7. Open the local application at:

`http://localhost:8501`

## Administrator Access

The default local demonstration password is `demo123`.

For deployment, configure a separate administrator password using Streamlit Secrets.

## Dataset Information

The historical dataset contains 1,000 simulated service records created for application demonstration and analytics.

It does not contain actual CHRIST University student or departmental records.

## Important Notes

- The application is a demonstration prototype and is not connected to official university systems.
- Waiting times are estimates based on historical average service duration and active counters.
- Public queue displays show token numbers and service information, not student names or register numbers.
- Persistent cloud storage requires a suitable hosted database.

## Future Enhancements

- Persistent cloud database integration
- Automatic live queue refresh
- SMS and email notifications
- Custom services for newly added departments
- Advanced waiting-time prediction

## Academic Project

**Course:** MCA411-2  
**Component:** Component 3 – Smart Dashboard Application Development  
**Institution:** CHRIST (Deemed to be University)
