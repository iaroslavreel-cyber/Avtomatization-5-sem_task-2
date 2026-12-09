from http import HTTPMethod

import allure
import pytest
from pydantic import MISSING

from api_tests.models import ALERTS_ADAPTER, AlertLevel


@allure.title('У новой помпы нет предупреждений')
def test_empty_alerts(client, pump_id):
    response = client.get_alerts(pump_id)

    assert response.status_code == 200, response.text
    assert response.json() == [], 'Список должен быть пустым'


@allure.title('Предупреждения после измерений')
def test_get_alerts(client, pump_id, alerts):
    response = client.get_alerts(pump_id)

    assert response.status_code == 200, response.text
    result = ALERTS_ADAPTER.validate_json(response.content)
    assert result, 'Ожидалось хотя бы одно предупреждение'
    empty_messages = [index for index, alert in enumerate(result) if not alert.message]
    assert not empty_messages, f'Нет текста у предупреждений с индексами {empty_messages}'
    assert result == alerts, 'Список предупреждений изменился'


@allure.title('Время предупреждения содержит часовой пояс')
def test_alert_timezone(client, pump_id, alerts):
    response = client.get_alerts(pump_id)

    assert response.status_code == 200, response.text
    result = ALERTS_ADAPTER.validate_json(response.content)
    assert result, 'Нет предупреждения для проверки времени'
    invalid_times = [
        (index, alert.timestamp)
        for index, alert in enumerate(result)
        if alert.timestamp is MISSING or alert.timestamp.utcoffset() is None
    ]
    assert not invalid_times, f'Нет времени или часового пояса (индекс, время): {invalid_times}'


@allure.title('Удаление одного предупреждения')
def test_delete_alert(client, pump_id, alerts):
    removed, remaining = alerts
    response = client.delete_alert(pump_id, removed.model_dump(mode='json'))

    assert response.status_code == 200, response.text
    result = ALERTS_ADAPTER.validate_json(response.content)
    assert result == [remaining], (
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
    error_fields = [error['loc'] for error in response.json()['detail']]
    assert field in error_fields, (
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
    result = ALERTS_ADAPTER.validate_json(saved.content)
    assert result, 'Ожидались сохранённые предупреждения'
    assert result == alerts, (
        'После отклонённого POST список должен остаться прежним'
    )
