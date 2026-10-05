from kivy.uix.screenmanager import Screen
from kivy.lang import Builder
import mysql.connector

Builder.load_file('ui/login.kv')

def create_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",          # your MySQL username
        password="12345",  # your MySQL password
        database="email_sender"       # your database name
    )

class LoginScreen(Screen):
    def login_user(self):
        email = self.ids.email.text
        password = self.ids.password.text
        
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            print("Login successful!")
            self.manager.current = 'home'
        else:
            print("Login failed! Invalid credentials.")

    def signup_user(self):
        email = self.ids.email.text
        password = self.ids.password.text

        conn = create_connection()
        cursor = conn.cursor()
        
        # Check if email already exists
        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        existing = cursor.fetchone()
        if existing:
            print("Email already exists.")
        else:
            cursor.execute("INSERT INTO users (email, password) VALUES (%s, %s)", (email, password))
            conn.commit()
            print("Signup successful!")
            self.manager.current = 'home'

        conn.close()
