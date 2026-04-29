from flask import Flask, redirect, url_for, render_template, request
from datetime import datetime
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
	clubName = "Woodland Appreciation Club"
	herourl = "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?q=80&w=2560&auto=format&fit=crop"
	clubDescr = "We are a humble club that is completely fictitious and exists only in the imaginations of the people presenting this website to you.\nImagine if YOUR awesome club was here instead!"
	other = "Visit the Events page to see what's happening in the Woodland Appreciation Club! You can sign up for events there.\nVisit the Profile page to see your account status, view what event you've signed up for, see your active club dues, and view past events you've attended."
	
	conn = mariadb.connect(
		user = "SE1DB",
		password = "TemporaryAuthentication",
		host = "localhost",
		port = 3306,
		database = "ClubDB")
	
	pointer = conn.cursor()
	
	# get username
	pointer.execute("SELECT * FROM Logins WHERE memberID = " + str(coolVar))
	loginInfo = pointer.fetchone()
	userName = loginInfo[1]
	
	# get profile picture
	pointer.execute("SELECT * FROM Members WHERE memberID = " + str(coolVar))
	memberInfo = pointer.fetchone()
	miniPic = memberInfo[7]
	permissionLv = int(memberInfo[3])
	
	return render_template("homePage.html", perLv = permissionLv, username=userName, picture=miniPic, clubname=clubName, heroURL=herourl, description=clubDescr, helpfulInstructions = other);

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
		
		if (result == None):
			error = 'Invalid username or password'
			pointer.close()
			conn.close()
		
		else:
			(memberID, t1, t2, t3) = result
			coolVar = memberID
			
			pointer.execute("UPDATE Members SET lastLogin = NOW() WHERE memberID = ?;", (coolVar,))
			conn.commit()
			
			pointer.close()
			conn.close()
			return redirect(url_for('homePage'))

	# the code below is executed if the request method
	# was GET or the credentials were invalid
	
	
	# return render_template('signingIn.html', error=error)
	return render_template("signingIn.html", ohno = error)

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
	pointer.execute("SELECT * FROM Logins WHERE memberID = " + str(coolVar))
	loginInfo = pointer.fetchone()
	userName = loginInfo[1]
	
	# get profile picture
	pointer.execute("SELECT * FROM Members WHERE memberID = " + str(coolVar))
	memberInfo = pointer.fetchone()
	profilePic = memberInfo[7]
	
	# get profile status
	accntStatus = memberInfo[6]
	
	# get permission Lv
	permissionLv = memberInfo[3]
	
	# get full list of events
	pointer.execute("SELECT * FROM Events")
	allEvents = pointer.fetchall()
	
	# get events that user is signed up for
	pointer.execute("SELECT * FROM Events INNER JOIN Attendance ON Events.eventID = Attendance.eventID WHERE Attendance.memberID = " + str(coolVar) + " AND Attendance.attended = 0")
	userUpcomingEvents = pointer.fetchall()
	if userUpcomingEvents is None:
		userUpcomingEvents = []
	
	upcomingEventNums = ()
	j = 0
	
	for k in range(len(allEvents)):
		if(len(userUpcomingEvents) <= j):
				break
		if(int(allEvents[k][0]) == int(userUpcomingEvents[j][0])):
			j += 1
			upcomingEventNums += (k,)
	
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
	
	
	
	attendedEventNums = ()
	j = 0
	
	for k in range(len(allEvents)):
		if(len(userAttendedEvents) <= j):
				break
		if(int(allEvents[k][0]) == int(userAttendedEvents[j][0])):
			j += 1
			attendedEventNums += (k,)
	
	
	pointer.close()
	conn.close()
	
	return render_template("profilePage.html", perLv = permissionLv, upEvNums = upcomingEventNums, atEvNums = attendedEventNums, username=userName, picture=profilePic, status=accntStatus, daRows=userUpcomingEvents[::-1], eventNum=len(userUpcomingEvents), eventRows=int(math.ceil(len(userUpcomingEvents)/2)), duesRows = userActiveDues, numDues = len(userActiveDues), activeDuesRows=int(math.ceil(len(userActiveDues)/2)), deeseRows=userAttendedEvents[::-1], eventNum2=len(userAttendedEvents), attendedEventRows=int(math.ceil(len(userAttendedEvents)/2)));

	
