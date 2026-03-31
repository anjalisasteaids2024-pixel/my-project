import os
print(os.getcwd())
from flask import Flask, render_template, request, redirect, session
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from flask_mail import Mail, Message

app = Flask(__name__)
app.secret_key = "supersecretkey"

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'aksharap078@gmail.com'
app.config['MAIL_PASSWORD'] = 'kjmk rxvv rxhd gscw'

mail = Mail(app)

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Anjali@1231",
    database="cep"
)

from datetime import datetime

# <--admin sign up-->
@app.route("/signup", methods=["GET","POST"])
def signup():

    if request.method == "POST":

        admin_name = request.form["admin_name"]
        email = request.form["email"]
        password = request.form["password"]

        cursor = db.cursor()

        sql = "INSERT INTO admin (admin_name,email,password) VALUES (%s,%s,%s)"
        val = (admin_name,email,password)

        cursor.execute(sql,val)
        db.commit()


        return redirect("/login")

    return render_template("login_index.html")



@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]   # 👈 ADD THIS

        cursor = db.cursor()

        # 🔥 CLEAR SESSION FIRST (VERY IMPORTANT)
        session.clear()

        # ✅ ADMIN LOGIN
        if role == "admin":
            cursor.execute(
                "SELECT * FROM admin WHERE email=%s AND password=%s",
                (email, password)
            )
            admin = cursor.fetchone()

            if admin:
                session["admin"] = admin[0]
                return redirect("home")

        # ✅ SALESMAN LOGIN
        elif role == "salesman":
            cursor.execute(
                "SELECT * FROM salesman WHERE sale_username=%s AND sale_password=%s",
                (email, password)
            )
            salesman = cursor.fetchone()

            if salesman:
                session["salesman"] = salesman[0]
                return redirect("/salesman_dashboard")

        return "Invalid Login"

    return render_template("login_index.html")

@app.route("/")
def index():
    return redirect("/login")

@app.route("/home")
def home():

    if "admin" in session:
        admin_id = session["admin"]
    elif "salesman" in session:
        return redirect("/salesman_dashboard")
    else:
        return redirect("/login")

    cursor = db.cursor()

    # TODAY ORDERS
    cursor.execute("""
        SELECT * FROM orders
        WHERE order_date = CURDATE() AND admin_id=%s
    """, (admin_id,))
    orders = cursor.fetchall()

    return render_template("index.html", orders=orders)

@app.route("/profile")
def profile():

    cursor = db.cursor(dictionary=True)

    # ADMIN PROFILE
    if "admin" in session:

        cursor.execute(
            "SELECT admin_id, admin_name, email FROM admin WHERE admin_id=%s",
            (session["admin"],)
        )

        user = cursor.fetchone()
        role = "Admin"

    # SALESMAN PROFILE
    elif "salesman" in session:

        cursor.execute(
            "SELECT id, name, email,phone,area FROM salesman WHERE id=%s",
            (session["salesman"],)
        )

        user = cursor.fetchone()
        role = "Salesman"

    else:
        return redirect("/login")

    return render_template("profile.html", user=user, role=role)

    



# salesman page
@app.route("/salesman_dashboard")
def salesman_dashboard():
    if "salesman" not in session:
        return redirect("/salesman_dashboard")

    cursor = db.cursor()
    cursor.execute(
        "SELECT * FROM salesman WHERE id=%s",
        (session["salesman"],)
    )

    data = cursor.fetchall()

    return render_template("salesman_dashboard.html", data=data)


@app.route("/add")
def add():
    if "admin" not in session:
        return redirect("/login")
    return render_template("add_salesman.html")


# INSERT
@app.route("/insert", methods=["POST"])
def insert():

    name = request.form["name"]
    phone = request.form["phone"]
    area = request.form["area"]
    email = request.form["email"]
    sale_username=request.form["sale_username"]
    sale_password=request.form["sale_password"]

    cursor = db.cursor()

    sql = "INSERT INTO salesman (name,phone,area,email,sale_username,sale_password, admin_id) VALUES (%s,%s,%s,%s,%s,%s,%s)"
    val = (name,phone,area,email,sale_username,sale_password, session["admin"])

    cursor.execute(sql,val)
    db.commit()

    # SEND EMAIL
    msg = Message(
        "Salesman Account Created",
        sender="aksharap078@gmail.com",
        recipients=[email]
    )

    msg.body = f"""
Hello {name},

Your Salesman account has been created.

Username: {sale_username}
Password: {sale_password}

Login here:
http://127.0.0.1:5000/login
"""

    mail.send(msg)

    return redirect("/salesman")


