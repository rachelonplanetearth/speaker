# Development Guide

## Quick Start

This project uses a structured 4-step feature development process. See `FEATURE_DEVELOPMENT_PROCESS.md` for full details.

## Development Workflow

### For New Features

1. **Plan** (Steps 1-3): Create planning documents in `docs/plans/`
   - Step 1 (optional): Solution assessment for complex features
   - Step 2: Feature description (problem, user stories, requirements)
   - Step 3: Development plan (atomic stages)

2. **Implement** (Step 4): 
   - Create feature branch: `feature/your-feature-name`
   - Commit planning documents first
   - Implement stages one at a time
   - Update implementation summary after each stage
   - Manual smoke testing is sufficient

### File Structure

```
speaker/
├── docs/
│   ├── plans/              # Feature planning documents
│   │   ├── {feature}_step1_solution_assessment.md
│   │   ├── {feature}_step2_feature_description.md
│   │   ├── {feature}_step3_development_plan.md
│   │   └── {feature}_step4_implementation_summary.md
│   ├── ARCHITECTURE.md     # System architecture (this file)
│   └── DEVELOPMENT.md      # Development guide
├── main.py                 # Main application
├── vibe_detector.py        # Vibe detection module
├── music_generator.py      # Music generation module
├── player.py               # MIDI playback module
├── config.py               # Configuration
└── requirements.txt        # Python dependencies
```

## Code Style

- **Python**: Follow PEP 8
- **Docstrings**: Use Google-style docstrings
- **Type Hints**: Use type hints for function signatures
- **Comments**: Explain "why" not "what"

## Testing

Currently manual testing:
- Run `./run.sh` and verify functionality
- Test with different lighting conditions
- Test with multiple faces
- Verify music generation and playback

## Common Tasks

### Adding a New Vibe Signal

1. Add detection method to `VibeDetector`
2. Update `extract_vibe()` to include new signal
3. Update `vibe_changed()` normalization if needed
4. Update `music_generator.py` to use new signal (optional)

### Adding a New Music Generation Algorithm

1. Add new method to `MusicGenerator`
2. Update `generate_from_vibe()` or add selection logic
3. Update config if needed

### Changing Instruments

1. Edit `config.py` INSTRUMENTS dictionary
2. Update instrument selection logic in `music_generator.py` if needed

### Adjusting Sensitivity

1. Edit thresholds in `config.py`
2. Test with different scenarios
3. Document changes if significant

## Git Workflow

### Feature Branches

- Always create feature branch before Step 4 implementation
- Branch naming: `feature/descriptive-name`
- Commit planning docs first, then implement stages

### Commit Messages

- Use clear, descriptive messages
- Reference planning stage if applicable
- Example: "Implement Stage 1: Add brightness normalization"

## Troubleshooting Development Issues

### Import Errors
- Use explicit Python path: `/Library/Frameworks/Python.framework/Versions/3.11/bin/python3`
- Or use `./run.sh` which handles this automatically

### Camera Issues
- Check permissions in System Settings
- Try different camera indices in `config.py`
- Code automatically tries multiple cameras

### Audio Issues
- Verify FluidSynth is installed: `which fluidsynth`
- Check soundfont path in `config.py`
- Test soundfont directly: `fluidsynth -a coreaudio /path/to/soundfont.sf2`

### MediaPipe Warnings
- Normal warnings about inference feedback managers
- Can be ignored unless causing actual issues

## Next Steps for Future Development

Potential features to consider:
- GUI interface (Tkinter or web-based)
- ML-based emotion detection
- Multiple music generation styles
- Audio effects and filters
- Recording/export functionality
- Network streaming
- Multi-camera support
- Real-time visualization

Use the feature development process for any of these!

