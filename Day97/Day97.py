import os
import re
import secrets

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for
from flask_login import LoginManager, current_user, login_required, login_user, logout_user
from flask_wtf.csrf import CSRFProtect
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException
from werkzeug.routing import IntegerConverter
from werkzeug.security import check_password_hash, generate_password_hash

from CartItem import CartItem
from CheckoutError import CheckoutError
from CheckoutForm import CheckoutForm
from Database import db
from LoginForm import LoginForm
from Order import Order
from OrderManager import OrderManager
from PaymentGateway import PaymentGateway
from Product import Product
from QuantityForm import QuantityForm
from RegisterForm import RegisterForm
from User import User
from product_data import products

HASH_METHOD = "pbkdf2:sha256"
SALT_LENGTH = 8
PAISE_PER_RUPEE = 100
MAX_SEARCH_LENGTH = 100
PAGES_AFTER_LOGIN = ("show_cart", "checkout", "show_orders")

print("Day 97 - 100 Days of Code.")
print("Welcome to The Little Bazaar.")

load_dotenv()


class IdConverter(IntegerConverter):
    """
    Matches the ID of a database row in a URL. An ID too large for SQLite matches no page, which gives a 404 error.
    """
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

order_manager = OrderManager(payment_gateway=PaymentGateway())
# Checked when an email is not registered, so that the response takes as long as it does for a wrong password.
unknown_user_hash = generate_password_hash(secrets.token_hex(16), method=HASH_METHOD, salt_length=SALT_LENGTH)


def add_products():
    """
    Adds the products to the database when it is still empty.
    """
    if db.session.scalar(db.select(Product.id).limit(1)) is not None:
        return
    for product in products:
        db.session.add(Product(
            name=product["name"],
            category=product["category"],
            description=product["description"],
            image=product["image"],
            price_paise=product["price_rupees"] * PAISE_PER_RUPEE,
            stock=product["stock"]
        ))
    db.session.commit()


with app.app_context():
    db.create_all()
    add_products()


@login_manager.user_loader
def load_user(user_id):
    """
    Loads the logged-in user from the ID stored in the session.

    Args:
        user_id (str): The ID of the user.

    Returns:
        User | None: The user, or None when the ID is not valid or the user no longer exists.
    """
    try:
        return db.session.get(User, int(user_id))
    except (ValueError, OverflowError):
        # The ID is not a number, or is too large for SQLite.
        return None


@app.template_filter("rupees")
def format_rupees(amount_paise):
    """
    Formats an amount for display, with the digits grouped in the Indian style.

    Args:
        amount_paise (int): The amount in paise.

    Returns:
        str: The amount in rupees, e.g. ₹1,23,456.00.
    """
    rupees, paise = divmod(amount_paise, PAISE_PER_RUPEE)
    grouped_rupees = re.sub(r"(?<=\d)(?=(\d\d)+\d$)", ",", str(rupees))
    return f"₹{grouped_rupees}.{paise:02d}"


@app.context_processor
def add_cart_count():
    """
    Makes the number of items in the cart available to every template.

    Returns:
        dict: The cart count shown in the navigation bar.
    """
    if not current_user.is_authenticated:
        return {"cart_count": 0}
    cart_count = db.session.scalar(
        db.select(db.func.sum(CartItem.quantity)).where(CartItem.user_id == current_user.id)
    )
    return {"cart_count": cart_count or 0}


@app.errorhandler(HTTPException)
def show_error(error):
    """
    Renders the error page, e.g. for an unknown page or an expired form.

    Args:
        error (HTTPException): The error to show.

    Returns:
        tuple[str, int]: Rendered HTML template for the error page and the status code.
    """
    return render_template(template_name_or_list="error.html", error=error), error.code


def get_redirect_target():
    """
    Finds the page to open after logging in. Only pages of this shop can be opened, never an address from the URL.

    Returns:
        str: The path of the product or page the user came from, or the path of the homepage.
    """
    product_id = request.args.get("product_id", type=int)
    if product_id is not None:
        return url_for("show_product", product_id=product_id)
    for page in PAGES_AFTER_LOGIN:
        if request.args.get("next") == url_for(page):
            return url_for(page)
    return url_for("home")


def get_cart_items():
    """
    Fetches the cart of the logged-in user.

    Returns:
        list[CartItem]: The items in the cart, in the order in which they were added.
    """
    return db.session.scalars(
        db.select(CartItem).where(CartItem.user_id == current_user.id).order_by(CartItem.id)
    ).all()


def get_total_paise(cart_items):
    """
    Works out the total of a cart from the current prices in the database.

    Args:
        cart_items (list[CartItem]): The items in the cart.

    Returns:
        int: The total in paise.
    """
    return sum(item.subtotal_paise for item in cart_items)


def flash_quantity_limit(product):
    """
    Tells the user how many of a product can be bought.

    Args:
        product (Product): The product.
    """
    if product.max_quantity == 0:
        flash(f"Sorry, {product.name} is sold out.")
    else:
        flash(f"You can have between 1 and {product.max_quantity} of {product.name} in your cart.")


@app.route("/")
def home():
    """
    Renders the homepage with the products that match the search and category.

    Returns:
        str: Rendered HTML template for the homepage.
    """
    search_text = request.args.get("search", "").strip()[:MAX_SEARCH_LENGTH]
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
    """
    Renders the page of a single product.

    Args:
        product_id (int): The ID of the product to display.

    Returns:
        str: Rendered HTML template for the product.
    """
    return render_template(template_name_or_list="product.html", product=db.get_or_404(Product, product_id))