# DELETE
@app.route("/delete/<id>")
def delete(id):

    cursor = db.cursor()
    cursor.execute("DELETE FROM salesman WHERE id=%s AND admin_id=%s",(id,session["admin"]))
    db.commit()

    return redirect("/salesman")


# EDIT PAGE
@app.route("/edit/<id>")
def edit(id):

    cursor = db.cursor()
    cursor.execute("SELECT * FROM salesman WHERE id=%s AND admin_id=%s",(id,session["admin"]))
    data = cursor.fetchone()

    return render_template("edit_salesman.html",data=data)


# UPDATE
@app.route("/update",methods=["POST"])
def update():

    id = request.form["id"]
    name = request.form["name"]
    phone = request.form["phone"]
    area = request.form["area"]

    cursor = db.cursor()

    sql = "UPDATE salesman SET name=%s, phone=%s, area=%s WHERE id=%s AND admin_id=%s"
    val = (name,phone,area,id,session["admin"])

    cursor.execute(sql,val)
    db.commit()

    return redirect("/salesman")




@app.route("/retail")
def retail():
    if "admin" not in session:
        return redirect("/login")

    cursor = db.cursor()
    cursor.execute("SELECT * FROM shop WHERE admin_id=%s",(session["admin"],))

    data = cursor.fetchall()

    return render_template("retail.html", data=data)


@app.route("/add_retail",methods=["GET","POST"])
def add_retail():
    if "admin" not in session:
        return redirect("/login")
    
    print("ROUTE HIT")
    if request.method == "POST":
        print("POST WORKING")   
        shop_name = request.form["shop_name"]
        owner = request.form["owner"]
        address = request.form["address"]
        city = request.form["city"]
        mobile = request.form["mobile"]

        cursor = db.cursor()

        cursor.execute("""
        INSERT INTO shop (shop_name, owner, address, city, mobile, admin_id)
        VALUES (%s,%s,%s,%s,%s,%s)
        """, (shop_name , owner, address ,city,mobile,session["admin"]))

        db.commit()

        return redirect("/retail")  
    return render_template("add_retail.html")

    # return render_template("add_retail.html")


# INSERT
@app.route("/insert_retail", methods=["POST"])
def insert_retail():

    shop_name = request.form["shop_name"]
    owner = request.form["owner"]
    address=request.form["address"]
    city=request.form["city"]
    mobile=request.form["mobile"]

    cursor = db.cursor()

    sql = "INSERT INTO shop (shop_name,owner,address,city,mobile,admin_id) VALUES (%s,%s,%s,%s,%s,%s)"
    val = (shop_name,owner,address,city,mobile,session["admin"])

    cursor.execute(sql,val)
    db.commit()

    return redirect("/retail")


# DELETE
@app.route("/delete_retail/<shop_id>")
def delete_retail(shop_id):

    cursor = db.cursor()
    cursor.execute("DELETE FROM shop WHERE shop_id=%s AND admin_id=%s",(shop_id,session["admin"]))
    db.commit()

    return redirect("/retail")


# EDIT PAGE
@app.route("/edit_retail/<shop_id>")
def edit_retail(shop_id):

    cursor = db.cursor()
    cursor.execute("SELECT * FROM shop WHERE shop_id=%s AND admin_id=%s",(shop_id,session["admin"]))
    data = cursor.fetchone()

    return render_template("edit_retail.html",data=data)


# UPDATE
@app.route("/update_retail",methods=["POST"])
def update_retail():

    shop_id = request.form["shop_id"]
    shop_name = request.form["shop_name"]
    owner = request.form["owner"]
    address = request.form["address"]
    city = request.form["city"]
    mobile = request.form["mobile"]

    cursor = db.cursor()

    sql = "UPDATE shop SET shop_name=%s, owner=%s, address=%s, city=%s, mobile=%s WHERE shop_id=%s AND admin_id=%s"
    val = (shop_name,owner,address,city,mobile,shop_id,session["admin"])

    cursor.execute(sql,val)
    db.commit()

    return redirect("/retail")



