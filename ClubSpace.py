from flask import Flask, redirect, url_for, render_template
import math, mariadb
app = Flask(__name__)

coolVar = 2525
""" Old code
@app.route("/<name>")
def home(name):
	return render_template("index.html", content=name, peopleNames=["Titus", "Noah", "Eliana"], var=25)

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
	
	# Connecting to the database itseft (Must be downloaded and created first)
	conn = mariadb.connect(
		user = "SE1DB",
		password = "TemporaryAuthentication",
		host = "localhost",
		port = 3306,
		database = "ClubDB")

	# Create cursor object to access database information
	pointer = conn.cursor()

	# SQL command string.
	# The "?" characters get replaced by the items in the "data" tuple, next line of code.
	sql = "insert into Events(name, location, description) values (?,?,?);"

	# Parameters to be substituted for the "?" in the "sql" statement. Doing it this way SHOULD auto-cleanse 
	# the parameters and help prevent SQL injections.
	data = ("testEvent", "nowhere", "Creating this event is the occasion for celebration")

	# run sql command with the coresponding data
	pointer.execute(sql, data); 

	# This loads the result of the SELECT function to be accessible by the next line of code. If no results from SELECT, returns null.
	pointer.execute("SELECT * FROM Events");
	# Fetches the first tuple from the previous SELECT statement output, and assigns the tuple values to individual variables.
	(ID, name, location, desc, n1, n2) = pointer.fetchone()
	print(desc)

	# Deletes the all entries from the Events table to undo test file changes.
	pointer.execute("DELETE FROM Events");
	
	return render_template("homePage.html");

@app.route("/signIn")
def signIn():
	return render_template("signingIn.html");
    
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
    memberInfo = [2525, "yeah", "Bob", 5, "stoat"]
    profilePic = memberInfo[4]
    
    '''pointer.close()
    conn.close()'''
    
    return render_template("profilePage.html", picture=profilePic);

# pages for the "Options" dropdown 
@app.route("/signOut")
def signOut():
	return "    YOU ARE SIGNED OUT. (Sort of.) (Not really.)";
    
@app.route("/eventsPage<num>")
def eventsPage(num):
	return render_template("eventsPage.html", eventNum=int(num), eventRows=int(math.ceil(int(num)/2)));
    
@app.route("/aVeryHungryDoor...")
def door3():
	return "<h1>OM NOM NOM NOM</h1><pre>\n\n\n...\n\n\n<pre><h4>*burp*<h4>";
#================================================

if __name__ == "__main__":
	app.run(debug=True) #dynamically update while in debug mode

#DataGrip & JetBrains AI :( / SQLWorkbench