@app.route("/register", methods=["GET", "POST"])
def register():
    """
    Renders the registration form, and creates the account and logs the user in when the form is valid.

    Returns:
        str | Response: Rendered HTML template for the form, or a redirect after the form is submitted.
    """
    if current_user.is_authenticated:
        return redirect(get_redirect_target())
    form = RegisterForm()
    if form.validate_on_submit():
        new_user = User(
            name=form.name.data.strip(),
            email=form.email.data.lower(),
            password_hash=generate_password_hash(form.password.data, method=HASH_METHOD, salt_length=SALT_LENGTH)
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
    """
    Renders the login form and logs the user in when the email and password are correct.

    Returns:
        str | Response: Rendered HTML template for the form, or a redirect after logging in.
    """
    if current_user.is_authenticated:
        return redirect(get_redirect_target())
    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.scalar(db.select(User).where(User.email == form.email.data.lower()))
        password_hash = user.password_hash if user else unknown_user_hash
        if check_password_hash(password_hash, form.password.data) and user:
            login_user(user)
            return redirect(get_redirect_target())
        # The message does not say which of the two is wrong, so it does not reveal who has an account.
        flash("Incorrect email or password. Please try again.")
    return render_template(template_name_or_list="login.html", form=form)


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    """
    Logs the user out. Only POST is accepted, so that a link on another website cannot do it.

    Returns:
        Response: Redirect to the homepage.
    """
    logout_user()
    return redirect(url_for("home"))


@app.route("/cart")
@login_required
def show_cart():
    """
    Renders the cart of the logged-in user.

    Returns:
        str: Rendered HTML template for the cart.
    """
    cart_items = get_cart_items()
    return render_template(
        template_name_or_list="cart.html",
        cart_items=cart_items,
        total_paise=get_total_paise(cart_items),
        is_ready_for_checkout=all(item.is_available for item in cart_items)
    )


@app.route("/cart/add/<id:product_id>", methods=["POST"])
def add_to_cart(product_id):
    """
    Adds a product to the cart, on top of any quantity that is already there.

    Args:
        product_id (int): The ID of the product to add.

    Returns:
        Response: Redirect to the cart, or back to the product when it cannot be added.
    """
    product = db.get_or_404(Product, product_id)
    if not current_user.is_authenticated:
        flash(login_manager.login_message)
        return redirect(url_for("login", product_id=product_id))

    form = QuantityForm()
    if not form.validate_on_submit() or form.quantity.data > product.max_quantity:
        flash_quantity_limit(product)
        return redirect(url_for("show_product", product_id=product_id))

    # One statement adds the item or raises its quantity, so a double click cannot break the limit.
    new_quantity = CartItem.quantity + form.quantity.data
    result = db.session.execute(
        insert(CartItem)
        .values(user_id=current_user.id, product_id=product_id, quantity=form.quantity.data)
        .on_conflict_do_update(
            index_elements=[CartItem.user_id, CartItem.product_id],
            set_={"quantity": new_quantity},
            where=new_quantity <= product.max_quantity
        )
    )
    db.session.commit()
    if result.rowcount == 0:
        flash_quantity_limit(product)
        return redirect(url_for("show_product", product_id=product_id))
    flash(f"{product.name} was added to your cart.")
    return redirect(url_for("show_cart"))


@app.route("/cart/update/<id:product_id>", methods=["POST"])
@login_required
def update_cart(product_id):
    """
    Changes the quantity of a product in the cart of the logged-in user.

    Args:
        product_id (int): The ID of the product to change.

    Returns:
        Response: Redirect to the cart.
    """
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
    """
    Removes a product from the cart of the logged-in user.

    Args:
        product_id (int): The ID of the product to remove.

    Returns:
        Response: Redirect to the cart.
    """
    db.session.execute(
        db.delete(CartItem).where(CartItem.user_id == current_user.id, CartItem.product_id == product_id)
    )
    db.session.commit()
    return redirect(url_for("show_cart"))


@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    """
    Renders the checkout page, and places the order when the form is valid and the simulated payment succeeds.

    Returns:
        str | Response: Rendered HTML template for the checkout, or a redirect to the order or the cart.
    """
    form = CheckoutForm(full_name=current_user.name)
    if form.validate_on_submit():
        new_order = Order(
            user_id=current_user.id,
            checkout_token=form.checkout_token.data,
            full_name=form.full_name.data,
            address=form.address.data,
            city=form.city.data,
            pin_code=form.pin_code.data
        )
        try:
            order = order_manager.place_order(
                new_order=new_order,
                shown_total=form.shown_total.data,
                is_payment_approved=form.pay.data and not form.decline.data
            )
        except CheckoutError as error:
            flash(str(error))
        else:
            if order is new_order:
                flash("Thank you! Your order has been placed.")
            else:
                flash("This order was already placed, so nothing was ordered again.")
            return redirect(url_for("show_order", order_id=order.id))

    cart_items = get_cart_items()
    if not cart_items or not all(item.is_available for item in cart_items):
        return redirect(url_for("show_cart"))
    total_paise = get_total_paise(cart_items)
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
    """
    Renders the order history of the logged-in user.

    Returns:
        str: Rendered HTML template for the order history, newest first.
    """
    orders = db.session.scalars(
        db.select(Order).where(Order.user_id == current_user.id).order_by(Order.id.desc())
    ).all()
    return render_template(template_name_or_list="orders.html", orders=orders)


@app.route("/orders/<id:order_id>")
@login_required
def show_order(order_id):
    """
    Renders the confirmation of an order. The order of another user gives the same 404 error as an unknown one.

    Args:
        order_id (int): The ID of the order to display.

    Returns:
        str: Rendered HTML template for the order.
    """
    order = db.first_or_404(db.select(Order).where(Order.id == order_id, Order.user_id == current_user.id))
    return render_template(template_name_or_list="order.html", order=order)


if __name__ == "__main__":
    app.run(port=5000)
