# Rover Control App 🚀

A Flutter-based mobile application for remote control of a rover vehicle with real-time camera feed, movement controls, and water level monitoring. This app provides an intuitive interface for controlling a rover through Firebase Realtime Database and WebSocket connections.

## 🌟 Features

### Core Functionality
- **Real-time Video Feed**: Live camera stream from the rover via WebView
- **Movement Controls**: Intuitive directional pad for rover movement (Forward, Backward, Left, Right)
- **Camera Control**: 
  - Switch between front and side cameras
  - Manual camera position control with percentage display
  - Auto mode toggle for camera positioning
- **Water Level Monitoring**: Visual water level indicator with half-circle progress bar
- **Full-screen Mode**: Toggle UI elements for immersive control experience

### Technical Features
- **Firebase Integration**: Real-time data synchronization using Firebase Realtime Database
- **WebSocket Communication**: Low-latency control commands via WebSocket
- **Responsive UI**: Optimized for landscape orientation with adaptive sizing
- **State Management**: Reactive state management using GetX
- **Cross-platform**: Supports Android, iOS, Web, Windows, macOS, and Linux

## 📱 Screenshots

The app features a landscape-oriented interface with:
- Live video feed taking up the full screen
- Control panel on the right side with directional controls
- Water level indicator on the left
- Camera controls and settings overlay

## 🛠️ Installation & Setup

### Prerequisites
- Flutter SDK (>=3.2.3)
- Dart SDK
- Android Studio / VS Code with Flutter extensions
- Firebase project setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd rover_app
```

### 2. Install Dependencies
```bash
flutter pub get
```

### 3. Firebase Configuration

#### Android Setup
1. Place your `google-services.json` file in `android/app/`
2. Ensure Firebase project is configured for Android

#### iOS Setup
1. Add `GoogleService-Info.plist` to `ios/Runner/`
2. Configure Firebase for iOS in your project

### 4. Configure Server Connection
Update the server URL in `lib/main.dart`:
```dart
String mainUrl = "YOUR_SERVER_IP_ADDRESS";
```

### 5. Run the Application
```bash
# For development
flutter run

# For specific platforms
flutter run -d android
flutter run -d ios
flutter run -d web
```

## 🏗️ Project Structure

```
lib/
├── main.dart              # Main application entry point
├── global.dart            # Global variables and utilities
utils/
├── color.dart             # Color constants
├── const.dart             # General constants
└── constants.dart         # Additional constants
```

## 🔧 Configuration

### Server Requirements
- **WebSocket Server**: Running on port 8765 for control commands
- **Video Stream Server**: Serving video feed on port 5555
- **Firebase Realtime Database**: For data synchronization

### Firebase Database Structure
```
control/
├── camera_auto          # Camera auto mode (0/1)
├── f, b, l, r          # Movement controls (0/1)
├── cam_up, cam_down     # Camera position controls
└── spr                 # Special control

data/
├── water_level         # Water level status (0/1)
├── camera/
│   └── camera_position_percentage  # Camera position (0-100)
└── last_camera_position # Last known camera position
```

## 🎮 Usage Instructions

### Basic Controls
1. **Movement**: Use the directional pad on the right side
   - Tap and hold for continuous movement
   - Release to stop
2. **Camera Switch**: Tap the camera icon to switch between front/side cameras
3. **Camera Position**: Use up/down arrows to adjust camera angle (manual mode only)
4. **Auto Mode**: Toggle the "Camera Auto" switch for automatic camera positioning
5. **Full Screen**: Tap the full-screen icon to hide/show UI elements

### Water Level Monitoring
- Monitor water level through the half-circle progress indicator
- Red indicates no water, blue indicates water present

## 🔌 API Integration

### WebSocket Commands
The app sends JSON messages via WebSocket:
```json
{
  "camera": "command",
  "frame_id": "null"
}
```

### Firebase Updates
Control values are updated in real-time:
- Movement controls: `control/f`, `control/b`, `control/l`, `control/r`
- Camera controls: `control/cam_up`, `control/cam_down`
- Auto mode: `control/camera_auto`

## 📦 Dependencies

### Core Dependencies
- `flutter`: Flutter SDK
- `get`: State management and navigation
- `firebase_core`: Firebase initialization
- `firebase_database`: Realtime database
- `webview_flutter`: Video feed display
- `web_socket_channel`: WebSocket communication

### UI Dependencies
- `cupertino_icons`: iOS-style icons
- `flutter_svg`: SVG support
- `google_fonts`: Custom fonts
- `shared_preferences`: Local storage

### Platform Dependencies
- `wifi_iot`: WiFi control
- `win32`: Windows platform support

## 🚀 Building for Production

### Android APK
```bash
flutter build apk --release
```

### iOS App
```bash
flutter build ios --release
```

### Web App
```bash
flutter build web --release
```

## 🔧 Troubleshooting

### Common Issues

1. **WebSocket Connection Failed**
   - Check server IP address and port 8765
   - Ensure server is running and accessible

2. **Video Feed Not Loading**
   - Verify video server is running on port 5555
   - Check network connectivity

3. **Firebase Connection Issues**
   - Verify `google-services.json` (Android) or `GoogleService-Info.plist` (iOS)
   - Check Firebase project configuration

4. **Build Errors**
   - Run `flutter clean` and `flutter pub get`
   - Check Flutter and Dart SDK versions

### Debug Mode
Enable debug mode by setting `debugMode = true` in `global.dart`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For support and questions:
- Create an issue in the repository
- Contact the development team

## 🔄 Version History

- **v1.0.0+1**: Initial release with basic rover control functionality
  - Real-time video feed
  - Movement controls
  - Camera switching
  - Water level monitoring
  - Firebase integration

## 🎯 Future Enhancements

- [ ] GPS tracking and mapping
- [ ] Multiple rover support
- [ ] Recording and playback functionality
- [ ] Advanced camera controls (zoom, focus)
- [ ] Voice control integration
- [ ] Offline mode support
- [ ] Enhanced UI themes
- [ ] Data logging and analytics

---

**Note**: This application is designed for specific rover hardware and requires proper server infrastructure to function correctly. Ensure all server components are properly configured before deployment.