# Body Gesture Control for Gaming 🎮

A real-time full-body gesture recognition system that allows you to control video games using body movements. Play your favorite games hands-free using intuitive gestures detected through your webcam!

## 🌟 Features

- **Real-time Body Tracking**: Uses MediaPipe Pose for accurate full-body landmark detection
- **Multiple Control Modes**: 
  - **Action Mode** - For fighting and adventure games
  - **Driving Mode** - For racing and driving simulators
- **Pre-configured Game Profiles**: Ready-to-use controls for popular games
- **Gesture Recognition**: Detects arm swings, leg movements, squats, and head tilts
- **Customizable Controls**: Easy-to-configure key mappings for any game
- **Visual Feedback**: Live camera feed with pose landmarks overlay
- **Background Segmentation**: Optional background blur/removal for better focus

## 🎯 Supported Games

The system comes with pre-configured controls for:

| Game | Genre | Control Mode |
|------|-------|--------------|
| **The Legend of Zelda** | Action/Adventure | Action |
| **Elden Ring** | Action RPG | Action |
| **God of War** | Action/Adventure | Action |
| **Euro Truck Simulator** | Driving | Driving |
| **Forza Horizon** | Racing | Driving |
| **Asphalt 9: Legends** | Racing | Driving |

## 🕹️ Gesture Controls

### Arm Gestures
- **Left Arm Swing** → Light attack / Accelerate
- **Right Arm Swing** → Heavy attack / Brake
- **Arms Crossed** → Toggle keyboard control ON/OFF
- **Arms Raised** → Special actions
- **Driving Position** → Steering (left/right)

### Leg Gestures
- **Walking Steps** → Character movement
  - Both arms up + step → Move backward
  - Left arm up + step → Move left
  - Right arm up + step → Move right
  - Normal step → Move forward
- **Squat** → Dodge/Roll/Crouch

### Face Gestures
- **Head Tilt Left** → Camera left / Steer left
- **Head Tilt Right** → Camera right / Steer right

## 📋 Requirements

### System Requirements
- Windows OS (current version)
- Webcam (720p or higher recommended)
- Python 3.8+

### Python Dependencies
```
opencv-python (cv2)
mediapipe
PySide6
pynput
numpy
```

## 🚀 Installation

1. **Clone or download this repository**
   ```bash
   cd path/to/__init__
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv myenv
   ```

3. **Activate the virtual environment**
   ```bash
   # Windows
   myenv\Scripts\activate
   ```

4. **Install required packages**
   ```bash
   pip install opencv-python mediapipe PySide6 pynput numpy
   ```

## 💻 Usage

1. **Run the application**
   ```bash
   python window.py
   ```

2. **Select your game** from the dropdown menu

3. **Choose control mode**
   - Action mode for fighting/adventure games
   - Driving mode for racing/driving games

4. **Position yourself** in front of the camera
   - Stand 5-6 feet away from the camera
   - Ensure good lighting
   - Keep your full body visible in the frame

5. **Cross your arms** to enable/disable keyboard control

6. **Start playing!** Your gestures will control the game

## ⚙️ Configuration

### Customizing Controls

Edit the `controls_list` in [window.py](window.py) to add your own game profiles:

```python
dict(
    name="Your Game Name",
    mappings=dict(
        left_swing="a",           # Key for left arm swing
        right_swing="d",          # Key for right arm swing
        walk="w",                 # Key for walking forward
        left_walk="a",            # Key for walking left
        right_walk="d",           # Key for walking right
        squat="space",            # Key for squat
        face_tilt_left="j",       # Key for head tilt left
        face_tilt_right="l",      # Key for head tilt right
        # Add more mappings as needed
    ),
),
```

### Adjusting Sensitivity

Modify parameters in the body module files:

- **[body/arm.py](body/arm.py)** - Arm gesture thresholds
  - `CURL_MAX_ANGLE = 45` - Maximum angle for arm curl detection
  - `ELBOW_CROSS_MAX_ANGLE = 60` - Angle threshold for crossed arms
  
- **[body/leg.py](body/leg.py)** - Leg gesture thresholds
  - `KNEE_UP_MAX_ANGLE = 155` - Angle threshold for knee lift
  
- **[body/face.py](body/face.py)** - Face gesture thresholds
  - `TILT_SLOPE_ANGLE = 35` - Head tilt angle threshold

### MediaPipe Settings

Adjust detection parameters in [window.py](window.py):

