from datetime import datetime, timezone

from api_tests.models import Telemetry


def make_telemetry(glucose):
    return Telemetry(
        glucose_value=glucose,
        glucose_unit='mmol/L',
        timestamp=datetime.now(timezone.utc),
    ).model_dump(mode='json')
