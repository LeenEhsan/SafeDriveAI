import numpy as np

import app


def drowsy_driver(_frame):
    return {
        "driver_detected": True, "eyes_closed": True, "yawning": False,
        "head_drop": True, "alertness_score": 25,
    }


def test_session_records_events_and_saves_a_report(client, monkeypatch):
    monkeypatch.setattr(app, "analyze_driver", drowsy_driver)
    assert client.post("/api/start-session").status_code == 200

    app.process_frame(np.zeros((540, 960, 3), dtype="uint8"))
    assert client.get("/api/status").get_json()["risk_level"] == "High"

    data = client.post("/api/end-session").get_json()
    report = data["report"]
    assert report["eye_closure_count"] == 1
    assert report["head_drop_count"] == 1
    assert report["high_alert_count"] == 1
    assert "stop in a safe place" in report["recommendation"]
    assert client.get(data["report_url"]).status_code == 200
    assert client.get("/api/reports").get_json()["count"] == 1


def test_only_one_session_can_run(client):
    client.post("/api/start-session")
    assert client.post("/api/start-session").status_code == 400


def test_ending_without_a_session_is_an_error(client):
    assert client.post("/api/end-session").status_code == 400


def test_voice_responses_are_counted(client):
    client.post("/api/start-session")
    for responded in (True, False):
        client.post(
            "/api/voice-event",
            json={"event_type": "driver_response", "question": "Are you awake?", "responded": responded},
        )
    session = client.get("/api/current-session").get_json()["session"]
    assert session["voice_response_success_count"] == 1
    assert session["voice_response_failure_count"] == 1


def test_missing_report_returns_404(client):
    assert client.get("/api/report/unknown").status_code == 404


def test_no_driver_is_not_reported_as_fatigue():
    result = app.normalize_analysis_result({"driver_detected": False, "alertness_score": 0})
    assert result["message"] == "Waiting for driver detection"


def test_detector_loads_and_finds_no_face_in_an_empty_frame():
    result = app.analyze_driver(np.zeros((480, 640, 3), dtype="uint8"))
    assert result["driver_detected"] is False
