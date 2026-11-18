# Troubleshooting Guide - YouTube 403 Forbidden Error

## Problem
When trying to download videos from YouTube, you get this error:
```
yt_dlp.utils.DownloadError: ERROR: unable to download video data: HTTP Error 403: Forbidden
```

## Causes
YouTube frequently changes its anti-scraping measures and may:
- Block requests from certain IPs
- Require specific headers
- Block videos in certain regions
- Require authentication for age-restricted content

## Solutions (In Order)

### 1. **Update yt-dlp (MOST IMPORTANT)**
yt-dlp is actively maintained and frequently updated to handle YouTube changes.

```powershell
pip install --upgrade yt-dlp
```

**This is the #1 solution.** The latest version includes fixes for YouTube's recent 403 errors.

### 2. **Verify FFmpeg Installation**
Make sure FFmpeg is properly installed and in the `bin/` folder:

```powershell
# Check if ffmpeg exists
Test-Path ".\bin\ffmpeg.exe"

# If not present, download from: https://ffmpeg.org/download.html
```

### 3. **Check Your Internet Connection**
YouTube may be blocking your IP. Try:
- Restart your router
- Use a VPN (not ideal, but can help with regional blocks)
- Wait a few minutes and retry (rate limiting)

### 4. **Clear Cache & Try Different Video**
Sometimes specific videos have region/age restrictions:

```powershell
# Clear the downloads folder
Remove-Item .\downloads\*.mp3 -Force

# Try a different, more popular video
```

### 5. **Check Application Logs**
The application logs detailed error messages. Run with:

```powershell
python myservices.py
```

Check the terminal output for detailed error messages that might indicate the real issue.

### 6. **Test with Direct Video URL**
Try downloading a specific video directly:

```powershell
python -c "import yt_dlp; yt_dlp.YoutubeDL({'outtmpl': 'test'}).download(['https://www.youtube.com/watch?v=dQw4w9WgXcQ'])"
```

### 7. **Update Headers (Already in Code)**
The application now includes modern browser headers:
- Chrome 120 User-Agent
- Proper Referer header
- Accept-Language header
- Connection headers

### 8. **Try Alternative Format**
If a specific format is blocked, yt-dlp will automatically try alternatives. The code uses `'format': 'bestaudio/best'` which will fallback to best available.

## Permanent Solutions

### Option A: Use OAuth2 Authentication
Some services require OAuth2. This would need implementation in the code.

### Option B: Use Residential Proxy
Commercial proxies from IPs that YouTube trusts better:
```python
'proxy': 'http://proxy.example.com:8080',
```

### Option C: Request Authentication
Modify code to handle age-restricted content:
```python
'quiet': False,
'no_warnings': False,
'age_limit': None,
```
(Already implemented)

## Quick Fixes Checklist

- [ ] Run `pip install --upgrade yt-dlp`
- [ ] Verify `bin/ffmpeg.exe` exists
- [ ] Try a different video (not region-locked)
- [ ] Check internet connection
- [ ] Clear download cache
- [ ] Check application logs for details
- [ ] Try within an hour (YouTube might be temporarily blocking)

## If Nothing Works

The 403 error from YouTube is usually temporary. Here are your options:

1. **Wait**: YouTube's blocks are often temporary. Try again in 1-2 hours.
2. **Use Different IP**: Connect through a VPN or different network
3. **Contact YouTube**: Report issues at youtube.com/support
4. **Check yt-dlp Issues**: Visit https://github.com/yt-dlp/yt-dlp/issues to see if it's a known issue

## For Developers

If you're modifying the code, make sure to:

```python
# Always use updated user agents
'http_headers': {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Referer': 'https://www.youtube.com/',
}

# Add retries
'retries': 5,
'socket_timeout': 30,
```

## Important Notes

⚠️ **Legal Disclaimer**: Downloading copyrighted music may violate YouTube's Terms of Service and local laws. This tool is for personal/educational use only.

⚠️ **Rate Limiting**: If you get multiple 403 errors, YouTube may have rate-limited your IP. Wait before retrying.

⚠️ **Maintenance Required**: YouTube continuously updates its anti-scraping measures. Keep yt-dlp updated!

