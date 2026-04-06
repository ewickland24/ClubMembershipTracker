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
	#if (admin): allow admin page. Otherwise, redrect
	return redirect(url_for("login", name="Admin")) #note: making the name="admin" will infinitely redirect to admin

if __name__ == "__main__":
	app.run(debug=True) #dynamically update while in debug mode

#DataGrip & JetBrains AI :( / SQLWorkbench
