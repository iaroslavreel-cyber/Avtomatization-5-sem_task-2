import allure

from api_tests.models import BolusStatus, PumpStatus, ResetResult, ResetStatus


@allure.title('Сброс при низкой глюкозе запрещён')
def test_reset_blocked_pump(client, blocked_pump):
    response = client.reset_block(blocked_pump)

    assert response.status_code == 403, response.text
    result = ResetResult.model_validate(response.json())
    assert result.status == ResetStatus.FAILED, 'Сброс должен быть отклонён'
    after = client.get_status(blocked_pump)
    assert after.status_code == 200, after.text
    state = PumpStatus.model_validate(after.json())
    assert state.bolus_status == BolusStatus.BLOCKED, 'Блокировка должна сохраниться'
    assert state.manual_action_required is True, 'Помпа должна требовать ручного сброса'


@allure.title('Сброс после нормального измерения')
def test_reset_recovered_pump(client, recovered_pump):
    response = client.reset_block(recovered_pump)

    assert response.status_code == 200, response.text
    result = ResetResult.model_validate(response.json())
    assert result.status == ResetStatus.OK, 'Сброс не выполнен'
    after = client.get_status(recovered_pump)
    assert after.status_code == 200, after.text
    state = PumpStatus.model_validate(after.json())
    assert state.manual_action_required is False, 'Помпа всё ещё требует ручного сброса'
