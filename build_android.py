# Creates the Android project in ./android_build from the flat files in this repo.
import os, shutil, base64
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "android_build")
PKG = "com.holstermart.manager"
shutil.rmtree(OUT, ignore_errors=True)

def w(path, text):
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)

w("settings.gradle", """pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }
dependencyResolutionManagement { repositories { google(); mavenCentral() } }
rootProject.name = "HolsterMart"
include(":app")
""")
w("build.gradle", """plugins { id 'com.android.application' version '8.5.2' apply false }
""")
w("gradle.properties", "org.gradle.jvmargs=-Xmx2g\nandroid.useAndroidX=true\n")
w("app/build.gradle", """plugins { id 'com.android.application' }
android {
    namespace '%s'
    compileSdk 34
    defaultConfig {
        applicationId '%s'
        minSdk 29
        targetSdk 34
        versionCode 1
        versionName '1.0'
    }
    signingConfigs {
        main {
            storeFile file('hm.keystore')
            storePassword 'holstermart'
            keyAlias 'hm'
            keyPassword 'holstermart'
        }
    }
    buildTypes {
        release {
            signingConfig signingConfigs.main
            minifyEnabled false
        }
    }
    compileOptions {
        sourceCompatibility JavaVersion.VERSION_17
        targetCompatibility JavaVersion.VERSION_17
    }
}
dependencies {
    implementation 'androidx.webkit:webkit:1.11.0'
    implementation 'com.google.mlkit:text-recognition:16.0.0'
}
""" % (PKG, PKG))

shutil.copy(os.path.join(ROOT, "hm.keystore"), os.path.join(OUT, "app", "hm.keystore"))
os.makedirs(os.path.join(OUT, "app/src/main/assets"), exist_ok=True)
shutil.copy(os.path.join(ROOT, "index.html"), os.path.join(OUT, "app/src/main/assets/index.html"))

w("app/src/main/AndroidManifest.xml", """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.INTERNET" />
    <application
        android:label="Holster Mart"
        android:icon="@mipmap/ic_launcher"
        android:allowBackup="true"
        android:theme="@android:style/Theme.DeviceDefault.NoActionBar">
        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:configChanges="orientation|screenSize|keyboardHidden|smallestScreenSize|screenLayout|uiMode"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
""")
os.makedirs(os.path.join(OUT, "app/src/main/res/drawable-nodpi"), exist_ok=True)
shutil.copy(os.path.join(ROOT, "icon_fg.png"), os.path.join(OUT, "app/src/main/res/drawable-nodpi/ic_fg.png"))
shutil.copy(os.path.join(ROOT, "icon_bg.png"), os.path.join(OUT, "app/src/main/res/drawable-nodpi/ic_bg.png"))
w("app/src/main/res/mipmap-anydpi/ic_launcher.xml", """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_bg" />
    <foreground android:drawable="@drawable/ic_fg" />
</adaptive-icon>
""")

