# 📱 Student Attendance Management System

A full-stack mobile application designed to simplify and digitize student attendance management. The system provides separate functionalities for students, faculty members, and administrators, with a centralized backend for attendance processing, data management, and reporting.

Built using **React Native (Expo), Python, Django REST Framework, and PostgreSQL**, the application focuses on structured backend architecture, role-based access control, and efficient attendance management.

---

## 🚀 Project Overview

The Student Attendance Management System is developed to make traditional attendance management more organized, accessible, and efficient.

The application supports multiple user roles, allowing faculty members to manage attendance, students to access their attendance information, and administrators to manage records and generate reports.

The project emphasizes backend development, REST API integration, database management, authentication, and mobile application functionality.

## ✨ Key Features

### 👨‍🎓 Student Module
- Secure student authentication.
- View personal attendance records.
- Monitor attendance percentage.
- Access attendance information.

### 👨‍🏫 Faculty Module
- Faculty authentication and role-based access.
- Manage student attendance.
- Maintain attendance records.
- Access relevant attendance information.

### 🛡️ Admin Module
- Centralized attendance management.
- Manage student and faculty records.
- Access attendance reports.
- Export attendance data into CSV and Excel formats.

### ⚙️ System Features
- RESTful API architecture.
- Role-based access control.
- Centralized database management.
- Structured backend validation.
- Mobile-friendly user interface.
- Automated backend testing.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Mobile Application | React Native, Expo |
| Backend | Python, Django 5.2.7 |
| API Development | Django REST Framework |
| Database | PostgreSQL |
| API Communication | REST APIs |
| Data Export | CSV, Excel |
| Testing | Automated Backend Tests |
| Development Tools | Git, GitHub, Postman, VS Code |

## 🏗️ System Architecture

The application follows a client-server architecture.

```text
┌──────────────────────────────┐
│     React Native (Expo)      │
│       Mobile Application     │
└──────────────┬───────────────┘
               │
               │ REST API Requests
               ▼
┌──────────────────────────────┐
│       Django Backend         │
│                              │
│  Authentication & Validation │
│  Business Logic              │
│  Attendance Management       │
│  Role-Based Access Control   │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│         PostgreSQL           │
│       Database Layer         │
└──────────────────────────────┘
```

## 📂 Project Structure

```text
Student-Attendance-System/
│
├── attendance_backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── config/
│   ├── apps/
│   └── ...
│
├── attendance_mobile/
│   ├── app/
│   ├── assets/
│   ├── components/
│   ├── package.json
│   └── ...
│
└── README.md
```

*Note: Adjust the folder structure according to your final GitHub repository.*

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Student-Attendance-System
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd attendance_backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the environment:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your PostgreSQL database and environment variables.

Run database migrations:

```bash
python manage.py migrate
```

Start the development server:

```bash
python manage.py runserver
```

### 3. Mobile Application Setup

Open another terminal:

```bash
cd attendance_mobile
```

Install dependencies:

```bash
npm install
```

Start the Expo development server:

```bash
npx expo start
```

Run the application using an Expo-supported device or emulator.

## 🧪 Testing

Backend functionality was tested using automated test cases.

**Testing Result:**
- 82 backend tests passed.
- API functionality tested.
- Backend logic and application behavior validated.

## 🎯 Learning Outcomes & Technical Contributions

This project provided practical experience in:

- Developing RESTful APIs using Django REST Framework.
- Building mobile applications using React Native and Expo.
- Implementing backend business logic.
- Designing and managing relational databases.
- Integrating mobile applications with backend APIs.
- Implementing role-based access and authentication.
- Generating structured CSV and Excel reports.
- Writing and executing automated backend tests.
- Understanding full-stack application architecture.

## 🔮 Future Enhancements

- Push notifications for attendance updates.
- Advanced attendance analytics and dashboards.
- Improved reporting and visualization.
- Additional authentication and security enhancements.
- Integration with institutional attendance hardware where required.

## 👨‍💻 Developer

**Nikhil Keshav Mali**

MCA Student | Full Stack Developer

Interested in building scalable web applications, mobile applications, and backend systems.

- **GitHub:** [nikhilkeshavmali](https://github.com/nikhilkeshavmali)
- **LinkedIn:** [Nikhil Keshav Mali](https://www.linkedin.com/in/nikhilkeshavmali/)

---

⭐ If you find this project interesting, consider giving the repository a star!
