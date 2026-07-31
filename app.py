from flask import Flask, render_template, request, session
import sqlite3
import hashlib

app = Flask(__name__)
app.secret_key = "cyberlab_secret"


def database():

    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY,
        username TEXT,
        password TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products(
        id INTEGER PRIMARY KEY,
        name TEXT,
        price TEXT
    )
    """)


    # weak passwords for lab testing

    cursor.execute(
    "INSERT OR IGNORE INTO users VALUES(1,'admin','admin123')"
    )

    cursor.execute(
    "INSERT OR IGNORE INTO users VALUES(2,'test','password')"
    )


    cursor.execute(
    "INSERT OR IGNORE INTO products VALUES(1,'Laptop','900')"
    )

    cursor.execute(
    "INSERT OR IGNORE INTO products VALUES(2,'Phone','500')"
    )

    conn.commit()
    conn.close()



@app.route("/")
def home():

    return render_template("index.html")



@app.route("/login", methods=["GET","POST"])
def login():

    message=""

    if request.method=="POST":

        username=request.form["username"]
        password=request.form["password"]


        conn=sqlite3.connect("database.db")
        cursor=conn.cursor()


        # INTENTIONALLY VULNERABLE
        query=f"""
        SELECT * FROM users 
        WHERE username='{username}' 
        AND password='{password}'
        """


        result=cursor.execute(query).fetchone()


        if result:

            session["user"]=username

            return render_template(
                "dashboard.html",
                user=username
            )

        else:
            message="Login failed"


    return render_template(
        "login.html",
        message=message
    )



@app.route("/products")
def products():

    pid=request.args.get("id")


    conn=sqlite3.connect("database.db")
    cursor=conn.cursor()


    # SQL injection demonstration

    query=f"SELECT * FROM products WHERE id={pid}"

    data=cursor.execute(query).fetchall()


    return render_template(
        "products.html",
        products=data
    )



@app.route("/admin")
def admin():

    return render_template("admin.html")



@app.route("/hashes")
def hashes():

    users=[
        "admin:admin123",
        "test:password"
    ]


    output=""

    for u in users:

        password=u.split(":")[1]

        hashed=hashlib.md5(
            password.encode()
        ).hexdigest()

        output+=f"{u.split(':')[0]}:{hashed}<br>"


    return output



if __name__=="__main__":

    database()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )