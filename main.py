import json
from pathlib import Path
from kivy.uix.scrollview import ScrollView
from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout  import BoxLayout
from kivy.uix.label import Label 
from kivy.uix.button import Button
from kivy.uix.progressbar import ProgressBar
from kivy.uix.widget import Widget
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.graphics import Color, RoundedRectangle
from config import BG, PANEL, GOLD, PARCHMENT, MUTED
from systems.save_system import load_progress, save_progress
from systems.exp_system import award_exp
from systems.subject_system import (
    load_subject_progress,
    save_subject_progress,
    complete_subject_lesson,
    get_subject_statistics,
    is_lesson_completed
)
from systems.rank_system import (
    get_academic_rank,
    get_unlocked_rank_count,
    get_rank_status,
    RANKS
)

class ProtocolButton(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = PANEL
        self.color = PARCHMENT
        self.font_size = "15sp"
        self.bold = True
        self.size_hint_y  = None
        self.height = dp(48)
        self.halign = "center"
        self.valign = "middle"

class AchievementCard(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        with self.canvas.before:
            Color(*PANEL)
            self.bg_rect = RoundedRectangle(
                radius=[dp(8)]
            )

            self.bind(
                pos=self.update_bg,
                size=self.update_bg
            )
    def update_bg(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size

class ProfileScreen(Screen):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app

        # MAIN PROFILE LAYOUT
        main_layout = BoxLayout(
            orientation="vertical",
            padding=dp(18),
            spacing=dp(10)
        )

        # PROFILE HEADER
        main_layout.add_widget(Label(
            text="[ STUDENT DOSSIER ]",
            color=GOLD,
            font_size="22sp",
            bold=True,
            size_hint_y=None,
            height=dp(50)
        ))

        main_layout.add_widget(Label(
            text="ACADEMIC CENTER",
            color=MUTED,
            font_size="12sp",
            size_hint_y=None,
            height=dp(25)
        ))

        #Scrollable Content 

        scroll = ScrollView(
        do_scroll_x=False,
        bar_width=dp(4)
        )

        self.profile_scroll = scroll

        content = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            padding=dp(12),
            spacing=dp(18)
        )

        content.bind(
            minimum_height=content.setter("height")
        )

        # Student Emblem

        content.add_widget(Label(
            text= "STUDENT RECORD",
            color=GOLD,
            font_size="20sp",
            bold=True,
            size_hint_y=None,
            height=dp(100)
        ))

        # Level
        self.profile_level = Label(
            text="ACADEMIC LEVEL 01",
            color=GOLD,
            font_size="20sp",
            size_hint_y=None,
            height=dp(45)
        )
        content.add_widget(self.profile_level)

        self.profile_rank = Label(
            text="RANK: FRESHMAN",
            color=GOLD,
            font_size="15sp",
            bold=True,
            size_hint_y=None,
            height=dp(30)
        )

        content.add_widget(self.profile_rank)

        # EXPERIENCE
        self.profile_exp = Label(
            text="EXPERIENCE 0 / 100",
            color=PARCHMENT,
            font_size="15sp",
            size_hint_y=None,
            height=dp(35)
        )
        content.add_widget(self.profile_exp)

        self.profile_exp_bar = ProgressBar(
            max=100,
            value=0,
            size_hint_y=None,
            height=dp(12)
        )
        content.add_widget(self.profile_exp_bar)

        # MISSION STATISTICS

        self.profile_mission = Label(
            text="LESSONS COMPLETED: 0 / 5",
            color=PARCHMENT,
            font_size="15sp",
            size_hint_y=None,
            height=dp(45)
        )
        content.add_widget(self.profile_mission)

        content.add_widget(Label(
            text="-- SUBJECT RECORDS --",
            color=GOLD,
            font_size="13sp",
            bold=True,
            size_hint_y=None,
            height=dp(40)
        ))

        self.english_stats = Label(
            text="ENGLISH | LEVEL 01 | EXP 0 / 100",
            color=PARCHMENT,
            font_size="13sp",
            size_hint_y=None,
            height=dp(35)
        )
        content.add_widget(self.english_stats)

        self.english_exp_bar = ProgressBar(
            max=100,
            value=0,
            size_hint_y=None,
            height=dp(10)
        )
        content.add_widget(self.english_exp_bar)

        self.python_stats = Label(
            text="PYTHON | LEVEL 01 | EXP 0 / 100",
            color=PARCHMENT,
            font_size="13sp",
            size_hint_y=None,
            height=dp(35)
        )
        content.add_widget(self.python_stats)

        self.python_exp_bar = ProgressBar(
            max=100,
            value=0,
            size_hint_y=None,
            height=dp(10)
        )
        content.add_widget(self.python_exp_bar)
        
        content.add_widget(Label(
            text="-- ACADEMIC ACHIEVEMENT --",
            color=GOLD,
            font_size="13sp",
            bold=True,
            size_hint_y=None,
            height=dp(50)
        ))

        self.achievement_list = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(10)
        )

        self.achievement_list.bind(
            minimum_height=self.achievement_list.setter("height")
        )

        content.add_widget(self.achievement_list)

        # MIssion archive place

        self.mission_archive = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(10)
        )

        self.mission_archive.bind(
            minimum_height=self.mission_archive.setter("height")
        )

        content.add_widget(Label(
            text="-- LESSON RECORD --",
            color=GOLD,
            font_size="13sp",
            bold=True,
            size_hint_y=None,
            height=dp(35)
        ))

        content.add_widget(self.mission_archive)

        content.add_widget(Widget(
                size_hint_y=None,
                height=dp(30)
                ))
        
        scroll.add_widget(content)
        main_layout.add_widget(scroll)
        
        #Fixed Navigation Button
        
        back_button = ProtocolButton(
            text="BACK TO CENTER"
        )
        
        back_button.bind(
            on_press=self.go_to_dashboard
        )
        
        main_layout.add_widget(back_button)
        
        self.add_widget(main_layout)

    def update_achievements(self):

        self.achievement_list.clear_widgets()

        achievements = [
            ( self.app.mission_index >= 1,
            "First Steps",
            "COMMON",
            "Complete your first learning lesson."),

            ( self.app.mission_index >= len(self.app.mission),
             "Knowledge Seeker",
                "RARE",
                "Complete every available lesson."),

            ( self.app.level >= 2,
             "The New Student",
                "EPIC",
                "Reach Academic Level 2"),

        ]

        for unlocked, achievement, rarity, description in achievements:

             if unlocked:
                 status = "[UNLOCKED]"
                 color = GOLD

             else:
                status = "[LOCKED]"
                color = MUTED

             achievement_card = AchievementCard(
                orientation="vertical",
                padding=dp(12),
                spacing=dp(5),
                size_hint_y=None,
                height=dp(95)
             )

             achievement_card.add_widget(Label(
                 text=f"{status} {achievement}",
                 color=color,
                 font_size="14sp",
                 bold=True,
                 halign="left"
             ))

             achievement_card.add_widget(Label(
                 text=description,
                 color=MUTED,
                 font_size="12sp",
                 halign="left",
                 valign="middle"
             ))

             achievement_card.add_widget(Label(
                 text=f" {rarity}",
                 color=MUTED,
                 font_size="11sp",
                 halign="left"
             ))

             self.achievement_list.add_widget(achievement_card)

    def update_mission_archive(self):
        self.mission_archive.clear_widgets()

        total_lessons = len(self.app.mission)
        completed_count = min(
            max(self.app.mission_index, 0),
            total_lessons
        )

        for index, mission in enumerate(self.app.mission):

            mission_box = BoxLayout(
                orientation="horizontal",
                size_hint_y=None,
                height=dp(65),
                spacing=dp(8),
                padding=[dp(8), dp(5)]
            )

            with mission_box.canvas.before:
                Color(*PANEL)
                mission_bg = RoundedRectangle(
                    pos=mission_box.pos,
                    size=mission_box.size,
                    radius=[dp(8)]
                )
            mission_box.bind(
               pos=lambda instance, value, bg=mission_bg:
               setattr(bg, "pos", value),

               size=lambda instance, value, bg=mission_bg:
               setattr(bg, "size", value)
           )
        
            mission_label = Label(
                text=f"LESSON {index + 1:02d}\n{mission['title']}",
                color=PARCHMENT,
                font_size="11sp",
                bold=True,
                halign="left",
                valign="middle",
                size_hint_x=0.48
            )

            mission_label.bind(
                size=lambda instance, value:
                setattr(instance, "text_size", value)
            )

            if index < completed_count:
                status = "COMPLETED!"
                status_color = GOLD
                button_text = "REVIEW"
                button_disabled = False

            elif index == completed_count:
                status = "CURRENT LESSON"
                status_color = GOLD
                button_text = "START"
                button_disabled = False 

            else:
                status = "LOCKED"
                status_color = MUTED
                button_text = "LOCKED"
                button_disabled = True

            status_label = Label(
                text=status,
                color=status_color,
                font_size="9sp",
                bold=True,
                size_hint_x=0.24,
                halign="center",
                valign="middle"
            )

            action_button = ProtocolButton(
                text=button_text,
                size_hint_x=0.28,
                disabled=button_disabled
            )

            if index < completed_count:
                action_button.bind(
                    on_press=lambda btn, i=index:
                    self.app.start_mission(
                        btn,
                        replay_index=i
                    )
                )

            elif index == completed_count:
                action_button.bind(
                    on_press=self.app.start_mission
                )

            mission_box.add_widget(mission_label)
            mission_box.add_widget(status_label)
            mission_box.add_widget(action_button)

            self.mission_archive.add_widget(mission_box)      

    def go_to_dashboard(self, instance):
     self.manager.current = "dashboard"