@app.route("/editProfilePicture", methods=["POST"])
def editProfilePicture():
	global coolVar
	if coolVar == -1:
		#print("Nice try!")
		return redirect(url_for('signIn'))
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
	
	sqlEvent = "insert into Events(name, location, description, startTime) values (?,?,?,?);"
	sqlMembers = "insert into Members(phone, email, permission, clubJoinDay, accountFlagged, memberPhoto) values (?,?,?,?,?,?);"
	sqlLogins = "insert into Logins(memberID, userName, passwordHash, isActive) values (?,?,?,?);"
	
	# Parameters to be substituted for the "?" in the "sql" statement. Doing it this way SHOULD auto-cleanse 
	# the parameters and help prevent SQL injections.
	dataEventA = ("Opening Party", "ASFCACFS", "Creating this event is the occasion for celebration.", datetime(datetime.now().year, 4, 30, 1, 00))
	dataEventB = ("Get Together", "LH 1302", "Talk about the future of the club.", datetime(datetime.now().year, 6, 16, 16, 4))
	dataEventC = ("Debate Time", "C10101", "Who is correct? Who is wrong?", datetime(datetime.now().year, 10, 31, 9, 45))
	dataEventD = ("The Event Of All Time", "Clock Tower", "Bing Bong goes the clock tower!", datetime(datetime.now().year, 12, 31, 23, 59))
	dataEventE = ("testEvent", "nowhere", "Creating this event is the occasion for celebration", datetime(datetime.now().year, 5, 9, 1, 00))
	
	dataMemberA = ("214-556-9020", "MrMays@letourneau.edu", 1, datetime(2001, 5, 16, 19, 1), False, "stoat.png")
	dataMemberB = ("(332)-293-8501", "MsWickland@letourneau.edu", 1, datetime(2923, 4, 11, 15, 15), False, "owl.png")
	dataMemberC = ("931225738989", "MrHall@letourneau.edu", 2, datetime(2015, 10, 30, 1, 0), False, "hedgehog.png")
	dataMemberD = ("1(800)-588-2300", "MrHammers@letourneau.edu", 1, datetime(10, 10, 10, 10, 10), True, "bear.png")
	dataMemberE = ("1(933)-232-2783", "DrZheng@letourneau.edu", 3, datetime(10, 10, 10, 10, 10), False, "drZheng.png")
	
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
	pointer.execute(sqlMembers, dataMemberE);
	
	pointer.execute("SELECT * FROM Members")
	daMems = pointer.fetchall()
	
	dataLoginsA = (daMems[0][0], "NoahM", "passwordA", True)
	dataLoginsB = (daMems[1][0], "ElianaW", "passwordB", True)
	dataLoginsC = (daMems[2][0], "TitusH", "passwordC", True)
	dataLoginsD = (daMems[3][0], "JoeH", "passwordD", True)
	dataLoginsE = (daMems[4][0], "DrZhengDaAdmin", "passwordE", True)
	
	pointer.execute(sqlLogins, dataLoginsA);
	pointer.execute(sqlLogins, dataLoginsB);
	pointer.execute(sqlLogins, dataLoginsC);
	pointer.execute(sqlLogins, dataLoginsD);
	pointer.execute(sqlLogins, dataLoginsE);
	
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

# pointer.execute("SELECT memberID, userName, phone, email, permission, clubJoinDay, lastLogin, accountFlagged, memberPhoto FROM ((SELECT * FROM Members WHERE permission >= ?) NATURAL JOIN Logins)", (-2))

