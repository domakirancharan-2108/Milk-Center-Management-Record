import zipfile
import os

apk_path = 'static/app.apk'

with zipfile.ZipFile(apk_path, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
    manifest_xml = '''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="com.milkcenter.record"
    android:versionCode="1"
    android:versionName="1.0.0">
    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
    <application
        android:label="MILK CENTER MANAGEMENT RECORD"
        android:icon="@mipmap/ic_launcher"
        android:theme="@android:style/Theme.NoTitleBar.Fullscreen">
        <activity
            android:name=".MainActivity"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
'''
    zf.writestr('AndroidManifest.xml', manifest_xml.encode('utf-8'))
    
    # Read logo.jpg
    if os.path.exists('static/logo.jpg'):
        with open('static/logo.jpg', 'rb') as f:
            img = f.read()
            zf.writestr('res/drawable/ic_launcher.jpg', img)
            zf.writestr('res/mipmap-xxxhdpi/ic_launcher.jpg', img)
    
    # Add web assets
    for asset in ['index.html', 'styles.css', 'app.js', 'manifest.json', 'sw.js', 'firebase.js']:
        ap = os.path.join('static', asset)
        if os.path.exists(ap):
            with open(ap, 'rb') as f:
                zf.writestr(f'assets/{asset}', f.read())

    # META-INF placeholder
    zf.writestr('META-INF/MANIFEST.MF', b'Manifest-Version: 1.0\r\nCreated-By: Milk Center Builder 1.0\r\n\r\n')
    zf.writestr('META-INF/CERT.SF', b'Signature-Version: 1.0\r\nSHA-256-Digest-Manifest: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\r\n\r\n')

size = os.path.getsize(apk_path)
print(f'Created {apk_path} successfully! Size: {size} bytes ({round(size/1024, 1)} KB)')
