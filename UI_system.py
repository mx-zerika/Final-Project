from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.properties import ListProperty, NumericProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.graphics import Color, RoundedRectangle

from config import BG, PANEL, GOLD, PARCHMENT, MUTED

COLORS = {
    "background": BG,
    "panel": PANEL,
    "gold": GOLD,
    "parchment": PARCHMENT,
    "muted": MUTED,
    "success": (0.42, 0.62, 0.43, 1),
    "error": (0.72, 0.32, 0.29, 1),
    "warning": (0.75, 0.56, 0.30, 1),
}

TYPOGRAPHY = {
    "title": {
        "font_size": sp(23),
        "bold": True,
        "color": PARCHMENT,
    },
    "heading": {
        "font_size": sp(18),
        "bold": True,
        "color": GOLD,
    },
    "subheading": {
        "font_size": sp(15),
        "bold": True,
        "color": PARCHMENT,
    },
    "body": {
        "font_size": sp(14),
        "color": PARCHMENT,
    },
    "caption": {
        "font_size": sp(11),
        "color": MUTED,
    },
    "small": {
        "font_size": sp(10),
        "color": MUTED,
    },
}

class ProtocolLabel(Label):

    def __init__(self, text="", role="body", **kwargs):
        style = TYPOGRAPHY.get(
            role,
            TYPOGRAPHY["body"]
        ).copy()

        style.update(kwargs)

        super().__init__(
            text=text,
            **style
        )

        self.halign = kwargs.get("halign", "left")
        self.valign = kwargs.get("valign", "middle")

        self.bind(
            size=self._update_text_size
        )

    def _update_text_size(self, instance, size):
        self.text_size = (
            size[0],
            None
        )

BUTTON_STYLES = {
    "primary": {
        "background_color": GOLD,
        "color": BG,
    },
    "secondary": {
        "background_color": PANEL,
        "color": PARCHMENT,
    },
    "danger": {
        "background_color": COLORS["error"],
        "color": PARCHMENT,
    },
    "success": {
        "background_color": COLORS["success"],
        "color": PARCHMENT,
    },
}


def style_button(button, variant="primary"):
    """
    Apply a shared style to an existing Kivy Button.

    This does not replace ProtocolButton.
    """

    style = BUTTON_STYLES.get(
        variant,
        BUTTON_STYLES["primary"]
    )

    button.background_normal = ""
    button.background_down = ""
    button.background_color = style["background_color"]
    button.color = style["color"]

    button.font_size = sp(13)
    button.bold = True

    if button.height == 100:
        button.height = dp(48)

    return button

class ProtocolPanel(BoxLayout):

    panel_color = ListProperty(PANEL)
    corner_radius = NumericProperty(12)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.orientation = kwargs.get(
            "orientation",
            "vertical"
        )

        self.padding = kwargs.get(
            "padding",
            dp(14)
        )

        self.spacing = kwargs.get(
            "spacing",
            dp(10)
        )

        with self.canvas.before:
            self._background_color = Color(
                *self.panel_color
            )

            self._background_rectangle = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[(dp(self.corner_radius), dp(self.corner_radius))] * 4
            )

        self.bind(
            pos=self._update_background,
            size=self._update_background,
            panel_color=self._update_background,
            corner_radius=self._update_background
        )

    def _update_background(self, *args):
        self._background_color.rgba = self.panel_color

        self._background_rectangle.pos = self.pos
        self._background_rectangle.size = self.size

        self._background_rectangle.radius = [
            (dp(self.corner_radius), dp(self.corner_radius))
        ] * 4

class ProtocolCard(ProtocolPanel):

    def __init__(self, **kwargs):
        kwargs.setdefault("padding", dp(12))
        kwargs.setdefault("spacing", dp(8))
        kwargs.setdefault("corner_radius", 10)

        super().__init__(**kwargs)

class SectionHeader(BoxLayout):

    def __init__(
        self,
        title,
        subtitle="",
        **kwargs
    ):
        super().__init__(
            orientation="vertical",
            spacing=dp(3),
            size_hint_y=None,
            height=dp(65),
            **kwargs
        )

        self.add_widget(
            ProtocolLabel(
                text=title,
                role="heading",
                size_hint_y=None,
                height=dp(32)
            )
        )

        if subtitle:
            self.add_widget(
                ProtocolLabel(
                    text=subtitle,
                    role="caption",
                    size_hint_y=None,
                    height=dp(23)
                )
            )

class EmptyState(BoxLayout):

    def __init__(
        self,
        message="Nothing here yet.",
        description="Your content will appear here.",
        **kwargs
    ):
        super().__init__(
            orientation="vertical",
            spacing=dp(8),
            padding=dp(20),
            **kwargs
        )

        self.add_widget(
            ProtocolLabel(
                text=message,
                role="heading",
                halign="center"
            )
        )

        self.add_widget(
            ProtocolLabel(
                text=description,
                role="caption",
                halign="center"
            )
        )

class LoadingState(BoxLayout):

    def __init__(
        self,
        message="PLEASE WAIT...",
        **kwargs
    ):
        super().__init__(
            orientation="vertical",
            padding=dp(20),
            **kwargs
        )

        self.add_widget(
            ProtocolLabel(
                text=message,
                role="subheading",
                halign="center"
            )
        )

def create_popup(
    title,
    message,
    size_hint=(0.86, 0.42),
    auto_dismiss=True
):
    content = BoxLayout(
        orientation="vertical",
        spacing=dp(14),
        padding=dp(16)
    )

    content.add_widget(
        ProtocolLabel(
            text=message,
            role="body",
            halign="center"
        )
    )

    popup = Popup(
        title=title,
        content=content,
        size_hint=size_hint,
        auto_dismiss=auto_dismiss,
        separator_color=GOLD,
        background_color=PANEL,
        title_color=PARCHMENT,
        title_size=sp(16)
    )

    return popup

def show_notification(
    message,
    notification_type="info",
    duration=2.5
):
    """
    Display a temporary notification popup.

    Types:
    info, success, error, warning
    """

    colors = {
        "info": GOLD,
        "success": COLORS["success"],
        "error": COLORS["error"],
        "warning": COLORS["warning"],
    }

    color = colors.get(
        notification_type,
        GOLD
    )

    content = BoxLayout(
        orientation="vertical",
        padding=dp(14)
    )

    content.add_widget(
        Label(
            text=message,
            color=color,
            font_size=sp(13),
            halign="center",
            valign="middle"
        )
    )

    popup = Popup(
        title="",
        content=content,
        size_hint=(0.82, 0.20),
        auto_dismiss=True,
        separator_height=0,
        background_color=PANEL
    )

    popup.open()

    Clock.schedule_once(
        lambda dt: popup.dismiss(),
        duration
    )

    return popup
