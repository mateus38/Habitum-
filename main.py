from logging import disable
import json
import os


from kivymd.app import MDApp
from kivy.lang import Builder
from kivymd.uix.button import MDFlatButton, MDTextButton, MDRaisedButton, MDIconButton
from kivymd.uix.datatables import MDDataTable
from kivymd.uix.list import OneLineListItem, MDList, TwoLineListItem
from kivymd.uix.screen import Screen
from kivy.uix.screenmanager import ScreenManager
import lmdb
from kivymd.uix.dialog import MDDialog
from datetime import datetime
import sqlite3
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.textfield import MDTextField
from kivymd.uix.boxlayout import MDBoxLayout
from kivy.metrics import dp
from kivymd.uix.label import MDLabel
from kivymd.uix.pickers import MDDatePicker
from kivymd.color_definitions import colors
from kivy.clock import Clock

class LoginScreen(Screen):
    pass

class ForgotPasswordScreen(Screen):
    pass

class SignUpScreen(Screen):
    pass

class MainScreen(Screen):
    pass
from helper import kv_string

habits = ('Running','Gym','Studying', 'Meditation', 'Reading', 'Cycling', )
list_helper = """
Screen:
    ScrollView:
        MDList
            id: container

"""


class LMDBManager:

    def __init__(self, db_path="gym_tracker.db"):
        self.db_path = db_path
        self.init_database()

    def init_database(self):
        try:
            self.env = lmdb.open(
                self.db_path,
                map_size=50 * 1024 * 1024,
                max_dbs=5,
                sync=True
            )

            with self.env.begin(write=True) as txn:
                self.exercises_db = self.env.open_db(b'exercises', txn=txn)
                self.habits_db = self.env.open_db(b'habits', txn=txn)
                self.counters_db = self.env.open_db(b'counters', txn=txn)

                if not txn.get(b'exercise_counter', db=self.counters_db):
                    txn.put(b'exercise_counter', b'0', db=self.counters_db)

            print("LMDB database initialized successfully")
        except Exception as e:
            print(f"Error initializing LMDB: {e}")

    def _get_next_exercise_id(self):
        with self.env.begin(write=True) as txn:
            current_id = int(txn.get(b'exercise_counter', db=self.counters_db) or b'0')
            next_id = current_id + 1
            txn.put(b'exercise_counter', str(next_id).encode(), db=self.counters_db)
            return next_id

    def save_exercise(self, habit_name, exercise_name, sets, reps, weight, notes=""):
        try:
            exercise_id = self._get_next_exercise_id()
            current_date = datetime.now().strftime("%Y-%m-%d")

            exercise_data = {
                'id': exercise_id,
                'habit_name': habit_name,
                'exercise_name': exercise_name,
                'sets': sets,
                'reps': reps,
                'weight': weight,
                'notes': notes,
                'date_recorded': current_date,
                'created_at': datetime.now().isoformat()
            }

            with self.env.begin(write=True) as txn:
                key = f"exercise_{exercise_id}".encode()
                value = json.dumps(exercise_data).encode()
                txn.put(key, value, db=self.exercises_db)

            print(f"Exercise saved with ID: {exercise_id}")
            return True
        except Exception as e:
            print(f"Error saving exercise: {e}")
            return False

    def get_exercise_history(self, habit_name, limit=20):
        try:
            exercises = []
            with self.env.begin() as txn:
                cursor = txn.cursor(db=self.exercises_db)
                for key, value in cursor:
                    exercise_data = json.loads(value.decode())
                    if exercise_data['habit_name'] == habit_name:
                        exercises.append(exercise_data)

            exercises.sort(key=lambda x: x['created_at'], reverse=True)
            return exercises[:limit]
        except Exception as e:
            print(f"Error getting exercise history: {e}")
            return []

    def get_exercises_by_date(self, date):
        try:
            exercises = []
            with self.env.begin() as txn:
                cursor = txn.cursor(db=self.exercises_db)
                for key, value in cursor:
                    exercise_data = json.loads(value.decode())
                    if exercise_data['date_recorded'] == date:
                        exercises.append(exercise_data)

            exercises.sort(key=lambda x: x['created_at'])
            return exercises
        except Exception as e:
            print(f"Error getting exercises by date: {e}")
            return []

    def get_grouped_activities(self):
        try:
            grouped = {}
            with self.env.begin() as txn:
                cursor = txn.cursor(db=self.exercises_db)
                for key, value in cursor:
                    exercise_data = json.loads(value.decode())
                    habit = exercise_data['habit_name']
                    date = exercise_data['date_recorded']

                    grouped.setdefault(habit, {})
                    grouped[habit].setdefault(date, [])
                    grouped[habit][date].append(exercise_data)

            for habit, dates in grouped.items():
                for date, exercises in dates.items():
                    exercises.sort(key=lambda x: x['created_at'])

            return grouped
        except Exception as e:
            print(f"Error grouping activities: {e}")
            return {}

    def delete_exercise(self, exercise_id):
        try:
            with self.env.begin(write=True) as txn:
                key = f"exercise_{exercise_id}".encode()
                if txn.delete(key, db=self.exercises_db):
                    print(f"Exercise {exercise_id} deleted successfully")
                    return True
                else:
                    print(f"Exercise {exercise_id} not found")
                    return False
        except Exception as e:
            print(f"Error deleting exercise: {e}")
            return False

    def get_all_exercises(self):
        try:
            exercises = []
            with self.env.begin() as txn:
                cursor = txn.cursor(db=self.exercises_db)
                for key, value in cursor:
                    exercise_data = json.loads(value.decode())
                    exercises.append(exercise_data)

            exercises.sort(key=lambda x: (x['date_recorded'], x['created_at']), reverse=True)
            return exercises
        except Exception as e:
            print(f"Error getting all exercises: {e}")
            return []

    def cleanup(self):
        if hasattr(self, 'env'):
            self.env.close()

    def get_dates_with_activities(self):
        try:
            dates = set()
            with self.env.begin() as txn:
                cursor = txn.cursor(db=self.exercises_db)
                for key, value in cursor:
                    exercise_data = json.loads(value.decode())
                    date_str = exercise_data['date_recorded']
                    dates.add(datetime.strptime(date_str, "%Y-%m-%d").date())
            return list(dates)
        except Exception as e:
            print(f"Error getting dates with activities: {e}")
            return []


class HabitApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.habits = []
        self.data_table = None
        self.dialog = None
        self.selected_habit = None
        self.current_gym_habit_index = None
        self.exercise_dialog = None
        self.selected_date = datetime.now().date()
        self.highlighted_dates = []





        self.db = LMDBManager()

        self.habit_list = [
            "Running",
            "Gym",
            "Cycling",
            "Reading",
            "Walking",
            "Meditation",
            "Studying"
        ]


    def build(self):
        self.dialog = None
        return Builder.load_string(kv_string)


    def on_start(self):
        self.create_data_table()
        self.update_activities_tab()

    def on_tab_switch(self, instance_tabs, instance_tab, instance_tab_label, tab_text):
        if instance_tab.name == "activities_tab":
            self.update_activities_tab()

    def highlight_dates_manually(self, date_dialog, *args):
        try:
            calendar_layout = date_dialog._calendar_layout

            current_year = date_dialog.year
            current_month = date_dialog.month

            for week in calendar_layout.children:
                for day_widget in week.children:
                    if hasattr(day_widget, 'text') and day_widget.text.isdigit():
                        day = int(day_widget.text)
                        date_to_check = datetime(current_year, current_month, day).date()

                        if date_to_check in self.highlighted_dates:
                            day_widget.md_bg_color = colors['Green']['500']
                            day_widget.text_color = [1, 1, 1, 1]
                        else:
                            day_widget.md_bg_color = [0, 0, 0, 0]
                            day_widget.text_color = [0, 0, 0, 1]
        except Exception as e:
            print(f"Error during manual date highlighting: {e}")

    def show_calendar(self, *args):
        self.highlighted_dates = self.db.get_dates_with_activities()

        date_dialog = MDDatePicker()
        Clock.schedule_once(lambda dt: self.highlight_dates_manually(date_dialog), 0.2)

        date_dialog.bind(on_save=self.on_calendar_save)
        date_dialog.open()

    def on_calendar_save(self, instance, date_obj, date_range):
        self.selected_date = date_obj
        self.update_activities_tab(date_obj)
    def on_stop(self):
        if hasattr(self, 'db'):
            self.db.cleanup()

    def change_screen(self, screen_name):
        self.root.current = screen_name

    def update_activities_tab(self, date=None):

        try:
            activities_list = self.root.get_screen("main").ids.activities_list
            date_label = self.root.get_screen("main").ids.selected_date_label
            activities_list.clear_widgets()

            if not date:
                date = self.selected_date

            date_label.text = date.strftime("Activities for %A, %B %d, %Y")
            date_label.theme_text_color = 'Primary'
            exercises = self.db.get_exercises_by_date(date.strftime("%Y-%m-%d"))

            if not exercises:
                no_activities_item = TwoLineListItem(
                    text="No activities recorded",
                    secondary_text=f"on {date.strftime('%B %d, %Y')}",
                    theme_text_color="Secondary"
                )
                activities_list.add_widget(no_activities_item)
                return

            for exercise in exercises:
                primary_text = exercise['exercise_name']
                secondary_text = ""
                if exercise['habit_name'] == 'Gym':
                    secondary_text = f"{exercise['sets']} sets × {exercise['reps']} reps @ {exercise['weight']} kg"
                else:
                    secondary_text = exercise.get('notes', '')

                item = TwoLineListItem(
                    text=primary_text,
                    secondary_text=secondary_text,
                    theme_text_color="Primary"
                )

                delete_button = MDIconButton(
                    icon="delete",
                    pos_hint={"center_x": 0.9,"center_y": 0.5},
                    theme_text_color="Custom",
                    text_color=self.theme_cls.error_color,
                    on_release=lambda x, eid=exercise['id']: self.confirm_delete(eid, exercise)
                )
                item.add_widget(delete_button)
                activities_list.add_widget(item)

        except Exception as e:
            print(f"Error updating activities tab: {e}")
            activities_list = self.root.get_screen("main").ids.activities_list
            activities_list.clear_widgets()
            error_item = OneLineListItem(
                text="Error loading activities",
                theme_text_color="Error"
            )
            activities_list.add_widget(error_item)


    def confirm_delete(self, exercise_id, exercise_data):
        self.dialog = MDDialog(
            title="Delete Exercise",
            text=f"Are you sure you want to delete the following exercise?\n\n[b]{exercise_data['exercise_name']}[/b] on [b]{exercise_data['date_recorded']}[/b]",
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    on_release=self.close_dialog
                ),
                MDFlatButton(
                    text="DELETE",
                    on_release=lambda x: self.delete_and_refresh(exercise_id)
                )
            ]
        )
        self.dialog.open()

    def delete_and_refresh(self, exercise_id):
        success = self.db.delete_exercise(exercise_id)
        if success:
            self.show_success_dialog("Exercise deleted successfully.")
            self.update_activities_tab(self.selected_date)
        else:
            self.show_error_dialog("Failed to delete exercise.")

        self.close_dialog()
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

    #def close_dialog(self,obj):
      # self.dialog.dismiss()

    def get_max_streak(self):
        if not self.habits:
            return 0
        return max([habit.get('streak', 0) for habit in self.habits], default=0)

    def get_current_date(self):
        return datetime.now().strftime("%Y-%m-%d")

    def create_data_table(self):
        self.data_table = MDDataTable(
            pos_hint={'center_x':0.5, 'center_y': 0.5},
            size_hint=(1,None),
            height="450",
            use_pagination=False,
            rows_num = 6,
            check=True,
            column_data=[
                ("Habit", dp(30)),
                ("Streak", dp(30)),
                ("Last Done", dp(30)),
            ],
            row_data=[],
            elevation=1
        )

        self.data_table.bind(on_row_press=self.on_row_press)
        self.data_table.bind(on_check_press=self.on_check_press)


        table_container = self.root.get_screen('main').ids.table_container
        table_container.add_widget(self.data_table)



