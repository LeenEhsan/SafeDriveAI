import pytest

from conftest import make_face
from vision.eye_detection import EyeStateTracker, analyze_eyes
from vision.fatigue_score import calculate_alertness_score, get_combined_result
from vision.head_pose import analyze_head_pose
from vision.yawn_detection import analyze_mouth


def test_eye_openness_is_measured():
    assert analyze_eyes(make_face(eye_open=0.3))["ear"] == pytest.approx(0.3)
    assert not analyze_eyes(make_face(eye_open=0.3))["eyes_closed"]
    assert analyze_eyes(make_face(eye_open=0.1))["eyes_closed"]


def test_a_blink_is_not_reported_as_closed_eyes():
    tracker = EyeStateTracker()
    closed = make_face(eye_open=0.1)
    states = [tracker.update(closed)["eyes_closed"] for _ in range(3)]
    assert states == [False, False, True]
    assert not tracker.update(make_face())["eyes_closed"]


def test_eye_threshold_adapts_to_the_driver():
    tracker = EyeStateTracker()
    for _ in range(30):
        result = tracker.update(make_face(eye_open=0.36))
    assert result["baseline_ear"] == pytest.approx(0.36)
    assert tracker.update(make_face(eye_open=0.36))["ear_threshold"] == pytest.approx(0.281)


def test_yawn_needs_a_wide_open_mouth():
    assert not analyze_mouth(make_face(mouth_open=0.2))["yawning"]
    assert analyze_mouth(make_face(mouth_open=0.6))["yawning"]


@pytest.mark.parametrize(
    ("face", "status", "drop"),
    [
        ({"nose": 0.5}, "straight", False),
        ({"nose": 0.7}, "down", True),
        ({"nose": 0.3}, "up", False),
        ({"chin_shift": 0.4}, "side", True),
    ],
)
def test_head_position(face, status, drop):
    result = analyze_head_pose(make_face(**face))
    assert (result["head_status"], result["head_drop"]) == (status, drop)


@pytest.mark.parametrize(
    ("eyes", "yawn", "head", "score", "risk"),
    [
        (False, False, False, 100, "Safe"),
        (False, True, False, 85, "Safe"),
        (False, False, True, 75, "Low"),
        (True, False, False, 65, "Low"),
        (True, True, False, 40, "Medium"),
        (True, False, True, 25, "High"),
        (True, True, True, 0, "High"),
    ],
)
def test_alertness_score(eyes, yawn, head, score, risk):
    result = calculate_alertness_score(
        {"eyes_closed": eyes}, {"yawning": yawn}, {"head_drop": head}
    )
    assert result == {"alertness_score": score, "risk_level": risk}


def test_combined_result_for_an_alert_driver():
    result = get_combined_result(make_face())
    assert result["alertness_score"] == 100
    assert result["risk_level"] == "Safe"
