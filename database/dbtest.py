########
# Author: Mr. Redacted
# Course: COSC 3403 Section 01 – Software Engineering 1
# Filename: dbtest.py
#
# Purpose: Provide a sample database access program to adapt to more specific uses.
# Operational Status: Useful Blueprint
#######

# Imports MariaDB connection stuff.
import mariadb

# Connects to MariaDB database, storing the connection as an object. We'll need the object to make the "cursor".
# SECURITY NOTE: Eventually we'll want to get the password out of plaintext in the program code. I'm thinking we'll probably have it inputted
# by the club admin at startup time.
conn = mariadb.connect(
	user = "SE1DB",
	password = "TemporaryAuthentication",
	host = "localhost",
	port = 3306,
	database = "ClubDB")
# Creates a "Cursor" object using the Connection. The cursor is our primary SQL interface, both sending SQL commands via .execute()
# and receiving data from the SQl command results.
pointer = conn.cursor()

# SQL command string.
# The "?" characters get replaced by the items in the "data" tuple, next line of code.
sql = "insert into Events(name, location, description) values (?,?,?);"
# Parameters to be substituted for the "?" in the "sql" statement. Doing it this way SHOULD auto-cleanse the parameters and help prevent SQL injections.
data = ("testEvent", "nowhere", "Creating this event is the occasion for celebration")
# The .execute() function runs SQL commands.
# Think of it like the printf() function in C code. "sql" is the main string, and "values" is a tuple containing the things to be substituted for
# all the "?" in the "sql" string.
# It's a void function, so you have to get things like SELECT statement output separately.
pointer.execute(sql, values); 

# This loads the result of the SELECT function to be accessible by the next line of code. If no results from SELECT, returns null.
pointer.execute("SELECT * FROM Events");
# Fetches the first tuple from the previous SELECT statement output, and assigns the tuple values to individual variables.
(ID, name, location, desc, n1, n2) = pointer.fetchone()
print(desc)

# Deletes the all entries from the Events table to undo test file changes.
pointer.execute("DELETE FROM Events");
# End of file
