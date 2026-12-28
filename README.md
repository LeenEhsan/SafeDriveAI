# SafeDriveAI: Driver Drowsiness Detection

[![Tests](https://github.com/LeenEhsan/SafeDriveAI/actions/workflows/tests.yml/badge.svg)](https://github.com/LeenEhsan/SafeDriveAI/actions/workflows/tests.yml)

A real-time system that watches the driver through a camera, detects signs of fatigue and gives an alert before the situation becomes dangerous.

![Report of a test session](docs/session-report.png)

**[Watch the demo video](https://github.com/LaylaKamal/SafeDriveAI/blob/main/media/demo.mov)**

## Features

- **Fatigue detection:** eye closure, yawning and head drop, measured from face landmarks
- **Alertness score:** a 0 to 100 score with a Safe, Low, Medium or High risk level
- **Alerts:** on-screen messages, sounds and a voice assistant that checks on the driver
- **Live dashboard:** camera feed, current risk and detected events
- **Trip reports:** a summary of every session with a recommendation

![Dashboard before a session starts](docs/dashboard.png)

## How it works

1. OpenCV reads each camera frame, and MediaPipe finds the face landmarks.
2. The eye aspect ratio shows whether the eyes are closed. The limit adapts to each driver, and a short blink is ignored.
3. The mouth aspect ratio shows yawning, and the nose and chin positions show a head drop.
4. Each sign lowers the alertness score, and signs that appear together lower it further.
5. Flask sends the result to the dashboard and saves the session report.

## Tech stack

| Layer | Tools |
|---|---|
| Computer vision | MediaPipe, OpenCV, NumPy |
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript, Web Speech API |

## Run locally

You need Python 3.9 to 3.12 and a webcam.

```bash
git clone https://github.com/LeenEhsan/SafeDriveAI.git
cd SafeDriveAI
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 and start a session. The voice assistant needs a browser with speech recognition, such as Chrome.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The tests cover the eye, yawn and head checks, the alertness score, sessions and reports. They need no camera, and run on GitHub for every push.

## Project structure

```text
app.py      Flask app, sessions and reports
vision/     Face landmarks, fatigue checks and alertness score
templates/  Dashboard and report pages
static/     Styles, scripts and sounds
tests/      Automated tests
```

## Current limitations

- This is a prototype and has not been validated for use in real vehicles.
- Detection depends on lighting, camera angle and a clear view of the face.

## Team

- [Layla Kamal](https://github.com/LaylaKamal): vision module and detection logic
- [Leen Alsulimani](https://github.com/LeenEhsan): Flask app, dashboard, trip reports and fatigue detection improvements

See [CHANGELOG.md](CHANGELOG.md) for the project history.
