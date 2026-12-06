# systems/navigation_system.py

from kivy.uix.screenmanager import SlideTransition


class NavigationController:
    """
    Central navigation controller for Student Protocol.

    Responsibilities:
    - Register screens without duplicates.
    - Navigate between registered screens.
    - Maintain navigation history.
    - Handle back navigation.
    - Refresh screens when they become active.
    - Provide access to shared application state.
    """

    def __init__(self, app, screen_manager):
        self.app = app
        self.screen_manager = screen_manager
        self.history = []

        self.transition_duration = 0.18

    def register_screen(self, screen):
        """
        Register a screen if it does not already exist.
        Returns the registered screen.
        """

        screen_name = screen.name

        if not screen_name:
            raise ValueError(
                "Every screen must have a valid name."
            )

        if self.screen_manager.has_screen(screen_name):
            return self.screen_manager.get_screen(
                screen_name
            )

        self.screen_manager.add_widget(screen)

        return screen

    def get_screen(self, screen_name):
        """Return a registered screen."""

        if not self.screen_manager.has_screen(screen_name):
            raise ValueError(
                f"Screen '{screen_name}' is not registered."
            )

        return self.screen_manager.get_screen(
            screen_name
        )

    def screen_exists(self, screen_name):
        return self.screen_manager.has_screen(
            screen_name
        )

    def go(self, screen_name, remember=True):
        """
        Navigate to a registered screen.

        remember=True stores the previous screen
        so the user can return to it.
        """

        if not self.screen_exists(screen_name):
            raise ValueError(
                f"Cannot navigate: '{screen_name}' "
                "is not registered."
            )

        current = self.screen_manager.current

        if current == screen_name:
            self.refresh_current()
            return

        if remember and current:
            if not self.history or self.history[-1] != current:
                self.history.append(current)

        self.screen_manager.transition = SlideTransition(
            direction="left",
            duration=self.transition_duration
        )

        self.screen_manager.current = screen_name

        self.refresh_current()

    def back(self, fallback="dashboard"):
        """
        Return to the previous screen.

        If history is empty, navigate to the fallback.
        """

        if self.history:
            previous_screen = self.history.pop()

            if self.screen_exists(previous_screen):
                self.screen_manager.transition = SlideTransition(
                    direction="right",
                    duration=self.transition_duration
                )

                self.screen_manager.current = previous_screen
                self.refresh_current()
                return

        if self.screen_exists(fallback):
            self.go(fallback, remember=False)

    def clear_history(self):
        """Clear the navigation history."""

        self.history.clear()

    def refresh_current(self):
        """
        Refresh the currently active screen.

        Supported optional screen methods:
        - on_protocol_enter()
        - refresh_screen()
        """

        screen_name = self.screen_manager.current

        if not screen_name:
            return

        screen = self.get_screen(screen_name)

        enter_callback = getattr(
            screen,
            "on_protocol_enter",
            None
        )

        refresh_callback = getattr(
            screen,
            "refresh_screen",
            None
        )

        if callable(enter_callback):
            enter_callback()

        if callable(refresh_callback):
            refresh_callback()

    def refresh(self, screen_name):
        """Refresh a particular registered screen."""

        screen = self.get_screen(screen_name)

        callback = getattr(
            screen,
            "refresh_screen",
            None
        )

        if callable(callback):
            callback()


    def get_app_state(self, attribute, default=None):
        """
        Safely retrieve shared application state.

        Examples:
        get_app_state("level")
        get_app_state("exp")
        get_app_state("game")
        get_app_state("subject_progress")
        """

        return getattr(
            self.app,
            attribute,
            default
        )

    def get_current_screen(self):
        return self.screen_manager.current

    def can_go_back(self):
        return bool(self.history)

    def get_history(self):
        return self.history.copy()