@app.route("/products")
def products():
    if "admin" not in session:
        return redirect("/login")

    search = request.args.get("search")  # get search value

    cursor = db.cursor()

    if search:
        cursor.execute("""
            SELECT * FROM products
            WHERE admin_id=%s AND products_name LIKE %s
        """, (session["admin"], "%" + search + "%"))
    else:
        cursor.execute("""
            SELECT * FROM products
            WHERE admin_id=%s
        """, (session["admin"],))

    data = cursor.fetchall()

    return render_template("products.html", data=data)


@app.route("/add_products")
def add_products():
    if "admin" not in session:
        return redirect("/login")
    return render_template("add_products.html")


# INSERT
@app.route("/insert_products", methods=["POST"])
def insert_products():

    if "admin" not in session:
        return redirect("/login")

    products_name = request.form.get("products_name")
    company = request.form.get("company")

    cursor = db.cursor()

    sql = """
    INSERT INTO products (products_name, company, admin_id)
    VALUES (%s, %s, %s)
    """

    val = (products_name, company, session["admin"])

    cursor.execute(sql, val)
    db.commit()

    return redirect("/products")


# DELETE
@app.route("/delete_products/<products_id>")
def delete_products(products_id):

    cursor = db.cursor()
    cursor.execute("DELETE FROM products WHERE products_id=%s AND admin_id=%s",(products_id,session["admin"]))
    db.commit()

    return redirect("/products")


# EDIT PAGE
@app.route("/edit_products/<products_id>")
def edit_products(products_id):

    cursor = db.cursor()
    cursor.execute("SELECT * FROM products WHERE products_id=%s AND admin_id=%s",(products_id,session["admin"]))
    data = cursor.fetchone()

    return render_template("edit_products.html",data=data)


# UPDATE
@app.route("/update_products",methods=["POST"])
def update_products():

    products_id = request.form["products_id"]
    products_name = request.form["products_name"]
    company = request.form["company"]
    quantity = request.form["quantity"]

    cursor = db.cursor()

    sql = "UPDATE products SET products_name=%s, company=%s, quantity=%s WHERE products_id=%s AND admin_id=%s"
    val = (products_name,company,quantity,products_id,session["admin"])

    cursor.execute(sql,val)
    db.commit()

    return redirect("/products")

@app.route("/all_orders")
def all_orders():

    if "admin" not in session:
        return redirect("/login")

    cursor = db.cursor()

    query = """
    SELECT o.order_id, s.shop_name, sm.name, o.order_date, o.order_time
    FROM orders o
    JOIN shop s ON o.shop_id = s.shop_id
    JOIN salesman sm ON o.salesman_id = sm.id
    WHERE o.admin_id=%s
    ORDER BY o.order_date DESC,TIME(o.order_time) DESC
    """

    cursor.execute(query,(session["admin"],))
    orders = cursor.fetchall()

    return render_template("all_orders.html", orders=orders)

@app.route("/order_details/<int:order_id>")
def order_details(order_id):

    if "salesman" not in session and "admin" not in session:
        return redirect("/login")

    cursor = db.cursor()

    # Order basic info
    query1 = """
    SELECT s.shop_name, sm.name, o.order_date, o.order_time
    FROM orders o
    JOIN shop s ON o.shop_id = s.shop_id
    JOIN salesman sm ON o.salesman_id = sm.id
    WHERE o.order_id = %s
    """

    cursor.execute(query1,(order_id,))
    order = cursor.fetchone()

    # Order products
    query2 = """
    SELECT p.products_name,oi.quantity,
    (s.price * oi.quantity) AS total
    FROM order_items oi
    JOIN sku s ON oi.sku_id = s.sku_id
    JOIN products p ON s.product_id = p.products_id
    WHERE oi.order_id = %s
    """

    cursor.execute(query2,(order_id,))
    products = cursor.fetchall()

    # Total quantity
    query3 = """
    SELECT SUM(quantity)
    FROM order_items
    WHERE order_id = %s
    """

    cursor.execute(query3,(order_id,))
    total = cursor.fetchone()

    query4 = """
    SELECT SUM(s.price * oi.quantity)
    FROM order_items oi
    JOIN sku s ON oi.sku_id = s.sku_id
    WHERE oi.order_id = %s
    """

    cursor.execute(query4,(order_id,))
    grand_total = cursor.fetchone()


    return render_template(
        "order_details.html",
        order=order,
        products=products,
        total=total[0],
        grand_total=grand_total[0]
    )