class SubjectSelectionScreen(Screen):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(18),
            spacing=dp(14)
        )

        layout.add_widget(Label(
            text="[  SUBJECT DIRECTORY ]",
            color=GOLD,
            font_size="21sp",
            bold=True,
            size_hint_y=None,
            height=dp(55)
        ))

        layout.add_widget(Label(
            text="Select An Academic Subject",
            color=MUTED,
            font_size="12sp",
            size_hint_y=None,
            height=dp(30)
        ))

        self.english_button = ProtocolButton(
            text="English"
        )
        self.english_button.bind(on_press=lambda instance: 
                                 self.app.open_subject("english")
        )

        self.python_button = ProtocolButton(
            text="Python"
        )
        self.python_button.bind( on_press=lambda instance:
                                 self.app.open_subject("python"))

        layout.add_widget(self.english_button)
        layout.add_widget(self.python_button)

        layout.add_widget(Widget())

        back_button = ProtocolButton(text="Back To Center")
        back_button.bind(on_press=lambda instance:
                         setattr(self.manager, "current", "dashboard"))

        layout.add_widget(back_button)
        self.add_widget(layout)

class SubjectPageScreen(Screen):
    def __init__(self, app, **kwargs):
       super().__init__(**kwargs)
       self.app = app
       self.subject = None 

       layout = BoxLayout(
           orientation="vertical",
           padding=dp(18),
           spacing=dp(12)
        )

       self.subject_title = Label(
           text="Subject",
           color=GOLD,
           font_size="22sp",
           bold=True,
           size_hint_y=None,
           height=dp(55)
       )

       self.subject_stats = Label(
        text="Level 01 | EXP 0 / 100",
        color=PARCHMENT,
        font_size="14sp",
        size_hint_y=None,
        height=dp(35)
       )

       self.subject_description = Label(
        text="",
        color=MUTED,
        font_size="13sp",
        size_hint_y=None,
        height=dp(65)
       )

       layout.add_widget(self.subject_title)
       layout.add_widget(self.subject_stats)
       layout.add_widget(self.subject_description)

       layout.add_widget(Label(
           text="-- Course Categories --",
           color=GOLD,
           font_size="13sp",
           size_hint_y=None,
           height=dp(45)
       ))

       lecture_button = ProtocolButton(text="Lecture")
       lecture_button.bind(on_press=lambda instance:
                           self.app.open_subject_lessons("lecture"))

       practical_button = ProtocolButton(text="Practical")
       practical_button.bind(on_press=lambda instance:
       self.app.open_subject_lessons("practical"))

       layout.add_widget(lecture_button)
       layout.add_widget(practical_button)
       layout.add_widget(Widget())

       back_button = ProtocolButton(text="Back To Center")
       back_button.bind(on_press=lambda instance:
                        setattr(self.manager, "current", "subjects"))

       layout.add_widget(back_button)
       self.add_widget(layout)

    def set_subject(self, subject):
        self.subject = subject

        stats = get_subject_statistics(self.app.subject_progress, subject)
        subject_name = subject.capitalize()
        self.subject_title.text = subject_name

        self.subject_stats.text = (
            f"LEVEL {stats['level']:02d} | "
            f"EXP {stats['exp']} / {stats['exp_required']} | "
            f"Completed: {stats['completed_count']}"
        )

        if subject == "english":
            self.subject_description.text = ("Develop your grammar, vocabulary, "
                                             "and reading comprehension!")
        elif subject == "python":
            self.subject_description.text = ("Develop your programming knowledge "
            "and Python problem-solving skills!")

