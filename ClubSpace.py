from flask import Flask, redirect, url_for, render_template
import math
app = Flask(__name__)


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

# Eliana Experiments ============================
@app.route("/homePage")
def homePage():
	return render_template("homePage.html");

@app.route("/signIn")
def signIn():
	return render_template("signingIn.html");
    
@app.route("/myProfile")
def myProfile():
	return render_template("profilePage.html"); # how can we get a name in here using the search bar?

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