@app.route("/visualization")
def visualization():

    if "admin" not in session:
        return redirect("/login")

    cursor = db.cursor()

    # 1️⃣ Orders by Salesman
    cursor.execute("""
        SELECT sm.name, COUNT(o.order_id)
        FROM orders o
        JOIN salesman sm ON o.salesman_id = sm.id
        WHERE o.admin_id = %s
        GROUP BY sm.name
    """, (session["admin"],))
    sales_data = cursor.fetchall()

    # 2️⃣ Product Demand
    cursor.execute("""
        SELECT p.products_name, SUM(oi.quantity)
        FROM order_items oi
        JOIN sku s ON oi.sku_id = s.sku_id
        JOIN products p ON s.products_id = p.products_id
        GROUP BY p.products_name
    """)
    product_data = cursor.fetchall()

    # 3️⃣ Orders Trend
    cursor.execute("""
        SELECT order_date, COUNT(*)
        FROM orders
        WHERE admin_id = %s
        GROUP BY order_date
        ORDER BY order_date
    """, (session["admin"],))
    trend_data = cursor.fetchall()

    # 4️⃣ Summary Cards
    cursor.execute("SELECT COUNT(*) FROM orders WHERE admin_id=%s", (session["admin"],))
    total_orders = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM products WHERE admin_id=%s", (session["admin"],))
    total_products = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM salesman WHERE admin_id=%s", (session["admin"],))
    total_salesmen = cursor.fetchone()[0]

    # Revenue
    cursor.execute("""
        SELECT SUM(s.price * oi.quantity)
        FROM order_items oi
        JOIN sku s ON oi.sku_id = s.sku_id
    """)
    revenue = cursor.fetchone()[0] or 0

    # 5️⃣ Recent Orders
    cursor.execute("""
        SELECT order_id, order_date
        FROM orders
        WHERE admin_id=%s
        ORDER BY order_id DESC
        LIMIT 5
    """, (session["admin"],))
    recent_orders = cursor.fetchall()

    return render_template(
        "visualization.html",
        sales_data=sales_data,
        product_data=product_data,
        trend_data=trend_data,
        total_orders=total_orders,
        total_products=total_products,
        total_salesmen=total_salesmen,
        revenue=revenue,
        recent_orders=recent_orders
    )

@app.route("/salesman_retailers_items/<int:shop_id>")
def retailers_items(shop_id):

    if "salesman" not in session:
        return redirect("/login")

    cursor = db.cursor(dictionary=True)

    search = request.args.get("search")

    # get products belonging to same admin as salesman
    if search:
        query = """
        SELECT p.products_id, p.products_name, p.company
        FROM products p
        JOIN salesman sm ON p.admin_id = sm.admin_id
        WHERE sm.id = %s AND p.products_name LIKE %s
        """
        cursor.execute(query, (session["salesman"], '%' + search + '%'))

    else:
        query = """
        SELECT p.products_id, p.products_name, p.company
        FROM products p
        JOIN salesman sm ON p.admin_id = sm.admin_id
        WHERE sm.id = %s
        """
        cursor.execute(query, (session["salesman"],))

    products = cursor.fetchall()

    return render_template(
        "salesman_retailers_items.html",
        products=products,
        shop_id=shop_id
    )
