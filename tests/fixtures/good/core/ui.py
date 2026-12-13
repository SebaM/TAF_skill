class UiDriver:
    def __init__(self, page, base_url):
        self._page, self._base_url = page, base_url

    def open(self, path):
        self._page.goto(self._base_url + path)

    def fill(self, test_id, value):
        self._page.get_by_test_id(test_id).fill(str(value))

    def click(self, test_id):
        self._page.get_by_test_id(test_id).click()

    def text_of(self, test_id):
        return self._page.get_by_test_id(test_id).inner_text()
