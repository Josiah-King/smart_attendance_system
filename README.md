# 🎓 Smart Attendance Management System

A web-based Smart Attendance Management System that uses **Facial Recognition** to automatically record student attendance. The system eliminates proxy attendance, improves accuracy, and provides real-time monitoring.

---

## 🚀 Features

* 🔐 User Authentication (Admin & Lecturer roles)
* 🧑‍🎓 Student Registration with Face Capture
* 📷 Real-time Face Recognition using webcam
* ✅ Automatic Attendance Recording
* 📊 Attendance Reports and Tracking
* 🗄 Centralized Database Management

---

## 🛠️ Technologies Used

* **Backend:** Django (Python)
* **Frontend:** HTML, CSS, Bootstrap
* **Database:** SQLite
* **Computer Vision:** OpenCV, face_recognition
* **Environment:** Python Virtual Environment (venv)

---

## ⚙️ How It Works

1. Register students and capture facial data
2. System converts images into face encodings
3. Webcam captures live video during attendance
4. Faces are detected and matched with stored data
5. Attendance is automatically recorded in the database

---

## 💻 Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/smart-attendance-system.git
cd smart-attendance-system
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

```bash
venv\Scripts\activate   # Windows
source venv/bin/activate   # Mac/Linux
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run Migrations

```bash
python manage.py migrate
```

### 6. Create Superuser

```bash
python manage.py createsuperuser
```

### 7. Run the Server

```bash
python manage.py runserver
```

### 8. Open in Browser

`
http://127.0.0.1:8000/
`


## 📸 Screenshots
*Add screenshots of your system here:*
* Login Page
* Admin Dashboard
* Lecturer Dashboard
* Face Recognition in action
* Attendance Reports

## ⚠️ Challenges
* Lighting conditions affecting face recognition
* Initial setup of facial recognition libraries

## 🔮 Future Improvements
* Deploy system to cloud (AWS, Heroku, etc.)
* Improve recognition accuracy under different conditions
* Add mobile application support
* Enhance UI/UX

## 📌 Use Cases
* Universities and Colleges
* Schools
* Workplaces (Employee Attendance)
* Events and Conferences
  

👨‍💻 Author
Josiah Chege
Bachelor of Science in Computer Science
Chuka University
