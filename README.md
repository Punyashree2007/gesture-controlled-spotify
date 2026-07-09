# Gesture Controlled Spotify 🎵🤚

Control Spotify playback using real-time hand gestures detected from your
webcam — no mouse, keyboard, or phone required.

Built with **Python**, **OpenCV**, **MediaPipe Hands**, and **Spotipy**.

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

---

## ✨ Features

- 🎥 Real-time webcam hand tracking with MediaPipe Hands
- 🖐️ Geometric finger-position gesture classification (no ML training needed)
- 🎶 Direct control of Spotify playback via the official Web API (Spotipy)
- ⏱️ 2-second cooldown to prevent a held gesture from repeat-firing commands
- 📊 Live on-screen HUD: detected gesture, FPS counter, last action/status
- 🧱 Clean, modular, fully object-oriented architecture
- 🛡️ Robust error handling for missing webcams, no active Spotify device,
  and OAuth/authentication failures

## 🎮 Supported Gestures

| Gesture       | Action              | Description                                      |
|---------------|----------------------|---------------------------------------------------|
| 👍 Thumbs Up  | Play                | Thumb pointing up, all other fingers curled       |
| 🖐️ Open Palm  | Pause               | All five fingers extended                         |
| 👉 Point Right| Next Track          | Only index finger extended, pointing right        |
| 👈 Point Left | Previous Track      | Only index finger extended, pointing left         |
| ✌️ Victory     | Volume Up (+10%)    | Index + middle extended ("peace sign")            |
| 🤘 Rock Sign   | Volume Down (-10%)  | Index + pinky extended ("sign of the horns")      |

---

## 📁 Project Structure

```
gesture-controlled-spotify/
│
├── main.py                # Application entry point & real-time loop
├── hand_tracker.py        # MediaPipe Hands wrapper
├── gesture_detector.py     # Finger-position gesture recognition logic
├── spotify_controller.py  # Spotipy wrapper with playback control + error handling
├── config.py               # All configuration constants & credentials
├── requirements.txt
└── README.md
```

**Architecture overview:**

```
Webcam Frame
     │
     ▼
HandTracker (MediaPipe) ──► 21 hand landmarks
     │
     ▼
GestureDetector ──► stabilized gesture name (debounced)
     │
     ▼
main.py (cooldown check + dispatch)
     │
     ▼
SpotifyController (Spotipy) ──► Spotify Web API
```

---

## 🔧 Prerequisites

- Python 3.9 or newer
- A working webcam
- A **Spotify Premium account** (the Web API's playback control endpoints
  require Premium — Free accounts can authenticate but cannot play/pause/skip
  via the API)
- The Spotify app open and actively playing on at least one device (desktop,
  mobile, or web player) so there's an "active device" for the API to target

---

## 📦 Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/yourusername/gesture-controlled-spotify.git
   cd gesture-controlled-spotify
   ```

2. **Create a virtual environment (recommended)**

   ```bash
   python -m venv venv
   source venv/bin/activate      # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

---

## 🔑 Spotify OAuth Setup

This app uses Spotify's **Authorization Code Flow** via Spotipy, which
requires you to register your own (free) Spotify Developer application.

### Step 1 — Create a Spotify Developer App

