from flask import Flask, request, render_template, session, redirect, flash 
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'secret'

@app.route('/')
def home():

    success = request.args.get('login')
    return render_template('index.html', success=success)

    
    
@app.route('/bookings', methods=['GET', 'POST'])
def bookings():
    if request.method == 'POST':
        email = request.form['email']
        name = request.form['name']
        booking_date_str = request.form['date']

       
        if '@' not in email or '.' not in email:
            return render_template('bookings.html', error="Email must include @ and .")

        
        try:
            partySize = int(request.form['size'])
        except ValueError:
            return render_template('bookings.html', error="Party size must be a number.")

        if partySize < 1 or partySize > 9:
            return render_template('bookings.html', error="Party size must be between 1 and 9.")

        booking_date = datetime.strptime(booking_date_str, "%Y-%m-%d").date()
        if booking_date < datetime.today().date():
             return render_template('bookings.html', error="Bookind date must not be in the past.")

        connection_obj = sqlite3.connect('databases/primary.db')
        cursor = connection_obj.cursor()

        cursor.execute("""CREATE TABLE IF NOT EXISTS BOOKINGS(
            EMAIL TEXT,
            NAME TEXT,
            SIZE INTEGER,
            DATE TEXT
        )""")

        cursor.execute(
            "INSERT INTO BOOKINGS VALUES (?, ?, ?, ?)",
            (email, name, partySize, booking_date_str)
        )

        connection_obj.commit()
        connection_obj.close()

        return render_template('bookings.html', success="Booking successful!")

    return render_template('bookings.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['username']
        email = request.form['email']
        password = request.form['password']
        age = request.form['age']
        
        if name.isdigit():
            return render_template('register.html', error="Invalid Input - Name must not be a number!")
        

        if '@' not in email or '.' not in email:
            return render_template('register.html', error="Invalid Input - Email must include @ and .domain.")
        
        if len(password) < 8:
            return render_template('register.html', error="Invalid Input - Password must be longer than 8 characters long.")
        
        try:
            int(age)
        except ValueError:
            if age < 18:
                return render_template('register.html', error=f"Invalid input - Age must be a number over 18 - Your Input: {age}")

        print(f"User Logged in: {name}")
        

        connection_obj = sqlite3.connect('databases/primary.db')
        cursor = connection_obj.cursor()
        

        cursor.execute("""CREATE TABLE IF NOT EXISTS USERS(
            USERNAME VARCHAR(255), 
            EMAIL VARCHAR(255), 
            PASSWORD VARCHAR(255),
            AGE INTEGER(2)
        )""")
        

        cursor.execute("INSERT INTO USERS VALUES (?, ?, ?, ?)", (name, email, password, age))
        
        connection_obj.commit()
        connection_obj.close()  
        
        return render_template('register.html', success = f"Registration Successful!")
    
 
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('databases/primary.db')
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM USERS WHERE EMAIL = ? AND PASSWORD = ?",
            (email, password)
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            session['user'] = email
            flash("Login successful!")
            return redirect('/?login=success')
        else:
            return render_template('login.html', error="Login failed")

    return render_template('login.html')

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

if __name__ == '__main__':
    app.run(debug=True)