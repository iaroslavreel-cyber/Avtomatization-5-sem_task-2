from uuid import uuid4

import pytest

from api_tests.client import PumpsClient


@pytest.fixture
def client():
    return PumpsClient('https://ips.alexgallax-edu.ru')


@pytest.fixture
def pump_id():
    return 'yaroslav-api-' + uuid4().hex
