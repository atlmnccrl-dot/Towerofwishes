// The game's version as the title screen shows it. The Android build's VERSION_NAME (android/gradle.properties)
// must say the same: test/platform-test.mjs compares the two.
export const VERSION = '1.1.1';
// The separate test page of the new road ships with this set (tools/test-build.mjs sets it in the copy it makes, never
// here): the title says TEST, offers a shortcut to the first door, and every save has its own key.
export const TEST_BUILD = false;
