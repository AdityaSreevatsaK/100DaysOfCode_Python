import os
import secrets

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for
from flask_login import LoginManager, current_user, login_required, login_user, logout_user
from flask_wtf.csrf import CSRFProtect
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException
from werkzeug.routing import IntegerConverter
from werkzeug.security import check_password_hash, generate_password_hash

from Forms import CheckoutForm, LoginForm, QuantityForm, RegisterForm
from Models import CartItem, Order, OrderItem, Product, User, db
from product_data import products

print("Day 97 - 100 Days of Code.")
print("Welcome to The Little Bazaar.")

load_dotenv()


class IdConverter(IntegerConverter):
    """Matches the ID in a URL. An ID too large for SQLite matches no page, which gives a 404 error."""
    regex = r"\d{1,18}"


app = Flask(__name__)
# Set FLASK_SECRET_KEY as an environment variable. The random fallback is for development and changes at every start.
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///shop.db"
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.url_map.converters["id"] = IdConverter

CSRFProtect(app)
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "Please log in to continue."

with app.app_context():
    db.create_all()
    if db.session.scalars(db.select(Product)).first() is None:
        for product_details in products:
            db.session.add(Product(
                name=product_details["name"],
                category=product_details["category"],
                description=product_details["description"],
                image=product_details["image"],
                price_paise=product_details["price_rupees"] * 100,
                stock=product_details["stock"]
            ))
        db.session.commit()


@login_manager.user_loader
def load_user(user_id):
    """Loads the logged-in user from the ID stored in the session."""
    return db.session.get(User, int(user_id))


@app.template_filter("rupees")
def format_rupees(amount_paise):
    """Formats an amount in paise for display, e.g. ₹1,299.00."""
    return f"₹{amount_paise / 100:,.2f}"


@app.context_processor
def add_cart_count():
    """Makes the number of items in the cart available to every template."""
    cart_count = 0
    if current_user.is_authenticated:
        cart_count = sum(item.quantity for item in get_cart_items())
    return {"cart_count": cart_count}


@app.errorhandler(HTTPException)
def show_error(error):
    """Renders the error page, e.g. for an unknown page or an expired form."""
    return render_template(template_name_or_list="error.html", error=error), error.code


def get_redirect_target():
    """Finds the page to open after logging in. Only pages of this shop are allowed, never an outside address."""
    product_id = request.args.get("product_id", type=int)
    if product_id is not None:
        return url_for("show_product", product_id=product_id)
    next_page = request.args.get("next")
    if next_page in (url_for("show_cart"), url_for("checkout"), url_for("show_orders")):
        return next_page
    return url_for("home")


def get_cart_items():
    """Fetches the cart of the logged-in user, in the order in which the items were added."""
    return db.session.scalars(
        db.select(CartItem).where(CartItem.user_id == current_user.id).order_by(CartItem.id)
    ).all()


def flash_quantity_limit(product):
    """Tells the user how many of a product can be bought."""
    if product.max_quantity == 0:
        flash(f"Sorry, {product.name} is sold out.")
    else:
        flash(f"You can have between 1 and {product.max_quantity} of {product.name} in your cart.")


def place_order(form):
    """Turns the cart into an order. Returns None when that is not possible, and the caller must then roll back."""
    # Emptying the cart first locks the database, so a second request waits here until this one has finished.
    cart_rows = db.session.execute(
        db.delete(CartItem)
        .where(CartItem.user_id == current_user.id)
        .returning(CartItem.product_id, CartItem.quantity)
    ).all()
    earlier_order = db.session.scalar(
        db.select(Order)
        .where(Order.user_id == current_user.id, Order.checkout_token == form.checkout_token.data)
    )
    if earlier_order is not None:
        # Keep anything that was added to the cart after the earlier order.
        db.session.rollback()
        flash("This order was already placed, so nothing was ordered again.")
        return earlier_order
    if not cart_rows:
        flash("Your cart is empty.")
        return None

    order = Order(
        user_id=current_user.id,
        checkout_token=form.checkout_token.data,
        full_name=form.full_name.data,
        address=form.address.data,
        city=form.city.data,
        pin_code=form.pin_code.data,
        total_paise=0
    )
    for product_id, quantity in cart_rows:
        product = db.session.get(Product, product_id)
        if quantity > product.stock:
            flash(f"There is not enough stock of {product.name}. Please update your cart.")
            return None
        product.stock -= quantity
        order.total_paise += product.price_paise * quantity
        order.items.append(OrderItem(
            product_id=product_id,
            product_name=product.name,
            unit_price_paise=product.price_paise,
            quantity=quantity
        ))
    if form.shown_total.data != str(order.total_paise):
        flash("Your cart has changed since you opened this page. Please check the new total.")
        return None

    # The payment is simulated. A real shop would send the customer to the page of a payment provider here.
    if form.decline.data or not form.pay.data:
        flash("The payment was declined. No order was placed and your cart is unchanged.")
        return None
    order.payment_reference = f"DEMO-{secrets.token_hex(6).upper()}"
    db.session.add(order)
    db.session.commit()
    flash("Thank you! Your order has been placed.")
    return order


@app.route("/")
def home():
    """Renders the homepage with the products that match the search and category."""
    search_text = request.args.get("search", "").strip()
    selected_category = request.args.get("category", "")

    query = db.select(Product).order_by(Product.id)
    if search_text:
        query = query.where(db.or_(
            Product.name.icontains(search_text, autoescape=True),
            Product.description.icontains(search_text, autoescape=True)
        ))
    if selected_category:
        query = query.where(Product.category == selected_category)
    return render_template(
        template_name_or_list="index.html",
        products=db.session.scalars(query).all(),
        categories=db.session.scalars(db.select(Product.category).distinct().order_by(Product.category)).all(),
        search_text=search_text,
        selected_category=selected_category
    )


