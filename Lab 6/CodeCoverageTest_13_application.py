
import pytest
from pet_walking_service import process_walking_routes, inspect_gps_collars


def test_invalid_routes():
    with pytest.raises(ValueError):
        process_walking_routes("invalid", 5.0)


def test_negative_transport_fee():
    with pytest.raises(ValueError):
        process_walking_routes([], -1.0)


def test_empty_routes():
    result = process_walking_routes([], 5.0)
    assert result == {"total_revenue": 0.0, "status": "ZERO_EARNINGS"}


def test_unconfirmed_route():
    routes = [{"route_confirmed": False}]
    result = process_walking_routes(routes, 5.0)
    assert result["status"] == "ZERO_EARNINGS"


def test_standard_60_weekend():
    routes = [{
        "route_confirmed": True,
        "session_type": "standard_60",
        "is_weekend": True,
        "walks": [{"num_pets": 2}]
    }]
    result = process_walking_routes(routes, 5.0)
    assert result["total_revenue"] == 50.0


def test_standard_30_with_medication():
    routes = [{
        "route_confirmed": True,
        "session_type": "standard_30",
        "walks": [{"num_pets": 1, "needs_meds": True}]
    }]
    result = process_walking_routes(routes, 5.0)
    assert result["total_revenue"] == 33.0


def test_express_15():
    routes = [{
        "route_confirmed": True,
        "session_type": "express_15",
        "walks": [{"num_pets": 2}]
    }]
    result = process_walking_routes(routes, 5.0)
    assert result["total_revenue"] == 24.0


def test_unknown_session_type():
    routes = [{
        "route_confirmed": True,
        "session_type": "unknown",
        "walks": [{"num_pets": 1}]
    }]
    result = process_walking_routes(routes, 5.0)
    assert result["status"] == "ZERO_EARNINGS"


def test_zero_pets():
    routes = [{
        "route_confirmed": True,
        "session_type": "standard_30",
        "walks": [{"num_pets": 0}]
    }]
    result = process_walking_routes(routes, 5.0)
    assert result["status"] == "ZERO_EARNINGS"


def test_aggression_standard_30():
    routes = [{
        "route_confirmed": True,
        "session_type": "standard_30",
        "walks": [{
            "num_pets": 2,
            "aggression_alert": True,
            "needs_meds": True
        }]
    }]
    result = process_walking_routes(routes, 5.0)
    assert result["total_revenue"] == 6.0


def test_aggression_standard_60():
    routes = [{
        "route_confirmed": True,
        "session_type": "standard_60",
        "walks": [
            {"num_pets": 2, "aggression_alert": True},
            {"num_pets": 1}
        ]
    }]
    result = process_walking_routes(routes, 5.0)
    assert result["status"] == "ZERO_EARNINGS"


def test_more_than_three_pets():
    routes = [{
        "route_confirmed": True,
        "session_type": "standard_30",
        "walks": [{"num_pets": 4}]
    }]
    result = process_walking_routes(routes, 5.0)
    assert result["total_revenue"] == 48.6


def test_incident_audit():
    routes = [{
        "route_confirmed": True,
        "session_type": "unknown"
    } for _ in range(5)]
    result = process_walking_routes(routes, 5.0)
    assert result["status"] == "INCIDENT_AUDIT"


def test_gps_no_data():
    assert inspect_gps_collars([]) == "NO_DATA"


def test_gps_online():
    assert inspect_gps_collars([[10, 30, 15, 25]]) == "ONLINE"


def test_gps_lost_signal():
    assert inspect_gps_collars([[10, 15, 30]]) == "LOST_SIGNAL_ALERT"


def test_gps_empty_logs():
    assert inspect_gps_collars([[]]) == "ONLINE"