```python
mp_config = dict(
    min_detection_confidence=0.5,  # Lower = more sensitive, Higher = more accurate
    min_tracking_confidence=0.5,   # Tracking smoothness
    model_complexity=1,            # 0=Lite, 1=Full, 2=Heavy
    enable_segmentation=True,      # Background blur/removal
)
```

## 🏗️ Project Structure

```
__init__/
├── window.py              # Main GUI application
├── cv2_thread.py          # Camera and MediaPipe processing thread
├── __init__.py            # Package initializer
├── body/                  # Gesture recognition modules
│   ├── init.py           # Main body state processor
│   ├── arm.py            # Arm gesture detection
│   ├── leg.py            # Leg gesture detection
│   ├── face.py           # Face gesture detection
│   ├── events.py         # Event handling and command routing
│   ├── command.py        # Keyboard command processor
│   ├── utils.py          # Utility functions
│   └── const.py          # Constants and configuration
└── myenv/                 # Virtual environment (if created)
```

## 🔧 Technical Details

### Architecture

1. **Camera Thread** ([cv2_thread.py](cv2_thread.py))
   - Captures webcam frames using OpenCV
   - Processes frames with MediaPipe Pose
   - Extracts 33 body landmarks
   - Updates body state and emits signals

2. **Body State Processor** ([body/init.py](body/init.py))
   - Calculates angles between body joints
   - Determines body positions and orientations
   - Updates arm, leg, and face states

3. **Gesture Recognition** ([body/](body/))
   - **Arms**: Detects swings, raises, curls, and crossed arms
   - **Legs**: Detects walking steps and squats
   - **Face**: Detects head tilts and facing direction

4. **Event System** ([body/events.py](body/events.py))
   - Manages gesture-to-command mapping
   - Routes commands to appropriate processors
   - Handles keyboard input simulation

5. **Command Processor** ([body/command.py](body/command.py))
   - Simulates keyboard presses using pynput
   - Manages key press/release timing
   - Prevents key conflicts

### Landmark Tracking

The system tracks 33 body landmarks including:
- Face: Nose, eyes, ears, mouth
- Upper body: Shoulders, elbows, wrists, hands (pinky, index, thumb)
- Lower body: Hips, knees, ankles

## 🎮 Tips for Best Performance

1. **Lighting**: Ensure good, even lighting without strong backlighting
2. **Background**: Plain backgrounds work best (or enable segmentation)
3. **Distance**: Stand 5-6 feet from the camera
4. **Visibility**: Keep your full body in frame, especially joints
5. **Clothing**: Wear fitted clothing for better landmark detection
6. **Calibration**: Practice gestures before starting the game
7. **Toggle Control**: Use arm crossing to disable control when needed

## 🐛 Troubleshooting

### Camera not detected
- Check if another application is using the camera
- Try changing camera index in [cv2_thread.py](cv2_thread.py): `cv2.VideoCapture(0)` → `cv2.VideoCapture(1)`

### Gestures not recognized
- Check the console for landmark visibility warnings
- Adjust lighting and camera position
- Lower detection confidence in settings
- Ensure full body is visible

### Keys not working in game
- Verify keyboard control is enabled (cross arms to toggle)
- Check game's key bindings match the profile
- Run the application as administrator if needed
- Test with the "Test" profile first

### Performance issues
- Lower model complexity to 0 (Lite)
- Disable segmentation
- Close other applications
- Reduce camera resolution

## 📝 Adding New Games

1. Add a new profile to `controls_list` in [window.py](window.py)
2. Map gestures to your game's controls
3. Test with the game running
4. Fine-tune timing intervals if needed:
   ```python
   events_config=dict(
       pressing_timer_interval=0.3,        # General commands
       d1_pressing_timer_interval=0.05,    # Walking/movement
       d2_pressing_timer_interval=0.1,     # Face/camera
   )
   ```

## 🤝 Contributing

Feel free to:
- Add new game profiles
- Improve gesture detection algorithms
- Add new gesture types
- Enhance the UI
- Fix bugs and improve performance

## ⚠️ Disclaimer

This software is for educational and personal use. Ensure you have proper permissions to use automation tools with your games. Some games may have anti-cheat systems that could flag keyboard automation.

## 📄 License

This project is provided as-is for educational purposes.

## 🙏 Acknowledgments

- **MediaPipe** by Google for pose estimation
- **OpenCV** for computer vision capabilities
- **PySide6** for the GUI framework
- **pynput** for keyboard control

---

**Enjoy gaming with your body! 🎮🕺**
