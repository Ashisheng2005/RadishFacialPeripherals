#!/usr/bin/env python
# _*_ coding: utf-8 _*_
# @Time : 2025/9/8 下午7:45 
# @Author : Huzhaojun
# @Version：V 1.0
# @File : main.py
# @desc : README.md

import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import win32con
import win32api
from mouse_ctype import *


def move_mouse(position, loc):
    """

    :param position: 当前鼠标位置
    :param loc: 目的坐标
    :return:
    """


    tx = int(loc[0] / win32api.GetSystemMetrics(0) * 65535)
    ty = int(loc[1] / win32api.GetSystemMetrics(1) * 65535)

    SendInput(mouse_input(win32con.MOUSEEVENTF_MOVE | win32con.MOUSEEVENTF_ABSOLUTE, tx, ty))


def move_to(to_x, to_y):
    # x_old, y_old = pyautogui.position()
    x, y = 320, 320
    x = to_x - x
    if abs(x) < 20:
        x = 0
    else:
        x = x // abs(x) * 20

    y = to_y - y
    if abs(y) < 20:
        y = 0

    else:
        y = y // abs(y) * 20
    pyautogui.moveRel(x, y)
    # pyautogui.moveTo(x_old + x, y_old + y, 0.08)


class Coordinate:

    def __init__(self, x, y):
        self.x = x
        self.y = y


# 初始化MediaPipe面部网格
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5)

# 获取屏幕尺寸
screen_width, screen_height = pyautogui.size()

# print(screen_width, screen_height)

# 初始化摄像头
cap = cv2.VideoCapture(0)

# 舌头状态跟踪
tongue_out = False
tongue_out_threshold = 0.05  # 调整此阈值以适应不同用户

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # 水平翻转图像以获得镜像效果
    frame = cv2.flip(frame, 1)
    # print(frame.shape[:2])
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # 处理帧并获取面部标志点
    results = face_mesh.process(rgb_frame)

    if results.multi_face_landmarks:
        face_landmarks = results.multi_face_landmarks[0]

        # 获取舌头相关关键点
        # MediaPipe面部网格中，舌头尖端大约是第18号点
        # tongue_tip = face_landmarks.landmark[18]

        # 获取嘴巴内部点用于检测舌头是否伸出
        mouth_inner_top = face_landmarks.landmark[13]  # 上唇内点
        mouth_inner_bottom = face_landmarks.landmark[14]  # 下唇内点
        # print(mouth_inner_top, mouth_inner_bottom)

        # 鼻尖
        nose_top = face_landmarks.landmark[1]

        # focus = Coordinate(mouth_inner_top.x, mouth_inner_top.y + ((mouth_inner_bottom.y - mouth_inner_top.y) / 2))

        focus = Coordinate(nose_top.x, nose_top.y)

        # 计算嘴巴张开程度
        mouth_openness = mouth_inner_bottom.y - mouth_inner_top.y
        if mouth_openness > 0.05:
            # print(mouth_openness)
            pyautogui.click()

        # 检测舌头是否伸出
        # tongue_current_state = tongue_tip.y < mouth_inner_bottom.y - tongue_out_threshold
        # if tongue_current_state:
        #     print("True")

        # 如果舌头状态从收回变为伸出，触发鼠标点击
        # if tongue_current_state and not tongue_out:
        #     pyautogui.click()

        # 更新舌头状态
        # tongue_out = tongue_current_state

        # 将舌头位置映射到屏幕坐标
        h, w, _ = frame.shape
        tongue_x = int(focus.x * w)
        tongue_y = int(focus.y * h)

        # 将舌头位置映射到屏幕坐标
        # x, y = map(lambda x: int(x * 100), [focus.x, focus.y])
        screen_x = min(int((screen_width + 500) / w * tongue_x), screen_width)
        screen_y = min(int((screen_height + 500) / h * (tongue_y - 50)), screen_height)

        # 移动鼠标到舌头位置
        x, y = pyautogui.position()
        if abs(screen_x - x) > 20 or abs(screen_y - y) > 20:
            # pyautogui.moveTo(screen_x, screen_y, 0.03)
            move_mouse(None, (screen_x, screen_y))

            # move_to(tongue_x, tongue_y)

        # move_to(tongue_x, tongue_y)

        # 在图像上绘制舌头位置（可选，用于调试）
        cv2.circle(frame, (tongue_x, tongue_y), 5, (0, 255, 0), -1)

    # 显示图像（可选）
    cv2.imshow('Tongue Mouse Control', frame)

    # 按'q'退出
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()