from datetime import datetime
from typing import Literal

from pydantic import BaseModel


AlertLevel = Literal['off', 'notification', 'warning', 'critical']


class Telemetry(BaseModel):
    glucose_value: float
    glucose_unit: str
    timestamp: datetime


class PumpStatus(BaseModel):
    is_on: bool | None = None
    current_glucose_value: float | None = None
    glucose_level: Literal['normal', 'low', 'high'] | None = None
    alert_level: AlertLevel | None = None
    bolus_status: Literal[
        'pump_off', 'limit_check', 'allowed', 'with_warning', 'suspended', 'blocked'
    ] | None = None
    basal_speed_pc: int | None = None
    manual_action_required: bool | None = None
    message: str | None = None
    action_message: str | None = None
    alerts_count: int = 0


class Alert(BaseModel):
    level: AlertLevel
    timestamp: datetime
    level_str: str = ''
    message: str = ''
    action_message: str = ''


class ResetResult(BaseModel):
    status: str
    message: str
