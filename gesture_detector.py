from collections import deque
from typing import List, Tuple

import config

WRIST = 0
THUMB_CMC, THUMB_MCP, THUMB_IP, THUMB_TIP = 1, 2, 3, 4
INDEX_MCP, INDEX_PIP, INDEX_DIP, INDEX_TIP = 5, 6, 7, 8
MIDDLE_MCP, MIDDLE_PIP, MIDDLE_DIP, MIDDLE_TIP = 9, 10, 11, 12
RING_MCP, RING_PIP, RING_DIP, RING_TIP = 13, 14, 15, 16
PINKY_MCP, PINKY_PIP, PINKY_DIP, PINKY_TIP = 17, 18, 19, 20

Landmark = Tuple[float, float, float]


class GestureDetector:
    def __init__(self) -> None:
        self._history: deque = deque(maxlen=config.GESTURE_STABILITY_FRAMES)
    @staticmethod
    def _finger_is_extended(landmarks: List[Landmark], tip_idx: int, pip_idx: int) -> bool:
        return landmarks[tip_idx][1] < landmarks[pip_idx][1]

    @staticmethod
    def _thumb_is_extended(landmarks: List[Landmark], handedness_sign: int = 1) -> bool:
    
        return (landmarks[THUMB_TIP][0] - landmarks[THUMB_IP][0]) * handedness_sign > 0

    @classmethod
    def _get_finger_states(cls, landmarks: List[Landmark]) -> dict:
        return {
            "thumb": cls._thumb_is_extended(landmarks),
            "index": cls._finger_is_extended(landmarks, INDEX_TIP, INDEX_PIP),
            "middle": cls._finger_is_extended(landmarks, MIDDLE_TIP, MIDDLE_PIP),
            "ring": cls._finger_is_extended(landmarks, RING_TIP, RING_PIP),
            "pinky": cls._finger_is_extended(landmarks, PINKY_TIP, PINKY_PIP),
        }
    @staticmethod
    def _is_thumbs_up(landmarks: List[Landmark], fingers: dict) -> bool:
        thumb_up = landmarks[THUMB_TIP][1] < landmarks[WRIST][1] - 0.05
        others_curled = not any(
            [fingers["index"], fingers["middle"], fingers["ring"], fingers["pinky"]]
        )
        return thumb_up and others_curled

    @staticmethod
    def _is_open_palm(fingers: dict) -> bool:
    
        return all(fingers.values())

    @staticmethod
    def _is_point_right(landmarks: List[Landmark], fingers: dict) -> bool:
        only_index = fingers["index"] and not any(
            [fingers["middle"], fingers["ring"], fingers["pinky"]]
        )
        pointing_right = (landmarks[INDEX_TIP][0] - landmarks[INDEX_MCP][0]) > 0.08
        return only_index and pointing_right

    @staticmethod
    def _is_point_left(landmarks: List[Landmark], fingers: dict) -> bool:
        only_index = fingers["index"] and not any(
            [fingers["middle"], fingers["ring"], fingers["pinky"]]
        )
        pointing_left = (landmarks[INDEX_MCP][0] - landmarks[INDEX_TIP][0]) > 0.08
        return only_index and pointing_left

    @staticmethod
    def _is_victory(fingers: dict) -> bool:
        return (
            fingers["index"]
            and fingers["middle"]
            and not fingers["ring"]
            and not fingers["pinky"]
        )

    @staticmethod
    def _is_rock_sign(fingers: dict) -> bool:
        return (
            fingers["index"]
            and fingers["pinky"]
            and not fingers["middle"]
            and not fingers["ring"]
        )
    def classify(self, landmarks: List[Landmark]) -> str:
        
        fingers = self._get_finger_states(landmarks)

        if self._is_thumbs_up(landmarks, fingers):
            return config.GESTURE_THUMBS_UP
        if self._is_victory(fingers):
            return config.GESTURE_VICTORY
        if self._is_rock_sign(fingers):
            return config.GESTURE_ROCK
        if self._is_point_right(landmarks, fingers):
            return config.GESTURE_POINT_RIGHT
        if self._is_point_left(landmarks, fingers):
            return config.GESTURE_POINT_LEFT
        if self._is_open_palm(fingers):
            return config.GESTURE_OPEN_PALM

        return config.GESTURE_NONE

    def get_stable_gesture(self, landmarks: List[Landmark]) -> str:
    
        current_gesture = self.classify(landmarks)
        self._history.append(current_gesture)

        if len(self._history) == self._history.maxlen and len(set(self._history)) == 1:
            return current_gesture

        return config.GESTURE_NONE

    def reset(self) -> None:
        self._history.clear()
