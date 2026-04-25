# 🚀 Hackathon Registration System (Flask + MongoDB)

## 📊 Project Overview
This project is a full-stack Hackathon Registration System developed using Flask and MongoDB. It allows users to register for a hackathon event through a web interface, while the backend processes and stores data in a NoSQL database.

---

## 🎯 Objectives
- Simplify hackathon registration process  
- Store participant data efficiently using MongoDB  
- Provide admin functionality for managing registrations  

---

## 🔧 Technologies Used
- Frontend: HTML, CSS, JavaScript  
- Backend: Python (Flask)  
- Database: MongoDB  
- Library: PyMongo  

---

## 🗄️ Database (MongoDB)
- MongoDB is used for storing participant data  
- Data is stored in collections (e.g., users/registrations)  
- PyMongo is used to connect Flask with MongoDB  
- Flexible schema allows easy data handling  

---

## ⚙️ Features
- User registration form  
- Data storage in MongoDB  
- Admin login system  
- Admin dashboard to view participants  
- File upload support  
- Form validation  

---

## 🧠 Project Workflow
1. User fills registration form  
2. Data is sent to Flask backend  
3. Backend stores data in MongoDB  
4. Admin can view/manage registered users  

---

## 📂 Project Structure
hackathon-registration-system/
│
├── app.py
├── requirements.txt
├── uploads/
│
├── templates/
│ ├── index.html
│ ├── admin.html
│ └── admin_login.html
│
├── static/
│ └── style.css


---

## ▶️ How to Run the Project

1. Install dependencies:
   pip install flask pymongo
   2. Add your MongoDB connection string in `app.py`:

MongoClient("your_mongodb_connection_string")


3. Run the application:

python app.py


4. Open browser:

http://127.0.0.1:5000/


---

## 📈 Output
- Users can register successfully  
- Data is stored in MongoDB  
- Admin can view and manage registrations  

---

## 🔮 Future Improvements
- Add authentication system  
- Email confirmation  
- Deploy project online  
- Improve UI/UX  

---

## 📌 Conclusion
This project demonstrates full-stack web development using Flask and MongoDB, integrating frontend, backend, and NoSQL database to build a scalable real-world application.

---

## 👨‍💻 Author
Mohit Rana  
M.Sc Data Science Student  
