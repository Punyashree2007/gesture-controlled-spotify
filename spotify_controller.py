from typing import Optional

import spotipy
from spotipy.oauth2 import SpotifyOAuth

import config


class SpotifyAuthError(Exception):
    """Raised when Spotify OAuth authentication fails outright."""


class SpotifyController:
    
    def __init__(self) -> None:
        self.client: Optional[spotipy.Spotify] = None
        self._authenticate()

    
    def _authenticate(self) -> None:
        
        if (
            not config.SPOTIFY_CLIENT_ID
            or config.SPOTIFY_CLIENT_ID == "YOUR_SPOTIFY_CLIENT_ID"
            or not config.SPOTIFY_CLIENT_SECRET
            or config.SPOTIFY_CLIENT_SECRET == "YOUR_SPOTIFY_CLIENT_SECRET"
        ):
            raise SpotifyAuthError(
                "Spotify credentials are not configured. Please set "
                "SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET as environment "
                "variables or edit config.py. See README.md for setup steps."
            )

        try:
            auth_manager = SpotifyOAuth(
                client_id=config.SPOTIFY_CLIENT_ID,
                client_secret=config.SPOTIFY_CLIENT_SECRET,
                redirect_uri=config.SPOTIFY_REDIRECT_URI,
                scope=config.SPOTIFY_SCOPE,
                cache_path=config.SPOTIFY_CACHE_PATH,
                open_browser=True,
            )
            self.client = spotipy.Spotify(auth_manager=auth_manager)

            
            self.client.current_user()

        except spotipy.SpotifyOauthError as exc:
            raise SpotifyAuthError(
                f"Spotify OAuth authentication failed: {exc}. "
                "Double-check your Client ID, Client Secret, and Redirect "
                "URI (it must exactly match the one in your Spotify "
                "Developer Dashboard)."
            ) from exc
        except Exception as exc:  # noqa: BLE001 - surface any auth failure clearly
            raise SpotifyAuthError(
                f"Unexpected error during Spotify authentication: {exc}"
            ) from exc

    
    def _has_active_device(self) -> bool:
    
        try:
            devices = self.client.devices()
            return bool(devices and devices.get("devices"))
        except Exception:
            
            return False

    def _safe_call(self, action_name: str, func, *args, **kwargs) -> str:
    
        if self.client is None:
            return "Error: Spotify client is not authenticated."

        if not self._has_active_device():
            return (
                f"Cannot {action_name}: No active Spotify device found. "
                "Please open Spotify (desktop, mobile, or web) and start "
                "playing something once, then try again."
            )

        try:
            func(*args, **kwargs)
            return f"Success: {action_name}"
        except spotipy.SpotifyException as exc:
            
            return f"Spotify API error during {action_name}: {exc.msg}"
        except Exception as exc:  # noqa: BLE001
            return f"Unexpected error during {action_name}: {exc}"

    def play(self) -> str:
        return self._safe_call("play", self.client.start_playback)

    def pause(self) -> str:
        return self._safe_call("pause", self.client.pause_playback)

    def next_track(self) -> str:
        return self._safe_call("skip to next track", self.client.next_track)

    def previous_track(self) -> str:
        return self._safe_call("go to previous track", self.client.previous_track)

    def volume_up(self, step: int = config.VOLUME_STEP) -> str:
        return self._adjust_volume(step, "increase volume")

    def volume_down(self, step: int = config.VOLUME_STEP) -> str:
        return self._adjust_volume(-step, "decrease volume")

    def _adjust_volume(self, delta: int, action_name: str) -> str:
        if self.client is None:
            return "Error: Spotify client is not authenticated."

        if not self._has_active_device():
            return (
                f"Cannot {action_name}: No active Spotify device found. "
                "Please open Spotify and start playing something first."
            )

        try:
            playback = self.client.current_playback()
            current_volume = (
                playback["device"]["volume_percent"]
                if playback and playback.get("device")
                else 50  
            )
            new_volume = max(0, min(100, current_volume + delta))
            self.client.volume(new_volume)
            return f"Success: {action_name} ({new_volume}%)"
        except spotipy.SpotifyException as exc:
            return f"Spotify API error during {action_name}: {exc.msg}"
        except Exception as exc:  # noqa: BLE001
            return f"Unexpected error during {action_name}: {exc}"

    def get_current_track_info(self) -> str:
        if self.client is None:
            return "Not authenticated"

        try:
            playback = self.client.current_playback()
            if playback and playback.get("item"):
                track = playback["item"]["name"]
                artists = ", ".join(a["name"] for a in playback["item"]["artists"])
                return f"{artists} - {track}"
            return "Nothing playing"
        except Exception:
            return "Unknown"