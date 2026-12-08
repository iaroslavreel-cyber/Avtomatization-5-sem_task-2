from datetime import datetime, timezone

from api_tests.constants import GLUCOSE_UNIT
from api_tests.models import Telemetry


def make_telemetry(glucose):
    return Telemetry(
        glucose_value=glucose,
        glucose_unit=GLUCOSE_UNIT,
        timestamp=datetime.now(timezone.utc),
    ).model_dump(mode='json')
