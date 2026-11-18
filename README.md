# Stellar - YouTube Music Streaming Service

A Flask-based web application that allows you to search for songs on YouTube and stream them as MP3 audio files.

## Overview

Stellar is a simple music streaming service that:
- Searches YouTube for songs based on user queries
- Downloads videos from YouTube
- Converts them to MP3 format using FFmpeg
- Streams the audio files directly to the client
- Caches downloaded files for faster access

## Prerequisites

Before you get started, make sure you have the following installed:

- **Python 3.7+**: [Download Python](https://www.python.org/downloads/)
- **FFmpeg**: Required for audio conversion
  - Windows: Download from [FFmpeg official site](https://ffmpeg.org/download.html)
  - The project includes FFmpeg binaries in the `bin/` folder

## Installation

### 1. Clone/Download the Project

Navigate to your project directory:
```bash
cd C:\Users\Administrator\PycharmProjects\stellarstellar
```

### 2. Create a Virtual Environment (Recommended)

```bash
python -m venv venv
```

Activate the virtual environment:
- **Windows PowerShell**: `.\venv\Scripts\Activate.ps1`
- **Windows Command Prompt**: `venv\Scripts\activate.bat`

### 3. Install Dependencies

```bash
pip install flask yt-dlp
```

Alternatively, create a `requirements.txt` file:
```
Flask==2.3.0
yt-dlp==2023.12.30
```

Then install with:
```bash
pip install -r requirements.txt
```

## Project Structure

```
stellarstellar/
├── myservices.py           # Main Flask application
├── bin/                    # FFmpeg binaries
│   ├── ffmpeg.exe
│   ├── ffplay.exe
│   └── ffprobe.exe
├── downloads/              # Downloaded MP3 files (auto-created)
├── templates/
│   └── index.html          # Web UI template
└── README.md               # This file
```

## Starting the Service

### Quick Start

```bash
python myservices.py
```

The application will start on `http://localhost:5000`

### With Virtual Environment

```bash
# Activate virtual environment first
.\venv\Scripts\Activate.ps1

# Then run the service
python myservices.py
```

### Output

You should see output similar to:
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

## API Endpoints

### 1. **Homepage**
- **URL**: `/`
- **Method**: `GET`
- **Description**: Serves the web UI (index.html)
- **Response**: HTML page

### 2. **Search Songs**
- **URL**: `/search`
- **Method**: `GET`
- **Parameters**: 
  - `q` (required): Search query
- **Example**: `http://localhost:5000/search?q=Imagine%20John%20Lennon`
- **Response**: JSON array of songs
```json
[
  {
    "id": "video_id_here",
    "title": "Song Title",
    "thumbnail": "https://...",
    "url": "https://www.youtube.com/watch?v=video_id_here"
  }
]
```

### 3. **Stream Audio**
- **URL**: `/stream/<video_id>`
- **Method**: `GET`
- **Parameters**:
  - `video_id` (required): YouTube video ID
- **Description**: Returns the MP3 audio file
- **Response**: MP3 audio stream
- **Example**: `http://localhost:5000/stream/dQw4w9WgXcQ`

### 4. **Library (Browse Downloads)**
- **URL**: `/library`
- **Method**: `GET`
- **Description**: Returns JSON list of all downloaded MP3 files
- **Response**: JSON array with file names, sizes, and download URLs
- **Example**: `http://localhost:5000/library`

### 5. **Download File (iPhone Transfer)**
- **URL**: `/download/<filename>`
- **Method**: `GET`
- **Parameters**:
  - `filename` (required): MP3 filename to download
- **Description**: Download MP3 file with iOS-friendly headers
- **Example**: `http://localhost:5000/download/Imagine%20-%20John%20Lennon.mp3`

### 6. **Delete File**
- **URL**: `/delete/<filename>`
- **Method**: `DELETE`
- **Parameters**:
  - `filename` (required): MP3 filename to delete
- **Description**: Delete MP3 file from library
- **Response**: JSON success/error message
- **Example**: `DELETE http://localhost:5000/delete/Imagine%20-%20John%20Lennon.mp3`

### 7. **Library UI (Download Manager)**
- **URL**: `/library-ui`
- **Method**: `GET`
- **Description**: Beautiful web interface to browse and download songs
- **Response**: HTML page with download manager
- **Example**: `http://localhost:5000/library-ui`

### 8. **Server Info (Connection Details)**
- **URL**: `/api/server-info`
- **Method**: `GET`
- **Description**: Get server connection information for WiFi access
- **Response**: JSON with local IP, port, and library URLs
- **Example**: `http://localhost:5000/api/server-info`

## Usage

### Stream Music on Computer
1. Open your browser and go to `http://localhost:5000`
2. Use the web UI to search for songs
3. Click on a song to start streaming
4. The audio will be downloaded (if not cached) and streamed to your browser

### Transfer to iPhone (WiFi)
1. Open your browser on iPhone (same WiFi network)
2. Navigate to `http://YOUR_COMPUTER_IP:5000/library-ui`
   - Find your IP: Run `ipconfig` on computer, look for IPv4
   - Or visit `http://localhost:5000/api/server-info` to see your IP
3. Browse your downloaded songs in the library
4. Click "Download" on any song
5. Select "Save to Files" on iPhone
6. Open the file in Apple Music or your favorite music app

### Command Line Examples
```bash
# View all downloaded songs (JSON format)
curl http://localhost:5000/library

# Download a specific song
curl -O http://localhost:5000/download/"Song Name.mp3"

# Get server connection info
curl http://localhost:5000/api/server-info
```

## Features

✅ YouTube song search  
✅ Automatic MP3 conversion  
✅ Audio file caching  
✅ Direct streaming to browser  
✅ Responsive web interface  
✅ Local FFmpeg integration  
✅ **WiFi File Transfer to iPhone** (NEW!)  
✅ **Download Library Manager** (NEW!)  
✅ **Mobile-Friendly Interface** (NEW!)  
✅ **File Deletion from Library** (NEW!)  

## Troubleshooting

### Issue: "FFmpeg not found"
- **Solution**: Ensure FFmpeg is in the `bin/` folder or installed system-wide
- Verify paths in the code: `'ffmpeg_location': './bin'`

### Issue: "Module not found: yt_dlp"
- **Solution**: Run `pip install yt-dlp`

### Issue: Downloads folder not created
- **Solution**: The application auto-creates the `downloads/` folder, but ensure the user has write permissions

### Issue: Port 5000 already in use
- **Solution**: Modify the port in `myservices.py`:
```python
app.run(debug=True, port=8000)  # Use port 8000 instead
```

## Development

### Enable Debug Mode
Debug mode is already enabled by default. To disable it:
```python
app.run(debug=False, port=5000)
```

### Modify Search Results
Change the number of search results by modifying the search endpoint:
```python
f"ytsearch10:{query}"  # Search for 10 results instead of 5
```

## Notes

- Downloaded files are cached in the `downloads/` folder
- Audio files are converted to MP3 at 192kbps quality
- The application uses yt-dlp for YouTube interaction (more reliable than youtube-dl)
- Ensure you have adequate disk space for downloaded files
- Respect YouTube's Terms of Service when using this service

## License

This project is provided as-is for educational and personal use.

## Support

For issues or questions, please check the troubleshooting section or refer to:
- [Flask Documentation](https://flask.palletsprojects.com/)
- [yt-dlp GitHub](https://github.com/yt-dlp/yt-dlp)
- [FFmpeg Documentation](https://ffmpeg.org/documentation.html)
