from collections import Counter
from uuid import uuid4

import pytest

from api_tests.client import PumpsClient
from api_tests.constants import BLOCKING_GLUCOSE, NORMAL_GLUCOSE, WARNING_GLUCOSE
from api_tests.models import Alert, AlertLevel, BolusStatus, GlucoseLevel, PumpStatus
from api_tests.telemetry import make_telemetry


@pytest.fixture
def client():
    return PumpsClient('https://ips.alexgallax-edu.ru')


@pytest.fixture
def pump_id():
    return 'yaroslav-api-' + uuid4().hex


@pytest.fixture
def alerts(client, pump_id):
    for glucose in (WARNING_GLUCOSE, BLOCKING_GLUCOSE):
        client.send_telemetry(pump_id, make_telemetry(glucose)).raise_for_status()
    response = client.get_alerts(pump_id)
    response.raise_for_status()
    result = [Alert.model_validate(item) for item in response.json()]
    expected_levels = {AlertLevel.CRITICAL: 1, AlertLevel.WARNING: 1}
    if Counter(alert.level for alert in result) != expected_levels:
        raise RuntimeError(f'Не удалось создать два предупреждения: {response.text}')
    return result


@pytest.fixture
def blocked_pump(client, pump_id):
    client.send_telemetry(pump_id, make_telemetry(BLOCKING_GLUCOSE)).raise_for_status()
    response = client.get_status(pump_id)
    response.raise_for_status()
    state = PumpStatus.model_validate(response.json())
    if state.bolus_status != BolusStatus.BLOCKED or state.manual_action_required is not True:
        raise RuntimeError(f'Помпа не заблокировалась: {response.text}')
    return pump_id


@pytest.fixture
def recovered_pump(client, blocked_pump):
    client.send_telemetry(blocked_pump, make_telemetry(NORMAL_GLUCOSE)).raise_for_status()
    response = client.get_status(blocked_pump)
    response.raise_for_status()
    state = PumpStatus.model_validate(response.json())
    if state.glucose_level != GlucoseLevel.NORMAL or state.manual_action_required is not True:
        raise RuntimeError(f'Помпа не готова к сбросу: {response.text}')
    return blocked_pump