@app.route("/salesman_retailers")
def salesman_retailers():
    if "salesman" not in session:
        return redirect("/login")

    cursor = db.cursor(dictionary=True)

    # 🔥 GET ADMIN ID OF SALESMAN
    cursor.execute(
        "SELECT admin_id FROM salesman WHERE id=%s",
        (session["salesman"],)
    )
    admin = cursor.fetchone()
    admin_id = admin["admin_id"]

    # 🔥 GET SHOPS OF THAT ADMIN
    cursor.execute("""
        SELECT 
            sh.shop_id,
            sh.shop_name,
            sh.owner,
            COUNT(oi.quantity) AS items
        FROM shop sh
        LEFT JOIN orders o ON sh.shop_id = o.shop_id
        LEFT JOIN order_items oi ON o.order_id = oi.order_id
        WHERE sh.admin_id = %s
        GROUP BY sh.shop_id
    """, (admin_id,))
    shops = cursor.fetchall()

    return render_template("salesman_retailers.html", shops=shops)
@app.route("/submit_order/<int:shop_id>", methods=["POST"])
def submit_order(shop_id):

    if "salesman" not in session:
        return redirect("/login")

    cursor = db.cursor(dictionary=True)

    salesman_id = session["salesman"]

    cursor.execute(
        "SELECT admin_id FROM salesman WHERE id=%s",
        (salesman_id,)
    )
    admin = cursor.fetchone()
    admin_id = admin["admin_id"]

    now = datetime.now()
    order_date = now.date()
    order_time = now.time()

    # 🔥 STEP 1: CHECK STOCK FIRST (BEFORE INSERT ORDER)
    cursor.execute("SELECT sku_id,stock FROM sku")
    products = cursor.fetchall()

    for p in products:
        sku_id = p["sku_id"]

        qty = request.form.get("qty_" + str(sku_id))

        if qty and int(qty) > 0:
            qty = int(qty)

            cursor.execute(
                "SELECT stock FROM sku WHERE sku_id = %s",
                (sku_id,)
            )
            stock = cursor.fetchone()["stock"]

            # ❌ STOP ORDER IF STOCK LOW
            if stock < qty:
                return f"Not enough stock for product ID {sku_id}"

    # ✅ STEP 2: INSERT ORDER ONLY IF ALL STOCK OK
    cursor.execute(
        """
        INSERT INTO orders (shop_id, salesman_id, admin_id, order_date, order_time)
        VALUES (%s,%s,%s,%s,%s)
        """,
        (shop_id, salesman_id, admin_id, order_date, order_time)
    )

    order_id = cursor.lastrowid

    # ✅ STEP 3: INSERT ITEMS + REDUCE STOCK
    for p in products:
        sku_id = p["sku_id"]

        qty = request.form.get("qty_" + str(sku_id))

        if qty and int(qty) > 0:
            qty = int(qty)

            cursor.execute(
                "INSERT INTO order_items (order_id, sku_id, quantity) VALUES (%s,%s,%s)",
                (order_id, sku_id, qty)
            )

            cursor.execute(
                """
                UPDATE sku
                SET stock = stock - %s
                WHERE sku_id = %s AND stock >= %s
                """,
                (qty, sku_id,qty)
            )

    db.commit()

    return redirect("/salesman_dashboard")

@app.route("/salesman_orders")
def salesman_orders():
    if "salesman" not in session:
        return redirect("/login")

    cursor = db.cursor(dictionary=True)

    query = """
    SELECT o.order_id, sh.shop_name, o.order_date,
    COALESCE (SUM(oi.quantity),0) AS total_items
    FROM orders o
    JOIN shop sh ON o.shop_id = sh.shop_id
    LEFT JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.salesman_id = %s
    GROUP BY o.order_id
    ORDER BY o.order_id DESC
    """

    cursor.execute(query,(session["salesman"],))
    orders = cursor.fetchall()

    print(orders)   

    return render_template("salesman_orders.html", orders=orders)



