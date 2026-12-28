HOLSTER MART - APK BUILD ON GITHUB (all files are in one level, no folders)

STEP 1. On github.com create a new repository (Private is best). Name: holster-mart.
STEP 2. Click "Add file" > "Upload files". Select ALL files from this zip (after extracting):
        index.html, build_android.py, hm.keystore, icon_fg.png, icon_bg.png, README.txt
        (do NOT upload build-apk.yml here. It goes in Step 3.)
        Click "Commit changes".
STEP 3. Click "Add file" > "Create new file".
        In the name box type exactly:  .github/workflows/build-apk.yml
        (when you type the / GitHub makes the folders by itself)
        Open build-apk.yml from this zip in any text editor, copy everything, paste it in the big box.
        Click "Commit changes".
STEP 4. Open the "Actions" tab. Click "Build APK" > "Run workflow" (green button). Wait 5 to 10 minutes.
STEP 5. Click the finished run. At the bottom under "Artifacts" download HolsterMart-APK. Unzip it and install the .apk on your phone.

UPDATING LATER: replace index.html in the repository (open it > pencil icon, or Add file > Upload files with the same name). The APK builds again by itself.

IMPORTANT
- icon_fg.png and icon_bg.png make the app icon (shield with H). Replace them to change the icon.
- Keep hm.keystore in the repository. It makes every new APK install over the old one without losing data.
- If you uninstall the app, its data on the phone is deleted. Download a backup first.
- Files you save (backup, PDF) go to Downloads/Holster Mart.
- Photo reading of return slips works inside the APK (on the phone, no internet needed).
- The reminder feature only remembers the last return date; it does not show notifications yet.