@app.route("/product/<id:product_id>")
def show_product(product_id):
    """Renders the page of a single product."""
    return render_template(template_name_or_list="product.html", product=db.get_or_404(Product, product_id))


@app.route("/register", methods=["GET", "POST"])
def register():
    """Renders the registration form, and creates the account and logs the user in when the form is valid."""
    if current_user.is_authenticated:
        return redirect(get_redirect_target())
    form = RegisterForm()
    if form.validate_on_submit():
        new_user = User(
            name=form.name.data.strip(),
            email=form.email.data.lower(),
            password_hash=generate_password_hash(form.password.data, method="pbkdf2:sha256", salt_length=8)
        )
        db.session.add(new_user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("That email is already registered. Please log in instead.")
            return redirect(url_for("login"))
        login_user(new_user)
        return redirect(get_redirect_target())
    return render_template(template_name_or_list="register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Renders the login form and logs the user in when the email and password are correct."""
    if current_user.is_authenticated:
        return redirect(get_redirect_target())
    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.scalar(db.select(User).where(User.email == form.email.data.lower()))
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)
            return redirect(get_redirect_target())
        flash("Incorrect email or password. Please try again.")
    return render_template(template_name_or_list="login.html", form=form)


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    """Logs the user out. Only POST is accepted, so that a link on another website cannot do it."""
    logout_user()
    return redirect(url_for("home"))


@app.route("/cart")
@login_required
def show_cart():
    """Renders the cart of the logged-in user."""
    cart_items = get_cart_items()
    return render_template(
        template_name_or_list="cart.html",
        cart_items=cart_items,
        total_paise=sum(item.subtotal_paise for item in cart_items),
        is_ready_for_checkout=all(item.is_available for item in cart_items)
    )


@app.route("/cart/add/<id:product_id>", methods=["POST"])
def add_to_cart(product_id):
    """Adds a product to the cart, on top of any quantity that is already there."""
    product = db.get_or_404(Product, product_id)
    if not current_user.is_authenticated:
        flash(login_manager.login_message)
        return redirect(url_for("login", product_id=product_id))

    form = QuantityForm()
    cart_item = db.session.scalar(
        db.select(CartItem).where(CartItem.user_id == current_user.id, CartItem.product_id == product_id)
    )
    quantity_in_cart = cart_item.quantity if cart_item else 0
    if not form.validate_on_submit() or quantity_in_cart + form.quantity.data > product.max_quantity:
        flash_quantity_limit(product)
        return redirect(url_for("show_product", product_id=product_id))

    if cart_item:
        cart_item.quantity += form.quantity.data
    else:
        db.session.add(CartItem(user_id=current_user.id, product_id=product_id, quantity=form.quantity.data))
    db.session.commit()
    flash(f"{product.name} was added to your cart.")
    return redirect(url_for("show_cart"))


@app.route("/cart/update/<id:product_id>", methods=["POST"])
@login_required
def update_cart(product_id):
    """Changes the quantity of a product in the cart."""
    product = db.get_or_404(Product, product_id)
    form = QuantityForm()
    if form.validate_on_submit() and form.quantity.data <= product.max_quantity:
        db.session.execute(
            db.update(CartItem)
            .where(CartItem.user_id == current_user.id, CartItem.product_id == product_id)
            .values(quantity=form.quantity.data)
        )
        db.session.commit()
    else:
        flash_quantity_limit(product)
    return redirect(url_for("show_cart"))


@app.route("/cart/remove/<id:product_id>", methods=["POST"])
@login_required
def remove_from_cart(product_id):
    """Removes a product from the cart."""
    db.session.execute(
        db.delete(CartItem).where(CartItem.user_id == current_user.id, CartItem.product_id == product_id)
    )
    db.session.commit()
    return redirect(url_for("show_cart"))


@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    """Renders the checkout page, and places the order when the form is valid and the simulated payment succeeds."""
    form = CheckoutForm(full_name=current_user.name)
    if form.validate_on_submit():
        order = place_order(form)
        if order is not None:
            return redirect(url_for("show_order", order_id=order.id))
        # Put the cart and the stock back as they were.
        db.session.rollback()

    cart_items = get_cart_items()
    if not cart_items or not all(item.is_available for item in cart_items):
        return redirect(url_for("show_cart"))
    total_paise = sum(item.subtotal_paise for item in cart_items)
    form.shown_total.data = str(total_paise)
    return render_template(
        template_name_or_list="checkout.html",
        form=form,
        cart_items=cart_items,
        total_paise=total_paise
    )


@app.route("/orders")
@login_required
def show_orders():
    """Renders the order history of the logged-in user, newest first."""
    orders = db.session.scalars(
        db.select(Order).where(Order.user_id == current_user.id).order_by(Order.id.desc())
    ).all()
    return render_template(template_name_or_list="orders.html", orders=orders)


@app.route("/orders/<id:order_id>")
@login_required
def show_order(order_id):
    """Renders the confirmation of an order. The order of another user gives the same 404 error as an unknown one."""
    order = db.first_or_404(db.select(Order).where(Order.id == order_id, Order.user_id == current_user.id))
    return render_template(template_name_or_list="order.html", order=order)


if __name__ == "__main__":
    app.run(port=5000)
