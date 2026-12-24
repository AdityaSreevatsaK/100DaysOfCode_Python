class CheckoutError(Exception):
    """
    Raised when an order cannot be placed. The message is written for the customer.
    """