#=========================================================
# Member code:
@app.route("/membersPage")
def membersPage():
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
	
	# Validate member permissions and get user profile picture
	pointer.execute("SELECT * FROM Members WHERE memberID = ?;", (coolVar,))
	memberInfo = pointer.fetchone()
	permissionLv = memberInfo[3]
	if (permissionLv < 2):
		pointer.close()
		conn.close()	
		return redirect(url_for('homePage'))
	miniPic = memberInfo[7]
	
	#pointer.execute("SELECT memberID, userName, phone, email, permission, clubJoinDay, lastLogin, accountFlagged, memberPhoto FROM (SELECT * FROM Members WHERE permission > -3) NATURAL JOIN Logins")
	pointer.execute("SELECT memberID, userName, phone, email, permission, clubJoinDay, lastLogin, accountFlagged, memberPhoto FROM Members NATURAL JOIN Logins WHERE Members.permission > -3")
	rows = pointer.fetchall()
	pointer.execute("SELECT memberID, userName, phone, email, permission, clubJoinDay, lastLogin, accountFlagged, memberPhoto FROM Members NATURAL JOIN Logins WHERE Members.accountFlagged = TRUE AND Members.permission > -3")
	flagrows = pointer.fetchall()
	pointer.close()
	conn.close()
	
	return render_template("membersPage.html", perLv = permissionLv, picture=miniPic, memberRows=rows, memberNum=len(rows), flaggedRows = flagrows, flaggedNum = len(flagrows), rowCount=int(math.ceil(len(rows)/2)));

@app.route("/addMember", methods=["POST"])
def addMember():
	conn = mariadb.connect(
		user = "SE1DB",
		password = "TemporaryAuthentication",
		host = "localhost",
		port = 3306,
		database = "ClubDB")
	
	pointer = conn.cursor()
	
	newMemberSQL = "INSERT INTO Members(phone, email, permission, clubJoinDay, memberPhoto) VALUES (?,?,1,NOW(),?) RETURNING memberID;"
	newMemberLoginSQL = "INSERT INTO Logins(memberID, userName, passwordHash) VALUES (?,?,?);"
	
	newMemberData = (request.form['newPhone'], request.form['newEmail'], "badger.png")
	pointer.execute(newMemberSQL, newMemberData)
	memID = (pointer.fetchone())[0]
	
	# SECURITY TODO: Convert to hashed passwords, along with the signin code.
	newMemberLoginData = (memID, request.form['newUserName'], request.form['newPassword'])
	pointer.execute(newMemberLoginSQL, newMemberLoginData)
	
	# commiting all changes within function to database
	conn.commit()
	
	pointer.close()
	conn.close()
	
	return redirect(url_for("membersPage"));

@app.route("/removeMember", methods=["POST"])
def removeMember():
	conn = mariadb.connect(
		user = "SE1DB",
		password = "TemporaryAuthentication",
		host = "localhost",
		port = 3306,
		database = "ClubDB")
	
	pointer = conn.cursor()
		
	removeName = request.form['memberToRemove']
	pointer.execute("SELECT * FROM Logins WHERE userName = ?", (removeName,))
	removeID = (pointer.fetchone())[0]
	
	# run sql commands with the coresponding data
	pointer.execute("UPDATE Members SET permission = -3 WHERE memberID = ?;", (removeID,))
	pointer.execute("UPDATE Logins SET isActive = FALSE WHERE memberID = ?;", (removeID,))
	
	# commiting all changes within function to database
	conn.commit()
	
	pointer.close()
	conn.close()
	
	return redirect(url_for("membersPage"));

#=========================================================
# Event code:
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
	
	# get username
	pointer.execute("SELECT * FROM Logins WHERE memberID = " + str(coolVar))
	loginInfo = pointer.fetchone()
	userName = loginInfo[1]
	
	# get profile picture
	pointer.execute("SELECT * FROM Members WHERE memberID = " + str(coolVar))
	memberInfo = pointer.fetchone()
	miniPic = memberInfo[7]
	permissionLv = int(memberInfo[3])
	
	
	# obtain all event info and store into eventData
	pointer.execute("SELECT * FROM Events")
	rows = pointer.fetchall()[::-1]
	
	pointer.close()
	conn.close()
	
	return render_template("eventsPage.html", username=userName, picture=miniPic, daRows=rows, eventNum=len(rows), eventRows=int(math.ceil(len(rows)/2)), perLv = permissionLv);

	
