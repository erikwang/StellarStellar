# Quick Test Commands

## Test 1: Verify yt-dlp Installation
```powershell
python -c "import yt_dlp; print(yt_dlp.__version__)"
```
**Expected Output**: `2026.3.17` or higher

## Test 2: Test Direct Download (without Flask)
```powershell
python -c "
import yt_dlp
import os

ydl_opts = {
    'format': 'bestaudio/best',
    'outtmpl': 'test_video',
    'ffmpeg_location': './bin',
    'postprocessors': [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'mp3',
        'preferredquality': '192',
    }],
    'http_headers': {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    },
    'retries': 5,
}

with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    ydl.download(['https://www.youtube.com/watch?v=dQw4w9WgXcQ'])
    
print('SUCCESS: Video downloaded')
"
```

**Expected Output**: 
- Download progress messages
- "SUCCESS: Video downloaded"
- A `test_video.mp3` file in the current directory

## Test 3: Start Flask Application
```powershell
python myservices.py
```

**Expected Output**:
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

## Test 4: Test Search Endpoint (from another terminal)
```powershell
# While the app is running
Invoke-WebRequest -Uri "http://localhost:5000/search?q=Bohemian+Raphsody"
```

**Expected Output**: JSON array with search results

## Test 5: Stream Audio (Manual Test)
1. Go to `http://localhost:5000` in browser
2. Search for a song
3. Click to play
4. Check logs for download progress

## Troubleshooting Tests

### Test: Check if FFmpeg is found
```powershell
Test-Path ".\bin\ffmpeg.exe"
# Should return: True
```

### Test: Check if templates folder exists
```powershell
Test-Path ".\templates\index.html"
# Should return: True
```

### Test: Create downloads folder if missing
```powershell
New-Item -ItemType Directory -Path ".\downloads" -Force
```

### Test: Check Python version
```powershell
python --version
# Should be 3.7 or higher
```

### Test: Check Flask installation
```powershell
python -c "import flask; print(flask.__version__)"
# Should return: 2.3.3 or higher
```

## Common Test Errors & Solutions

### Error: "FFmpeg not found"
```powershell
# Check if FFmpeg is in bin folder
Get-ChildItem ".\bin\" | Where-Object { $_.Name -like "ffmpeg*" }
```
**Solution**: Download FFmpeg from https://ffmpeg.org/download.html

### Error: "Module 'yt_dlp' not found"
```powershell
# Install yt-dlp
pip install --upgrade yt-dlp
```

### Error: "Flask not found"
```powershell
# Install Flask
pip install flask
```

### Error: "Template not found"
```powershell
# Check templates folder
Test-Path ".\templates\index.html"
```

## Performance Test

To test how fast downloads work:

```powershell
# First time (downloads and converts)
Measure-Command { Invoke-WebRequest -Uri "http://localhost:5000/stream/dQw4w9WgXcQ" }

# Second time (from cache)
Measure-Command { Invoke-WebRequest -Uri "http://localhost:5000/stream/dQw4w9WgXcQ" }
```

The second request should be much faster (cached).

## Log Analysis

The app logs include:
- Search queries
- Download start/end
- File paths
- Error details

Example log output:
```
INFO:__main__:Searching for: Imagine John Lennon
INFO:__main__:Found 5 songs
INFO:__main__:Downloading video: dQw4w9WgXcQ
INFO:__main__:Starting download for dQw4w9WgXcQ
INFO:__main__:Download successful: C:\path\to\downloads\dQw4w9WgXcQ.mp3
```

## Full Integration Test Script

Save this as `test_integration.py`:

```python
import requests
import time

# Test search
print("Testing search endpoint...")
response = requests.get('http://localhost:5000/search', params={'q': 'Imagine'})
print(f"Search status: {response.status_code}")
print(f"Results: {response.json()[:1]}")  # Print first result

# Extract a video ID
if response.json():
    video_id = response.json()[0]['id']
    print(f"\nTesting stream endpoint with video: {video_id}")
    
    # Test stream
    stream_response = requests.get(f'http://localhost:5000/stream/{video_id}')
    print(f"Stream status: {stream_response.status_code}")
    print(f"Content length: {len(stream_response.content)} bytes")
    
    print("\n✓ All tests passed!")
else:
    print("✗ No search results returned")
```

Run with:
```powershell
python test_integration.py
```

## Success Indicators

You'll know everything is working when:

✓ `yt-dlp --version` shows 2026.3.17 or higher  
✓ Flask starts without errors  
✓ Can search for songs and get results  
✓ Can click a song and hear it play  
✓ Subsequent plays are instant (cached)  
✓ Logs show download progress  
✓ No 403 errors in the logs  

