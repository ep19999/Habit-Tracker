import sqlite3

from datetime import datetime, timedelta
from flask import Flask, flash, redirect, render_template, request, session, g
from flask_session import Session   
from helpers import login_required, get_db, calculate_streak, is_habit_logged_today
from werkzeug.security import check_password_hash, generate_password_hash

# Configure application
app = Flask(__name__)  

# Configure session to use filesystem
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure sqlite database
DATABASE = 'habits.db'


# Decorator to ensure connections to DATABASE are closed post request (chatgpt aided)
@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.route('/', methods=['GET', 'POST'])
@login_required
def index():
	# Get user_id from session
	user_id = session["user_id"]
	
	# Get username from database
	db = get_db(DATABASE)
	result = db.execute("SELECT username FROM users WHERE id = ?", (user_id, )).fetchall()
	username = result[0][0]

	# Get habits from database
	habits = db.execute("SELECT id, name FROM habits WHERE user_id = ?", (user_id,)).fetchall()
	habit_names = [habit[1] for habit in habits]
	habit_ids = [habit[0] for habit in habits]

	# Get streaks for each habit
	streaks = []
	for habit_id in habit_ids:
		streak = calculate_streak(user_id, habit_id)
		streaks.append(streak)

	# Get list of habits logged today
	logged_today = []
	for habit_id in habit_ids:
		if is_habit_logged_today(user_id, habit_id):
			logged_today.append(True)
		else:
			logged_today.append(False)

	# Create list of dictionaries for each habit and its details to send to template
	habits = []
	for i in range(len(habit_names)):
		habits.append({
			"id": habit_ids[i],
			"name": habit_names[i],
			"streak": streaks[i],
			"logged_today": logged_today[i]
		})

	return render_template('index.html', habits=habits, username=username)	

@app.route('/about', methods=['GET'])
@login_required
def about():
	return render_template('about.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
	'''Use to login to the site'''
	if request.method == "POST":
	
		username = request.form.get("username")
		password = request.form.get("password")	
		db = get_db(DATABASE)

		# Check if username in request is in database
		result = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchall()
		
		if result is not None:
			# check if password matches
			if check_password_hash(result[0][2], password):
				# store userid in session and redirect 
				session["user_id"] = result[0][0]
				return redirect("/")
			else:
				return "invalid username and/or password"
		else:
			return "invalid username and/or password"
	
	return render_template('/login.html')



@app.route('/logout', methods=['GET'])
def logout():
	# Forget user details and redirect
	session.clear()

	return redirect('/')



@app.route('/register', methods=['GET', 'POST'])
def register():
	
	if request.method == "POST":
	
		# connect to DATABASE
		db = get_db(DATABASE)
	
		# Validate User Inputs
		username = str(request.form.get("username"))
		password = request.form.get("password")
		passwordCheck = request.form.get("passwordCheck")
		
		# Check valid username
		if not username or len(username) < 3 or len(username) > 15:
			return "invalid username: Must be between 3 and 15 characters"
		elif any(username.isspace() for c in username):
			return "invalid username: remove whitespace"
		
		# Check if username exists
		result = db.execute("SELECT username FROM users WHERE username = ?", (username,)).fetchone()
		if result is not None:
			return "Invalid username: user exists"
		
		# check for valid password
		if not password or len(password) < 8 or len(password) > 20:
			return "Invalid password: Must be between 8 and 20 characters"
		elif any(password.isspace() for c in password):
			return "invalid password: remove whitespace"
		
		# Check if passwords match
		if password != passwordCheck:
			return "Invalid password: passwords do not match"
		
		# Commit to users data
		db.execute("INSERT INTO users(username, password) VALUES(?, ?)", (username, generate_password_hash(password)))
		db.commit()

		return render_template('/login.html')
	
	return render_template('/register.html')

@app.route('/add_habit', methods=['POST'])
@login_required
def add_habit():
	# Get habit name from form
	habit = request.form.get("habit")
	user_id = session["user_id"]
	db = get_db(DATABASE)
	
	# check if habit already exists
	result = db.execute("SELECT * FROM habits WHERE user_id = ? AND name = ?", (user_id, habit)).fetchall()
	if result:
		flash("Habit already exists")
		return redirect("/")
	
	# Add habit to database
	db.execute("INSERT INTO habits(user_id, name) VALUES(?, ?)", (user_id, habit))
	db.commit()
	
	return redirect("/")

@app.route('/delete_habit', methods=['POST'])
@login_required
def delete_habit():
	# Get habit name from form
	habit = request.form.get("habit")
	user_id = session["user_id"]
	db = get_db(DATABASE)
	
	# check if habit exists
	result = db.execute("SELECT * FROM habits WHERE user_id = ? AND name = ?", (user_id, habit)).fetchall()
	if not result:
		flash("Habit does not exist")
		return redirect("/")
	
	# delete habit from database
	db.execute("DELETE FROM habits WHERE user_id = ? AND name = ?", (user_id, habit))
	db.commit()
	
	return redirect("/")


@app.route('/log_habit', methods=['POST'])
@login_required
def log_habit():
	# Get habit_id from form
	habit_id = request.form.get("habit_id")
	user_id = session["user_id"]
	db = get_db(DATABASE)
	
	# check if habit exists
	result = db.execute("SELECT * FROM habits WHERE user_id = ? AND id = ?", (user_id, habit_id)).fetchall()
	if not result:
		flash("Habit does not exist")
		return redirect("/")
	
	# log habit in database
	db.execute("INSERT INTO logs(user_id, habit_id, datetime) VALUES(?, ?, ?)", (user_id, habit_id, datetime.now().replace(microsecond=0)))
	db.commit()
	
	return redirect("/")

	
          

    
  