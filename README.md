# 📚 Library Management System

A web-based Library Management System developed using **Python Flask, HTML, CSS, JavaScript, and JSON file storage**. This application helps librarians efficiently manage books, library members, book issuing, returning, and transaction records through a user-friendly interface.

## 📌 Project Overview

The Library Management System is designed to simplify daily library operations and reduce manual paperwork. It provides a centralized platform to maintain book records, manage members, track issued books, and monitor overdue returns.

The application uses JSON files for storing data instead of a traditional database.

## ✨ Features

### 1. Dashboard
- Displays total book copies.
- Shows available book copies.
- Displays currently issued books.
- Shows total registered members.
- Provides recent transaction information.
- Displays book category statistics.

### 2. Book Management
- Add new books.
- Edit existing book details.
- Delete book records.
- Search books by title, author, ISBN, or category.
- Filter books by category.
- Track total and available copies.
- Validate ISBN numbers.

### 3. Member Management
- Register new library members.
- Update member information.
- Delete member records.
- Search members.
- Maintain member details such as name, email, phone number, and address.

### 4. Book Issue Management
- Issue books to registered members.
- Select issue and due dates.
- Automatically update available book copies.
- Prevent issuing unavailable books.
- Prevent duplicate active issues of the same book to a member.

### 5. Book Return Management
- Record returned books.
- Automatically update available book copies.
- View pending and completed returns.
- Track overdue books.

### 6. Transaction History
- Maintain book issue and return records.
- Display transaction details.
- Track issue dates and due dates.
- Calculate overdue days.

### 7. Reports
- View currently issued books.
- View returned books.
- Identify overdue books.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| HTML5 | Webpage structure |
| CSS3 | Styling and layout |
| JavaScript | Frontend functionality |
| JSON | Data storage |
| Font Awesome | Icons |
| Chart.js | Graphs and statistics |

## 📂 Project Structure

```text
library-management-system/
│
├── app.py
│
├── requirements.txt
│
├── data/
│   ├── books.json
│   ├── members.json
│   └── transactions.json
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── templates/
│   ├── dashboard.html
│   ├── books.html
│   ├── members.html
│   ├── add_book.html
│   ├── edit_book.html
│   ├── add_member.html
│   ├── edit_member.html
│   ├── issue_book.html
│   ├── return_book.html
│   ├── transactions.html
│   ├── reports.html
│   └── about.html
│
└── README.md
```

## ⚙️ Installation and Setup

Follow these steps to run the project on your local computer.

### Step 1: Clone the Repository

```bash
git clone https://github.com/myselfshibam/library-management-system.git
```

### Step 2: Navigate to the Project Directory

```bash
cd library-management-system
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

**For Windows:**

```bash
venv\Scripts\activate
```

**For macOS/Linux:**

```bash
source venv/bin/activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
python app.py
```

### Step 7: Open in Browser

Open your browser and visit:

```text
http://127.0.0.1:5000
```

The Library Management System will now be running locally.

## 💾 Data Storage

The application uses JSON files to store information.

- **books.json:** Stores book details and availability.
- **members.json:** Stores registered member information.
- **transactions.json:** Stores book issuing and returning records.

The application automatically creates the required JSON files with sample records when they are missing.

## 🔐 Security and Validation

- CSRF protection for form submissions.
- Input validation for book and member details.
- Duplicate ISBN prevention.
- Duplicate member email prevention.
- Validation of issue and due dates.
- Prevention of deleting books or members with active transactions.

## 🎯 Objectives

1. To develop a computerized library management system.
2. To reduce manual record-keeping.
3. To simplify book issuing and returning processes.
4. To maintain accurate book and member information.
5. To track overdue books and transactions.
6. To provide an easy-to-use interface for library management.

## 🚀 Future Enhancements

- User authentication and role-based access.
- Database integration using MySQL or SQLite.
- Automated email notifications for due dates.
- Fine calculation for overdue books.
- Book reservation functionality.
- Export reports to PDF and Excel.
- Online book search and availability checking.

## 👩‍💻 Project Information

**Project Name:** Library Management System

**Project Type:** Web-Based Application

**Backend:** Python Flask

**Frontend:** HTML, CSS, JavaScript

**Storage:** JSON File Storage

**Framework:** Flask

## 📜 License

This project is developed for educational and academic purposes.

## 🙏 Acknowledgement

We would like to express our gratitude to our teachers and mentors for their guidance and support throughout the development of this project.

We also acknowledge the open-source community for providing useful tools and technologies that helped us complete this 
