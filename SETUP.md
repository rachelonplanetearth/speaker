# Setup Guide - macOS

## ✅ Step 1: Python Dependencies (COMPLETED)

All Python packages are now installed:
- ✅ pretty-midi
- ✅ opencv-python  
- ✅ mediapipe
- ✅ numpy

## ⚠️ Step 2: Grant Camera Permission

macOS requires explicit permission to access your camera:

1. **First time running**: When you run `python3 main.py`, macOS will prompt you to grant camera access. Click "Allow" or "OK".

2. **If you denied permission**: 
   - Go to **System Settings** (or System Preferences on older macOS)
   - Go to **Privacy & Security** → **Camera**
   - Find your terminal app (Terminal, iTerm, etc.) in the list
   - Check the box to allow camera access
   - Or find Python in the list and enable it

3. **Alternative**: You can also grant permission via Terminal:
   ```bash
   # This will open System Settings to the Camera privacy section
   open "x-apple.systempreferences:com.apple.preference.security?Privacy_Camera"
   ```

## ⚠️ Step 3: Install Soundfont

FluidSynth needs a soundfont file to generate audio. Here are your options:

### Option A: Download FluidR3_GM (Recommended - Free, High Quality)

1. Visit: https://member.keymusician.com/Member/FluidR3_GM/index.html
2. Register (free) and download `FluidR3_GM.sf2`
3. Move it to a convenient location:
   ```bash
   # Create directory if it doesn't exist
   mkdir -p ~/soundfonts
   
   # Move the downloaded FluidR3_GM.sf2 to ~/soundfonts/
   mv ~/Downloads/FluidR3_GM.sf2 ~/soundfonts/
   ```
4. Update `config.py`:
   ```python
   SOUNDFONT_PATH = "/Users/rachel/soundfonts/FluidR3_GM.sf2"
   ```
   (Replace `rachel` with your username)

### Option B: Download GeneralUser GS (Free, No Registration)

1. Visit: https://www.schristiancollins.com/generaluser.php
2. Download `GeneralUser_GS_1.471.sf2`
3. Move it to `~/soundfonts/` (create the directory first)
4. Update `config.py` with the path

### Option C: Use a Smaller Soundfont (Quick Test)

For a quick test, you can download a smaller soundfont:
1. Search for "free sf2 soundfont" online
2. Download any General MIDI compatible soundfont (.sf2 file)
3. Place it somewhere and update `config.py`

## Step 4: Test the Application

Once camera permission is granted and soundfont is configured:

```bash
python3 main.py
```

The app should:
1. Start your webcam
2. Begin capturing frames
3. Generate music based on the room vibe

## Troubleshooting

### "Could not start webcam"
- Check camera permissions (see Step 2 above)
- Make sure no other app is using the camera
- Try closing Zoom, FaceTime, or other video apps

### "Soundfont not found"
- Make sure the path in `config.py` is correct
- Use absolute path (starting with `/`)
- Check that the file exists: `ls -la /path/to/your/soundfont.sf2`

### "fluidsynth: command not found"
- FluidSynth is already installed ✅
- If you get this error, try: `brew install fluid-synth`

### No audio output
- Check your system volume
- Try running fluidsynth manually:
  ```bash
  fluidsynth -a coreaudio /path/to/your/soundfont.sf2
  ```
- If that works, the issue is in the Python code

## Quick Test Commands

Test camera access:
```bash
python3 -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera FAILED'); cap.release()"
```

Test soundfont:
```bash
fluidsynth -a coreaudio /path/to/your/soundfont.sf2
# (Press Ctrl+C to exit)
```

Test all imports:
```bash
python3 -c "import pretty_midi, cv2, mediapipe, numpy; print('All imports OK!')"
```

