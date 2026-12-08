import allure
import requests


class PumpsClient:
    def __init__(self, base_url, timeout=15):
        self.url = base_url.rstrip('/') + '/api/v1/pumps'
        self.timeout = timeout

    @allure.step('Получить статус: {pump_id}')
    def get_status(self, pump_id):
        return requests.get(f'{self.url}/{pump_id}/status', timeout=self.timeout)

    @allure.step('Получить предупреждения: {pump_id}')
    def get_alerts(self, pump_id):
        return requests.get(f'{self.url}/{pump_id}/alerts', timeout=self.timeout)

    @allure.step('Удалить одно предупреждение: {pump_id}')
    def delete_alert(self, pump_id, alert):
        return requests.delete(
            f'{self.url}/{pump_id}/alerts', json=alert, timeout=self.timeout
        )

    @allure.step('Удалить все предупреждения: {pump_id}')
    def delete_all_alerts(self, pump_id):
        return requests.delete(f'{self.url}/{pump_id}/alerts/all', timeout=self.timeout)

    @allure.step('Отправить POST на alerts/all: {pump_id}')
    def post_all_alerts(self, pump_id):
        return requests.post(f'{self.url}/{pump_id}/alerts/all', timeout=self.timeout)

    @allure.step('Сбросить блокировку: {pump_id}')
    def reset_block(self, pump_id):
        return requests.post(f'{self.url}/{pump_id}/block/reset', timeout=self.timeout)

    @allure.step('Отправить измерение: {pump_id}')
    def send_telemetry(self, pump_id, data):
        return requests.post(
            f'{self.url}/{pump_id}/telemetry', json=data, timeout=self.timeout
        )
