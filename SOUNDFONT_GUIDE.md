# SoundFont Setup Guide

## What You Need

For FluidSynth, you need a **SoundFont file (.sf2)** - this is a sampler file format, NOT a plugin (VST/AU/CLAP/LV2).

## Recommended SoundFonts (Free)

### Option 1: FluidR3_GM (Recommended - High Quality, ~140MB)

1. Visit: https://member.keymusician.com/Member/FluidR3_GM/index.html
2. Register (free, just email)
3. Download `FluidR3_GM.sf2`
4. Save to: `~/soundfonts/FluidR3_GM.sf2`

### Option 2: GeneralUser GS (Good Quality, ~30MB)

1. Visit: https://www.schristiancollins.com/generaluser.php
2. Click "Download GeneralUser GS v1.471"
3. Download the ZIP file
4. Extract the `.sf2` file
5. Save to: `~/soundfonts/GeneralUser_GS_1.471.sf2`

### Option 3: SGM-V2.01 (Good Quality, ~230MB)

1. Visit: https://musical-artifacts.com/artifacts/57
2. Click the download link
3. Save the `.sf2` file to: `~/soundfonts/SGM-V2.01.sf2`

## Quick Setup Steps

1. **Download** one of the soundfonts above
2. **Place** the `.sf2` file in `~/soundfonts/` (create the folder if needed):
   ```bash
   mkdir -p ~/soundfonts
   # Move your downloaded .sf2 file there
   ```

3. **Update config.py** - Open `config.py` and set:
   ```python
   SOUNDFONT_PATH = "/Users/rachel/soundfonts/FluidR3_GM.sf2"
   ```
   (Replace with your actual filename and path)

4. **Test** it works:
   ```bash
   fluidsynth -a coreaudio ~/soundfonts/your_soundfont.sf2
   ```
   (Press Ctrl+C to exit)

## Verify It's Working

After setting up, run:
```bash
./run.sh
```

If you see "Using soundfont: /path/to/your/soundfont.sf2", you're all set!

