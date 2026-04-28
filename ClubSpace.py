from flask import Flask, redirect, url_for, render_template, request
from datetime import datetime
import math, mariadb
app = Flask(__name__)

# The first entry in the database, which should be the Admin account, uses the value 1 for MemberID.
# As a result, -1 is available for us to use as the sentinel value, rather than using null variables.
coolVar = -1
memberInfo = [2525, "yeah", "Bob", 5, "stoat.png"]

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

# use to form a DB that can be used for testing
@app.route("/loadTempDB")
def loadTempDB():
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
	sqlEvent = "insert into Events(name, location, description, startTime) values (?,?,?,?);"
	sqlMembers = "insert into Members(phone, email, permission, accountFlagged, memberPhoto) values (?,?,?,?,?);"
	sqlLogins = "insert into Logins(memberID, userName, passwordHash, isActive) values (?,?,?,?);"
	
	# Parameters to be substituted for the "?" in the "sql" statement. Doing it this way SHOULD auto-cleanse 
	# the parameters and help prevent SQL injections.
	dataEventA = ("Opening Party", "ASFCACFS", "Creating this event is the occasion for celebration.", datetime(datetime.now().year, 12, 31, 14, 30))
	dataEventB = ("Get Together", "LH 1302", "Talk about the future of the club.", datetime(datetime.now().year, 12, 31, 14, 30))
	dataEventC = ("Debate Time", "C10101", "Who is correct? Who is wrong?", datetime(datetime.now().year, 12, 31, 14, 30))
	dataEventD = ("The Event Of All Time", "Clock Tower", "Bing Bong goes the clock tower!", datetime(datetime.now().year, 12, 31, 14, 30))
	dataEventE = ("testEvent", "nowhere", "Creating this event is the occasion for celebration", datetime(datetime.now().year, 12, 31, 14, 30))
	
	dataMemberA = ("214-556-9020", "MrMays@letourneau.edu", 1, False, "stoat.png")
	dataMemberB = ("(332)-293-8501", "MsWickland@letourneau.edu", 1, False, "rabbit.png")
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
	
	#obtain permissions level
	pointer.execute("select * from Members where memberID = " + str(coolVar))
	permissionLv = int(pointer.fetchone()[3])
	
	# optain all event info and store into eventData
	pointer.execute("SELECT * FROM Events")
	rows = pointer.fetchall()
	
	pointer.close()
	conn.close()
	
	return render_template("eventsPage.html", daRows=rows, eventNum=len(rows), eventRows=int(math.ceil(len(rows)/2)), perLv = permissionLv);
	
@app.route("/createNewEvent", methods=["POST"])
def createNewEvent():
	conn = mariadb.connect(
        user = "SE1DB",
        password = "TemporaryAuthentication",
        host = "localhost",
        port = 3306,
        database = "ClubDB")
	
	pointer = conn.cursor()
	
	sqlNewEvent = "insert into Events(name, location, description, startTime) values (?,?,?,?);"
	
	evMonth = request.form['daEventMonth']
	
	if(evMonth == "January"):
		evMonth = 1;
	elif(evMonth == "Febuary"):
		evMonth = 2;
	elif(evMonth == "March"):
		evMonth = 3;
	elif(evMonth == "April"):
		evMonth = 4;
	elif(evMonth == "May"):
		evMonth = 5;
	elif(evMonth == "June"):
		evMonth = 6;
	elif(evMonth == "July"):
		evMonth = 7;
	elif(evMonth == "August"):
		evMonth = 8;
	elif(evMonth == "September"):
		evMonth = 9;
	elif(evMonth == "October"):
		evMonth = 10;
	elif(evMonth == "November"):
		evMonth = 11;
	else:
		evMonth = 12;
	
	daEventDateTime = datetime(datetime.now().year, evMonth, int(request.form['daEventDay']), int(request.form['daHour']), int(request.form['daMinute']))
	
	if(daEventDateTime < datetime.now()):
		#daEventDateTime = daEventDateTime + relativedelta(years=1)
		daEventDateTime = daEventDateTime.replace(year = daEventDateTime.year + 1)
	
	newEventData = (request.form['daEventName'], request.form['daEventLocation'], request.form['daEventDescription'], daEventDateTime)
	
	# run sql commands with the coresponding data
	pointer.execute(sqlNewEvent, newEventData);
	
	# commiting all changes within function to database
	conn.commit()
	
	pointer.close()
	conn.close()
	
	return redirect(url_for("eventsPage"));

