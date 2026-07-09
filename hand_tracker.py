from typing import List, Tuple

import cv2
import mediapipe as mp

import config


class HandTracker:
    def __init__(
        self,
        max_num_hands: int = config.MAX_NUM_HANDS,
        min_detection_confidence: float = config.MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence: float = config.MIN_TRACKING_CONFIDENCE,
    ) -> None:
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,          
            max_num_hands=max_num_hands,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )

    def find_hands(self, frame, draw: bool = True):
        
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)

        all_hands_landmarks: List[List[Tuple[float, float, float]]] = []

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                landmark_list = [
                    (lm.x, lm.y, lm.z) for lm in hand_landmarks.landmark
                ]
                all_hands_landmarks.append(landmark_list)

                if draw:
                    self.mp_drawing.draw_landmarks(
                        frame,
                        hand_landmarks,
                        self.mp_hands.HAND_CONNECTIONS,
                        self.mp_drawing_styles.get_default_hand_landmarks_style(),
                        self.mp_drawing_styles.get_default_hand_connections_style(),
                    )

        return frame, all_hands_landmarks

    def get_pixel_coordinates(
        self, landmarks: List[Tuple[float, float, float]], frame_shape
    ) -> List[Tuple[int, int]]:
        height, width = frame_shape[0], frame_shape[1]
        return [(int(x * width), int(y * height)) for x, y, _ in landmarks]

    def close(self) -> None:
        self.hands.close()
