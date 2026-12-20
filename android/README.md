# AFTERHOURS offline test APK

Android 8+ (API 26), target 35. Use a current Android System WebView.
Build from a full checkout on Linux with JDK 17, Android SDK Platform 35,
Build Tools 35.0.0, Git, Python 3, tar and zip. Set ANDROID_HOME to the SDK
root or set BUILD_TOOLS and ANDROID_JAR to absolute paths.

```sh
cd android
./build.sh
python3 check_assets.py
```

The optional second command uses Python Playwright and Chromium. It serves
the APK's actual web assets via in-process request interception and checks
mobile layout, persistence, navigation and the generator. It does not run
the Activity. On an emulator also check cold launch in airplane mode,
system Back from Chaos to Home and from Home to exit, rotation, and
persistence after reopening.

The build pins the web snapshot in build.sh. It omits service worker
registration and SVG download links. Clipboard support depends on WebView.
Only packaged paths are served under the local HTTPS origin. No Android
permissions, JavaScript bridge, server or analytics are required.
App data is separate from the browser. Clearing it or uninstalling resets it.

Each run creates a fresh temporary test signing key, verifies the APK
and discards the key. The output is android/AFTERHOURS.apk. A new build
cannot update an existing installation signed with a different key.
Use a separately managed stable signing key for any future release.
