import allure
import pytest

from api_tests.constants import (
    ABOVE_CRITICAL_GLUCOSE,
    BELOW_CRITICAL_GLUCOSE,
    CRITICAL_GLUCOSE_THRESHOLD,
)
from api_tests.models import AlertLevel, BolusStatus, PumpStatus
from api_tests.telemetry import make_telemetry


@allure.title('Статус новой помпы')
def test_new_pump(client, pump_id):
    response = client.get_status(pump_id)

    assert response.status_code == 200, response.text
    state = PumpStatus.model_validate(response.json())
    assert 'current_glucose_value' in response.json(), 'Нет поля с измерением'
    assert state.current_glucose_value is None, 'У новой помпы уже есть измерение'
    assert 'alerts_count' in state.model_fields_set, 'Нет счётчика предупреждений'
    assert state.alerts_count == 0, 'У новой помпы уже есть предупреждения'
    assert state.manual_action_required is False, 'Новая помпа требует сброса'


@allure.title('Статус при глюкозе {glucose}')
@pytest.mark.parametrize('glucose, level, bolus, manual_reset', [
    (BELOW_CRITICAL_GLUCOSE, AlertLevel.CRITICAL, BolusStatus.BLOCKED, True),
    (CRITICAL_GLUCOSE_THRESHOLD, AlertLevel.CRITICAL, BolusStatus.BLOCKED, True),
    (ABOVE_CRITICAL_GLUCOSE, AlertLevel.WARNING, BolusStatus.SUSPENDED, False),
])
def test_glucose_boundary(client, pump_id, glucose, level, bolus, manual_reset):
    client.send_telemetry(pump_id, make_telemetry(glucose)).raise_for_status()
    response = client.get_status(pump_id)

    assert response.status_code == 200, response.text
    state = PumpStatus.model_validate(response.json())
    assert state.current_glucose_value == glucose, 'Сохранилось другое измерение'
    assert state.alert_level == level, f'При {glucose} ожидается {level}'
    assert state.bolus_status == bolus, f'При {glucose} ожидается {bolus}'
    assert state.manual_action_required is manual_reset, 'Неверный признак ручного сброса'
