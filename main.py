import sys
import time

import cv2

import config
from gesture_detector import GestureDetector
from hand_tracker import HandTracker
from spotify_controller import SpotifyController, SpotifyAuthError


class GestureSpotifyApp:
    def __init__(self) -> None:
        try:
            self.spotify = SpotifyController()
        except SpotifyAuthError as exc:
            print("=" * 70)
            print("SPOTIFY AUTHENTICATION FAILED")
            print("=" * 70)
            print(str(exc))
            print("\nSee README.md for step-by-step Spotify setup instructions.")
            sys.exit(1)

        self.hand_tracker = HandTracker()
        self.gesture_detector = GestureDetector()
        self.cap = cv2.VideoCapture(config.CAMERA_INDEX)
        if not self.cap.isOpened():
            print("=" * 70)
            print("WEBCAM ERROR")
            print("=" * 70)
            print(
                f"Could not open webcam at index {config.CAMERA_INDEX}. "
                "Please check that:\n"
                "  - A webcam is physically connected\n"
                "  - No other application is currently using the webcam\n"
                "  - You have granted camera permissions to this program\n"
                "  - Try changing CAMERA_INDEX in config.py (e.g. to 1)"
            )
            sys.exit(1)

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
        self.gesture_actions = {
            config.GESTURE_THUMBS_UP: self.spotify.play,
            config.GESTURE_OPEN_PALM: self.spotify.pause,
            config.GESTURE_POINT_RIGHT: self.spotify.next_track,
            config.GESTURE_POINT_LEFT: self.spotify.previous_track,
            config.GESTURE_VICTORY: self.spotify.volume_up,
            config.GESTURE_ROCK: self.spotify.volume_down,
        }
        self.last_action_time = 0.0         
        self.last_action_status = "Ready"     
        self.current_gesture_display = config.GESTURE_NONE

        # --- FPS tracking ---
        self.prev_frame_time = time.time()
        self.fps = 0.0

        self.font = getattr(cv2, config.FONT)

    def _cooldown_active(self) -> bool:
        return (time.time() - self.last_action_time) < config.GESTURE_COOLDOWN_SECONDS

    def _cooldown_remaining(self) -> float:
        remaining = config.GESTURE_COOLDOWN_SECONDS - (time.time() - self.last_action_time)
        return max(0.0, remaining)

    def _update_fps(self) -> None:
        current_time = time.time()
        delta = current_time - self.prev_frame_time
        self.fps = 1.0 / delta if delta > 0 else 0.0
        self.prev_frame_time = current_time

    def _execute_gesture_action(self, gesture: str) -> None:
        if gesture not in self.gesture_actions:
            return

        if self._cooldown_active():
            return  

        action_func = self.gesture_actions[gesture]
        status = action_func()  
        self.last_action_status = status
        self.last_action_time = time.time()
        print(f"[{gesture}] -> {status}")

    def _draw_overlay(self, frame):
        height, width = frame.shape[:2]
        panel_height = 150
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (width, panel_height), config.PANEL_COLOR, -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

        cv2.putText(
            frame, "Gesture Controlled Spotify", (15, 28),
            self.font, 0.7, config.ACCENT_COLOR, 2, cv2.LINE_AA,
        )
        cv2.putText(
            frame, f"FPS: {self.fps:.1f}", (width - 140, 28),
            self.font, 0.6, config.TEXT_COLOR, 2, cv2.LINE_AA,
        )

        cv2.putText(
            frame, f"Gesture: {self.current_gesture_display}", (15, 65),
            self.font, 0.65, config.TEXT_COLOR, 2, cv2.LINE_AA,
        )

        status_color = (
            config.WARNING_COLOR
            if self.last_action_status.lower().startswith(("error", "cannot", "spotify api error"))
            else config.ACCENT_COLOR
        )
        cv2.putText(
            frame, f"Action: {self.last_action_status}", (15, 95),
            self.font, 0.55, status_color, 1, cv2.LINE_AA,
        )

        if self._cooldown_active():
            remaining = self._cooldown_remaining()
            cv2.putText(
                frame, f"Cooldown: {remaining:.1f}s", (15, 125),
                self.font, 0.55, (0, 200, 255), 1, cv2.LINE_AA,
            )
        else:
            cv2.putText(
                frame, "Ready for next gesture", (15, 125),
                self.font, 0.55, config.TEXT_COLOR, 1, cv2.LINE_AA,
            )

        return frame

    def run(self) -> None:
        print("Gesture Controlled Spotify is running. Press 'q' to quit.")
        print("Supported gestures:")
        print("  Thumbs Up    -> Play")
        print("  Open Palm    -> Pause")
        print("  Point Right  -> Next Track")
        print("  Point Left   -> Previous Track")
        print("  Victory Sign -> Volume Up")
        print("  Rock Sign    -> Volume Down")

        try:
            while True:
                success, frame = self.cap.read()
                if not success:
                    print("Warning: Failed to read frame from webcam. Retrying...")
                    continue

                if config.FLIP_CAMERA:
                    frame = cv2.flip(frame, 1)  # Mirror for natural interaction

             
                frame, all_hands = self.hand_tracker.find_hands(frame, draw=True)

                if all_hands:
                    
                    landmarks = all_hands[0]
                    stable_gesture = self.gesture_detector.get_stable_gesture(landmarks)
                    self.current_gesture_display = stable_gesture

                    if stable_gesture != config.GESTURE_NONE:
                        self._execute_gesture_action(stable_gesture)
                else:
                    
                    self.gesture_detector.reset()
                    self.current_gesture_display = config.GESTURE_NONE

               
                self._update_fps()
                frame = self._draw_overlay(frame)

                cv2.imshow(config.WINDOW_NAME, frame)

                
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

        except KeyboardInterrupt:
            print("\nInterrupted by user.")
        finally:
            self._cleanup()

    def _cleanup(self) -> None:
        print("Shutting down gracefully...")
        self.cap.release()
        self.hand_tracker.close()
        cv2.destroyAllWindows()


def main() -> None:
    app = GestureSpotifyApp()
    app.run()


if __name__ == "__main__":
    main()
