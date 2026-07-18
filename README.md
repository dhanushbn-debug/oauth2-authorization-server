# OAuth2 Authorization Server using Flask

## Overview

This project is a complete **OAuth2 Authorization Server** built from scratch using **Python** and **Flask**. It implements the OAuth 2.0 Authorization Code Flow without using high-level OAuth libraries such as Authlib or Flask-JWT-Extended. JWT generation and verification are implemented manually using **PyJWT** to better understand the internal working of OAuth2 and JSON Web Tokens.

The project demonstrates secure user authentication, client registration, authorization code generation, JWT access tokens, refresh tokens, protected APIs, password management, and session handling.

---

## Features

### User Authentication

* User Registration
* User Login
* Remember Me functionality
* User Logout
* Change Password
* Forgot Password
* Password Reset using secure token

### OAuth2 Features

* OAuth Client Registration
* Authorization Endpoint (`/authorize`)
* Authorization Code Generation
* Authorization Code Expiration
* Token Endpoint (`/token`)
* JWT Access Token Generation
* Refresh Token Generation
* Refresh Token Flow
* Protected API using Bearer Token
* OAuth Client Demo

### User APIs

* Get All Users
* Get User by ID
* Update User
* Delete User

---

## Technologies Used

* Python
* Flask
* Flask-SQLAlchemy
* MySQL
* Flask-Bcrypt
* PyJWT
* HTML
* CSS
* Requests Library

---

## Project Structure

```text
OAuth2-Authorization-Server/
│
├── app.py
├── config.py
├── models.py
├── extensions.py
├── requirements.txt
│
├── routes/
│   └── auth.py
│
├── templates/
│
├── static/
│   ├── css/
│   └── images/
│
└── README.md
```

---

## OAuth2 Authorization Code Flow

```
User
 │
 ▼
Login
 │
 ▼
Register OAuth Client
 │
 ▼
Client Requests Authorization
 │
 ▼
/authorize
 │
 ▼
User Grants Permission
 │
 ▼
Authorization Code Generated
 │
 ▼
/token
 │
 ▼
JWT Access Token
+
Refresh Token
 │
 ▼
Protected API (/api/profile)
```

---

## API Endpoints

### Authentication

| Method | Endpoint  | Description       |
| ------ | --------- | ----------------- |
| GET    | /register | Registration Page |
| POST   | /register | Register User     |
| GET    | /login    | Login Page        |
| POST   | /login    | User Login        |
| GET    | /logout   | Logout            |

---

### OAuth2

| Method   | Endpoint         | Description                            |
| -------- | ---------------- | -------------------------------------- |
| GET      | /client/register | Client Registration Page               |
| POST     | /client/register | Register OAuth Client                  |
| GET/POST | /authorize       | Authorization Endpoint                 |
| POST     | /token           | Exchange Authorization Code for Tokens |
| POST     | /refresh         | Generate New Access Token              |
| GET      | /api/profile     | Protected Resource                     |

---

### User APIs

| Method | Endpoint    |
| ------ | ----------- |
| GET    | /users      |
| GET    | /users/{id} |
| PUT    | /users/{id} |
| DELETE | /users/{id} |

---

## Security Features

* Password hashing using Flask-Bcrypt
* JWT Access Tokens
* Refresh Tokens
* Authorization Code Expiration
* One-Time Authorization Codes
* Session Management
* Secure Password Reset Tokens
* Protected APIs using Bearer Authentication

---

## How to Run the Project

### Clone the Repository

```bash
git clone https://github.com/dhanushbn-debug/oauth2-authorization-server.git
```

### Navigate to the Project

```bash
cd oauth2-authorization-server
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure the Database

* Install MySQL
* Create a database
* Update the database configuration in `config.py`

### Run the Application

```bash
python app.py
```

The application will run at:

```
http://127.0.0.1:5000
```

---

## What I Learned

Through this project I gained practical experience with:

* OAuth2 Authorization Code Flow
* JWT Authentication
* Refresh Token Management
* Flask Session Handling
* Cookies and Session Security
* Password Hashing
* SQLAlchemy ORM
* REST API Development
* Client Registration
* Protected Resource APIs
* Authentication vs Authorization
* Secure Web Application Development

---

## Future Improvements

* Role-Based Access Control (RBAC)
* OAuth2 PKCE Support
* Email Integration for Password Reset
* Docker Deployment
* API Documentation using Swagger/OpenAPI
* Unit Testing
* HTTPS Configuration
* Production Deployment

---

## Author

**Dhanush B N**

Computer Science Engineering Student

Built as a learning project to understand OAuth2 and JWT authentication by implementing the protocol from scratch using Flask.
