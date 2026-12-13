import pytest

from business.orders import Orders
from core.ui import UiDriver


@pytest.fixture
def orders(page, base_url):
    return Orders(UiDriver(page, base_url))
