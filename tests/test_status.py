import allure
import pytest

from api_tests.constants import (
    ABOVE_CRITICAL_GLUCOSE,
    BELOW_CRITICAL_GLUCOSE,
    CRITICAL_GLUCOSE_THRESHOLD,
)
from api_tests.models import AlertLevel, BolusStatus, GlucoseLevel, PumpStatus
from api_tests.telemetry import make_telemetry


CRITICAL_STATUS = PumpStatus(
    is_on=True,
    current_glucose_value=None,
    glucose_level=GlucoseLevel.LOW,
    alert_level=AlertLevel.CRITICAL,
    bolus_status=BolusStatus.BLOCKED,
    basal_speed_pc=0,
    manual_action_required=True,
    message='Критическое понижение уровня глюкозы!',
    action_message='Подача инсулина заблокирована',
    alerts_count=1,
)

WARNING_STATUS = PumpStatus(
    is_on=True,
    current_glucose_value=None,
    glucose_level=GlucoseLevel.LOW,
    alert_level=AlertLevel.WARNING,
    bolus_status=BolusStatus.SUSPENDED,
    basal_speed_pc=20,
    manual_action_required=False,
    message='Существенное понижение уровня глюкозы',
    action_message='Минимальная подача инсулина',
    alerts_count=1,
)


@allure.title('Статус новой помпы')
def test_new_pump(client, pump_id):
    expected = PumpStatus(
        is_on=True,
        current_glucose_value=None,
        glucose_level=GlucoseLevel.NORMAL,
        alert_level=AlertLevel.OFF,
        bolus_status=BolusStatus.ALLOWED,
        basal_speed_pc=100,
        manual_action_required=False,
        message='',
        action_message='',
        alerts_count=0,
    )
    response = client.get_status(pump_id)

    assert response.status_code == 200, response.text
    state = PumpStatus.model_validate(response.json())
    missing_fields = expected.model_fields_set - state.model_fields_set
    assert not missing_fields, f'В ответе нет полей статуса: {sorted(missing_fields)}'
    assert state == expected, 'Неверный начальный статус помпы'


@allure.title('Статус при глюкозе {glucose}')
@pytest.mark.parametrize('glucose, expected_status', [
    pytest.param(BELOW_CRITICAL_GLUCOSE, CRITICAL_STATUS, id='below'),
    pytest.param(CRITICAL_GLUCOSE_THRESHOLD, CRITICAL_STATUS, id='at'),
    pytest.param(ABOVE_CRITICAL_GLUCOSE, WARNING_STATUS, id='above'),
])
def test_glucose_boundary(client, pump_id, glucose, expected_status):
    expected = expected_status.model_copy(update={'current_glucose_value': glucose})
    client.send_telemetry(pump_id, make_telemetry(glucose)).raise_for_status()
    response = client.get_status(pump_id)

    assert response.status_code == 200, response.text
    state = PumpStatus.model_validate(response.json())
    missing_fields = expected.model_fields_set - state.model_fields_set
    assert not missing_fields, f'В ответе нет полей статуса: {sorted(missing_fields)}'
    assert state == expected, f'Неверный статус помпы при глюкозе {glucose}'
