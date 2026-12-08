from uuid import uuid4

import pytest

from api_tests.client import PumpsClient
from api_tests.models import Alert
from api_tests.telemetry import make_telemetry


@pytest.fixture
def client():
    return PumpsClient('https://ips.alexgallax-edu.ru')


@pytest.fixture
def pump_id():
    return 'yaroslav-api-' + uuid4().hex


@pytest.fixture
def alerts(client, pump_id):
    # 3.0 даёт предупреждение, 2.0 — критическую тревогу и блокировку.
    for glucose in [3.0, 2.0]:
        client.send_telemetry(pump_id, make_telemetry(glucose)).raise_for_status()
    response = client.get_alerts(pump_id)
    response.raise_for_status()
    result = [Alert.model_validate(item) for item in response.json()]
    if sorted(alert.level for alert in result) != ['critical', 'warning']:
        raise RuntimeError(f'Не удалось создать два предупреждения: {response.text}')
    return result
