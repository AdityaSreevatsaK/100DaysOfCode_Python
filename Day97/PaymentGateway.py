import secrets

REFERENCE_BYTES = 6


class PaymentGateway:
    """
    Simulated payment provider. No money is taken, and card details are never asked for or stored.

    To accept real payments, replace this class with one that calls a payment provider. The provider's own page should
    collect the card details, and the order should be saved as pending until the provider confirms the payment.
    """

    def charge(self, amount_paise, idempotency_key, is_approved):
        """
        Method to pretend to charge the customer.

        Args:
            amount_paise (int): The amount in paise. Unused here, but a real provider needs it.
            idempotency_key (str): Unused here, but lets a real provider recognise a repeated request.
            is_approved (bool): The outcome chosen on the checkout page.

        Returns:
            str | None: The payment reference, or None when the payment is declined.
        """
        if not is_approved:
            return None
        return f"DEMO-{secrets.token_hex(REFERENCE_BYTES).upper()}"
