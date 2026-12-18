SQL INJECTION ASSIGNMENT - SIGNUP FIRST VERSION

PAGES AND FLOW
1. Signup page appears first at http://127.0.0.1:5000.
2. After signup, the user is redirected to the login page.
3. After successful login, the user reaches Search Record Details.

SETUP (Windows / Git Bash)
1. Extract this ZIP into a new folder.
2. Open that extracted folder in VS Code or Git Bash.
3. Install Flask:
     python -m pip install flask
   If needed, try:
     py -m pip install flask
4. Run:
     python app.py
   Or:
     py app.py
5. Open http://127.0.0.1:5000

SAMPLE LOGIN (seeded automatically on first run)
Username: JohnB
Password: jb1234+

Other sample records: MaryT / mary123; PeterN / peter456.

SQL INJECTION CLASSROOM TEST
On the login page, try username:
' OR '1'='1' --
Enter any password. This illustrates why concatenating user input into SQL
is unsafe. Use only this local application and fictional records.

SAFETY
The login and record-search SQL statements are intentionally vulnerable for
a controlled educational demonstration. Signup uses a parameterized INSERT
as an example of safer SQL. Do not deploy this app publicly or expose it to
the internet. Passwords are plain text solely for this simplified classroom
demo; real applications must hash passwords and never display them.
