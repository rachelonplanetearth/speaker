#!/bin/bash
# Helper script to set up soundfont for vibe-to-music

SOUNDFONT_DIR="$HOME/soundfonts"
CONFIG_FILE="config.py"

echo "Soundfont Setup for vibe-to-music"
echo "=================================="
echo ""

# Create soundfont directory
mkdir -p "$SOUNDFONT_DIR"

echo "This script will help you set up a soundfont."
echo ""
echo "Option 1: Download GeneralUser GS (Free, no registration required)"
echo "Option 2: Manual setup (you download and place the file)"
echo ""
read -p "Choose option (1 or 2): " choice

if [ "$choice" == "1" ]; then
    echo ""
    echo "Downloading GeneralUser GS soundfont..."
    echo "This is a free, high-quality General MIDI soundfont."
    echo ""
    
    # Try to download using curl
    DOWNLOAD_URL="https://www.schristiancollins.com/soundfonts/GeneralUser_GS_1.471.zip"
    ZIP_FILE="$SOUNDFONT_DIR/GeneralUser_GS.zip"
    
    if command -v curl &> /dev/null; then
        echo "Downloading from $DOWNLOAD_URL..."
        curl -L -o "$ZIP_FILE" "$DOWNLOAD_URL" 2>&1 | grep -E "(Downloading|%|completed)"
        
        if [ -f "$ZIP_FILE" ]; then
            echo "Extracting..."
            cd "$SOUNDFONT_DIR"
            if command -v unzip &> /dev/null; then
                unzip -q "$ZIP_FILE" 2>/dev/null
                # Find the .sf2 file
                SF2_FILE=$(find . -name "*.sf2" -type f | head -1)
                if [ -n "$SF2_FILE" ]; then
                    SF2_PATH="$SOUNDFONT_DIR/$(basename "$SF2_FILE")"
                    # Move to soundfont dir if it's in a subdirectory
                    if [ "$(dirname "$SF2_FILE")" != "." ]; then
                        mv "$SF2_FILE" "$SOUNDFONT_DIR/"
                        SF2_PATH="$SOUNDFONT_DIR/$(basename "$SF2_FILE")"
                    fi
                    echo "✅ Soundfont extracted: $SF2_PATH"
                    rm -f "$ZIP_FILE"
                else
                    echo "❌ Could not find .sf2 file in archive"
                    exit 1
                fi
            else
                echo "❌ unzip not found. Please extract $ZIP_FILE manually"
                exit 1
            fi
        else
            echo "❌ Download failed. Please download manually from:"
            echo "   https://www.schristiancollins.com/generaluser.php"
            exit 1
        fi
    else
        echo "❌ curl not found. Please download manually:"
        echo "   1. Visit: https://www.schristiancollins.com/generaluser.php"
        echo "   2. Download GeneralUser_GS_1.471.zip"
        echo "   3. Extract and place the .sf2 file in $SOUNDFONT_DIR"
        exit 1
    fi
else
    echo ""
    echo "Manual setup:"
    echo "1. Download a soundfont (.sf2 file) from:"
    echo "   - https://www.schristiancollins.com/generaluser.php (GeneralUser GS)"
    echo "   - https://member.keymusician.com/Member/FluidR3_GM/index.html (FluidR3_GM)"
    echo ""
    echo "2. Place the .sf2 file in: $SOUNDFONT_DIR"
    echo ""
    read -p "Enter the full path to your .sf2 file: " SF2_PATH
    
    if [ ! -f "$SF2_PATH" ]; then
        echo "❌ File not found: $SF2_PATH"
        exit 1
    fi
    
    # Copy to soundfont directory if it's not already there
    if [ "$(dirname "$SF2_PATH")" != "$SOUNDFONT_DIR" ]; then
        cp "$SF2_PATH" "$SOUNDFONT_DIR/"
        SF2_PATH="$SOUNDFONT_DIR/$(basename "$SF2_PATH")"
    fi
fi

# Update config.py
if [ -f "$SF2_PATH" ]; then
    echo ""
    echo "Updating config.py..."
    
    # Escape the path for sed
    ESCAPED_PATH=$(echo "$SF2_PATH" | sed 's/\//\\\//g')
    
    # Check if SOUNDFONT_PATH already exists in config
    if grep -q "SOUNDFONT_PATH" "$CONFIG_FILE"; then
        # Update existing line
        if [[ "$OSTYPE" == "darwin"* ]]; then
            # macOS
            sed -i '' "s|SOUNDFONT_PATH = .*|SOUNDFONT_PATH = \"$SF2_PATH\"|" "$CONFIG_FILE"
        else
            # Linux
            sed -i "s|SOUNDFONT_PATH = .*|SOUNDFONT_PATH = \"$SF2_PATH\"|" "$CONFIG_FILE"
        fi
    else
        # Add new line after SOUNDFONT_PATH = None
        if [[ "$OSTYPE" == "darwin"* ]]; then
            # macOS
            sed -i '' "s|SOUNDFONT_PATH = None|SOUNDFONT_PATH = \"$SF2_PATH\"|" "$CONFIG_FILE"
        else
            # Linux
            sed -i "s|SOUNDFONT_PATH = None|SOUNDFONT_PATH = \"$SF2_PATH\"|" "$CONFIG_FILE"
        fi
    fi
    
    echo "✅ Config updated!"
    echo ""
    echo "Soundfont setup complete!"
    echo "Soundfont location: $SF2_PATH"
    echo ""
    echo "You can now run: ./run.sh"
else
    echo "❌ Soundfont file not found: $SF2_PATH"
    exit 1
fi

