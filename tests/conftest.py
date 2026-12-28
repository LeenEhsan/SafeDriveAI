import sys
import types
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from vision.landmarks import (  # noqa: E402
    CHIN, FOREHEAD, LEFT_EYE, MOUTH_BOTTOM, MOUTH_LEFT, MOUTH_RIGHT, MOUTH_TOP,
    NOSE_BRIDGE, NOSE_TIP, RIGHT_EYE,
)


def make_face(eye_open=0.3, mouth_open=0.2, nose=0.5, chin_shift=0.0):
    """Build landmarks for a face with the given eye, mouth and head position."""
    points = [types.SimpleNamespace(x=0.0, y=0.0) for _ in range(478)]

    def place(index, x, y):
        points[index].x, points[index].y = x, y

    for eye, left in ((RIGHT_EYE, 0.3), (LEFT_EYE, 0.6)):
        width, half = 0.1, eye_open * 0.1 / 2
        p1, p2, p3, p4, p5, p6 = eye
        place(p1, left, 0.4)
        place(p4, left + width, 0.4)
        place(p2, left + 0.03, 0.4 - half)
        place(p6, left + 0.03, 0.4 + half)
        place(p3, left + 0.07, 0.4 - half)
        place(p5, left + 0.07, 0.4 + half)

    width, half = 0.2, mouth_open * 0.2 / 2
    place(MOUTH_LEFT, 0.4, 0.7)
    place(MOUTH_RIGHT, 0.4 + width, 0.7)
    for upper, lower in ((MOUTH_TOP, MOUTH_BOTTOM), (13, 14)):
        place(upper, 0.5, 0.7 - half)
        place(lower, 0.5, 0.7 + half)

    place(FOREHEAD, 0.5, 0.1)
    place(CHIN, 0.5 + chin_shift, 0.9)
    place(NOSE_BRIDGE, 0.5, 0.35)
    place(NOSE_TIP, 0.5, 0.1 + 0.8 * nose)
    return points


@pytest.fixture
def client(monkeypatch, tmp_path):
    import app

    monkeypatch.setattr(app, "REPORTS_DIR", str(tmp_path))
    monkeypatch.setattr(app, "SESSIONS_FILE", str(tmp_path / "sessions.json"))
    monkeypatch.setattr(app, "session_active", False)
    monkeypatch.setattr(app, "current_session", None)
    return app.app.test_client()
