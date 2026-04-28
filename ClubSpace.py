from flask import Flask, redirect, url_for, render_template, request
import math, mariadb
app = Flask(__name__)

# The first entry in the database, which should be the Admin account, uses the value 1 for MemberID.
# As a result, -1 is available for us to use as the sentinel value, rather than using null variables.
coolVar = -1

# Site Pages ============================
@app.route("/homePage")
def homePage():
	global coolVar
	if coolVar == -1:
		#print("Nice try!")
		return redirect(url_for('signIn'))
	return render_template("homePage.html");

@app.route("/signIn", methods=['POST', 'GET'])
def signIn():
	global coolVar
	if coolVar != -1:
		#print("Already signed in!")
		return redirect(url_for('homePage'))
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

@app.route("/myProfile")
def myProfile():
	global coolVar
	if coolVar == -1:
		#print("Nice try!")
		return redirect(url_for('signIn'))
	conn = mariadb.connect(
		user = "SE1DB",
		password = "TemporaryAuthentication",
		host = "localhost",
		port = 3306,
		database = "ClubDB")
	
	pointer = conn.cursor()
    
	# get username
	pointer.execute("SELECT * from Logins where memberID = " + str(coolVar))
	loginInfo = pointer.fetchone()
	userName = loginInfo[1]
    
    # get profile picture
	pointer.execute("SELECT * from Members where memberID = " + str(coolVar))
	memberInfo = pointer.fetchone()
	profilePic = memberInfo[7]
    
    # get events that user is signed up for
	pointer.execute("SELECT * FROM Events INNER JOIN Attendance ON Events.eventID = Attendance.eventID WHERE Attendance.memberID = " + str(coolVar) + " AND Attendance.attended = 0")
	userUpcomingEvents = pointer.fetchall()
	if userUpcomingEvents is None:
		userUpcomingEvents = []

	# get user's active dues
	pointer.execute("SELECT * FROM DuesHistory WHERE memberID = ? AND paid = ?", (str(coolVar), 0))
	userActiveDues = pointer.fetchall()
	if userActiveDues == None:
		userActiveDues = []
	
    # get past events that user attended (DOES NOT CHECK THE DATE)
	pointer.execute("SELECT * FROM Events INNER JOIN Attendance ON Events.eventID = Attendance.eventID WHERE Attendance.memberID = " + str(coolVar) + " AND Attendance.attended = 1")
	userAttendedEvents = pointer.fetchall()
	if userAttendedEvents is None:
		userAttendedEvents = []
	#userAttendedEvents = []
	pointer.close()
	conn.close()
	
	return render_template("profilePage.html", username=userName, picture=profilePic, daRows=userUpcomingEvents, eventNum=len(userUpcomingEvents), eventRows=int(math.ceil(len(userUpcomingEvents)/2)), duesRows = userActiveDues, numDues = len(userActiveDues), activeDuesRows=int(math.ceil(len(userActiveDues)/2)), deeseRows=userAttendedEvents, eventNum2=len(userAttendedEvents), attendedEventRows=int(math.ceil(len(userAttendedEvents)/2)));

    
@app.route("/editProfilePicture", methods=["POST"])
def editProfilePicture():
    # connect to the database
    conn = mariadb.connect(
        user = "SE1DB",
        password = "TemporaryAuthentication",
        host = "localhost",
        port = 3306,
        database = "ClubDB")
    
    pointer = conn.cursor()
    
    # set new profile photo
    selectedPic = request.form['profilePicOption']
    pointer.execute("UPDATE Members SET memberPhoto = ? WHERE memberID = ?", (str(selectedPic), coolVar))
    
    # commit the change to the database
    conn.commit()
    
    pointer.close()
    conn.close()
    
    # reload the profile page so new picture apprears
    return redirect(url_for("myProfile"));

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
	pointer.execute("DELETE FROM Attendance");
	pointer.execute("DELETE FROM Events");
	pointer.execute("DELETE FROM Logins");
	pointer.execute("DELETE FROM Members");
	
	# SQL command string.
	# The "?" characters get replaced by the items in the "data" tuple, next line of code.
	sqlEvent = "insert into Events(name, location, description) values (?,?,?);"
	sqlMembers = "insert into Members(phone, email, permission, accountFlagged, memberPhoto) values (?,?,?,?,?);"
	sqlLogins = "insert into Logins(memberID, userName, passwordHash, isActive) values (?,?,?,?);"
	
	# Parameters to be substituted for the "?" in the "sql" statement. Doing it this way SHOULD auto-cleanse 
	# the parameters and help prevent SQL injections.
	dataEventA = ("Opening Party", "ASFCACFS", "Creating this event is the occasion for celebration.")
	dataEventB = ("Get Together", "LH 1302", "Talk about the future of the club.")
	dataEventC = ("Debate Time", "C10101", "Who is correct? Who is wrong?")
	dataEventD = ("The Event Of All Time", "Clock Tower", "Bing Bong goes the clock tower!")
	dataEventE = ("testEvent", "nowhere", "Creating this event is the occasion for celebration")
	
	dataMemberA = ("214-556-9020", "MrMays@letourneau.edu", 1, False, "stoat.png")
	dataMemberB = ("(332)-293-8501", "MsWickland@letourneau.edu", 1, False, "owl.png")
	dataMemberC = ("931225738989", "MrHall@letourneau.edu", 2, False, "hedgehog.png")
	dataMemberD = ("1(933)-232-2783", "DrZheng@letourneau.edu", 3, False, "drZheng.png")

	# run sql commands with the coresponding data
	pointer.execute(sqlEvent, dataEventA);
	pointer.execute(sqlEvent, dataEventB);
	pointer.execute(sqlEvent, dataEventC);
	pointer.execute(sqlEvent, dataEventD);
	pointer.execute(sqlEvent, dataEventE);
	
	pointer.execute(sqlMembers, dataMemberA);
	pointer.execute(sqlMembers, dataMemberB);
	pointer.execute(sqlMembers, dataMemberC);
	pointer.execute(sqlMembers, dataMemberD);
	
	pointer.execute("select * from Members")
	daMems = pointer.fetchall()
	
	dataLoginsA = (daMems[0][0], "NoahM", "passwordA", True)
	dataLoginsB = (daMems[1][0], "ElianaW", "passwordB", True)
	dataLoginsC = (daMems[2][0], "TitusH", "passwordC", True)
	dataLoginsD = (daMems[3][0], "DrZhengDaAdmin", "passwordD", True)
	
	pointer.execute(sqlLogins, dataLoginsA);
	pointer.execute(sqlLogins, dataLoginsB);
	pointer.execute(sqlLogins, dataLoginsC);
	pointer.execute(sqlLogins, dataLoginsD);
	
	# commiting all changes within function to database
	conn.commit()
	
	# using function to close connection to database
	pointer.close()
	conn.close()
	
	return redirect(url_for("signIn"));


