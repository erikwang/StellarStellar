# iPhone Transfer - Quick Start Guide

## 🎯 Get Songs to Your iPhone in 3 Steps

### Step 1: Start the Service
```powershell
python myservices.py
```

Look at the terminal output. You'll see something like:
```
 * Running on http://127.0.0.1:5000
```

Note your computer's local IP address (e.g., `192.168.1.100`)

### Step 2: Search & Download Songs
Open your browser:
```
http://localhost:5000
```

1. Search for a song (e.g., "Imagine")
2. Click to play/download
3. Wait for download to complete (10-30 seconds)
4. Repeat for more songs

### Step 3: Transfer to iPhone
On your **iPhone** connected to the **same WiFi**:

1. Open Safari
2. Type in address bar:
   ```
   http://192.168.1.100:5000/library-ui
   ```
   (Replace `192.168.1.100` with your computer's IP)

3. You'll see the library page with all your songs
4. Click "Download" on any song
5. Select "Save to Files"
6. Open Files app and tap the MP3
7. Choose "Open in..." → Select a music app
8. Enjoy! 🎵

---

## 📱 If You Don't Know Your Computer's IP

### Option 1: Terminal (Easiest)
```powershell
ipconfig | findstr "IPv4"
```

Look for a line like:
```
IPv4 Address  . . . . . . . . . . . : 192.168.1.100
```

Use that IP!

### Option 2: From Browser
On the same computer, visit:
```
http://localhost:5000/api/server-info
```

You'll see:
```json
{
  "local_ip": "192.168.1.100",
  "library_url": "http://192.168.1.100:5000/library-ui"
}
```

Copy the `local_ip` value!

### Option 3: Look at Terminal
When you run `python myservices.py`, the terminal shows connection info.

---

## 🎧 Three Ways to Access

### Method 1: Library UI (Recommended)
```
http://192.168.1.100:5000/library-ui
```
✅ Beautiful interface
✅ See file sizes
✅ One-click download
✅ Auto-refreshes

### Method 2: Direct Download
```
http://192.168.1.100:5000/download/Song Name.mp3
```
✅ Direct download
✅ Works with any device
✅ No refresh needed

### Method 3: API List
```
http://192.168.1.100:5000/library
```
✅ JSON format
✅ For developers
✅ Machine readable

---

## 🎵 What Happens After Download

### Option A: Save to iPhone Files
1. Download completes
2. iOS asks "Save to Files?"
3. Choose location
4. File appears in Files app

### Option B: Open in Music App
1. Download completes
2. Choose "Open in" → Apple Music (or other app)
3. Song plays immediately
4. May be added to library

### Option C: Manual File Management
1. Save to Files app
2. Open Files app
3. Navigate to Downloads
4. Tap MP3 file
5. Choose music app

---

## ❓ Quick Troubleshooting

### "Connection refused"
- ✅ Check computer and iPhone on same WiFi
- ✅ Check IP address is correct
- ✅ Check service is running (`python myservices.py`)
- ✅ Check firewall allows port 5000

### "File not found"
- ✅ Download song first on main page
- ✅ Wait for download to complete
- ✅ Refresh library page (swipe down)
- ✅ Check file exists in downloads folder

### "File won't play"
- ✅ Try different app (VLC, Spotify, etc.)
- ✅ Check file size > 0 bytes
- ✅ Download again
- ✅ Ensure download completed

### "Can't see iPhone on WiFi"
- ✅ Connect iPhone to WiFi network
- ✅ Long press WiFi network to confirm
- ✅ Check WiFi password is correct
- ✅ Restart WiFi on both devices

---

## 💡 Pro Tips

### Tip 1: Bookmark the Library
Save this URL on iPhone:
```
http://192.168.1.100:5000/library-ui
```
Tap bookmark → Add to Home Screen for quick access!

### Tip 2: Download Multiple Songs
1. Open library in iPhone
2. Open each link in new tab
3. Download from each tab
4. iOS queues downloads

### Tip 3: Organize with Playlists
1. Download songs to iPhone
2. Open Apple Music
3. Create playlist
4. Add downloaded songs
5. Organize by artist/genre

### Tip 4: Fast WiFi
- Use 5GHz WiFi (if available)
- Large files (~3MB) download in seconds
- Check WiFi signal strength

### Tip 5: Share with Others
1. Note your IP: `192.168.1.100`
2. Share URL with others on same WiFi:
   ```
   http://192.168.1.100:5000/library-ui
   ```
3. They can download songs too!

---

## 📊 Common File Sizes

| Song Type | Size | Download Time |
|-----------|------|---|
| 3-minute pop song | 2-3 MB | 2-5 seconds |
| 4-minute average | 3-4 MB | 3-7 seconds |
| 5-minute long | 4-5 MB | 4-10 seconds |

Times depend on WiFi speed!

---

## 🔗 Quick Links

From iPhone, you can access:

| What | URL |
|-----|-----|
| Search & Stream | `http://IP:5000` |
| Download Library | `http://IP:5000/library-ui` |
| JSON API | `http://IP:5000/library` |
| Server Info | `http://IP:5000/api/server-info` |

(Replace `IP` with your computer's IP address)

---

## ✅ Verify It Works

### Quick Test
1. Start service: `python myservices.py`
2. Download a song: http://localhost:5000
3. Open on iPhone: http://YOUR_IP:5000/library-ui
4. See the song in library? ✅
5. Click Download? ✅
6. File saved to iPhone? ✅

If all checks pass, you're ready to go! 🎵

---

## 📞 Still Need Help?

1. Read **IPHONE_TRANSFER.md** for detailed guide
2. Check **TROUBLESHOOTING.md** for solutions
3. Verify WiFi connection and IP address
4. Restart service and try again

---

**Status**: ✅ Ready to Use  
**Feature**: WiFi iPhone Transfer  
**Date**: March 30, 2026

