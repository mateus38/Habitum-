from kivymd.app import MDApp
from kivy.lang import Builder
from kivymd.uix.button import MDFlatButton, MDTextButton, MDRaisedButton
from kivymd.uix.list import OneLineListItem
from kivymd.uix.screen import Screen
from kivy.uix.screenmanager import ScreenManager
from kivymd.uix.dialog import MDDialog
from datetime import datetime
from kivymd.uix.textfield import MDTextField
from kivymd.uix.boxlayout import MDBoxLayout

class LoginScreen(Screen):
    pass

class ForgotPasswordScreen(Screen):
    pass

class SignUpScreen(Screen):
    pass

class MainScreen(Screen):
    pass
from helper import kv_string

habits = ('Running','Gym', 'Meditation', 'Reading', 'Cycling')
list_helper = """
Screen:
    ScrollView:
        MDList
            id: container

"""
class HabitApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.habits = []
        self.data_table = None
        self.dialog = None
        self.selected_habit = None

        self.habit_list = [
            "Running"
            "Gym"
            "Cycling"
            "Reading"
            "Walking"
            "Meditation"
        ]


    def build(self):
        self.dialog = None
        return Builder.load_string(kv_string)



    def change_screen(self, screen_name):
        self.root.current = screen_name


    def send_recovery_email(self):
        email = self.root.get_screen('forgot_password').ids.email_field.text.strip()

        if not email or "@" not in email:
            text = "Please enter a valid email address."
        else:
            text = "If this email is registered, a recovery link has been sent."

        if not self.dialog:
            self.dialog = MDDialog(
                title="Password Recovery",
                text=text,
                size_hint=(0.7, 1),
                buttons=[
                    MDFlatButton(text="OK", on_release=self.close_dialog)
                ],
            )
        else:
            self.dialog.text = text

        self.dialog.open()

    def close_dialog(self, *args):
        if self.dialog:
            self.dialog.dismiss()
            self.dialog = None

    def navigation_draw(self):
        print("Navigation")

    def show_data(self, obj):

        close_button = MDFlatButton(text='Close', on_release=self.close_dialog)
        self.dialog = MDDialog(title='Recovery Information', text='This page recovers your account. For recovery enter the account email and enter the OTP (One Time Password)', size_hint=(0.7,1), buttons=close_button )
        self.dialog.open()

    def close_dialog(self,obj):
       self.dialog.dismiss()

    def get_current_date(self):
        return datetime.now().strftime("%Y-%m-%d")

    def add_habit(self):

        if not self.dialog:
            content = MDBoxLayout(
                orientation="vertical",
                spacing="12dp",
                size_hint_y=None,
                height="120dp"
            )
            i = 0

            while i < len(habits):
                items = OneLineListItem(text=habits[i])
                i += 1
                content.add_widget(items)
                break



            self.dialog = MDDialog(
                title="Add a New Habit",
                type="custom",
                content_cls=content,
                buttons=[
                    MDFlatButton(
                        text="CANCEL",
                        theme_text_color="Custom",
                        text_color=self.theme_cls.primary_color,
                        on_release=self.close_dialog
                    ),
                    MDRaisedButton(
                        text="ADD",
                        on_release=self.save_habit
                    ),
                ],
            )

        self.dialog.open()

    def save_habit(self, *args):
        habit_name = self.habit_name_field.text.strip()

        if habit_name:
            new_habit = {
                'name': habit_name,
                'streak': 0,
                'last_done': 'Never',
                'status': 'Not Done',
                'created_date': self.get_current_date()
                }

            self.habits.append(new_habit)
            self.update_data_table()
            self.close_dialog()

            self.habit_name_field.text = ""
        else:
            pass



HabitApp().run()