@app.route("/generate_bill/<int:order_id>")
def generate_bill(order_id):
    if "salesman" not in session and "admin" not in session:
        return redirect("/login")

    cursor = db.cursor(dictionary=True)

    # ✅ SHOP DETAILS
    cursor.execute("""
        SELECT s.shop_name, s.owner, s.address, s.city, s.mobile
        FROM orders o
        JOIN shop s ON o.shop_id = s.shop_id
        WHERE o.order_id = %s
    """, (order_id,))
    shop = cursor.fetchone()

    # ✅ ORDER ITEMS (FIXED COLUMN NAME)
    cursor.execute("""
    SELECT 
        p.products_name,
        p.products_id,
        COALESCE(s.price,0) AS price,
        oi.quantity,
        COALESCE(s.discount,0) AS discount,
        COALESCE(s.GST,0) AS GST,

        (COALESCE(s.price,0) * oi.quantity) AS total

    FROM order_items oi
    JOIN sku s ON oi.sku_id = s.sku_id
    JOIN products p ON s.product_id = p.products_id

    WHERE oi.order_id = %s
""", (order_id,))

        
    items = cursor.fetchall()

    # ✅ GRAND TOTAL
    grand_total = round(sum(i["total"] for i in items), 2) if items else 0

    today = datetime.now().strftime("%d-%m-%Y")

    return render_template(
        "bill.html",
        items=items,
        order_id=order_id,
        grand_total=grand_total,
        today=today,
        shop=shop
    )
@app.route("/product_skus/<int:products_id>")
def product_skus(products_id):

    if "admin" not in session:
        return redirect("/login")

    cursor = db.cursor()

    # get product name
    cursor.execute("SELECT products_name FROM products WHERE products_id=%s", (products_id,))
    product = cursor.fetchone()

    # get SKUs of that product
    cursor.execute("""
        SELECT sku_id, price, weight, stock
        FROM sku
        WHERE products_id = %s
    """, (products_id,))

    skus = cursor.fetchall()

    return render_template("product_skus.html", product=product, skus=skus,products_id=products_id)
@app.route("/add_sku/<int:products_id>", methods=["GET","POST"])
def add_sku(products_id):

    if request.method == "POST":
        price = request.form["price"]
        weight = request.form["weight"]
        stock = request.form["stock"]

        cursor = db.cursor()

        cursor.execute("""
        INSERT INTO sku (products_id, price, weight, stock)
        VALUES (%s,%s,%s,%s)
        """, (products_id, price, weight, stock))

        db.commit()

        return redirect(f"/product_skus/{products_id}")

    return render_template("add_sku.html", products_id=products_id)
@app.route("/delete_sku/<int:sku_id>")
def delete_sku(sku_id):

    cursor = db.cursor()

    cursor.execute("DELETE FROM sku WHERE sku_id=%s", (sku_id,))
    db.commit()

    return redirect(request.referrer)
@app.route("/edit_sku/<int:sku_id>", methods=["GET","POST"])
def edit_sku(sku_id):

    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM sku WHERE sku_id=%s", (sku_id,))
    sku = cursor.fetchone()
    
    if request.method == "POST":
        price = request.form["price"]
        weight = request.form["weight"]
        stock = request.form["stock"]

        cursor.execute("""
        UPDATE sku
        SET price=%s, weight=%s, stock=%s
        WHERE sku_id=%s
        """, (price, weight, stock, sku_id))

        db.commit()

        return redirect(f"/product_skus/{sku['products_id']}")

    cursor.execute("SELECT * FROM sku WHERE sku_id=%s", (sku_id,))
    sku = cursor.fetchone()

    return render_template("edit_sku.html", sku=sku)

@app.route("/salesman_product_skus/<int:products_id>/<int:shop_id>")
def salesman_product_skus(products_id, shop_id):

    if "salesman" not in session:
        return redirect("/login")

    cursor = db.cursor(dictionary=True)

    query = """
    SELECT s.sku_id, s.weight, s.price, s.stock,
           p.products_name, p.company
    FROM sku s
    JOIN products p ON s.products_id = p.products_id
    WHERE s.products_id = %s
    """

    cursor.execute(query, (products_id,))
    skus = cursor.fetchall()

    return render_template("salesman_product_skus.html",
                           skus=skus,
                           shop_id=shop_id)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/salesman")
def salesman():
    if "admin" not in session:
        return redirect("/login")

    cursor = db.cursor()
    cursor.execute("SELECT * FROM salesman WHERE admin_id=%s", (session["admin"],))
    data = cursor.fetchall()

    return render_template("salesman.html", data=data)
if __name__ == "__main__":
    app.run(debug=True)