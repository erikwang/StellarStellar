# Quick Reference - Stellar Music Streaming Service

## 🚀 Quick Start (30 seconds)

```powershell
# 1. Update yt-dlp
pip install --upgrade yt-dlp

# 2. Start the service
python myservices.py

# 3. Open browser
# http://localhost:5000
```

## 📝 API Endpoints

| Endpoint | Method | Purpose | Example |
|----------|--------|---------|---------|
| `/` | GET | Home page | `http://localhost:5000/` |
| `/search` | GET | Search songs | `http://localhost:5000/search?q=Imagine` |
| `/stream/<id>` | GET | Stream MP3 | `http://localhost:5000/stream/dQw4w9WgXcQ` |

## 🛠️ Common Commands

```powershell
# Update dependencies
pip install --upgrade yt-dlp

# Check yt-dlp version
python -c "import yt_dlp; print(yt_dlp.__version__)"

# Test search
$response = Invoke-WebRequest -Uri "http://localhost:5000/search?q=Imagine"
$response.Content | ConvertFrom-Json

# Clear cache
Remove-Item .\downloads\*.mp3 -Force

# Check FFmpeg
Test-Path ".\bin\ffmpeg.exe"
```

## ❌ Common Issues & Fixes

| Issue | Solution |
|-------|----------|
| HTTP 403 Forbidden | `pip install --upgrade yt-dlp` |
| FFmpeg not found | Download from ffmpeg.org, put in `bin/` folder |
| Module not found | `pip install flask yt-dlp` |
| Port 5000 in use | Change port in myservices.py (last line) |
| Template not found | Check `templates/index.html` exists |

## 📊 Project Structure

```
stellarstellar/
├── myservices.py          Main app
├── bin/
│   └── ffmpeg.exe         FFmpeg binary
├── downloads/             MP3 cache
├── templates/
│   └── index.html         Web UI
└── requirements.txt       Dependencies
```

## 📚 Documentation

- **README.md** - Project overview
- **SETUP.md** - Full setup guide
- **TROUBLESHOOTING.md** - Detailed troubleshooting
- **TEST_COMMANDS.md** - Test and verify
- **SOLUTION.md** - What was fixed
- **FIX_SUMMARY.md** - Technical details

## ⚡ Performance Tips

1. **First search**: 2-5 seconds (YouTube API)
2. **First stream**: 10-30 seconds (download + convert)
3. **Cached stream**: < 1 second (from disk)

Enable caching by replaying same song = instant!

## 🔐 Security Notes

- ⚠️ Violates YouTube TOS - use for personal use only
- ⚠️ Respect copyright laws
- ⚠️ YouTube may block your IP if you download too much
- ⚠️ Some videos have regional restrictions

## 🆘 Emergency Fixes

```powershell
# 1. Update yt-dlp (solves 80% of issues)
pip install --upgrade yt-dlp

# 2. If still failing, restart Flask
# Stop the app (Ctrl+C) and run again
python myservices.py

# 3. If that fails, clear cache and retry
Remove-Item .\downloads\* -Force
python myservices.py

# 4. Last resort - full reinstall
pip install -r requirements.txt --force-reinstall
python myservices.py
```

## 📊 Logs to Watch For

```
# Good signs:
INFO:__main__:Searching for: ...
INFO:__main__:Found X songs
INFO:__main__:Download successful

# Bad signs:
ERROR:__main__:Error downloading
ERROR:__main__:HTTP Error 403: Forbidden
ERROR:__main__:FFmpeg not found
```

## 💡 Tips & Tricks

1. **Popular videos are safer** - Try "Imagine John Lennon" or "Bohemian Rhapsody"
2. **Cached videos play instantly** - Downloaded files stay in `downloads/` folder
3. **Clear cache to free space** - `Remove-Item .\downloads\*.mp3`
4. **Check logs for details** - Run `python myservices.py` in terminal to see logs

## 📞 Resources

- **yt-dlp GitHub**: https://github.com/yt-dlp/yt-dlp
- **Flask Docs**: https://flask.palletsprojects.com/
- **FFmpeg**: https://ffmpeg.org/download.html

## ✅ Verification Checklist

- [ ] yt-dlp version is 2026.3.17+
- [ ] FFmpeg is in `bin/` folder
- [ ] `templates/index.html` exists
- [ ] Flask starts on http://localhost:5000
- [ ] Can search for songs
- [ ] Can download and stream

## 🎯 Next Steps

1. ✅ `pip install --upgrade yt-dlp`
2. ✅ `python myservices.py`
3. ✅ Open http://localhost:5000
4. ✅ Search and enjoy!

---

**Version**: 1.0  
**Status**: ✅ Working  
**Last Updated**: March 30, 2026

