import allure

from api_tests.models import Alert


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


