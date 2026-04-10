from flask import Flask, redirect, url_for, render_template

app = Flask(__name__)

@app.route("/<name>")
def home(name):
	return render_template("index.html", content=name, peopleNames=["Titus", "Noah", "Eliana"], var=25)

@app.route("/login")
def guestLogin():
	return redirect(url_for("login", name="Guest"))

@app.route("/login<name>")
def login(name):
	return f"Hello {name}!"

@app.route("/signin")
def signingIn():
	return render_template("signingIn.html");

@app.route("/signinHome")
def signingInHome():
	return redirect(url_for("guestLogin"));

@app.route("/admin/")
def admin():
	#if (admin): allow admin page. Otherwise, redirect
	return redirect(url_for("login", name="Admin")) #note: making the name="admin" will infinitely redirect to admin

# Eliana Experiments ============================
@app.route("/homePage")
def homePage():
	return render_template("homePage.html");
    
@app.route("/myProfile")
def myProfile():
	return render_template("profilePage.html"); # how can we get a name in here using the search bar?

# pages for the "Options" dropdown 
@app.route("/signOut")
def signOut():
	return "    YOU ARE SIGNED OUT. (Sort of.) (Not really.)";
    
@app.route("/viewAsGuest")
def guestView():
	return render_template("guestProfile.html");
    
@app.route("/aVeryHungryDoor...")
def door3():
	return "<h1>OM NOM NOM NOM</h1><pre>\n\n\n...\n\n\n<pre><h4>*burp*<h4>";
#================================================

if __name__ == "__main__":
	app.run(debug=True) #dynamically update while in debug mode

#DataGrip & JetBrains AI :( / SQLWorkbench
