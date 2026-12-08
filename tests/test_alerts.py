from http import HTTPMethod

import allure
import pytest
from pydantic import MISSING

from api_tests.models import Alert, AlertLevel


@allure.title('У новой помпы нет предупреждений')
def test_empty_alerts(client, pump_id):
    response = client.get_alerts(pump_id)

    assert response.status_code == 200, response.text
    assert response.json() == [], 'Список должен быть пустым'


@allure.title('Предупреждения после измерений')
def test_get_alerts(client, pump_id, alerts):
    response = client.get_alerts(pump_id)

    assert response.status_code == 200, response.text
    result = [Alert.model_validate(item) for item in response.json()]
    assert result == alerts, 'Список предупреждений изменился'
    assert all(alert.message for alert in result), 'Есть предупреждение без текста'


@allure.title('Время предупреждения содержит часовой пояс')
def test_alert_timezone(client, pump_id, alerts):
    response = client.get_alerts(pump_id)

    assert response.status_code == 200, response.text
    assert response.json(), 'Нет предупреждения для проверки времени'
    alert = Alert.model_validate(response.json()[0])
    assert alert.timestamp is not MISSING, 'В предупреждении отсутствует время'
    assert alert.timestamp.utcoffset() is not None, (
        f'Сервер вернул время без часового пояса: {alert.timestamp}'
    )


@allure.title('Удаление одного предупреждения')
def test_delete_alert(client, pump_id, alerts):
    removed, remaining = alerts
    response = client.delete_alert(pump_id, removed.model_dump(mode='json'))

    assert response.status_code == 200, response.text
    assert [Alert.model_validate(item) for item in response.json()] == [remaining], (
        'После удаления должно остаться второе предупреждение'
    )
    saved = client.get_alerts(pump_id)
    assert saved.status_code == 200, saved.text
    assert saved.json() == response.json(), 'Удаление не сохранилось'


@allure.title('Удаление с неверными данными')
@pytest.mark.parametrize('data, field', [
    (None, ['body']),
    ({'level': 'unknown', 'timestamp': '2026-01-01T10:00:00Z'}, ['body', 'level']),
    ({'level': AlertLevel.WARNING.value, 'timestamp': 'not-a-date'}, ['body', 'timestamp']),
])
def test_delete_invalid_alert(client, pump_id, data, field):
    response = client.delete_alert(pump_id, data)

    assert response.status_code == 422, f'Ожидалась ошибка данных: {response.text}'
    assert any(error['loc'] == field for error in response.json()['detail']), (
        f'Сервер должен указать ошибку в {field}: {response.text}'
    )


@allure.title('Удаление всех предупреждений')
def test_delete_all_alerts(client, pump_id, alerts):
    response = client.delete_all_alerts(pump_id)

    assert response.status_code == 200, response.text
    assert response.json() == [], 'Не все предупреждения удалены'
    saved = client.get_alerts(pump_id)
    assert saved.status_code == 200, saved.text
    assert saved.json() == [], 'Удаление не сохранилось'


@allure.title('Удаление при пустом списке')
def test_delete_empty_list(client, pump_id):
    response = client.delete_all_alerts(pump_id)

    assert response.status_code == 200, response.text
    assert response.json() == [], 'Пустой список должен остаться пустым'


@allure.title('POST alerts/all не поддерживается')
def test_post_all_alerts(client, pump_id, alerts):
    response = client.post_all_alerts(pump_id)

    assert response.status_code == 405, response.text
    assert response.headers.get('Allow') == HTTPMethod.DELETE, f'Ожидался метод {HTTPMethod.DELETE}'
    saved = client.get_alerts(pump_id)
    assert saved.status_code == 200, saved.text
    assert [Alert.model_validate(item) for item in saved.json()] == alerts, (
        'После отклонённого POST список должен остаться прежним'
    )