w("app/src/main/java/com/holstermart/manager/MainActivity.java", r'''package com.holstermart.manager;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.ContentValues;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.net.Uri;
import android.os.Bundle;
import android.os.Environment;
import android.provider.MediaStore;
import android.util.Base64;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import androidx.webkit.WebViewAssetLoader;

import com.google.mlkit.vision.common.InputImage;
import com.google.mlkit.vision.text.TextRecognition;
import com.google.mlkit.vision.text.latin.TextRecognizerOptions;

import org.json.JSONObject;

import java.io.OutputStream;

public class MainActivity extends Activity {
    private static final int REQ_FILE = 7;
    private static final String HOST = "appassets.androidplatform.net";
    private WebView web;
    private ValueCallback<Uri[]> chooser;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        web = new WebView(this);
        setContentView(web);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(true);
        s.setUseWideViewPort(true);          // honour the page's viewport meta (same as Chrome)
        s.setLoadWithOverviewMode(false);
        s.setTextZoom(100);
        s.setSupportZoom(false);             // no pinch zoom, like a normal Android app
        s.setBuiltInZoomControls(false);
        s.setDisplayZoomControls(false);
        getWindow().setStatusBarColor(0xFF0B1426);
        getWindow().setNavigationBarColor(0xFF0B1426);

        final WebViewAssetLoader loader = new WebViewAssetLoader.Builder()
                .addPathHandler("/assets/", new WebViewAssetLoader.AssetsPathHandler(this))
                .build();
        web.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                return loader.shouldInterceptRequest(r.getUrl());
            }
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                Uri u = r.getUrl();
                if (HOST.equals(u.getHost())) return false;
                try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception e) { }
                return true;
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView w, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (chooser != null) chooser.onReceiveValue(null);
                chooser = cb;
                try {
                    startActivityForResult(p.createIntent(), REQ_FILE);
                } catch (Exception e) {
                    chooser = null;
                    return false;
                }
                return true;
            }
        });
        web.addJavascriptInterface(new SaveBridge(), "AndroidSave");
        web.addJavascriptInterface(new OcrBridge(), "AndroidOcr");
        web.addJavascriptInterface(new RemindBridge(), "AndroidRemind");
        web.loadUrl("https://" + HOST + "/assets/index.html");
    }

    @Override
    protected void onActivityResult(int req, int res, Intent data) {
        if (req == REQ_FILE) {
            if (chooser != null) {
                chooser.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(res, data));
                chooser = null;
            }
            return;
        }
        super.onActivityResult(req, res, data);
    }

    @Override
    public void onBackPressed() {
        web.evaluateJavascript(
                "(function(){var b=document.getElementById('back');if(b&&b.offsetParent){b.click();return 1}return 0})()",
                r -> { if (!"1".equals(r)) finish(); });
    }

    private void toast(final String t) {
        runOnUiThread(() -> Toast.makeText(MainActivity.this, t, Toast.LENGTH_LONG).show());
    }

    private void js(final String code) {
        runOnUiThread(() -> web.evaluateJavascript(code, null));
    }

    // window.AndroidSave.saveFile(name, base64, mime)  -> Downloads/Holster Mart
    private class SaveBridge {
        @JavascriptInterface
        public void saveFile(String name, String b64, String mime) {
            try {
                byte[] d = Base64.decode(b64, Base64.DEFAULT);
                String m = (mime == null || mime.isEmpty()) ? "application/octet-stream" : mime;
                ContentValues v = new ContentValues();
                v.put(MediaStore.Downloads.DISPLAY_NAME, name);
                v.put(MediaStore.Downloads.MIME_TYPE, m);
                v.put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/Holster Mart");
                Uri u = getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, v);
                if (u == null) throw new Exception("storage error");
                try (OutputStream o = getContentResolver().openOutputStream(u)) { o.write(d); }
                toast("Saved in Downloads/Holster Mart: " + name);
                if (m.equals("application/pdf") || m.startsWith("image/")) {
                    Intent i = new Intent(Intent.ACTION_VIEW);
                    i.setDataAndType(u, m);
                    i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
                    try { startActivity(i); } catch (ActivityNotFoundException e) { }
                }
            } catch (Throwable e) {
                toast("Could not save: " + e.getMessage());
            }
        }
    }

    // window.AndroidOcr.read(base64Image) -> calls window.__ocr(text) or window.__ocrFail()
    private class OcrBridge {
        @JavascriptInterface
        public void read(final String b64) {
            new Thread(() -> {
                try {
                    byte[] d = Base64.decode(b64, Base64.DEFAULT);
                    BitmapFactory.Options o = new BitmapFactory.Options();
                    o.inJustDecodeBounds = true;
                    BitmapFactory.decodeByteArray(d, 0, d.length, o);
                    int big = Math.max(o.outWidth, o.outHeight), sample = 1;
                    while (big / sample > 3000) sample *= 2;
                    o = new BitmapFactory.Options();
                    o.inSampleSize = sample;
                    Bitmap bmp = BitmapFactory.decodeByteArray(d, 0, d.length, o);
                    if (bmp == null) { js("window.__ocrFail&&window.__ocrFail()"); return; }
                    TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)
                            .process(InputImage.fromBitmap(bmp, 0))
                            .addOnSuccessListener(t -> js("window.__ocr&&window.__ocr(" + JSONObject.quote(t.getText()) + ")"))
                            .addOnFailureListener(e -> js("window.__ocrFail&&window.__ocrFail()"));
                } catch (Throwable e) {
                    js("window.__ocrFail&&window.__ocrFail()");
                }
            }).start();
        }
    }

    // window.AndroidRemind.setLastReturn(dateText): only remembered for now, no notification is shown
    private class RemindBridge {
        @JavascriptInterface
        public void setLastReturn(String s) {
            SharedPreferences p = getSharedPreferences("hm", MODE_PRIVATE);
            p.edit().putString("lastReturn", s == null ? "" : s).apply();
        }
    }
}
''')
print("Android project created in", OUT)
