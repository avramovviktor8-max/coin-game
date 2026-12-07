
import math
import random

from kivy.app import App
from kivy.clock import Clock
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.graphics import (
    Color, Rectangle, Ellipse, Line, Triangle
)
from kivy.core.window import Window

Window.clearcolor = (0.08, 0.09, 0.12, 1)


class CoinGame(Widget):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.px = 0
        self.pz = 0
        self.angle = 0

        self.speed = 7
        self.coins_collected = 0

        self.coins = []

        for i in range(30):
            self.coins.append((
                random.uniform(-18, 18),
                random.uniform(5, 35)
            ))

        self.move_x = 0
        self.move_y = 0
        self.left_touch = None
        self.right_touch = None

        self.hud = Label(
            text="COINS: 0 / 30",
            font_size="23sp",
            bold=True,
            color=(1, 0.8, 0.15, 1),
            size_hint=(None, None),
            size=(220, 55),
            pos_hint={"x": 0.03, "top": 0.98}
        )
        self.add_widget(self.hud)

        self.info = Label(
            text="DRAG RIGHT SIDE TO LOOK",
            font_size="11sp",
            color=(1, 1, 1, 0.7),
            size_hint=(None, None),
            size=(260, 30),
            pos_hint={"center_x": 0.5, "y": 0.01}
        )
        self.add_widget(self.info)

        Clock.schedule_interval(self.update, 1 / 30)

    def update(self, dt):
        a = math.radians(self.angle)

        forward = self.move_y
        sideways = self.move_x

        self.px += (
            math.sin(a) * forward +
            math.cos(a) * sideways
        ) * self.speed * dt

        self.pz += (
            math.cos(a) * forward -
            math.sin(a) * sideways
        ) * self.speed * dt

        remaining = []

        for x, z in self.coins:
            distance = math.sqrt(
                (x - self.px) ** 2 +
                (z - self.pz) ** 2
            )

            if distance < 1.1:
                self.coins_collected += 1
                self.hud.text = (
                    f"COINS: {self.coins_collected} / 30"
                )
            else:
                remaining.append((x, z))

        self.coins = remaining

        if not self.coins:
            self.info.text = "ALL COINS COLLECTED! TAP TOP RIGHT TO RESTART"

        self.draw_world()

    def draw_world(self):
        w, h = self.size
        cx = w / 2
        horizon = h * 0.57
        focal = w * 0.85

        self.canvas.clear()

        with self.canvas:
            # Sky
            Color(0.20, 0.43, 0.65)
            Rectangle(pos=(0, horizon), size=(w, h - horizon))

            # Sun
            Color(1, 0.85, 0.48)
            Ellipse(
                pos=(w * 0.76, h * 0.72),
                size=(w * 0.12, w * 0.12)
            )

            # Ground
            Color(0.19, 0.36, 0.20)
            Rectangle(pos=(0, 0), size=(w, horizon))

            # Perspective ground lines
            Color(0.29, 0.48, 0.27, 0.8)

            for i in range(1, 12):
                y = horizon - (horizon * i / 12) ** 1.4
                Line(
                    points=(0, y, w, y),
                    width=1
                )

            # Perspective projection
            visible = []

            for x, z in self.coins:
                dx = x - self.px
                dz = z - self.pz

                a = math.radians(self.angle)

                side = dx * math.cos(a) - dz * math.sin(a)
                depth = dx * math.sin(a) + dz * math.cos(a)

                if depth < 0.5:
                    continue

                screen_x = cx + side * focal / depth

                if screen_x < -50 or screen_x > w + 50:
                    continue

                screen_y = horizon - focal * 0.9 / depth

                radius = max(3, min(35, focal * 0.12 / depth))

                visible.append((
                    depth, screen_x, screen_y, radius
                ))

            # Draw distant coins first
            visible.sort(reverse=True)

            for depth, x, y, r in visible:

                # Coin shadow
                Color(0.12, 0.15, 0.12, 0.5)
                Ellipse(
                    pos=(x-r, y-r*0.2),
                    size=(r*2, r*0.5)
                )

                # Golden coin
                Color(0.95, 0.62, 0.06)
                Ellipse(
                    pos=(x-r, y),
                    size=(r*2, r*1.5)
                )

                Color(1, 0.88, 0.24)
                Ellipse(
                    pos=(x-r*0.65, y+r*0.15),
                    size=(r*1.3, r*1.2)
                )

                # Coin detail
                Color(0.75, 0.39, 0.02)
                Line(
                    ellipse=(x-r*0.3, y+r*0.3, r*0.6, r*0.6),
                    width=1.2
                )

            # Crosshair
            Color(1, 1, 1, 0.8)
            Line(
                points=(cx-7, h*0.53, cx+7, h*0.53),
                width=1.2
            )
            Line(
                points=(cx, h*0.53-7, cx, h*0.53+7),
                width=1.2
            )

            # Joystick background
            Color(0.05, 0.05, 0.05, 0.4)
            Ellipse(
                pos=(w*0.07, h*0.08),
                size=(w*0.25, w*0.25)
            )

            Color(0.75, 0.75, 0.75, 0.5)
            Ellipse(
                pos=(w*0.13, h*0.08+w*0.06),
                size=(w*0.13, w*0.13)
            )

            # Joystick knob
            Color(0.95, 0.75, 0.18, 0.9)
            Ellipse(
                pos=(
                    w*0.195 + self.move_x*w*0.045 - w*0.035,
                    h*0.08+w*0.125 + self.move_y*w*0.045 - w*0.035
                ),
                size=(w*0.07, w*0.07)
            )

    def on_touch_down(self, touch):
        w, h = self.size

        # Restart button
        if touch.x > w*0.83 and touch.y > h*0.87:
            self.px = 0
            self.pz = 0
            self.angle = 0
            self.coins_collected = 0

            self.coins = [
                (random.uniform(-18, 18),
                 random.uniform(5, 35))
                for i in range(30)
            ]

            self.hud.text = "COINS: 0 / 30"
            self.info.text = "DRAG RIGHT SIDE TO LOOK"
            return True

        # Left side: movement joystick
        if touch.x < w * 0.5 and touch.y < h * 0.55:
            self.left_touch = touch.uid
            self.update_joystick(touch)
            touch.grab(self)
            return True

        # Right side: camera
        if touch.x >= w * 0.5:
            self.right_touch = touch.uid
            touch.grab(self)
            return True

        return True

    def update_joystick(self, touch):
        w, h = self.size

        dx = (touch.x - w*0.195) / (w*0.10)
        dy = (touch.y - (h*0.08+w*0.125)) / (w*0.10)

        length = math.sqrt(dx*dx + dy*dy)

        if length > 1:
            dx /= length
            dy /= length

        self.move_x = dx
        self.move_y = dy

    def on_touch_move(self, touch):
        if touch.grab_current is not self:
            return False

        if touch.uid == self.left_touch:
            self.update_joystick(touch)

        elif touch.uid == self.right_touch:
            self.angle += touch.dx * 0.35

        return True

    def on_touch_up(self, touch):
        if touch.grab_current is self:
            touch.ungrab(self)

        if touch.uid == self.left_touch:
            self.left_touch = None
            self.move_x = 0
            self.move_y = 0

        if touch.uid == self.right_touch:
            self.right_touch = None

        return True


class CoinExplorer(App):

    def build(self):
        self.title = "Coin Explorer"
        return CoinGame()


if __name__ == "__main__":
    CoinExplorer().run()
      