@app.route("/deleteEvent", methods=["POST"])
def deleteEvent():
	conn = mariadb.connect(
        user = "SE1DB",
        password = "TemporaryAuthentication",
        host = "localhost",
        port = 3306,
        database = "ClubDB")
	
	pointer = conn.cursor()
		
	evName = request.form['daEventDeleteName']
	
	
	# run sql commands with the coresponding data
	pointer.execute("delete from Events where name = '" + str(evName) + "'");
	
	# commiting all changes within function to database
	conn.commit()
	
	pointer.close()
	conn.close()
	
	return redirect(url_for("eventsPage"));
	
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
	
	#obtain permissions level
	pointer.execute("select * from Members where memberID = " + str(coolVar))
	permissionLv = int(pointer.fetchone()[3])
	
	pointer.execute("SELECT Members.memberPhoto, Logins.userName, Members.phone, Members.email FROM Attendance JOIN Members ON Attendance.memberID = Members.memberID JOIN Logins ON Members.memberID = Logins.memberID WHERE Attendance.eventID = " + str(evID))
	signedInMembers = pointer.fetchall()
	
	pointer.close()
	conn.close()
	
	return render_template("eventDetails.html", perLv = permissionLv, memNum = len(signedInMembers), availableMembers = signedInMembers, signUp = isSignedUp, eventNumber = eventNum, eventIdentity = evID, eventName = evName, eventWhere = evLocation, eventWhat = evDiscription, eventWhen = evStart);

@app.route("/takeAttendance/<eventID>/<eventNumber>", methods=["POST"])
def takeAttendance(eventID, eventNumber):
	conn = mariadb.connect(
        user = "SE1DB",
        password = "TemporaryAuthentication",
        host = "localhost",
        port = 3306,
        database = "ClubDB")
	
	pointer = conn.cursor()
	
	pointer.execute("select Attendance.memberID from Attendance where Attendance.eventID = " + str(eventID))
	attendingMems = pointer.fetchall()
	for c in range(len(attendingMems)):
		evAttendance = request.form.get("daCheck" + str(c)) #attendingMems[c][0])
		if(evAttendance == None):
			pointer.execute("update Attendance set attended = false where memberID = " + str(attendingMems[c][0]) + " and eventID = " + str(eventID)) 
		else:
			pointer.execute("update Attendance set attended = true where memberID = " + str(attendingMems[c][0]) + " and eventID = " + str(eventID))
	
	
	# commiting all changes within function to database
	conn.commit()
	
	pointer.close()
	conn.close()
	
	return redirect(url_for("goToEventPage", eventNum = eventNumber));

@app.route("/eventSignUp/<evID>/<evNum>/<amISignedUp>")
def eventSignUp(evID, evNum, amISignedUp):
	
	conn = mariadb.connect(
		user = "SE1DB",
		password = "TemporaryAuthentication",
		host = "localhost",
		port = 3306,
		database = "ClubDB")
	
	pointer = conn.cursor()
	if(amISignedUp == "False"):
		sqlEventSignUp = "insert into Attendance(memberID, eventID, attended) values (?,?,?);"
		pointer.execute(sqlEventSignUp, [coolVar, evID, False])
	elif(amISignedUp == "True"):
		pointer.execute("DELETE FROM Attendance where memberID = " + str(coolVar) + " and eventID = " + str(evID) + ";");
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
