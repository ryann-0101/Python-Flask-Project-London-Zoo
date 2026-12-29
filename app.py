#module imports 
from flask import Flask, request, render_template, session, redirect
import sqlite3
import calendar
from datetime import date, datetime
from flask import flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'secret'

#Home Page
@app.route('/')
def home():
    return render_template('index.html',) #Loads home page

#Register Page
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        #requesting details from html form
        email = request.form['email']
        firstName = request.form['fname']
        surname = request.form['surname']
        username = request.form['username']
        plain_password = request.form['pword']
        confirm_password = request.form['pword2']


    #REGISTRATION VALIDATION CHECKS
        if '@' not in email or '.' not in email:
            return render_template('register.html', error="Email must include @ and .")

        if len(firstName) < 2 or len(surname) < 2:
            return render_template('register.html', error="Invalid first name or surname!")

        if len(plain_password) < 8:
            return render_template('register.html', error="Password does not meet length requirements - 8+ char.")

        if not any(char.isdigit() for char in plain_password):
            return render_template('register.html', error="Password does not meet complexity requirements - 1+ digit.")

        if plain_password != confirm_password:
            return render_template('register.html', error="Passwords do not match.")

        #PASSWORD HASHING - salted and slow, safe to store
        password = generate_password_hash(plain_password)

    #databaase cocnnection
        connection_obj = sqlite3.connect('Databases/primary.db')
        cursor = connection_obj.cursor() 

        cursor.execute("""CREATE TABLE IF NOT EXISTS USERS(
            EMAIL TEXT,
            FNAME TEXT,
            USERNAME TEXT,
            SURNAME TEXT,
            PWORD TEXT,
            POINTS INTEGER DEFAULT 0
        )""")

    #insert user info into user table
        cursor.execute(
            "INSERT INTO USERS VALUES (?, ?, ?, ?, ?, ?)",
            (email, firstName, username, surname, password, 0)
        )

        connection_obj.commit() #save changes to db
        connection_obj.close()
        return redirect("/login")
    return render_template('register.html',)


#Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():

    if 'email'  in session:
        return redirect('/dashboard')
    if request.method == 'POST':
        #get details from html form
        email = request.form['email']
        plain_password = request.form['pword']

        #open db connection
        connection_obj = sqlite3.connect('Databases/primary.db')
        cursor = connection_obj.cursor() 

        #look the user up by email only, then check the password hash
        cursor.execute(
            "SELECT PWORD FROM USERS WHERE EMAIL = ?",
            (email,)
        )

        row = cursor.fetchone()

        connection_obj.close()

        if row and check_password_hash(row[0], plain_password):
            session['email'] = email #creates a session on login
            return redirect('/dashboard') #if login valid redirect home

        else:
            return render_template(
                'login.html',
                error_message='Invalid email or password!' #give error for invalid login under form
            )
    return render_template('login.html',)

@app.route('/dashboard')
def dashboard():
    if 'email' not in session:
        return redirect('/login')

    connection_obj = sqlite3.connect('Databases/primary.db')
    cursor = connection_obj.cursor()

    # GET USER DETAILS
    cursor.execute(
        "SELECT FNAME, POINTS FROM USERS WHERE EMAIL = ?",
        (session['email'],)
    )

    user = cursor.fetchone()

    # GET USER BOOKINGS
    cursor.execute(
        "SELECT * FROM BOOKINGS WHERE NAME = ?",
        (session['email'],)
    )

    bookings = cursor.fetchall()

    connection_obj.close()

    return render_template(
        'dash.html',
        firstName=user[0],
        points=user[1],
        bookings=bookings
    )

#Bookings Page (calendar)
@app.route('/bookings', methods=['GET', 'POST'])
def bookings():
    today = datetime.today() #FIXED - datetime is the class here, so no .date
    weeks = calendar.monthcalendar(today.year, today.month)
    month = calendar.month_name[today.month]

    if request.method == 'POST':
        name = request.form['name']
        date = request.form['date']
        time = request.form['time']
        size = request.form['size']

        # VALIDATION
        if len(name) < 2:
            return render_template('bookings.html', error="Invalid name!",
                                   weeks=weeks, today=today, month=month)

        # DATABASE
        connection_obj = sqlite3.connect('Databases/primary.db')
        cursor = connection_obj.cursor()

        cursor.execute("""CREATE TABLE IF NOT EXISTS BOOKINGS(
            NAME TEXT,
            DATE TEXT,
            TIME TEXT,
            SIZE INTEGER
        )""")

        cursor.execute("INSERT INTO BOOKINGS VALUES (?, ?, ?,?)", (name, date, time, size))

        connection_obj.commit()
        connection_obj.close()
        flash("Booking Success!","success")
        
    
    return render_template('bookings.html', weeks=weeks, today=today, month=month)

@app.route('/logout')
def logout():
    session.clear() #clears current session (Logs user out)
    return redirect('/') #refirects home

@app.route('/education')
def education():
    return render_template('education.html',)

@app.route('/contact')
def contact():
    return render_template('contact.html',)

#Function Runner 
if __name__ == '__main__': 
    app.run(debug=True)
