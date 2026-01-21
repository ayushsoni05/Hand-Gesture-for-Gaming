import sys
from PySide6.QtCore import Qt, Slot  
from PySide6.QtGui import QImage, QPixmap, QFont  
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QCheckBox,
    QVBoxLayout,
    QWidget,
    QFormLayout,
    QSlider,
    QPushButton,
)
from pynput.keyboard import Key  
from body.const import IMAGE_HEIGHT, IMAGE_WIDTH  # Importing constants for image dimensions
from cv2_thread import Cv2Thread  # Importing a custom thread for handling OpenCV operations

# Configurations for mediapipe pose solution
mp_config = dict(
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5,
    model_complexity=1,
    enable_segmentation=True,
)

# List of body modes
body_modes = [
    "Action",
    "Driving",
]

# Configuration for body processor
body_config = dict(
    draw_angles=False,  
    show_coords=False,  
)

# List of control configurations for different games
controls_list = [
    # Configuration for Zelda game controls
    dict(
        name="Zelda",
        mappings=dict(
            cross="",
            left_swing="a",
            left_swing_hold="w",
            right_swing="d",
            right_swing_hold="s",
            face_tilt_left="j",
            face_tilt_right="l",
            walk=Key.up,
            left_walk=Key.left,
            right_walk=Key.right,
            down_walk=Key.down,
            squat="",
        ),
    ),
    # Configuration for Elden Ring game controls
    dict(
        name="Elden Ring",
        mappings=dict(
            cross="",
            left_swing="n",
            left_swing_hold="f",
            right_swing=Key.space,
            right_swing_hold="x",
            face_tilt_left="j",
            face_tilt_right="l",
            walk="w",
            left_walk="a",
            right_walk="d",
            down_walk="s",
            squat="",
        ),
    ),
    # Configuration for God of War (GoW) game controls
    dict(
        name="GoW",
        mappings=dict(
            cross="",
            left_swing="z",
            left_swing_hold="1",
            right_swing="f",
            right_swing_hold="2",
            face_tilt_left=Key.left,
            face_tilt_right=Key.right,
            walk="w",
            left_walk="a",
            right_walk="d",
            down_walk="s",
            squat="e",
        ),
    ),
    # Configuration for Euro Truck game controls
    dict(
        name="Euro Truck",
        mappings=dict(
            d2_driving_up=Key.up,
            d1_driving_left=Key.left,
            d1_driving_right=Key.right,
        ),
        events_config=dict(
            pressing_timer_interval=0.3,
            d1_pressing_timer_interval=0.05,
        ),
    ),
    # Configuration for Forza Horizon game controls
    dict(
        name="Forza Horizon",
        mappings=dict(
            d2_driving_up="w",
            d1_driving_left="a",
            d1_driving_right="d",
            d1_driving_default="",
        ),
        events_config=dict(
            pressing_timer_interval=0.3,
            d1_pressing_timer_interval=0.1,
        ),
    ),
    # Configuration for testing purposes
    dict(
        name="Test",
        mappings=dict(
            cross="c",
            left_swing="a",
            left_swing_hold="w",
            right_swing="d",
            right_swing_hold="s",
            hold_hands="n",
            face_tilt_left="j",
            face_tilt_right="l",
            walk="t",
            left_walk="f",
            left_walk_both="r",
            right_walk="h",
            right_walk_both="y",
            down_walk="g",
            squat="b",
        ),
    ),
    # Configuration for Asphalt 9: Legends game controls
    dict(
        name="Asphalt 9: Legends",
        mappings=dict(
            accelerate="w",
            brake="s",
            left="a",
            right="d",
        ),
    ),
]

# Configuration for events
events_config = dict(
    keyboard_enabled=False,  
    cross_cmd_enabled=True,  
    pressing_timer_interval=0.3,  
    d1_pressing_timer_interval=1.0,  
    d2_pressing_timer_interval=0.1,  
    command_key_mappings=controls_list[0]["mappings"],  # Initial command key mappings
    asphalt9_mappings=controls_list[-1]["mappings"],  # Asphalt 9 control mappings
)