#HABIT ADDING
    def on_row_press(self, instance_table, instance_row):

        row_index = instance_row.index // len(instance_table.column_data)

        row_data = instance_table.row_data[row_index]
        print("Row pressed:", row_data)

        habit_name = row_data[0]

        habit = next((h for h in self.habits if h['name'] == habit_name), None)
        if habit:
            print("Habit found:", habit)
            idx = self.habits.index(habit)

            if habit['name'] == 'Gym':
                self.show_gym_exercise(idx)
            elif habit['name'] == 'Running':
                self.show_running_stopwatch(idx)
            elif habit['name'] == 'Cycling':
                self.show_running_stopwatch(idx)
            elif habit['name'] == 'Studying':
                self.show_running_stopwatch(idx)


    def add_data(self, instance_table, current_row):
        row_contents = (instance_table, current_row)
        close_button = MDFlatButton(text='Close', on_release=self.close_dialog)
        save_button = MDFlatButton(text='Save', on_release=self.save_data)
        print(row_contents)
        self.dialog = MDDialog(
            title = 'Enter a title',
            size_hint=(0.7, 1),
            buttons = [close_button]

        )
        self.dialog.open()



    def save_data(self):
        if self.dialog:
            self.dialog.dismiss()
        pass

    def show_gym_exercise(self, habit_index):
        self.current_gym_habit_index = habit_index

        content = MDBoxLayout(
            orientation="vertical",
            spacing="12dp",
            size_hint_y=None,
            height="200dp",
            adaptive_height=True,
            padding=["20dp", "20dp", "20dp", "20dp"]
        )

        exercise_field = MDTextField(
            hint_text="Exercise Name (e.g. Bench Press)",
            required = True,
            helper_text="Enter name of exercise",
            helper_text_mode="on_focus"
        )
        content.add_widget(exercise_field)

        sets_field = MDTextField(
            hint_text="Number of Sets",
            required=True,
            input_filter="int",
            helper_text="Enter number of sets performed",
            helper_text_mode="on_focus"
        )
        content.add_widget(sets_field)

        reps_field = MDTextField(
            hint_text="Reps per set",
            required=True,
            input_filter="int",
            helper_text="Enter repetitions",
            helper_text_mode="on_focus"
        )
        content.add_widget(reps_field)

        weight_field = MDTextField(
            hint_text="Weight (kg)",
            required=True,
            input_filter="float",
            helper_text="Enter weight",
            helper_text_mode="on_focus"
        )
        content.add_widget(weight_field)

        self.exercise_fields = {
            'exercise': exercise_field,
            'sets': sets_field,
            'reps': reps_field,
            'weight': weight_field
        }

        self.exercise_dialog = MDDialog(
            title="Log Gym Exercise",
            type="custom",
            content_cls=content,
            size_hint=(0.9, None),
            height="500dp",
            buttons = [
                MDFlatButton(
                    text="VIEW HISTORY",
                    theme_text_color="Custom",
                    text_color=self.theme_cls.primary_color,
                    on_release=self.view_exercise_history
                ),
                MDFlatButton(
                    text="CANCEL",
                    theme_text_color="Custom",
                    text_color=self.theme_cls.primary_color,
                    on_release=self.close_exercise_dialog
                ),
                MDRaisedButton(
                    text="SAVE EXERCISE",
                    on_release=self.save_exercise_data
                ),


            ],
        )
        self.exercise_dialog.open()

    def save_exercise_data(self, *args):
        try:
            exercise_name = self.exercise_fields['exercise'].text.strip()
            sets = self.exercise_fields['sets'].text.strip()
            reps = self.exercise_fields['reps'].text.strip()
            weight = self.exercise_fields['weight'].text.strip()


            if not all([exercise_name, sets, reps, weight]):
                self.show_error_dialog("All fields are required")
                return

            sets = int(sets)
            reps = int(reps)
            weight = float(weight)

            if sets <= 0 or reps <= 0 or weight < 0:
                self.show_error_dialog("Sets and reps must be positive. Weight cannot be negative.")
                return

            habit_name = self.habits[self.current_gym_habit_index]['name']
            success = self.db.save_exercise(
                habit_name=habit_name,
                exercise_name=exercise_name,
                sets=sets,
                reps=reps,
                weight=weight,
            )

            if success:
                habit = self.habits[self.current_gym_habit_index]
                current_date = self.get_current_date()

                if habit['last_done'] != current_date:
                    habit['streak'] += 1
                    habit['last_done'] = current_date
                    habit['status'] = 'Done Today'

                self.update_data_table()
                self.close_exercise_dialog()
                self.update_activities_tab()

                self.show_success_dialog(
                    f"Exercise '{exercise_name}' logged successfully!\n\n"
                    f"Sets: {sets}\n"
                    f"Reps: {reps}\n"
                    f"Weight: {weight} kg\n"
                )
            else:
                self.show_error_dialog("Failed to save exercise to database.")

        except ValueError:
            self.show_error_dialog("Please enter valid numbers for sets, reps, and weight.")
        except Exception as e:
            self.show_error_dialog(f"Error saving exercise: {str(e)}")
        pass

    def close_exercise_dialog(self, *args):
        if self.exercise_dialog:
            self.exercise_dialog.dismiss()
            self.exercise_dialog = None
            self.current_gym_habit_index = None
            pass


    def show_error_dialog(self, message):
        error_dialog = MDDialog(
            title="Error",
            text=message,
            buttons=[
                MDFlatButton(
                    text="OK",
                    on_release=lambda x: error_dialog.dismiss()
                )
            ]
        )
        error_dialog.open()

    def show_success_dialog(self, message):
        success_dialog = MDDialog(
            title="Success",
            text=message,
            buttons=[
                MDFlatButton(
                    text="OK",
                    on_release=lambda x: success_dialog.dismiss()
                )
            ]
        )
        success_dialog.open()

    def view_exercise_history(self, *args):
        try:
            if self.current_gym_habit_index is None:
                return

            habit_name = self.habits[self.current_gym_habit_index]['name']
            exercises = self.db.get_exercise_history(habit_name, limit=20)

            if not exercises:
                self.show_error_dialog("No exercise history found for this habit.")
                return

            scroll = MDScrollView(size_hint=(1, None), height="400dp")
            content = MDList()

            for exercise in exercises:
                primary_text = f"{exercise['exercise_name']}"
                secondary_text = f"{exercise['sets']} sets × {exercise['reps']} reps @ {exercise['weight']} kg"
                tertiary_text = f"{exercise['date_recorded']}"

                if exercise.get('notes'):
                    tertiary_text += f" - {exercise['notes'][:30]}{'...' if len(exercise['notes']) > 30 else ''}"

                item = TwoLineListItem(
                    text=primary_text,
                    secondary_text=f"{secondary_text} - {tertiary_text}"
                )
                content.add_widget(item)

            scroll.add_widget(content)



            history_dialog = MDDialog(
                title=f"Exercise History - {habit_name}",
                type="custom",
                content_cls=scroll,
                size_hint=(0.9, 0.8),
                buttons=[
                    MDFlatButton(
                        text="CLOSE",
                        on_release=lambda x: history_dialog.dismiss()
                    )
                ]
            )
            history_dialog.open()

        except Exception as e:
            self.show_error_dialog(f"Error loading exercise history: {str(e)}")
        pass

    def add_habit(self):

        if self.dialog:
            self.dialog = None
        scroll = MDScrollView(size_hint=(1, None), height="300dp")
        content = MDList()

        for habit_text in self.habit_list:
            habit_added = any(h['name'] == habit_text for h in self.habits)

            if not habit_added:
                item = OneLineListItem(
                    text=habit_text,
                    on_release= lambda x, habit=habit_text: self.select_habit(habit)
                )
                content.add_widget(item)

        if content.children == []:
            no_habits_label = OneLineListItem(
                text="All available habits have been added"
            )
            content.add_widget(no_habits_label)
        scroll.add_widget(content)


        self.dialog = MDDialog(
            title="Choose a habit to add",
            type="custom",
            content_cls=scroll,
            buttons=[
                 MDFlatButton(
                    text="CANCEL",
                    theme_text_color="Custom",
                    text_color=self.theme_cls.primary_color,
                    on_release=self.close_dialog
                ),
                MDRaisedButton(
                    text="ADD",
                    on_release=self.save_habit,
                    disabled=True
                ),
            ],
        )

        self.dialog.open()

    def select_habit(self, habit_text):
        self.selected_habit = habit_text

        if self.dialog and len(self.dialog.buttons) > 1:
            self.dialog.buttons[1].disabled = False

    def save_habit(self, *args):
        if not self.selected_habit:
            return

        new_habit = {
            'name': self.selected_habit,
            'streak': 0,
            'last_done': 'Never',
            'status': 'Not Done',
            'created_date': self.get_current_date()
            }

        self.habits.append(new_habit)
        self.update_data_table()
        self.close_dialog()
        self.selected_habit = None

    def show_running_stopwatch(self, habit_index):
        self.current_running_habit_index = habit_index
        self.running_start_time = None
        self.running_elapsed_time = 0
        self.is_running = False
        self.stopwatch_event = None

        content = MDBoxLayout(
            orientation="vertical",
            spacing="20dp",
            size_hint_y=None,
            adaptive_height=True,
            padding=["20dp", "30dp", "20dp", "20dp"]
        )

        self.time_display = MDLabel(
            text="00:00:00",
            font_style="H2",
            halign="center",
            theme_text_color="Primary",
            size_hint_y=None,
            height="80dp"
        )
        content.add_widget(self.time_display)

        if self.current_running_habit_index == "Running":
            self.distance_field = MDTextField(
                hint_text="Distance (km) - Optional",
                input_filter="float",
                helper_text="Enter distance covered",
                helper_text_mode="on_focus",
                size_hint_y=None,
                height="56dp"
            )
            content.add_widget(self.distance_field)
        elif self.current_running_habit_index == "Cycling":
            self.distance_field = MDTextField(
                hint_text="Distance (km) - Optional",
                input_filter="float",
                helper_text="Enter distance covered",
                helper_text_mode="on_focus",
                size_hint_y=None,
                height="56dp"
            )
            content.add_widget(self.distance_field)
        elif self.current_running_habit_index == "Reading":
            self.reading_field = MDTextField(
                hint_text="Ex: Pages Read",
                input_filter="float",
                helper_text="Enter your notes",
                helper_text_mode="on_focus",
                size_hint_y=None,
                height="56dp"
            )
            content.add_widget(self.reading_field)
        elif self.current_running_habit_index == "Studying":
            self.studying_field = MDTextField(
                hint_text="Ex: Content Studied",
                input_filter="float",
                helper_text="Enter your notes",
                helper_text_mode="on_focus",
                size_hint_y=None,
                height="56dp"
            )
            content.add_widget(self.studying_field)
        elif self.current_running_habit_index == "Meditation":
            self.meditation_field = MDTextField(
                hint_text="Ex: Meditation",
                input_filter="float",
                helper_text="Enter your notes",
                helper_text_mode="on_focus",
                size_hint_y=None,
                height="56dp"
            )
            content.add_widget(self.meditation_field)

        # Notes field
        self.notes_field = MDTextField(
            hint_text="Notes (optional)",
            helper_text="Add any notes about your run",
            helper_text_mode="on_focus",
            multiline=True,
            size_hint_y=None,
            height="80dp"
        )
        content.add_widget(self.notes_field)

        button_layout = MDBoxLayout(
            orientation="horizontal",
            spacing="10dp",
            size_hint_y=None,
            height="50dp",
            adaptive_width=True
        )

        self.start_stop_btn = MDRaisedButton(
            text="START",
            md_bg_color=[0.2, 0.8, 0.2, 1],
            size_hint=(None, None),
            size=("100dp", "40dp"),
            on_release=self.toggle_stopwatch
        )
        button_layout.add_widget(self.start_stop_btn)

        self.reset_btn = MDFlatButton(
            text="RESET",
            theme_text_color="Custom",
            text_color=[0.8, 0.2, 0.2, 1],
            size_hint=(None, None),
            size=("100dp", "40dp"),
            on_release=self.reset_stopwatch
        )
        button_layout.add_widget(self.reset_btn)

        content.add_widget(button_layout)

        self.stopwatch_dialog = MDDialog(
            title="Running Stopwatch",
            type="custom",
            content_cls=content,
            size_hint=(0.9, None),
            height="400dp",
            buttons=[
                MDFlatButton(
                    text="VIEW HISTORY",
                    theme_text_color="Custom",
                    text_color=self.theme_cls.primary_color,
                    on_release=self.view_running_history
                ),
                MDFlatButton(
                    text="CANCEL",
                    theme_text_color="Custom",
                    text_color=self.theme_cls.primary_color,
                    on_release=self.close_stopwatch_dialog
                ),
                MDRaisedButton(
                    text="SAVE RUN",
                    on_release=self.save_running_data,
                    disabled=True
                ),
            ]
        )

        self.stopwatch_dialog.open()

    def toggle_stopwatch(self, *args):
        if not self.is_running:
            self.running_start_time = datetime.now()
            self.is_running = True
            self.start_stop_btn.text = "STOP"
            self.start_stop_btn.md_bg_color = [0.8, 0.2, 0.2, 1]

            from kivy.clock import Clock
            self.stopwatch_event = Clock.schedule_interval(self.update_stopwatch_display, 0.1)

        else:
            if self.stopwatch_event:
                self.stopwatch_event.cancel()
            self.is_running = False
            self.start_stop_btn.text = "START"
            self.start_stop_btn.md_bg_color = [0.2, 0.8, 0.2, 1]

            if len(self.stopwatch_dialog.buttons) > 2:
                self.stopwatch_dialog.buttons[2].disabled = False

    def update_stopwatch_display(self, dt):
        if self.is_running and self.running_start_time:
            elapsed = datetime.now() - self.running_start_time
            self.running_elapsed_time = elapsed.total_seconds()

            hours = int(self.running_elapsed_time // 3600)
            minutes = int((self.running_elapsed_time % 3600) // 60)
            seconds = int(self.running_elapsed_time % 60)

            time_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
            self.time_display.text = time_str

    def reset_stopwatch(self, *args):

        if self.stopwatch_event:
            self.stopwatch_event.cancel()

        self.is_running = False
        self.running_start_time = None
        self.running_elapsed_time = 0
        self.time_display.text = "00:00:00"
        self.start_stop_btn.text = "START"
        self.start_stop_btn.md_bg_color = [0.2, 0.8, 0.2, 1]

        if len(self.stopwatch_dialog.buttons) > 2:
            self.stopwatch_dialog.buttons[2].disabled = True

    def save_running_data(self, *args):

        try:
            if self.running_elapsed_time <= 0:
                self.show_error_dialog("Please use the stopwatch before saving.")
                return

            distance_text = self.distance_field.text.strip()
            reading_text = self.reading_field.text.strip()
            notes_text = self.notes_field.text.strip()

            distance = 0.0
            if distance_text:
                try:
                    distance = float(distance_text)
                    if distance < 0:
                        self.show_error_dialog("Distance cannot be negative.")
                        return
                except ValueError:
                    self.show_error_dialog("Please enter a valid distance.")
                    return

            hours = int(self.running_elapsed_time // 3600)
            minutes = int((self.running_elapsed_time % 3600) // 60)
            seconds = int(self.running_elapsed_time % 60)
            duration_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"

            pace_info = ""
            if distance > 0:
                pace_per_km = self.running_elapsed_time / distance / 60
                pace_minutes = int(pace_per_km)
                pace_seconds = int((pace_per_km - pace_minutes) * 60)
                pace_info = f" | Pace: {pace_minutes:02d}:{pace_seconds:02d}/km"

            habit_name = self.habits[self.current_running_habit_index]['name']

            success = self.db.save_exercise(
                habit_name=habit_name,
                exercise_name="Running Session",
                sets=1,
                reps=int(self.running_elapsed_time),
                weight=distance,
                notes=f"Duration: {duration_str}{pace_info}" + (f" | Notes: {notes_text}" if notes_text else "")
            )

            if success:
                habit = self.habits[self.current_running_habit_index]
                current_date = self.get_current_date()

                if habit['last_done'] != current_date:
                    habit['streak'] += 1
                    habit['last_done'] = current_date
                    habit['status'] = 'Done Today'

                self.update_data_table()
                self.close_stopwatch_dialog()
                self.update_activities_tab()

                success_msg = f"Running session saved!\n\nDuration: {duration_str}"
                if distance > 0:
                    success_msg += f"\nDistance: {distance} km{pace_info}"
                if notes_text:
                    success_msg += f"\nNotes: {notes_text}"

                self.show_success_dialog(success_msg)
            else:
                self.show_error_dialog("Failed to save running session.")

        except Exception as e:
            self.show_error_dialog(f"Error saving running session: {str(e)}")

    def view_running_history(self, *args):
        try:
            if self.current_running_habit_index is None:
                return

            habit_name = self.habits[self.current_running_habit_index]['name']
            exercises = self.db.get_exercise_history(habit_name, limit=20)

            if not exercises:
                self.show_error_dialog("No running history found.")
                return

            scroll = MDScrollView(size_hint=(1, None), height="400dp")
            content = MDList()

            for exercise in exercises:
                duration_seconds = exercise['reps']
                distance = exercise['weight']

                hours = int(duration_seconds // 3600)
                minutes = int((duration_seconds % 3600) // 60)
                seconds = int(duration_seconds % 60)
                duration_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"

                primary_text = f"Running Session - {duration_str}"
                secondary_text = f"{exercise['date_recorded']}"

                if distance > 0:
                    secondary_text += f" | {distance} km"

                item = TwoLineListItem(
                    text=primary_text,
                    secondary_text=secondary_text
                )
                content.add_widget(item)

            scroll.add_widget(content)

            history_dialog = MDDialog(
                title=f"Running History - {habit_name}",
                type="custom",
                content_cls=scroll,
                size_hint=(0.9, 0.8),
                buttons=[
                    MDFlatButton(
                        text="CLOSE",
                        on_release=lambda x: history_dialog.dismiss()
                    )
                ]
            )
            history_dialog.open()

        except Exception as e:
            self.show_error_dialog(f"Error loading running history: {str(e)}")

    def close_stopwatch_dialog(self, *args):
        if self.stopwatch_event:
            self.stopwatch_event.cancel()

        if self.stopwatch_dialog:
            self.stopwatch_dialog.dismiss()
            self.stopwatch_dialog = None

        self.close_exercise_dialog()

        self.is_running = False
        self.running_start_time = None
        self.running_elapsed_time = 0
        self.current_gym_habit_index = None

    def update_data_table(self):
        row_data = []
        for i, habit in enumerate(self.habits):
            row_data.append((
                habit['name'],
                str(habit['streak']),
                "Manage"
            ))



        self.data_table.row_data = row_data


    def on_check_press(self, instance_table, instance_row):
        pass



HabitApp().run()

