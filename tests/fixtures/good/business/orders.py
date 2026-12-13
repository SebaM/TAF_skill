class Orders:
    def __init__(self, ui):
        self.ui = ui

    def place_order(self, product, quantity):
        self.ui.open("/")
        self.ui.fill("product", product)
        self.ui.fill("quantity", quantity)
        self.ui.click("submit")
        return self.ui.text_of("result")