# List of inputs configurations
inputs = [
    # Configuration for minimum detection confidence slider
    dict(
        name="Min detection confidence",
        key="min_detection_confidence",
        type="mp",
        input="slider_percentage",
        min=0,
        max=100,
        value=mp_config["min_detection_confidence"] * 100,
        hidden=True,
    ),
    # Configuration for minimum tracking confidence slider
    dict(
        name="Min tracking confidence",
        key="min_tracking_confidence",
        type="mp",
        input="slider_percentage",
        min=0,
        max=100,
        value=mp_config["min_tracking_confidence"] * 100,
        hidden=True,
    ),
    # Configuration for model complexity slider
    dict(
        name="Model complexity",
        key="model_complexity",
        type="mp",
        input="slider",
        min=0,
        max=2,
        value=mp_config["model_complexity"],
        hidden=True,
    ),
    # Configuration for showing segmentation checkbox
    dict(
        name="Show segmentation",
        key="enable_segmentation",
        type="mp",
        input="checkbox",
    ),
    # Configuration for showing angles checkbox
    dict(
        name="Show angles",
        key="draw_angles",
        type="body",
        input="checkbox",
    ),
    # Configuration for showing body coordinates checkbox
    dict(
        name="Show body coords",
        key="show_coords",
        type="body",
        input="checkbox",
    ),
    # Configuration for enabling keyboard checkbox
    dict(
        name="Enable keyboard",
        key="keyboard_enabled",
        type="events",
        input="checkbox",
    ),
    # Configuration for using cross command to toggle keyboard checkbox
    dict(
        name="Use cross command to toggle keyboard",
        key="cross_cmd_enabled",
        type="events",
        input="checkbox",
    ),
]

