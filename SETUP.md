# Complete Setup Guide

## Prerequisites
- Windows PowerShell
- Python 3.7+ 
- FFmpeg binaries (already in `bin/` folder)

## Step-by-Step Setup

### 1. Install/Update Dependencies
```powershell
# Update yt-dlp to latest version (CRITICAL for 403 fixes)
pip install --upgrade yt-dlp

# Or install all dependencies from requirements.txt
pip install -r requirements.txt --upgrade
```

### 2. Verify Installation
```powershell
# Check yt-dlp version (should be 2026.3.17 or higher)
python -c "import yt_dlp; print(f'yt-dlp version: {yt_dlp.__version__}')"

# Check FFmpeg exists
Test-Path ".\bin\ffmpeg.exe"
# Should return: True

# Check templates folder
Test-Path ".\templates\index.html"
# Should return: True
```

### 3. Run the Application
```powershell
# Navigate to project directory if needed
cd C:\Users\Administrator\PycharmProjects\stellarstellar

# Start the Flask app
python myservices.py
```

### 4. Access the Application
Open your browser and go to:
```
http://localhost:5000
```

## What's Included in This Fix

### Code Changes
✅ **Modern Browser Headers** - Updated to Chrome 120 user agent  
✅ **Enhanced Error Handling** - Specific 403 error messages  
✅ **Logging System** - Detailed logs for debugging  
✅ **Retry Logic** - 5 retries for network resilience  
✅ **Absolute Paths** - Works from any directory  
✅ **HTTP Optimizations** - Proper headers for YouTube authentication  

### New Documentation
📄 **README.md** - General project information  
📄 **TROUBLESHOOTING.md** - Complete troubleshooting guide  
📄 **TEST_COMMANDS.md** - Test commands and verification  
📄 **FIX_SUMMARY.md** - What was fixed  
📄 **SETUP.md** - This file  

### Updated Files
🔧 **myservices.py** - Enhanced with fixes  
🔧 **requirements.txt** - Latest versions  

## Common Setup Issues

### Issue: "Module not found: yt_dlp"
```powershell
pip install --upgrade yt_dlp
```

### Issue: "FFmpeg not found"
```powershell
# Verify FFmpeg is in bin folder
Get-ChildItem ".\bin\" | Where-Object { $_.Name -like "ffmpeg*" }

# If not found, download from https://ffmpeg.org/download.html
```

### Issue: "Port 5000 already in use"
```python
# Edit myservices.py, change port on last line:
app.run(debug=True, port=8000)  # Use 8000 instead
```

### Issue: "Template not found"
```powershell
# Make sure templates folder exists
Get-ChildItem ".\templates\"
# Should list: index.html

# If missing, download from the project repository
```

## Testing the Setup

### Quick Test: Search
```powershell
# While app is running, open another PowerShell:
$response = Invoke-WebRequest -Uri "http://localhost:5000/search?q=Imagine"
$response.Content | ConvertFrom-Json | Select-Object -First 1
```

### Quick Test: Stream
```powershell
# Get a video ID from search, then test stream
Invoke-WebRequest -Uri "http://localhost:5000/stream/dQw4w9WgXcQ" -OutFile "test.mp3"
```

## Performance Expectations

- **First search**: 2-5 seconds (YouTube API call)
- **First stream**: 10-30 seconds (download + conversion)
- **Cached stream**: < 1 second (served from disk)

## Troubleshooting 403 Error

If you still get "HTTP Error 403: Forbidden":

1. **Update yt-dlp** (most important)
   ```powershell
   pip install --upgrade yt-dlp
   ```

2. **Try different video** - Some videos are region-locked

3. **Wait 1-2 hours** - YouTube may have rate-limited your IP

4. **Check logs** - Look at the terminal output for details
   ```
   ERROR:__main__:Error downloading...: HTTP Error 403
   ```

5. **See TROUBLESHOOTING.md** - More detailed solutions

## Virtual Environment (Optional but Recommended)

```powershell
# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run app
python myservices.py

# Deactivate when done
deactivate
```

## Running as Background Service

To keep the app running in the background:

```powershell
# Open new PowerShell window and run:
python myservices.py

# Or use nohup alternative on Windows
Start-Process python -ArgumentList "myservices.py" -WindowStyle Hidden
```

## File Structure After Setup

```
stellarstellar/
├── bin/
│   ├── ffmpeg.exe
│   ├── ffplay.exe
│   └── ffprobe.exe
├── downloads/           (created automatically)
│   └── *.mp3           (cached MP3 files)
├── templates/
│   └── index.html
├── myservices.py       (main app)
├── requirements.txt    (dependencies)
├── README.md
├── TROUBLESHOOTING.md
├── FIX_SUMMARY.md
├── TEST_COMMANDS.md
└── SETUP.md           (this file)
```

## Next Steps

1. ✅ Install dependencies
2. ✅ Run the application
3. ✅ Open http://localhost:5000
4. ✅ Search for a popular song
5. ✅ Click to play
6. ✅ Enjoy!

## Support & Resources

- **yt-dlp GitHub**: https://github.com/yt-dlp/yt-dlp
- **Flask Documentation**: https://flask.palletsprojects.com/
- **FFmpeg Documentation**: https://ffmpeg.org/documentation.html

## Important Notes

⚠️ **Legal**: Only download music you have permission to download. Respect copyright.

⚠️ **TOS**: This tool violates YouTube's Terms of Service. Use at your own risk.

⚠️ **Maintenance**: YouTube constantly updates defenses. Keep yt-dlp updated!

⚠️ **Rate Limiting**: If you get 403 errors, wait before retrying.

---

**Last Updated**: March 30, 2026  
**yt-dlp Version**: 2026.3.17+  
**Status**: ✅ All 403 fixes applied