# pages for the "Options" dropdown 
@app.route("/signOut")
def signOut():
	global coolVar
	coolVar = -1
	return redirect(url_for("signIn"));
	
@app.route("/eventsPage")
def eventsPage():
	global coolVar
	if coolVar == -1:
		#print("Nice try!")
		return redirect(url_for('signIn'))
	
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

@app.route("/loadEvent<eventNum>")
def goToEventPage(eventNum):
	
	conn = mariadb.connect(
		user = "SE1DB",
		password = "TemporaryAuthentication",
		host = "localhost",
		port = 3306,
		database = "ClubDB")
	
	pointer = conn.cursor()
	
	# optain all event info and store into eventData
	pointer.execute("SELECT * FROM Events")
	daEvent = pointer.fetchall()
	evID, evName, evLocation, evDiscription, evStart, evStop = daEvent[int(eventNum)]
	
	pointer.execute("select * from Attendance where memberID = " + str(coolVar) + " and eventID = " + str(evID))
	isSignedUp = pointer.fetchone()
	if (isSignedUp == None):
		isSignedUp = False
	else:
		isSignedUp = True
	
	pointer.execute("SELECT Members.memberPhoto, Logins.userName, Members.phone, Members.email FROM Attendance JOIN Members ON Attendance.memberID = Members.memberID JOIN Logins ON Members.memberID = Logins.memberID WHERE Attendance.eventID = " + str(evID))
	
	signedInMembers = pointer.fetchall()
	print(signedInMembers)
	pointer.close()
	conn.close()
	
	return render_template("eventDetails.html", memNum = len(signedInMembers), availableMembers = signedInMembers, signUp = isSignedUp, eventNumber = eventNum, eventIdentity = evID, eventName = evName, eventWhere = evLocation, eventWhat = evDiscription, eventWhen = evStart);

@app.route("/eventSignUp/<evID>/<evNum>/<amISignedUp>")
def eventSignUp(evID, evNum, amISignedUp):
	
	conn = mariadb.connect(
		user = "SE1DB",
		password = "TemporaryAuthentication",
		host = "localhost",
		port = 3306,
		database = "ClubDB")
	
	pointer = conn.cursor()
	print(amISignedUp);
	if(amISignedUp == "False"):
		print("signing up")
		sqlEventSignUp = "insert into Attendance(memberID, eventID, attended) values (?,?,?);"
		pointer.execute(sqlEventSignUp, [coolVar, evID, False])
	elif(amISignedUp == "True"):
		print("signing away")
		pointer.execute("DELETE FROM Attendance where memberID = " + str(coolVar) + " and eventID = " + str(evID) + ";");
	print(coolVar)
	print(evID)
	conn.commit()
	
	pointer.close()
	conn.close()
	
	return redirect(url_for("goToEventPage", eventNum = evNum))
	
@app.route("/aVeryHungryDoor...")
def door3():
	global coolVar
	if coolVar == -1:
		#print("Nice try!")
		return redirect(url_for('signIn'))
	return "<h1>OM NOM NOM NOM</h1><pre>\n\n\n...\n\n\n<pre><h4>*burp*<h4>";
#================================================




if __name__ == "__main__":
	app.run(debug=True) #dynamically update while in debug mode
