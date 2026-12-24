def total(price, quantity):
    """Calculate an order total in whole rupees."""
    return price * quantity


if __name__ == "__main__":
    print(f"3 items at Rs 150 each cost Rs {total(150, 3)}")
