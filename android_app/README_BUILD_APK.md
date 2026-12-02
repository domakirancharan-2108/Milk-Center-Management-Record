# Building MILK CENTER MANAGEMENT RECORD Android APK

This folder contains the ready-to-compile Android WebView wrapper project for **MILK CENTER MANAGEMENT RECORD**.

## Requirements
- Android Studio (or Android SDK + JDK 17 + Gradle)

## Steps to Build `app.apk`
1. Open `android_app/` in **Android Studio**.
2. Wait for Gradle sync to complete.
3. Optional: Update `APP_URL` in `app/src/main/java/com/milkcenter/record/MainActivity.java` if your server IP or hosted domain changes.
4. Click **Build -> Build Bundle(s) / APK(s) -> Build APK(s)** (or run `./gradlew assembleDebug` in terminal).
5. Copy the generated `app-debug.apk` (or signed `app-release.apk`) to:
   - `static/app.apk`
   - `frontend/app.apk`
6. Once `static/app.apk` is placed there, the **Download APK** button inside the web application will download `MILK_CENTER_MANAGEMENT_RECORD.apk` directly!