class SubjectLessonListScreen(Screen):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.subject = None
        self.lesson_type = None

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(15),
            spacing=dp(10)
        )

        self.title_label = Label(
            text="Lesson Directory",
            color=GOLD,
            font_size="19sp",
            bold=True,
            size_hint_y=None,
            height=dp(50)
        )
        layout.add_widget(self.title_label)

        scroll = ScrollView(
            do_scroll_x=False,
            bar_width=dp(4)
        )

        self.lesson_list = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(10),
            padding=dp(5)
        )
        self.lesson_list.bind(minimum_height=self.lesson_list.setter("height"))

        scroll.add_widget(self.lesson_list)
        layout.add_widget(scroll)

        back_button = ProtocolButton(text="Back To Center")
        back_button.bind(on_press=lambda instance:
        self.app.open_subject(self.subject))

        layout.add_widget(back_button)
        self.add_widget(layout)

    def set_listing(self, subject, lesson_type):
        self.subject = subject
        self.lesson_type = lesson_type

        self.title_label.text = (f"{subject.upper()} | {lesson_type.upper()}")
        self.lesson_list.clear_widgets()

        lessons = self.app.load_subject_lessons(subject, lesson_type)

        if not lessons:
            self.lesson_list.add_widget(Label(
                text="No Lessons Available",
                color=MUTED,
                size_hint_y=None,
                height=dp(60)
            ))
            return

        for lesson in lessons:
            completed = is_lesson_completed(
                self.app.subject_progress, subject, lesson["id"])

            status = "Review" if completed else "Start"
            button = ProtocolButton(
                text=f"{lesson['title']} | {status}",
                size_hint_y=None,
                height=dp(55)
            )
            button.bind(on_press=lambda instance, data=lesson:
                        self.app.open_subject_lesson(data))

            self.lesson_list.add_widget(button)

