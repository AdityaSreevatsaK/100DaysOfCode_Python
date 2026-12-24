from CartItem import CartItem
from CheckoutError import CheckoutError
from Database import db
from Order import Order
from OrderItem import OrderItem
from Product import Product


class OrderManager:
    """
    Turns the cart of a user into an order. The cart, stock and order change together, or not at all.
    """

    def __init__(self, payment_gateway):
        """
        Method to set the payment gateway used for every order.

        Args:
            payment_gateway (PaymentGateway): The gateway that charges the customer.
        """
        self.payment_gateway = payment_gateway

    def place_order(self, new_order, shown_total, is_payment_approved):
        """
        Method to pay for the cart and save the order.

        Args:
            new_order (Order): The order with its user, checkout token and delivery details.
            shown_total (str): The total in paise that the customer saw on the checkout page.
            is_payment_approved (bool): The payment outcome chosen on the checkout page.

        Returns:
            Order: The new order, or the earlier order when the same checkout page was already used.

        Raises:
            CheckoutError: If the order cannot be placed. Nothing is changed in that case.
        """
        try:
            # Emptying the cart first locks the database, so a second request waits here until this one has finished.
            cart_rows = db.session.execute(
                db.delete(CartItem)
                .where(CartItem.user_id == new_order.user_id)
                .returning(CartItem.product_id, CartItem.quantity)
            ).all()
            earlier_order = db.session.scalar(
                db.select(Order)
                .where(Order.user_id == new_order.user_id, Order.checkout_token == new_order.checkout_token)
            )
            if earlier_order is not None:
                # Keep anything that was added to the cart after the earlier order.
                db.session.rollback()
                return earlier_order
            if not cart_rows:
                raise CheckoutError("Your cart is empty.")

            new_order.items = [self.reserve_product(product_id, quantity) for product_id, quantity in cart_rows]
            new_order.total_paise = sum(item.subtotal_paise for item in new_order.items)
            if shown_total != str(new_order.total_paise):
                raise CheckoutError("Your cart has changed since you opened this page. Please check the new total.")

            new_order.payment_reference = self.payment_gateway.charge(
                amount_paise=new_order.total_paise,
                idempotency_key=new_order.checkout_token,
                is_approved=is_payment_approved
            )
            if new_order.payment_reference is None:
                raise CheckoutError("The payment was declined. No order was placed and your cart is unchanged.")
            db.session.add(new_order)
            db.session.commit()
            return new_order
        except CheckoutError:
            db.session.rollback()
            raise

    def reserve_product(self, product_id, quantity):
        """
        Method to take a product out of the stock.

        Args:
            product_id (int): The ID of the product.
            quantity (int): How many to take.

        Returns:
            OrderItem: The line of the order, with the current name and price of the product.

        Raises:
            CheckoutError: If there is not enough stock.
        """
        # The check and the change are one statement, so two customers cannot both take the last item.
        result = db.session.execute(
            db.update(Product)
            .where(Product.id == product_id, Product.stock >= quantity)
            .values(stock=Product.stock - quantity)
        )
        product = db.session.get(Product, product_id)
        if result.rowcount == 0:
            raise CheckoutError(f"There is not enough stock of {product.name}. Please update your cart.")
        return OrderItem(
            product_id=product_id,
            product_name=product.name,
            unit_price_paise=product.price_paise,
            quantity=quantity
        )
