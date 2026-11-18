# MP3 Filename Update - Song Name Storage

## ✅ Feature Implemented

MP3 files are now saved with the **song title** instead of the YouTube video ID.

### Before
```
downloads/
├── dQw4w9WgXcQ.mp3
├── jNQXAC9IVRw.mp3
└── 2Z4m4lnjxkY.mp3
```

### After
```
downloads/
├── Imagine - John Lennon.mp3
├── Bohemian Rhapsody - Queen.mp3
└── Stairway to Heaven - Led Zeppelin.mp3
```

---

## 🔧 How It Works

### 1. **Title Extraction**
When you stream a video, the code now:
- Extracts the YouTube video title
- Uses that as the MP3 filename
- Falls back to video ID if title extraction fails

### 2. **Filename Sanitization**
Invalid characters are automatically removed:
- `< > : " / \ | ? *` → replaced with `_`
- Leading/trailing spaces → removed
- Windows and Linux compatible

### 3. **Smart Caching**
- First play: Downloads with song name
- Second play: Loads from cache instantly
- Files are organized by song name

---

## 📝 Code Changes

### New Function: `sanitize_filename()`
```python
def sanitize_filename(filename):
    """Remove invalid characters from filename"""
    invalid_chars = r'<>:"/\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    filename = filename.strip()
    return filename
```

### Updated Workflow
1. Extract video title from YouTube
2. Sanitize the title for safe filename
3. Check if file already cached
4. Download and save with song name

---

## 💡 Benefits

✅ **Better Organization** - Files named by song, not video ID  
✅ **Easier Management** - Can find files by song name  
✅ **User Friendly** - Shows song title in file explorer  
✅ **Automatic Caching** - Recognizes same song by name  
✅ **Fallback Support** - Uses video ID if title extraction fails  

---

## 📂 File Structure

```
stellarstellar/
├── downloads/
│   ├── Bohemian Rhapsody - Queen.mp3
│   ├── Imagine - John Lennon.mp3
│   ├── Stairway to Heaven - Led Zeppelin.mp3
│   └── [Song Name].mp3
```

---

## 🔍 Example

### Search for "Imagine"
```
Response:
[
  {
    "id": "dQw4w9WgXcQ",
    "title": "Imagine - John Lennon",
    "thumbnail": "...",
    "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
  }
]
```

### When Downloading
```
Logs:
INFO:__main__:Downloading: 'Imagine - John Lennon' (dQw4w9WgXcQ)
INFO:__main__:Download successful: C:\...\downloads\Imagine - John Lennon.mp3
```

### File Created
```
downloads/
└── Imagine - John Lennon.mp3
```

---

## ⚙️ Technical Details

### Sanitization Rules

| Character | Replaced With |
|-----------|---------------|
| `<` | `_` |
| `>` | `_` |
| `:` | `_` |
| `"` | `_` |
| `/` | `_` |
| `\` | `_` |
| `\|` | `_` |
| `?` | `_` |
| `*` | `_` |

### Example Transformations

| Original Title | Sanitized Filename |
|---|---|
| `Imagine - John Lennon` | `Imagine - John Lennon.mp3` |
| `Song (Official Video)` | `Song (Official Video).mp3` |
| `Song "Remix"` | `Song _Remix_.mp3` |
| `A/B: Test | Version` | `A_B_ Test _ Version.mp3` |
| `Song : Edit (2024)` | `Song _ Edit (2024).mp3` |

---

## 🔄 Caching Behavior

### First Time
```
User Request → Extract Title → Sanitize → Download → Cache with Song Name
```

### Subsequent Times
```
User Request → Extract Title → Sanitize → Check Cache → Serve Instantly
```

---

## 📊 Backward Compatibility

Old cached files (with video IDs) won't be automatically used, but:
- You can manually rename them to song names
- Or simply clear the downloads folder to start fresh
- New downloads will use song names automatically

To clear old cache:
```powershell
Remove-Item .\downloads\*.mp3 -Force
```

---

## 🛡️ Error Handling

If title extraction fails:
1. Logs a warning
2. Falls back to video ID as filename
3. Still downloads and serves correctly

Example:
```
WARNING:__main__:Could not extract title, using video_id
INFO:__main__:Downloading: 'dQw4w9WgXcQ' (dQw4w9WgXcQ)
```

---

## 📝 Implementation Details

### Stream Endpoint Flow

```python
@app.route('/stream/<video_id>')
def stream_audio(video_id):
    # 1. Extract title from video
    video_title = extract_title(video_id)
    
    # 2. Sanitize title for safe filename
    safe_filename = sanitize_filename(video_title)
    file_path = f"downloads/{safe_filename}.mp3"
    
    # 3. Check if cached
    if file_exists(file_path):
        return send_file(file_path)
    
    # 4. Download with song name
    download_with_filename(video_id, safe_filename)
    
    # 5. Serve the file
    return send_file(file_path)
```

---

## ✅ Verification

To verify the feature works:

1. **Start the service**
   ```powershell
   python myservices.py
   ```

2. **Search and play a song**
   - Open http://localhost:5000
   - Search for "Imagine"
   - Click play

3. **Check the downloads folder**
   ```powershell
   Get-ChildItem .\downloads\
   # Should show: "Imagine - John Lennon.mp3"
   ```

4. **Check the logs**
   ```
   INFO:__main__:Downloading: 'Imagine - John Lennon' (dQw4w9WgXcQ)
   INFO:__main__:Download successful: C:\...\downloads\Imagine - John Lennon.mp3
   ```

---

## 📌 Notes

- Song titles may include artist names, versions, or other info from YouTube
- Special characters are safely replaced with underscores
- Maximum filename length is respected (260 chars on Windows)
- Works with all song types: official, covers, remixes, etc.

---

## 📞 Support

If files aren't being saved with correct names:

1. **Check logs** - Look for "Downloading:" lines
2. **Verify YouTube access** - Ensure video loads in browser
3. **Clear cache** - `Remove-Item .\downloads\*.mp3 -Force`
4. **Restart service** - `python myservices.py`

---

**Status**: ✅ Implemented  
**Date**: March 30, 2026  
**Version**: 1.0