class SubjectLessonScreen(Screen):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.lesson = None

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(18),
            spacing=dp(12)
        )

        self.title_label = Label(
            text="LESSON",
            color=GOLD,
            font_size="18sp",
            bold=True,
            size_hint_y=None,
            height=dp(55)
        )

        self.description_label = Label(
            text="",
            color=MUTED,
            font_size="13sp",
            size_hint_y=None,
            height=dp(75)
        )

        self.question_label = Label(
            text="",
            color=PARCHMENT,
            font_size="16sp",
            bold=True,
            size_hint_y=None,
            height=dp(125)
        )

        layout.add_widget(self.title_label)
        layout.add_widget(self.description_label)
        layout.add_widget(self.question_label)

        self.answer_list = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            size_hint_y=None
        )

        self.answer_list.bind(
            minimum_height=self.answer_list.setter("height")
        )

        layout.add_widget(self.answer_list)

        self.status_label = Label(
            text="AWAITING ANSWER",
            color=MUTED,
            font_size="12sp",
            size_hint_y=None,
            height=dp(45)
        )

        layout.add_widget(self.status_label)
        layout.add_widget(Widget())

        back_button = ProtocolButton(
            text="BACK TO LESSONS"
        )

        back_button.bind(
            on_press=lambda instance:
            self.app.back_to_subject_lessons()
        )

        layout.add_widget(back_button)
        self.add_widget(layout)

    def set_lesson(self, lesson):

        self.lesson = lesson

        self.title_label.text = lesson["title"]

        self.description_label.text = lesson.get(
            "description",
            "No description available."
        )

        self.question_label.text = lesson["question"]

        self.status_label.text = "AWAITING ANSWER"

        self.answer_list.clear_widgets()

        for answer in lesson["answers"]:

            button = ProtocolButton(
                text=answer
            )

            button.bind(
                on_press=lambda instance, value=answer:
                self.app.check_subject_lesson_answer(value)
            )

            self.answer_list.add_widget(button)

class RankArchiveScreen(Screen):

    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app

        #MAIN LAYOUT BOSS
        main_layout = BoxLayout(
            orientation="vertical",
            padding=dp(18),
            spacing=dp(10)
        )

        #Header nya
        main_layout.add_widget(Label(
             text="[ ACADEMIC RANK ]",
             color=GOLD,
             font_size="12sp",
             bold=True,
             size_hint_y=None,
             height=dp(50)
         ))

        main_layout.add_widget(Label(
            text="YOUR ACADEMIC JOURNEY",
            color=MUTED,
            font_size="12sp",
            size_hint_y=None,
            height=dp(25)
        ))

        self.rank_count_label = Label(
            text="RANKS UNLOCKED: 0 / 5",
            color=GOLD,
            font_size="13sp",
            bold=True,
            size_hint_y=None,
            height=dp(30)
        )

        main_layout.add_widget(self.rank_count_label)

        #Scrollable rank content yeyyy

        scroll = ScrollView(
            do_scroll_x=False,
            bar_width=dp(4)
        )

        self.rank_scroll = scroll

        self.rank_list = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            padding=dp(12),
            spacing=dp(15)
        )

        self.rank_list.bind(
            minimum_height=self.rank_list.setter("height")
        )

        scroll.add_widget(self.rank_list)
        main_layout.add_widget(scroll)

        #Going back button
        back_button = ProtocolButton(
            text="BACK"
        )

        back_button.bind(
            on_press=self.go_to_dashboard
        )

        main_layout.add_widget(back_button)
        self.add_widget(main_layout)

    def update_ranks(self):

        self.rank_list.clear_widgets()

        unlocked_count = get_unlocked_rank_count(self.app.level)

        self.rank_count_label.text = (
            f"RANKS UNLOCKED: {unlocked_count} / {len(RANKS)}"
        )

        for rank_name, min_level, max_level in RANKS:
            status = get_rank_status(
                self.app.level,
                min_level,
                max_level
            )
            
            if status == "CURRENT":
                status_text = "CURRENT RANK"
                color = GOLD

            elif status == "UNLOCKED":
                status_text = "UNLOCKED"
                color = PARCHMENT

            else:
                status_text = "LOCKED"
                color = MUTED

            rank_card = AchievementCard(
                orientation="vertical",
                padding=dp(15),
                spacing=dp(8),
                size_hint_y=None,
                height=dp(115)
            )

            rank_card.add_widget(Label(
                text=rank_name,
                color=GOLD,
                font_size="16sp",
                bold=True
            ))

            rank_card.add_widget(Label(
                text=f"LEVEL {min_level:02d} - {max_level:02d}",
                color=MUTED,
                font_size="12sp"
            ))

            rank_card.add_widget(Label(
                text=status_text,
                color=MUTED,
                font_size="12sp",
                bold=True
            ))

            self.rank_list.add_widget(rank_card)

    def go_to_dashboard(self, instance):
        self.manager.current = "dashboard"