# Class for the main window
class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pose Detection")
        self.setGeometry(100, 100, 900, 650)
        self.setStyleSheet("background-color: #303030; color: white;")

        self.camera_label = QLabel(self)
        self.camera_label.setFixedSize(IMAGE_WIDTH, IMAGE_HEIGHT)

        log_layout = QVBoxLayout()

        self.cv2_btn = QPushButton(text="Restart camera")
        self.cv2_btn.clicked.connect(self.cv2_btn_clicked)
        self.create_cv2_thread()

        # Adding input widgets to the layout
        for input in inputs:
            if "hidden" in input and input["hidden"]:
                continue
            input_type = input["input"]
            if input_type == "checkbox":
                self.add_checkbox(input, log_layout)
            elif "slider" in input_type:
                self.add_slider(input, log_layout)

        self.add_controls_mode_combobox(log_layout)
        self.add_controls_combobox(log_layout)

        self.state_label = QLabel(self)
        self.state_label.setMinimumSize(550, 500)
        self.state_label.setMaximumSize(550, 1000)
        self.state_label.setWordWrap(True)
        log_layout.addWidget(self.state_label)

        layout = QHBoxLayout()
        layout.addWidget(self.camera_label)
        layout.addLayout(log_layout)

        widget = QWidget(self)
        widget.setLayout(layout)
        self.setCentralWidget(widget)
        self.cv2_thread.start()

    def create_cv2_thread(self):
        # Creating a new Cv2Thread instance
        self.cv2_thread = Cv2Thread(
            self,
            mp_config=mp_config,
            body_config=body_config,
            events_config=events_config,
        )
        self.cv2_thread.finished.connect(self.close)
        self.cv2_thread.update_frame.connect(self.setImage)
        self.cv2_thread.update_state.connect(self.setState)

        self.cv2_btn.setDisabled(True)

    def cv2_btn_clicked(self):
        # Handling the button click to restart the camera
        self.create_cv2_thread()
        self.cv2_thread.start()

    @Slot(QImage)
    def setImage(self, image):
        # Slot function to update the camera label with a new image
        self.camera_label.setPixmap(QPixmap.fromImage(image))

    @Slot(dict)
    def setState(self, state):
        # Slot function to update the state label with new state information
        self.state_label.setText(str(state["body"]))
        self.cv2_btn.setDisabled(False)

    def add_slider(self, slider, layout):
        # Function to add a slider widget to the layout
        key = slider["key"]
        _type = slider["type"]
        _input = slider["input"]

        row = QFormLayout()

        _slider = QSlider(Qt.Horizontal)
        _slider.setRange(slider["min"], slider["max"])
        _slider.setValue(slider["value"])
        _slider.setSingleStep(1)
        _slider.setStyleSheet("QSlider::groove:horizontal {background-color: #666666; height: 5px; border-radius: 2px;} QSlider::handle:horizontal {background-color: #00BFFF; border: 1px solid #00BFFF; width: 10px; margin: -3px 0; border-radius: 5px;}")
        _slider.valueChanged.connect(
            lambda value: self.slider_value_changed(key, value, _type, _input)
        )
        row.addRow(slider["name"], _slider)
        layout.addLayout(row)

    def slider_value_changed(self, key, value, type, input):
        # Function to handle slider value change events
        if "percentage" in input:
            value /= 100
        if type == "mp":
            self.cv2_thread.mp_config[key] = value
        elif type == "body":
            self.cv2_thread.body[key] = value
        elif type == "events":
            self.cv2_thread.body.events[key] = value

    def add_checkbox(self, checkbox, layout):
        # Function to add a checkbox widget to the layout
        _checkbox = QCheckBox(checkbox["name"])
        key = checkbox["key"]
        _type = checkbox["type"]

        checked = Qt.Unchecked
        if _type == "mp":
            checked = Qt.Checked if mp_config[key] else Qt.Unchecked
        elif _type == "body":
            checked = Qt.Checked if body_config[key] else Qt.Unchecked
        elif _type == "events":
            checked = Qt.Checked if events_config[key] else Qt.Unchecked
        _checkbox.setCheckState(checked)

        _checkbox.stateChanged.connect(
            lambda value: self.checkbox_state_changed(key, value, _type)
        )
        _checkbox.setStyleSheet("QCheckBox::indicator {width: 20px; height: 20px;} QCheckBox::indicator:checked {image: url(check.png);}")
        layout.addWidget(_checkbox)

    def checkbox_state_changed(self, key, value, type):
        # Function to handle checkbox state change events
        if type == "mp":
            self.cv2_thread.mp_config[key] = not not value
        elif type == "body":
            self.cv2_thread.body[key] = not not value
        elif type == "events":
            self.cv2_thread.body.events[key] = not not value

    def add_controls_combobox(self, layout):
        # Function to add a combobox for selecting game controls to the layout
        controls_row = QFormLayout()

        controls_combobox = QComboBox()
        controls_combobox.setMaximumSize(150, 100)
        controls_combobox.addItems(list(map(lambda i: i["name"], controls_list)))
        controls_combobox.currentIndexChanged.connect(self.controls_combobox_change)

        controls_row.addRow("Control", controls_combobox)
        layout.addLayout(controls_row)

    def controls_combobox_change(self, index):
        # Function to handle the change in game controls selection
        self.cv2_thread.body.events.command_key_mappings = controls_list[index][
            "mappings"
        ]
        new_events_config = events_config
        if "events_config" in controls_list[index]:
            new_events_config = controls_list[index]["events_config"]
            print("new events config", new_events_config)
        for k, v in new_events_config.items():
            self.cv2_thread.body.events[k] = v

    def add_controls_mode_combobox(self, layout):
        # Function to add a combobox for selecting body modes to the layout
        controls_row = QFormLayout()

        controls_mode_combobox = QComboBox()
        controls_mode_combobox.setMaximumSize(150, 100)
        controls_mode_combobox.addItems(body_modes)
        controls_mode_combobox.currentIndexChanged.connect(
            self.controls_mode_combobox_change
        )

        controls_row.addRow("Mode", controls_mode_combobox)
        layout.addLayout(controls_row)

    def controls_mode_combobox_change(self, index):
        # Function to handle the change in body mode selection
        self.cv2_thread.body.mode = body_modes[index]


if __name__ == "__main__":
    app = QApplication()
    w = Window()
    w.show()
    sys.exit(app.exec())
