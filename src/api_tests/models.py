from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, MISSING, TypeAdapter


class AlertLevel(StrEnum):
    OFF = 'off'
    NOTIFICATION = 'notification'
    WARNING = 'warning'
    CRITICAL = 'critical'


class GlucoseLevel(StrEnum):
    NORMAL = 'normal'
    LOW = 'low'
    HIGH = 'high'


class BolusStatus(StrEnum):
    PUMP_OFF = 'pump_off'
    LIMIT_CHECK = 'limit_check'
    ALLOWED = 'allowed'
    WITH_WARNING = 'with_warning'
    SUSPENDED = 'suspended'
    BLOCKED = 'blocked'


class ResetStatus(StrEnum):
    OK = 'OK'
    FAILED = 'FAILED'


class Telemetry(BaseModel):
    glucose_value: float
    glucose_unit: str
    timestamp: datetime


class PumpStatus(BaseModel):
    # OpenAPI разрешает пропуск этих ключей и отличает его от null.
    is_on: bool | None | MISSING = MISSING
    current_glucose_value: float | None | MISSING = MISSING
    glucose_level: GlucoseLevel | None | MISSING = MISSING
    alert_level: AlertLevel | None | MISSING = MISSING
    bolus_status: BolusStatus | None | MISSING = MISSING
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


ALERTS_ADAPTER = TypeAdapter(list[Alert])


class ResetResult(BaseModel):
    status: str
    message: str
