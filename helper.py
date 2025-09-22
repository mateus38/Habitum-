#:import MDToolbar kivymd.uix.toolbar.MDToolbar
kv_string = """
ScreenManager:
    LoginScreen:
    ForgotPasswordScreen:
    SignUpScreen:
    MainScreen:
    
    

<LoginScreen>:
    name: 'login'

    canvas.before:
        Color:
            rgba: 1, 1, 1, 1
        Rectangle:
            pos: self.pos
            size: self.size

    MDTextField:
        id: login_username
        hint_text: "Username"
        helper_text: "or click on forgot username"
        helper_text_mode: "on_focus"
        icon_right: "account"
        pos_hint: {'center_x': 0.5, 'center_y': 0.6}
        size_hint_x: None
        width: 660

    MDTextField:
        id: login_password
        hint_text: "Password"
        helper_text: "or click on forgot password"
        helper_text_mode: "on_focus"
        icon_right: "lock"
        pos_hint: {'center_x': 0.5, 'center_y': 0.5}
        size_hint_x: None
        width: 660
    
    MDRaisedButton:
        text: "Login"
        pos_hint: {"center_x": 0.5, "center_y": 0.4}
        size_hint: None, None
        size: 600, 50
        md_bg_color: 0.2, 0.6, 0.86, 1  # blueish background
        text_color: 1, 1, 1, 1 
        on_release: app.change_screen('main')
    

    MDTextButton:
        text: "[u]Forgot Username or Password?[/u]"
        markup: True
        theme_text_color: "Custom"
        text_color: 0.4, 0.7, 1, 1
        pos_hint: {'center_x': 0.6, 'center_y': 0.3}
        on_release: app.change_screen('forgot_password')

    MDTextButton:
        text: "[u]Don't have an account?[/u]"
        markup: True
        theme_text_color: "Custom"
        text_color: 0.4, 0.7, 1, 1
        pos_hint: {'center_x': 0.35, 'center_y': 0.3}
        on_release: app.change_screen('sign_up')

<ForgotPasswordScreen>:
    name: 'forgot_password'

    canvas.before:
        Color:
            rgba: 1, 1, 1, 1
        Rectangle:
            pos: self.pos
            size: self.size
    BoxLayout:
        orientation: 'vertical'

        # Navigation Bar at the top
        MDTopAppBar: 
            title: 'Recover Password'
            left_action_items: [["arrow-left-box", lambda x: app.change_screen('login')]]
            right_action_items: [["information", lambda x: app.navigation_draw()]]
            elevation: 8

        MDLabel:
            text: ''
            halign: 'center'

          

    MDTextField:
        id: email_field
        hint_text: "Enter your registered email"
        icon_right: "email"
        pos_hint: {"center_x": 0.5, "center_y": 0.6}
        size_hint_x: None
        width: 460

    MDRaisedButton:
        text: "Send Recovery Link"
        pos_hint: {"center_x": 0.5, "center_y": 0.45}
        on_release: app.send_recovery_email()

<SignUpScreen>:
    name: 'sign_up'
    canvas.before:
        Color:
            rgba: 1, 1, 1, 1
        Rectangle:
            pos: self.pos
            size: self.size

    BoxLayout:
        orientation: 'vertical'

        # Navigation Bar at the top
        MDTopAppBar: 
            title: 'Sign Up'
            left_action_items: [["arrow-left-box", lambda x: app.change_screen('login')]]
            right_action_items: [["information", lambda x: app.navigation_draw()]]
            elevation: 8

        MDLabel:
            text: ''
            halign: 'center'

            
    MDTextField:
        id: email_field
        hint_text: "Enter a E-Mail"
        icon_right: "mail"
        pos_hint: {'center_x': 0.5, 'center_y': 0.6}
        size_hint_x: None
        width: 460
  
    MDTextField:
        id: username_field
        hint_text: "Enter a Username"
        icon_right: "account"
        pos_hint: {'center_x': 0.5, 'center_y': 0.5}
        size_hint_x: None
        width: 460
    MDTextField:
        id: password_field
        hint_text: "Enter a Password"
        icon_right: "lock"
        pos_hint: {'center_x': 0.5, 'center_y': 0.4}
        size_hint_x: None
        width: 460
    MDRaisedButton:
        text: "Sign Up"
        pos_hint: {"center_x": 0.5, "center_y": 0.3}
        size_hint: None, None
        size: 600, 50
        md_bg_color: 0.2, 0.6, 0.86, 1  # blueish background
        text_color: 1, 1, 1, 1 
        on_release: app.change_screen('login')


<MainScreen>:
    name: "main"

    MDBottomNavigation:
        panel_color: 1, 1, 1, 1

        MDBottomNavigationItem:
            name: "screen 1"
            text: "Profile"
            icon: "account"

            BoxLayout:
                orientation: "vertical"
                padding: "16dp"
                spacing: "20dp"

                # Profile Header (Image + Username)
                BoxLayout:
                    orientation: "horizontal"
                    spacing: "16dp"
                    size_hint_y: None
                    height: self.minimum_height

                    FitImage:
                        source: "chess.png"  # Make sure this image exists
                        size_hint: None, None
                        size: "100dp", "100dp"
                        radius: [50, 50]

                    BoxLayout:
                        orientation: "vertical"
                        spacing: "8dp"
                        size_hint_y: None
                        height: self.minimum_height

                        MDLabel:
                            text: "Username"
                            font_style: "H6"
                            halign: "left"
                            valign: "top"
                            size_hint_y: None
                            height: self.texture_size[1]

                        MDLabel:
                            text: f"Habit Streak: {app.get_max_streak()} days"
                            font_style: "Subtitle1"
                            halign: "left"
                            size_hint_y: None
                            height: self.texture_size[1]

                MDSeparator:
                    height: "1dp"
                    
                BoxLayout:
                    orientation: "horizontal"
                    spacing: "16dp"
                    size_hint_y: None
                    height: "50dp"

                    MDLabel:
                        text: f"Date: {app.get_current_date()}"
                        halign: "left"
                        valign: "middle"

                    Widget:  # pushes button to the right

                    MDRaisedButton:
                        text: "Add a Habit"
                        size_hint: None, None
                        size: "120dp", "40dp"
                        md_bg_color: 0.2, 0.6, 0.86, 1
                        text_color: 1, 1, 1, 1
                        on_release: app.add_habit()

                MDSeparator:
                    height: "1dp"
                        
                MDLabel:
                    text: "Your Habits"
                    font_style: "H6"
                    size_hint_y: None
                    height: "40dp"
                    padding_y: "10dp"

                
                MDBoxLayout:
                    id: table_container
                    orientation: "vertical"
                    size_hint_y: None
                    height: "150dp"
                    spacing: "5dp"
                    

                # Spacer
                Widget:
                    size_hint_y: None
                    height: "1dp"
                        
                    

                        
        MDBottomNavigationItem:
            name: "activities"
            text: "Activities"
            icon: "calendar"
            

            title: "Activities"
            name: "activities_tab"
            MDBoxLayout:
                orientation: 'vertical'
                MDTopAppBar:
                    title: "Activity History"
                    elevation: 4
                    left_action_items: [["calendar", lambda x: app.show_calendar()]]
                MDLabel:
                    id: selected_date_label
                    text: "Select a date to view activities"
                    halign: 'center'
                    size_hint_y: None
                    height: dp(40)
                    font_style: 'Caption'
                    theme_text_color: 'Hint'
                MDScrollView:
                    MDList:
                        id: activities_list
                        spacing: dp(10)
                
            
        MDBottomNavigationItem:
            name: "screen 3"
            text: "Settings"
            icon: "cog"
            MDLabel:
                text: "This is Settings"
                halign: "center"

"""
