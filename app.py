from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# =========================
# DATABASE CONFIGURATION
# =========================
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///restaurant.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# =========================
# MENU TABLE
# =========================
class Menu(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    food_name = db.Column(db.String(100), nullable=False)

    price = db.Column(db.Integer, nullable=False)

    category = db.Column(db.String(100), nullable=False)


# =========================
# ORDER TABLE
# =========================
class Order(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    customer_name = db.Column(db.String(100), nullable=False)

    food_name = db.Column(db.String(100), nullable=False)

    quantity = db.Column(db.Integer, nullable=False)

    total_price = db.Column(db.Integer, nullable=False)


# =========================
# HOME PAGE
# =========================
@app.route("/")
def home():

    menu_items = Menu.query.all()

    return render_template("index.html", items=menu_items)


# =========================
# ADD FOOD ITEM
# =========================
@app.route("/add", methods=["GET", "POST"])
def add_item():

    if request.method == "POST":

        food_name = request.form["food_name"]

        price = request.form["price"]

        category = request.form["category"]

        new_food = Menu(
            food_name=food_name,
            price=price,
            category=category
        )

        db.session.add(new_food)

        db.session.commit()

        return redirect("/")

    return render_template("add_item.html")


# =========================
# DELETE FOOD ITEM
# =========================
@app.route("/delete/<int:id>")
def delete_item(id):

    item = Menu.query.get(id)

    if item:

        db.session.delete(item)

        db.session.commit()

    return redirect("/")


# =========================
# UPDATE FOOD ITEM
# =========================
@app.route("/update/<int:id>", methods=["GET", "POST"])
def update_item(id):

    item = Menu.query.get(id)

    if request.method == "POST":

        item.food_name = request.form["food_name"]

        item.price = request.form["price"]

        item.category = request.form["category"]

        db.session.commit()

        return redirect("/")

    return render_template("update_item.html", item=item)


# =========================
# ORDER PAGE
# =========================
@app.route("/order", methods=["GET", "POST"])
def order_food():

    menu_items = Menu.query.all()

    if request.method == "POST":

        customer_name = request.form["customer_name"]

        food_name = request.form["food_name"]

        quantity = int(request.form["quantity"])

        item = Menu.query.filter_by(food_name=food_name).first()

        # =========================
        # BILL CALCULATION
        # =========================
        subtotal = item.price * quantity

        gst = subtotal * 0.18

        total_price = subtotal + gst

        # =========================
        # CREATE ORDER
        # =========================
        new_order = Order(
            customer_name=customer_name,
            food_name=food_name,
            quantity=quantity,
            total_price=total_price
        )

        db.session.add(new_order)

        db.session.commit()

        return render_template(
            "bill.html",
            customer_name=customer_name,
            food_name=food_name,
            quantity=quantity,
            subtotal=subtotal,
            gst=gst,
            total_price=total_price
        )

    return render_template("order.html", items=menu_items)


# =========================
# ADMIN DASHBOARD
# =========================
@app.route("/admin")
def admin_dashboard():

    total_orders = Order.query.count()

    total_revenue = db.session.query(
        db.func.sum(Order.total_price)
    ).scalar()

    most_sold = db.session.query(
        Order.food_name,
        db.func.count(Order.food_name)
    ).group_by(Order.food_name).all()

    return render_template(
        "admin.html",
        total_orders=total_orders,
        total_revenue=total_revenue,
        most_sold=most_sold
    )


# =========================
# MAIN PROGRAM
# =========================
if __name__ == "__main__":

    with app.app_context():

        db.create_all()

        # Insert starter items only if database empty
        if Menu.query.count() == 0:

            sample_items = [

                Menu(food_name="Burger", price=120, category="Fast Food"),

                Menu(food_name="Pizza", price=250, category="Italian"),

                Menu(food_name="Pasta", price=180, category="Italian"),

                Menu(food_name="Fried Rice", price=150, category="Chinese"),

                Menu(food_name="Grilled Fish", price=350, category="Seafood"),

                Menu(food_name="Prawn Curry", price=420, category="Seafood"),

                Menu(food_name="Butter Garlic Crab", price=550, category="Seafood"),

                Menu(food_name="Fish Fingers", price=280, category="Seafood"),

                Menu(food_name="Lemon Juice", price=80, category="Beverage"),

                Menu(food_name="Cold Coffee", price=120, category="Beverage")

            ]

            db.session.add_all(sample_items)

            db.session.commit()

    app.run(debug=True)