class StudentProtocol(App):
    def load_progress(self):
        load_progress(self)

    def save_progress(self):
        save_progress(self)

    def build(self):
        Window.clearcolor = BG
        Window.size = (430, 760)
        self.screen_manager = ScreenManager ()

        self.exp = 0
        self.level  = 1
        self.mission_index = 0
        self.load_progress()
        self.is_replay = False

        #MISSION DATABASE

        self.mission = [
            {
                "id": "PY-L001",
                "title": "PROGRAMMING FUNDAMENTALS",
                "subject": "python",
                "lesson_type": "lecture",
                "question": "Which language is used to build this prototype?",
                "answers": ["Python", "HTML", "SQL"],
                "correct": "Python"
            },

            {
                "id": "GEN-L001",
                "title": "WEB DEVELOPMENT",
                "subject": None,
                "lesson_type": "lecture",
                "question": "Which language is used to style web pages?",
                "answers": ["CSS", "HTML", "SQL"],
                "correct": "CSS"
            },

            { 
                "id": "GEN-002",
                "title": "DATABASE FUNDAMENTALS",
                "subject": None,
                "lesson_type": "lecture",
                "question": "Which language is commonly used to query databases?",
                "answers": ["CSS", "Kotlin", "SQL"],
                "correct": "SQL"
            },


            {
                "id": "PY-L002",
                "title": "PYTHON FUNDAMENTALS II",
                "subject": "python",
                "lesson_type": "lecture",
                "question": "Which keyword is used to define a function in Python?",
                "answers": [
                    "def",
                    "class",
                    "import"
                ],
                "correct": "def"
            },


            {
                "id": "PY-L003",
                "title": "PYTHON DATA TYPES",
                "subject": "python",
                "lesson_type": "lecture",
                "question": "Which data type is used to store True or False values in Python?",
                "answers": [
                    "String",
                    "Boolean",
                    "Integer"
                ],
                "correct": "Boolean"
            },
            {
                "id": "EN-L001",
                "title": "ENGLISH GRAMMAR I",
                "subject": "english",
                "lesson_type": "lecture",
                "question": "Which sentence uses the correct present simple form?",
                "answers": [
                    "She go to school.",
                    "She goes to school.",
                    "She going to school."
                ],
                "correct": "She goes to school."
            },
            {
                "id": "EN-L002",
                "title": "ENGLISH VOCABULARY I",
                "subject": "english",
                "lesson_type": "lecture",
                "question": "What is the closest meaning of the word 'abundant'?",
                "answers": [
                    "Scarce",
                    "Plentiful",
                    "Fragile"
                ],
                "correct": "Plentiful"
            },
            {
                "id": "EN-P001",
                "title": "ENGLISH GRAMMAR PRACTICE",
                "subject": "english",
                "lesson_type": "practical",
                "question": "Complete the sentence: 'If I ___ enough time, I would learn another language.'",
                "answers": [
                    "have",
                    "had",
                    "having"
                ],
                "correct": "had"
            },
            {
                "id": "EN-P002",
                "title": "ENGLISH READING PRACTICE",
                "subject": "english",
                "lesson_type": "practical",
                "question": "Read: 'Despite the heavy rain, the students continued their journey.' What does 'despite' express?",
                "answers": [
                    "A contrast",
                    "A cause",
                    "A conclusion"
                ],
                "correct": "A contrast"
            }
        ]

        self.subject_progress = load_subject_progress()
        self.sync_subject_progress()


        root = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(6)
        )

        root.add_widget(Label(
            text="[ THE STUDENT  PROTOCOL ]",
            color=GOLD,
            font_size="22sp",
            bold=True,
            size_hint_y=None,
            height=dp(52),
        ))

        root.add_widget(Label(
            text="ACADEMIC CENTER",
            color=MUTED,
            font_size="12sp",
            size_hint_y=None,
            height=dp(25),
        ))

        root.add_widget(Widget(
            size_hint_y=None, 
            height=dp(5)
            ))

        root.add_widget(Label(
            text="STUDENT PROFILE",
            color=PARCHMENT,
            font_size="17sp",
            bold=True,
            size_hint_y=None,
            height=dp(32),
        ))

        self.level_label  =  Label(
            text="ACADEMIC LEVEL 01",
            color=GOLD,
            font_size="19sp",
            bold=True,
            size_hint_y=None,
            height=dp(35),
        )

        root.add_widget(self.level_label)

        self.rank_label = Label(
            text="RANK: FRESHMAN",
            color=PARCHMENT,
            font_size="14sp",
            bold=True,
            size_hint_y=None,
            height=dp(26)
        )

        root.add_widget(self.rank_label)

        self.exp_label  = Label(
            text="EXPERIENCE 0 / 100",
            color=PARCHMENT,
            size_hint_y=None,
            height=dp(28),
        )
        root.add_widget(self.exp_label)

        self.exp_bar = ProgressBar(
            max=100,
            value=0,
            size_hint_y=None,
            height=dp(12),
        )
        root.add_widget(self.exp_bar)

        root.add_widget(Widget(
            size_hint_y=None, 
            height=dp(8)
            ))

        root.add_widget(Label(
            text="ACADEMIC CURRICULUM",
            color=PARCHMENT,
            font_size="18sp",
            bold=True,
            size_hint_y=None,
            height=dp(36)
        ))

        self.mission_label = Label(
            text="LESSON 01 | KNOWLEDGE CHECK",
            color=GOLD,
            font_size="14sp",
            size_hint_y=None,
            height=dp(30)
        )
        root.add_widget(self.mission_label)

        self.mission_progress_label = Label(
            text="LESSONS COMPLETED: 0/5",
            color=PARCHMENT,
            font_size="13sp",
            size_hint_y=None,
            height=dp(28)        
            )

        root.add_widget(self.mission_progress_label)

        self.mission_progress_bar = ProgressBar(
            max=len(self.mission),
            value=0,
            size_hint_y=None,
            height=dp(10)
        )

        root.add_widget(self.mission_progress_bar)

        self.mission_button =ProtocolButton(
            text="Start Lesson",
        )

        self.mission_button.bind(on_press=self.start_mission)
        root.add_widget(self.mission_button)

        profile_button = ProtocolButton(
            text="Student Profile"
        )

        profile_button.bind(
            on_press=self.open_profile
        )

        root.add_widget(profile_button)

        subject_button = ProtocolButton(text="Subject Center")
        subject_button.bind(on_press=self.open_subject_center)
        root.add_widget(subject_button)

        rank_button = ProtocolButton(
            text="Academic Ranks"
        )

        rank_button.bind(
            on_press=self.open_rank_archive
        )

        root.add_widget(rank_button)

        root.add_widget(Widget())

        self.status_label = Label(
            text="System Ready. Awaiting Student Input..",
            color=MUTED,
            font_size="12sp",
            size_hint_y=None,
            height=dp(36),
            halign="center",
            valign="middle",
        )
        root.add_widget(self.status_label)

        # Restore Dashboard
        self.refresh_dashboard_display()

        if self.mission_index < len(self.mission):
            next_number = self.mission_index + 1
            self.mission_label.text = (
                f"LESSON {next_number:02d} | KNOWLEDGE CHECK"
            )
        else:
            self.mission_label.text = "ALL LESSONS COMPLETED!"
            self.mission_button.text = "LESSONS COMPLETED!"
            self.mission_button.disabled = True
            self.status_label.text = "ACADEMIC STATUS: COMPLETED!"

        # Dashboard Screen

        dashboard_screen = Screen(name="dashboard")
        dashboard_screen.add_widget(root)

        self.screen_manager.add_widget(dashboard_screen)

        #Profile Screen
        self.profile_screen = ProfileScreen(
            self, name="profile"
        )

        self.screen_manager.add_widget(self.profile_screen)

        #Rank Archive Screen
        self.rank_archive_screen = RankArchiveScreen(
            self, name="rank_archive"
        )

        self.screen_manager.add_widget(self.rank_archive_screen)

        self.subject_selection_screen = SubjectSelectionScreen(self, name="subjects")
        self.screen_manager.add_widget(self.subject_selection_screen)

        self.subject_page_screen = SubjectPageScreen(self, name="subject_page")
        self.screen_manager.add_widget(self.subject_page_screen)

        self.subject_lesson_list_screen = SubjectLessonListScreen(self, name="subject_lessons")
        self.screen_manager.add_widget(self.subject_lesson_list_screen)

        self.subject_lesson_screen = SubjectLessonScreen(self, name="subject_lesson")
        self.screen_manager.add_widget(self.subject_lesson_screen)

        return self.screen_manager

    def load_subject_lessons(self, subject, lesson_type):
        file_path = (Path(__file__).resolve().parent / "data" / f"{subject}_lessons.json")

        if not file_path.exists():
            return []
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (json.JSONDecodeError, OSError):
            return []

        lesson_types = data.get("lesson_types", {})

        if not isinstance(lesson_types, dict):
            return []
        
        lessons = lesson_types.get(lesson_type, [])

        if not isinstance(lessons, list):
            return []

        return [
            lesson for lesson in lessons
            if isinstance(lesson, dict) and all(
                key in lesson for key in ("id", "title", "question", "answers", "correct")
            )
        ]

    def refresh_dashboard_display(self):
        total_lessons = len(self.mission)
        completed_lessons = min(self.mission_index, total_lessons)

        #Academic infor
        self.level_label.text = (
            f"ACADEMIC LEVEL {self.level:02d}"
        )

        self.rank_label.text = (
            f"RANK: {self.get_academic_rank()}"
        )

        #EXP infor
        self.exp_label.text = (
            f"EXPERIENCE {self.exp} / 100"
        )

        self.exp_bar.value = self.exp

        #Lesson progress cuy
        self.mission_progress_label.text = (
            f"LESSONS COMPLETED: "
            f"{completed_lessons} / {total_lessons}"
        )

        self.mission_progress_bar.max = total_lessons
        self.mission_progress_bar.value = completed_lessons 

    def refresh_profile_display(self):
        profile = self.profile_screen
        profile.profile_level.text = (
            f"ACADEMIC LEVEL {self.level:02d}"
        )
        profile.profile_rank.text = (
            f"RANK: {self.get_academic_rank()}"
        )
        profile.profile_exp.text = (
            f"EXPERIENCE {self.exp} / 100"
        )

        profile.profile_exp_bar.value = self.exp

        profile.profile_mission.text = (
            f"LESSONS COMPLETED: "
            f"{self.mission_index} / {len(self.mission)}"
        )

        english = self.get_subject_statistics("english")
        python = self.get_subject_statistics("python")

        profile.english_stats.text = (
            f"ENGLISH | LEVEL {english['level']:02d} | "
            f"EXP {english['exp']} / 100 | "
            f"LESSONS {english['completed_count']}"
        )

        profile.english_exp_bar.value = english["exp"]

        profile.python_stats.text = (
            f"PYTHON | LEVEL {python['level']:02d} | "
            f"EXP {python['exp']} / 100 | "
            f"LESSONS {python['completed_count']}"
        )

        profile.python_exp_bar.value = python["exp"]

        profile.update_achievements()
        profile.update_mission_archive()

    def open_profile(self, instance):
       self.refresh_profile_display()
       self.profile_screen.profile_scroll.scroll_y = 1
       self.screen_manager.current = "profile"

    def open_rank_archive(self, instance):

        self.rank_archive_screen.update_ranks()
        self.screen_manager.current = "rank_archive"

    def start_mission(self, instance, replay_index=None):

        # Determine if this is a replay
        is_replay = replay_index is not None

        if is_replay:
            mission = self.mission[replay_index]

        else:
            if self.mission_index >= len(self.mission):
             return

        
            mission = self.mission[self.mission_index]

        
        content  = BoxLayout(
        orientation="vertical",
        padding=dp(18),
        spacing=dp(14),
    )

        #QUESTION YALL

        question_label = (Label(
        text=mission["question"],
        color=PARCHMENT,
        font_size="17sp",
        bold=True,
        size_hint_y=None,
        height=dp(130),
        halign="center",
        valign="middle",
    ))

        question_label.bind(
            size=lambda instance, value:
            setattr(instance, "text_size",value)
        )

        content.add_widget(question_label)

        popup = Popup(
            title=mission["title"] + (
                "  |  REPLAY" if is_replay else ""
            ),
            content=content,
            size_hint=(0.88, 0.62),
            separator_color=GOLD,
            background_color=PANEL,
            auto_dismiss=False
        )

        for answer in mission["answers"]:

            button =  ProtocolButton(text=answer)
            
            button.bind(
                on_press=lambda btn, a=answer, m=mission, p=popup, r=is_replay:
                self.check_answer(
                    a,
                    m["correct"],
                    p,
                    r 
                    )
            )

            content.add_widget(button)
       
        popup.open()

    def check_answer(self, answer, correct_answer, popup, is_replay=False):
        
        popup.dismiss()
        
        previously_unlocked = self.get_unlocked_achivements()

        if answer == correct_answer:

            if is_replay:
                self.status_label.text = "LESSON REVIEW COMPLETED. NO EXP GAINED"
            else:
               old_rank = self.get_academic_rank()

               current_lesson = self.mission[self.mission_index]
               lesson_id = current_lesson.get("id")
               subject = current_lesson.get("subject")
               old_level, new_level = award_exp(self, 20)

               if subject and lesson_id:
                   complete_subject_lesson(
                       self.subject_progress,
                       subject,
                       lesson_id
                   )

               self.mission_index += 1
               self.save_progress()

               new_rank = self.get_academic_rank()

               if new_level > old_level:
                    if new_rank != old_rank:
                        self.show_rank_up_popup(new_rank)
                    else:
                        self.show_level_up_popup()

               if self.mission_index < len(self.mission):
                    next_number = self.mission_index + 1

                    self.mission_label.text = (
                        f"LESSON {next_number:02d} | KNOWLEDGE CHECK"
                    )

                    self.mission_button.text = "START LESSON"
                    self.mission_button.disabled = False
                    self.status_label.text = "CORRECT ANSWER. KNOWLEDGE ACQUIRED"

               else:
                   self.mission_label.text = "All Lessons Completed!"
                   self.mission_button.text = "Lessons Completed!"
                   self.mission_button.disabled = True
                   self.status_label.text = "Academic Record: All Lessons Completed"
                   
        else:
            if is_replay:
                self.status_label.text = (
                    "INCORRECT REVIEW ANSWER."
                )
            else:
                self.status_label.text = "INCORRECT ANSWER. TRY AGAIN?"

        #Update Dashboard - renew again 
        self.refresh_dashboard_display()
        self.refresh_profile_display()

        self.status_label.text = (
            "Academic Record: All Lessons Completed"
        )
    
        newly_unlocked = (
            self.get_unlocked_achivements()
            - previously_unlocked
        )

        if newly_unlocked:
            self.show_achivements_popup(
                sorted(newly_unlocked)
            )

    def show_level_up_popup(self):


        content = BoxLayout(
            orientation="vertical",
            spacing=dp(15),
            padding=dp(20)
        )

        title = Label(
            text="ACADEMIC RECORD UPDATED",
            color=GOLD,
            font_size="20sp",
            bold=True
        )

        level_text = Label(
            text=f"YOU HAVE REACHED LEVEL {self.level:02d}!",
            color=PARCHMENT,
            font_size="16sp"
        )

        message = (
            "ACADEMIC RECORD UPDATE\n\n"
            "Your academic experience has increased.\n"
            "A new level has been achieved."
        )

        close_button = ProtocolButton(
            text="CONTINUE"
        )

        content.add_widget(title)
        content.add_widget(level_text)
        content.add_widget(message)
        content.add_widget(close_button)

        popup = Popup(
            title="",
            content=content,
            size_hint=(None, None),
            size=(dp(340), dp(280)),
            background_color=BG,
            separator_height=0
        )

        close_button.bind(on_press=popup.dismiss)

        popup.open()

    def show_rank_up_popup(self, new_rank):
        content = BoxLayout(
            orientation="vertical",
            padding=dp(20),
            spacing=dp(15)
        )

        content.add_widget(Label(
            text="ACADEMIC PROMOTION!",
            color=GOLD,
            font_size="13sp",
            bold=True
        ))

        content.add_widget(Label(
            text="NEW RANK ACHIEVED!",
            color=PARCHMENT,
            font_size="20sp",
            bold=True
        ))

        content.add_widget(Label(
            text=new_rank,
            color=GOLD,
            font_size="18sp",
            bold=True
        ))

        content.add_widget(Label(
            text="Your academic journey continues..",
            color=MUTED,
            font_size="12sp"
        ))

        message = (
            f"ACADEMIC PROMOTION CONFIRMED\n\n"
            f"Your new academic rank is:\n"
            f"{new_rank}\n\n"
            "Your academic record has been updated."
        )

        close_button = ProtocolButton(
            text="CONTINUE"
        )

        content.add_widget(close_button)

        popup = Popup(
            title="ACADEMIC PROMOTION",
            content=content,
            size_hint=(0.85, 0.55),
            auto_dismiss=False
        )

        close_button.bind(
            on_press=popup.dismiss
        )

        popup.open()
            
    def get_unlocked_achivements(self):
        unlocked = set()

        if self.mission_index >= 1:
            unlocked.add("FIRST STEPS")

        if self.mission_index >= len(self.mission):
            unlocked.add("KNOWLEDGE SEEKER")

        if self.level >= 2:
            unlocked.add("THE NEW STUDENT")

        return unlocked

    def show_achivements_popup(self, new_achivements):

        description = {
            "FIRST STEPS": "Complete your first learning lesson.",
            "KNOWLEDGE SEEKER": "Complete every available lesson.",
            "THE NEW STUDENT": "Reach Level 2."
        }

        message = (
            "New academic achievement unlocked\n\n"
            + "\n\n".join(
                f"★ {name}" for name in new_achivements
            )
        )

        popup = Popup(
            title="ACADEMIC ACHIEVEMENT",
            content=Label(
                text=message,
                color=PARCHMENT,
                halign="center",
                valign="middle"
            ),
            size_hint=(None, None),
            size=(dp(340), dp(250)),
            background_color=PANEL,
            separator_color=GOLD
        )

        popup.open()

    def get_academic_rank(self):
        return get_academic_rank(self.level)

    def show_notification(self, title, message):

        content = BoxLayout(
            orientation="vertical",
            padding=dp(18),
            spacing=dp(14)
        )

        message_label = Label(
            text=message,
            color=PARCHMENT,
            font_size="15sp",
            halign="center",
            valign="middle"
        )

        message_label.bind(
            size=lambda instance, value:
            setattr(instance, "text_size", value)
        )

        content.add_widget(message_label)

        close_button = ProtocolButton(
            text="Acknowlegde"
        )

        content.add_widget(close_button)

        popup = Popup(
            title=title,
            content=content,
            size_hint=(0.85, 0.42),
            background_color=PANEL,
            separator_color=GOLD,
            auto_dismiss =False
        )

        close_button.bind(on_press=lambda instance: popup.dismiss())
        
        popup.open()

    def sync_subject_progress(self):
        for lesson in self.mission[:self.mission_index]:

            subject = lesson.get("subject")
            lesson_id = lesson.get("id")

            if subject and lesson_id:
                complete_subject_lesson(
                    self.subject_progress,
                    subject,
                    lesson_id
                )

            save_subject_progress(self.subject_progress)

    def get_subject_statistics(self, subject):
        return get_subject_statistics(
            self.subject_progress,
            subject
        )

    def get_all_subject_statistics(self):
        return {
            "english": self.get_subject_statistics("english"),
            "python": self.get_subject_statistics("python")
        }

    def open_subject_center(self, instance):
        self.screen_manager.current = "subjects"
    
    def open_subject(self, subject):
        if subject not in ("english", "python"):
            return
        
        self.active_subject = subject
        self.subject_page_screen.set_subject(subject)
        self.screen_manager.current = "subject_page"

    def open_subject_lessons(self, lesson_type):
        if lesson_type not in ("lecture", "practical"):
            return

        if not hasattr(self, "active_subject"):
            return
        
        self.active_lesson_type = lesson_type
        self.subject_lesson_list_screen.set_listing(self.active_subject, lesson_type)
        self.screen_manager.current = "subject_lessons"

    def open_subject_lesson(self, lesson):
        self.active_subject_lesson = lesson
        self.subject_lesson_screen.set_lesson(lesson)
        self.screen_manager.current = "subject_lesson"

    def back_to_subject_lessons(self):
        self.open_subject_lessons(self.active_lesson_type)

    def check_subject_lesson_answer(self, answer):
        lesson = self.active_subject_lesson
        subject = self.active_subject

        if answer != lesson["correct"]:
            self.subject_lesson_screen.status_label.text = (
                "Incorrect."
            )
            return

        already_completed = is_lesson_completed(
            self.subject_progress, subject, lesson["id"]
            )

        if already_completed:
            self.subject_lesson_screen.status_label.text = ("Review completed.")
            return

        complete_subject_lesson(
            self.subject_progress, subject, lesson["id"]
        )

        old_level, new_level = award_exp(self, 20)
        self.save_progress()

        self.subject_lesson_screen.status_label.text = ("Lesson completed!\n" "+20 Subject EXP\n" "+20 Academic EXP")
        self.subject_page_screen.set_subject(subject)

        self.refresh_dashboard_display()
        self.refresh_profile_display()

        if new_level > old_level:
            self.show_level_up_popup()

if __name__ == "__main__":
    StudentProtocol().run()
