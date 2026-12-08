from datetime import datetime
from typing import Literal

from pydantic import BaseModel, MISSING


AlertLevel = Literal['off', 'notification', 'warning', 'critical']


class Telemetry(BaseModel):
    glucose_value: float
    glucose_unit: str
    timestamp: datetime


class PumpStatus(BaseModel):
    # OpenAPI разрешает пропуск этих ключей и отличает его от null.
    is_on: bool | None | MISSING = MISSING
    current_glucose_value: float | None | MISSING = MISSING
    glucose_level: Literal['normal', 'low', 'high'] | None | MISSING = MISSING
    alert_level: AlertLevel | None | MISSING = MISSING
    bolus_status: Literal[
        'pump_off', 'limit_check', 'allowed', 'with_warning', 'suspended', 'blocked'
    ] | None | MISSING = MISSING
    basal_speed_pc: int | None | MISSING = MISSING
    manual_action_required: bool | None | MISSING = MISSING
    message: str | None | MISSING = MISSING
    action_message: str | None | MISSING = MISSING
    alerts_count: int = 0


class Alert(BaseModel):
    level: AlertLevel | MISSING = MISSING
    timestamp: datetime | MISSING = MISSING
    level_str: str = ''
    message: str = ''
    action_message: str = ''


class ResetResult(BaseModel):
    status: str
    message: str