@app.route("/createNewEvent", methods=["POST"])
def createNewEvent():
	conn = mariadb.connect(
		user = "SE1DB",
		password = "TemporaryAuthentication",
		host = "localhost",
		port = 3306,
		database = "ClubDB")
	
	pointer = conn.cursor()
	
	sqlNewEvent = "INSERT INTO Events(name, location, description, startTime) VALUES (?,?,?,?);"
	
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
	pointer.execute("DELETE FROM Events WHERE name = '" + str(evName) + "'");
	
	# commiting all changes within function to database
	conn.commit()
	
	pointer.close()
	conn.close()
	
	return redirect(url_for("eventsPage"));
	
@app.route("/loadEvent<eventNum>")
def goToEventPage(eventNum):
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
	
	# obtain all event info and store into eventData
	pointer.execute("SELECT * FROM Events")
	daEvent = pointer.fetchall()
	evID, evName, evLocation, evDiscription, evStart, evStop = daEvent[int(eventNum)]
	
	pointer.execute("SELECT * FROM Attendance WHERE memberID = " + str(coolVar) + " AND eventID = " + str(evID))
	isSignedUp = pointer.fetchone()
	if (isSignedUp == None):
		isSignedUp = False
	else:
		isSignedUp = True
	
	#obtain permissions level
	pointer.execute("SELECT * FROM Members WHERE memberID = " + str(coolVar))
	memberInfo = pointer.fetchone()
	miniPic = memberInfo[7]
	permissionLv = int(memberInfo[3])
	
	# get username
	pointer.execute("SELECT * FROM Logins WHERE memberID = " + str(coolVar))
	loginInfo = pointer.fetchone()
	userName = loginInfo[1]
	
	pointer.execute("SELECT Members.memberPhoto, Logins.userName, Members.phone, Members.email FROM Attendance JOIN Members ON Attendance.memberID = Members.memberID JOIN Logins ON Members.memberID = Logins.memberID WHERE Attendance.eventID = " + str(evID))
	signedInMembers = pointer.fetchall()
	
	pointer.close()
	conn.close()
	
	return render_template("eventDetails.html", perLv = permissionLv, memNum = len(signedInMembers), availableMembers = signedInMembers, signUp = isSignedUp, eventNumber = eventNum, eventIdentity = evID, eventName = evName, eventWhere = evLocation, eventWhat = evDiscription, eventWhen = evStart, username=userName, picture=miniPic);




@app.route("/takeAttendance/<eventID>/<eventNumber>", methods=["POST"])
def takeAttendance(eventID, eventNumber):
	conn = mariadb.connect(
		user = "SE1DB",
		password = "TemporaryAuthentication",
		host = "localhost",
		port = 3306,
		database = "ClubDB")
	
	pointer = conn.cursor()
	
	pointer.execute("SELECT Attendance.memberID FROM Attendance WHERE Attendance.eventID = " + str(eventID))
	attendingMems = pointer.fetchall()
	for c in range(len(attendingMems)):
		evAttendance = request.form.get("daCheck" + str(c)) #attendingMems[c][0])
		if(evAttendance == None):
			pointer.execute("UPDATE Attendance SET attended = false WHERE memberID = " + str(attendingMems[c][0]) + " AND eventID = " + str(eventID)) 
		else:
			pointer.execute("UPDATE Attendance SET attended = true WHERE memberID = " + str(attendingMems[c][0]) + " AND eventID = " + str(eventID))
	
	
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
		sqlEventSignUp = "INSERT INTO Attendance(memberID, eventID, attended) VALUES (?,?,?);"
		pointer.execute(sqlEventSignUp, [coolVar, evID, False])
	elif(amISignedUp == "True"):
		pointer.execute("DELETE FROM Attendance WHERE memberID = " + str(coolVar) + " AND eventID = " + str(evID) + ";");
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
