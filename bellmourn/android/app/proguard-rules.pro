# The JavaScript bridge: its methods are called by name from the game's JavaScript.
-keepclassmembers class com.bledinkstudios.bellmourn.NativeBridge {
    @android.webkit.JavascriptInterface <methods>;
}
-keepattributes JavascriptInterface
