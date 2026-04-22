from flask import Flask, redirect, url_for, render_template, request
import math, mariadb
app = Flask(__name__)

# The first entry in the database, which should be the Admin account, uses the value 1 for MemberID.
# As a result, -1 is available for us to use as the sentinel value, rather than using null variables.
coolVar = -1
memberInfo = [2525, "yeah", "Bob", 5, "stoat"]

""" Old code
@app.route("/<name>")
def home(name):
	return render_template("index.html", content=name, peopleNames=["Mr. Redacted", "Noah", "Eliana"], var=25)

@app.route("/login")
def guestLogin():
	return redirect(url_for("login", name="Guest"))

@app.route("/login<name>")
def login(name):
	return f"Hello {name}!"

@app.route("/signinHome")
def signingInHome():
	return redirect(url_for("guestLogin"));

@app.route("/admin/")
def admin():
	#if (admin): allow admin page. Otherwise, redirect
	return redirect(url_for("login", name="Admin")) #note: making the name="admin" will infinitely redirect to admin
"""

# Site Pages ============================
@app.route("/homePage")
def homePage():
	return render_template("homePage.html");

@app.route("/signIn", methods=['POST', 'GET'])
def signIn():
	global coolVar
	error = None
	if request.method == 'POST':
		uname = request.form['username']
		pword = request.form['password']
		
		conn = mariadb.connect(
			user = "SE1DB",
			password = "TemporaryAuthentication",
			host = "localhost",
			port = 3306,
			database = "ClubDB")
		pointer = conn.cursor()
		
		pointer.execute("SELECT * FROM Logins WHERE userName = ? AND passwordHash = ? AND isActive = ?;", (uname, pword, True))
		result = pointer.fetchone()
		pointer.close()
		conn.close()
		print(result)
		if (result == None):
			error = 'Invalid username or password'
		else:
			(memberID, t1, t2, t3) = result
			coolVar = memberID
			return redirect(url_for('homePage'))

	# the code below is executed if the request method
	# was GET or the credentials were invalid
	
	# return render_template('signingIn.html', error=error)
	return render_template("signingIn.html")

# use to form a DB that can be used for testing
@app.route("/loadTempDB")
def loadTempDB():
	# connect to database
	conn = mariadb.connect(
		user = "SE1DB",
		password = "TemporaryAuthentication",
		host = "localhost",
		port = 3306,
		database = "ClubDB")
	
	# using function to connect to database
	pointer = conn.cursor()
	
	# Deletes the all entries from the Events table to undo test file changes.
	pointer.execute("DELETE FROM Events");
	
	# SQL command string.
	# The "?" characters get replaced by the items in the "data" tuple, next line of code.
	sqlEvent = "insert into Events(name, location, description) values (?,?,?);"

	# Parameters to be substituted for the "?" in the "sql" statement. Doing it this way SHOULD auto-cleanse 
	# the parameters and help prevent SQL injections.
	dataEventA = ("Opening Party", "ASFCACFS", "Creating this event is the occasion for celebration.")
	dataEventB = ("Get Together", "LH 1302", "Talk about the future of the club.")
	dataEventC = ("Debate Time", "C10101", "Who is correct? Who is wrong?")
	dataEventD = ("The Event Of All Time", "Clock Tower", "Bing Bong goes the clock tower!")
	dataEventE = ("testEvent", "nowhere", "Creating this event is the occasion for celebration")
	
	# run sql command with the coresponding data
	pointer.execute(sqlEvent, dataEventA);
	pointer.execute(sqlEvent, dataEventB);
	pointer.execute(sqlEvent, dataEventC);
	pointer.execute(sqlEvent, dataEventD);
	pointer.execute(sqlEvent, dataEventE);

	# This loads the result of the SELECT function to be accessible by the next line of code. If no results from SELECT, returns null.
	# pointer.execute("SELECT * FROM Events");
	
	# Fetches the first tuple from the previous SELECT statement output, and assigns the tuple values to individual variables.
	# (ID, name, location, desc, n1, n2) = pointer.fetchone()
		
	# Fetches the first tuple from the previous SELECT statement output, and assigns the tuple values to individual variables.
	# (ID, name, location, desc, n1, n2) = pointer.fetchone()
	# print(desc)
	
	# displaying/obtaining specific information
	# pointer.execute("SELECT * FROM Events")
	# rows = pointer.fetchall()
	# print(f'{len(rows)}')
	# for row in rows:
	# 	print(f"ID: {row[0]}, Name: {row[1]}")
	
	# commiting all changes within function to database
	conn.commit()
	
	# using function to close connection to database
	pointer.close()
	conn.close()
	
	return redirect(url_for("signIn"));
    
@app.route("/myProfile")
def myProfile():
    '''conn = mariadb.connect(
        user = "SE1DB",
        password = "TemporaryAuthentication",
        host = "localhost",
        port = 3306,
        database = "ClubDB")
    
    pointer = conn.cursor()
    
    pointer.execute("SELECT * from Members where memberID = " + str(coolVar))
    memberInfo = pointer.fetchone()'''
    #memberInfo = [2525, "yeah", "Bob", 5, "stoat"]
    profilePic = memberInfo[4]
    
    '''pointer.close()
    conn.close()'''
    
    return render_template("profilePage.html", picture=profilePic);
    
@app.route("/editProfilePicture", methods=["POST"])
def editProfilePicture():
    '''conn = mariadb.connect(
        user = "SE1DB",
        password = "TemporaryAuthentication",
        host = "localhost",
        port = 3306,
        database = "ClubDB")
    
    pointer = conn.cursor()
    
    pointer.execute("SELECT * from Members where memberID = " + str(coolVar))
    memberInfo = pointer.fetchone()'''
    #memberInfo = [2525, "yeah", "Bob", 5, "stoat"]
    selectedPic = request.form['profilePicOption']
    memberInfo[4] = str(selectedPic)
    
    '''pointer.close()
    conn.close()'''
    
    return redirect(url_for("myProfile"));
    
    
# pages for the "Options" dropdown 
@app.route("/signOut")
def signOut():
	return "    YOU ARE SIGNED OUT. (Sort of.) (Not really.)";
    
@app.route("/eventsPage")
def eventsPage():
	
	conn = mariadb.connect(
		user = "SE1DB",
		password = "TemporaryAuthentication",
		host = "localhost",
		port = 3306,
		database = "ClubDB")
	
	pointer = conn.cursor()
	
	# optain all event info and store into eventData
	pointer.execute("SELECT * FROM Events")
	rows = pointer.fetchall()
	
	pointer.close()
	conn.close()
	
	return render_template("eventsPage.html", daRows=rows, eventNum=len(rows), eventRows=int(math.ceil(len(rows)/2)));
    
@app.route("/aVeryHungryDoor...")
def door3():
	return "<h1>OM NOM NOM NOM</h1><pre>\n\n\n...\n\n\n<pre><h4>*burp*<h4>";
#================================================




if __name__ == "__main__":
	app.run(debug=True) #dynamically update while in debug mode