1. Go to the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard).
2. Log in with your Spotify account.
3. Click **"Create app"**.
4. Fill in:
   - **App name**: e.g. `Gesture Controlled Spotify`
   - **App description**: e.g. `Personal project for gesture-based playback control`
   - **Redirect URI**: `http://127.0.0.1:8888/callback`
     (must match exactly what's in `config.py`)
5. Check the box agreeing to Spotify's Developer Terms, then click **Save**.

### Step 2 — Get Your Credentials

1. On your new app's dashboard page, click **"Settings"**.
2. Copy the **Client ID**.
3. Click **"View client secret"** and copy the **Client Secret**.

### Step 3 — Configure Your Credentials

You have two options:

**Option A — Environment variables (recommended, especially for public repos):**

```bash
# macOS / Linux
export SPOTIFY_CLIENT_ID="your_client_id_here"
export SPOTIFY_CLIENT_SECRET="your_client_secret_here"
export SPOTIFY_REDIRECT_URI="http://127.0.0.1:8888/callback"

# Windows (PowerShell)
$env:SPOTIFY_CLIENT_ID="your_client_id_here"
$env:SPOTIFY_CLIENT_SECRET="your_client_secret_here"
$env:SPOTIFY_REDIRECT_URI="http://127.0.0.1:8888/callback"
```

**Option B — Edit `config.py` directly:**

```python
SPOTIFY_CLIENT_ID = "your_client_id_here"
SPOTIFY_CLIENT_SECRET = "your_client_secret_here"
SPOTIFY_REDIRECT_URI = "http://127.0.0.1:8888/callback"
```

> ⚠️ **Never commit real credentials to a public GitHub repo.** If you use
> Option B for local testing, add `config.py` to `.gitignore` or revert your
> secrets before pushing.

### Step 4 — First-Run Authentication

The first time you run `main.py`, a browser window will open asking you to
log in to Spotify and approve the requested permissions (playback read/write).
After approving, you'll be redirected to your Redirect URI — this is normal,
even though the page may show "can't be reached" (the auth code is captured
from the URL automatically by Spotipy). Your session token is then cached
locally in `.spotify_token_cache` so you won't need to log in again until it
expires.

---

## ▶️ Usage

1. Open Spotify on your phone, desktop app, or web player, and start
   playing any track (this registers an "active device" with the API).
2. Run the application:

   ```bash
   python main.py
   ```

3. Position your hand clearly in front of the webcam and try the gestures
   listed in the table above.
4. Press **`q`** at any time to quit.

### Tips for reliable detection

- Ensure good, even lighting on your hand.
- Keep your hand roughly 30–60 cm from the camera.
- Hold a gesture steady for under a second — the app requires a few
  consecutive matching frames before treating it as "stable" to avoid
  accidental triggers.
- Only one hand is tracked by default (configurable via `MAX_NUM_HANDS`
  in `config.py`).

---

## ⚙️ Configuration

All tunable parameters live in `config.py`, including:

- `CAMERA_INDEX` — change if you have multiple webcams
- `GESTURE_COOLDOWN_SECONDS` — time between allowed commands (default: 2.0s)
- `GESTURE_STABILITY_FRAMES` — consecutive frames required to confirm a gesture
- `VOLUME_STEP` — volume change percentage per Victory/Rock gesture
- `MIN_DETECTION_CONFIDENCE` / `MIN_TRACKING_CONFIDENCE` — MediaPipe thresholds

---

## 🛠️ Troubleshooting

| Problem | Likely Cause / Fix |
|---|---|
| `WEBCAM ERROR` on startup | Webcam in use by another app, wrong `CAMERA_INDEX`, or missing camera permissions |
| `SPOTIFY AUTHENTICATION FAILED` | Invalid/missing Client ID or Secret, or Redirect URI mismatch with the Dashboard |
| `Cannot play: No active Spotify device found` | Open Spotify on any device and start playback once before using gestures |
| `Spotify API error ... Premium required` | Spotify's playback control API requires a Premium subscription |
| Gestures not detected reliably | Improve lighting, move hand closer/farther, ensure full hand is in frame |
| Same gesture triggers twice quickly | Increase `GESTURE_COOLDOWN_SECONDS` in `config.py` |

---

## 🧩 Extending the Project

Some ideas for further development:

- Add multi-hand gestures (e.g. two-hand pinch for seek/scrub)
- Add a "swipe" gesture using hand trajectory over multiple frames instead of static poses
- Display album art / track info overlay using `SpotifyController.get_current_track_info()`
- Package as a desktop tray app that runs in the background
- Add gesture customization through a config UI

---

## 📜 License

This project is released under the MIT License. Feel free to use, modify,
and share it.

## 🙏 Acknowledgements

- [MediaPipe](https://developers.google.com/mediapipe) by Google for hand
  landmark detection
- [Spotipy](https://spotipy.readthedocs.io/) for the Python Spotify Web API client
- [OpenCV](https://opencv.org/) for real-time video processing
