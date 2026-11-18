import os
import yt_dlp
from flask import Flask, request, jsonify, send_file, render_template, make_response
import logging
import socket

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get the absolute path to the project directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, template_folder=os.path.join(BASE_DIR, 'templates'))
DOWNLOAD_FOLDER = os.path.join(BASE_DIR, 'downloads')
MP3_FOLDER = os.path.join(DOWNLOAD_FOLDER, 'mp3')
METADATA_FOLDER = os.path.join(DOWNLOAD_FOLDER, 'metadata')
FFMPEG_PATH = os.path.join(BASE_DIR, 'bin')

# Create folders if they don't exist
for folder in [DOWNLOAD_FOLDER, MP3_FOLDER, METADATA_FOLDER]:
    if not os.path.exists(folder):
        os.makedirs(folder)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/search', methods=['GET'])
def search_song():
    query = request.args.get('q')
    if not query:
        return jsonify({"error": "Missing query parameter"}), 400
    
    ydl_opts = {
        'quiet': False,
        'extract_flat': True,
        'force_generic_extractor': False,
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Referer': 'https://www.youtube.com/',
            'Origin': 'https://www.youtube.com',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
        },
        'socket_timeout': 30,
        'retries': 10,
        'no_warnings': False,
        'age_limit': None,
        'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
        'allow_unplayable_formats': True,
    }

    try:
        logger.info(f"Searching for: {query}")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch50:{query}", download=False)
            entries = info.get('entries', [])
            songs = []
            for entry in entries:
                if entry:
                    # With extract_flat=True, entries have type 'url' for actual videos
                    # Skip playlists and channels (type is 'playlist' or 'channel')
                    entry_type = entry.get('_type', 'url')
                    if entry_type != 'playlist' and entry_type != 'channel':
                        v_id = entry.get('id')
                        songs.append({
                            'id': v_id,
                            'title': entry.get('title'),
                            'thumbnail': entry.get('thumbnails', [{}])[-1].get('url', ''),  # Use highest resolution
                            'url': f"https://www.youtube.com/watch?v={v_id}",
                            'uploader': entry.get('channel') or entry.get('uploader') or ''
                        })
            logger.info(f"Found {len(songs)} video results (filtered)")
            return jsonify(songs)
    except Exception as e:
        logger.error(f"Search error: {str(e)}")
        return jsonify({"error": str(e)}), 500


def sanitize_filename(filename):
    """Remove invalid characters from filename for Windows/Linux compatibility"""
    invalid_chars = r'<>:"/\|?*#'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    # Also remove leading/trailing spaces
    filename = filename.strip()
    return filename


def find_downloaded_mp3(safe_filename):
    """Find the actual MP3 file that was downloaded, accounting for filename variations"""
    file_path = os.path.join(MP3_FOLDER, f"{safe_filename}.mp3")
    if os.path.exists(file_path):
        return file_path
    
    # If exact filename not found, look for files starting with the safe_filename
    try:
        for filename in os.listdir(MP3_FOLDER):
            if filename.endswith('.mp3') and filename.startswith(safe_filename):
                return os.path.join(MP3_FOLDER, filename)
    except Exception as e:
        logger.warning(f"Error searching for MP3 file: {str(e)}")
    
    return None


def extract_video_id(url_or_id):
    """Extract video ID from YouTube URL or return as-is if already a video ID"""
    import re
    # Pattern for various YouTube URL formats
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([^&\n?#]+)',  # youtube.com/watch?v=... or youtu.be/...
        r'youtube\.com\/watch\?v=([^&]+)',  # youtube.com/watch?v=...
        r'youtu\.be\/([^?]+)',  # youtu.be/...
        r'^([a-zA-Z0-9_-]{11})$'  # Just a video ID (11 chars)
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url_or_id)
        if match:
            return match.group(1)
    
    # If no match, assume it's a video ID
    return url_or_id


def save_video_metadata(filename, video_info):
    """Save video metadata to a JSON file in the metadata folder"""
    import json
    from datetime import datetime
    
    metadata_path = os.path.join(METADATA_FOLDER, f"{filename}.json")
    metadata = {
        'title': video_info.get('title', filename),
        'thumbnail': video_info.get('thumbnail', ''),
        'video_id': video_info.get('id', ''),
        'date_added': datetime.now().isoformat(),
        'duration': video_info.get('duration', 0)
    }
    
    try:
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        logger.info(f"Saved metadata for {filename}")
    except Exception as e:
        logger.warning(f"Could not save metadata: {str(e)}")


def load_video_metadata(filename):
    """Load video metadata from JSON file in the metadata folder"""
    import json
    import time
    
    metadata_path = os.path.join(METADATA_FOLDER, f"{filename}.json")
    
    if os.path.exists(metadata_path):
        try:
            with open(metadata_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    
    # Fallback: use file modification time from MP3 folder
    filepath = os.path.join(MP3_FOLDER, filename)
    if os.path.exists(filepath):
        mtime = os.path.getmtime(filepath)
        from datetime import datetime
        return {
            'title': filename.replace('.mp3', ''),
            'thumbnail': '',
            'date_added': datetime.fromtimestamp(mtime).isoformat()
        }
    
    return {}


def get_downloaded_video_ids():
    """Get a set of all downloaded video IDs from metadata files"""
    import json
    video_ids = set()
    
    try:
        if os.path.exists(METADATA_FOLDER):
            for filename in os.listdir(METADATA_FOLDER):
                if filename.endswith('.json'):
                    try:
                        metadata_path = os.path.join(METADATA_FOLDER, filename)
                        with open(metadata_path, 'r', encoding='utf-8') as f:
                            metadata = json.load(f)
                            video_id = metadata.get('video_id')
                            if video_id:
                                video_ids.add(video_id)
                    except:
                        pass
    except Exception as e:
        logger.warning(f"Error getting downloaded video IDs: {str(e)}")
    
    return video_ids


@app.route('/check-downloaded', methods=['POST'])
def check_downloaded():
    """Check if a video is already downloaded"""
    data = request.get_json()
    video_id = data.get('video_id', '').strip()
    
    if not video_id:
        return jsonify({"error": "Missing video_id"}), 400
    
    downloaded_ids = get_downloaded_video_ids()
    is_downloaded = video_id in downloaded_ids
    
    logger.info(f"Checking video {video_id}: downloaded={is_downloaded}")
    return jsonify({"downloaded": is_downloaded})


@app.route('/stream/<video_id>')
def stream_audio(video_id):
    # Extract video ID in case a URL was passed
    video_id = extract_video_id(video_id)
    logger.info(f"Downloading video: {video_id}")
    
    # First, extract video info to get the title
    info_opts = {
        'quiet': False,
        'no_warnings': False,
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Referer': 'https://www.youtube.com/',
            'Origin': 'https://www.youtube.com',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
        },
        'socket_timeout': 30,
        'retries': 10,
        'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
        'allow_unplayable_formats': True,
    }
    
    try:
        # Extract video info to get the title
        with yt_dlp.YoutubeDL(info_opts) as ydl:
            video_info = ydl.extract_info(f"https://www.youtube.com/watch?v={video_id}", download=False)
            video_title = video_info.get('title', video_id)
    except Exception as e:
        logger.warning(f"Could not extract title, using video_id: {str(e)}")
        video_title = video_id
        video_info = {}
     
    # Sanitize the title for use as filename
    safe_filename = sanitize_filename(video_title)
    file_path = os.path.join(MP3_FOLDER, f"{safe_filename}.mp3")
     
    # Check if file already exists (cached)
    if os.path.exists(file_path):
        logger.info(f"Serving cached file: {file_path}")
        return send_file(file_path, mimetype="audio/mpeg")

    logger.info(f"Downloading: '{video_title}' ({video_id})")
     
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(MP3_FOLDER, safe_filename),
        'ffmpeg_location': FFMPEG_PATH,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '320',
        }],
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Referer': 'https://www.youtube.com/',
            'Origin': 'https://www.youtube.com',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
        },
        'socket_timeout': 30,
        'retries': 10,
        'fragment_retries': 10,
        'quiet': False,
        'no_warnings': False,
        'age_limit': None,
        'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
        'allow_unplayable_formats': True,
        'skip_unavailable_fragments': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            logger.info(f"Starting download for {video_id}")
            ydl.download([f"https://www.youtube.com/watch?v={video_id}"])
          
        # Find the actual downloaded file (accounting for filename variations)
        actual_file_path = find_downloaded_mp3(safe_filename)
        
        if actual_file_path and os.path.exists(actual_file_path):
            logger.info(f"Download successful: {actual_file_path}")
            # Save metadata for library display
            actual_filename = os.path.basename(actual_file_path)
            save_video_metadata(actual_filename, {
                'id': video_id,
                'title': video_title,
                'thumbnail': video_info.get('thumbnails', [{}])[-1].get('url', '') if video_info else '',
                'duration': video_info.get('duration', 0) if video_info else 0
            })
            return send_file(actual_file_path, mimetype="audio/mpeg")
        else:
            logger.error(f"MP3 file not found after download for: {safe_filename}")
            return jsonify({"error": "Failed to convert video to MP3"}), 500
    
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error for {video_id}: {error_msg}")
        if "403" in error_msg or "Forbidden" in error_msg:
            return jsonify({"error": "Video is blocked or unavailable. Try a different video."}), 403
        return jsonify({"error": f"Download failed: {error_msg}"}), 500


@app.route('/video-info', methods=['POST'])
def get_video_info():
    """Get video metadata without downloading"""
    data = request.get_json()
    url = data.get('url', '').strip()
    
    if not url:
        return jsonify({"error": "Missing URL"}), 400
    
    # Extract video ID from URL
    video_id = extract_video_id(url)
    
    if not video_id:
        return jsonify({"error": "Invalid YouTube URL"}), 400
    
    logger.info(f"Fetching info for video: {video_id}")
    
    info_opts = {
        'quiet': False,
        'no_warnings': False,
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Referer': 'https://www.youtube.com/',
            'Origin': 'https://www.youtube.com',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
        },
        'socket_timeout': 30,
        'retries': 10,
        'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
        'allow_unplayable_formats': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(info_opts) as ydl:
            video_info = ydl.extract_info(f"https://www.youtube.com/watch?v={video_id}", download=False)
            return jsonify({
                'id': video_id,
                'title': video_info.get('title', 'Unknown'),
                'thumbnail': video_info.get('thumbnails', [{}])[-1].get('url', ''),
                'duration': video_info.get('duration', 0),
                'url': f"https://www.youtube.com/watch?v={video_id}",
                'uploader': video_info.get('channel') or video_info.get('uploader') or ''
            })
    except Exception as e:
        logger.error(f"Error fetching video info: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/recommendations', methods=['POST'])
def recommendations():
    """Recommend similar YouTube videos based on a selected video."""
    data = request.get_json() or {}
    video_id = extract_video_id(data.get('url', '').strip()) if data.get('url') else data.get('id')
    title = (data.get('title') or '').strip()
    uploader = (data.get('uploader') or '').strip()

    if not title and not uploader:
        return jsonify({"error": "Missing video title"}), 400

    artist = uploader
    if artist:
        query = f"{artist} similar songs"
    else:
        query = f"{title} similar song"

    ydl_opts = {
        'quiet': True,
        'extract_flat': True,
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://www.youtube.com/',
        },
        'socket_timeout': 30,
        'retries': 5,
        'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch12:{query}", download=False)
            entries = info.get('entries', []) if info else []
            recommendations_list = []
            seen_ids = set()

            for entry in entries:
                if not entry:
                    continue
                entry_id = entry.get('id')
                if not entry_id or entry_id == video_id or entry_id in seen_ids:
                    continue
                entry_type = entry.get('_type', 'url')
                if entry_type in ('playlist', 'channel'):
                    continue

                seen_ids.add(entry_id)
                recommendations_list.append({
                    'id': entry_id,
                    'title': entry.get('title') or 'Unknown',
                    'thumbnail': entry.get('thumbnails', [{}])[-1].get('url', ''),
                    'url': f"https://www.youtube.com/watch?v={entry_id}",
                    'uploader': entry.get('channel') or entry.get('uploader') or ''
                })
                if len(recommendations_list) == 8:
                    break

        return jsonify(recommendations_list)
    except Exception as e:
        logger.error(f"Recommendation error: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/stream-from-url', methods=['POST'])
def stream_from_url():
    """Download from a direct YouTube URL"""
    data = request.get_json()
    url = data.get('url', '').strip()
    
    if not url:
        return jsonify({"error": "Missing URL"}), 400
    
    # Extract video ID from URL
    video_id = extract_video_id(url)
    
    if not video_id:
        return jsonify({"error": "Invalid YouTube URL"}), 400
    
    logger.info(f"Processing URL: {url} -> Video ID: {video_id}")
    
    # Redirect to the existing stream endpoint
    return stream_audio(video_id)


@app.route('/library')
def library():
    """List all downloaded MP3 files (for API calls)"""
    try:
        files = []
        if os.path.exists(MP3_FOLDER):
            for filename in os.listdir(MP3_FOLDER):
                if filename.endswith('.mp3'):
                    filepath = os.path.join(MP3_FOLDER, filename)
                    filesize = os.path.getsize(filepath)
                    
                    # Load metadata
                    metadata = load_video_metadata(filename)
                    
                    files.append({
                        'name': filename,
                        'title': metadata.get('title', filename.replace('.mp3', '')),
                        'thumbnail': metadata.get('thumbnail', ''),
                        'date_added': metadata.get('date_added', ''),
                        'size': filesize,
                        'size_mb': round(filesize / (1024 * 1024), 2),
                        'download_url': f'/download/{filename}'
                    })
        
        # Sort by filename
        files.sort(key=lambda x: x['name'])
        logger.info(f"Library contains {len(files)} MP3 files")
        return jsonify(files)
    except Exception as e:
        logger.error(f"Library error: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/download/<path:filename>')
def download_file(filename):
    """Download MP3 file with iOS-friendly headers"""
    try:
        # Security: prevent directory traversal
        if '..' in filename or filename.startswith('/'):
            return jsonify({"error": "Invalid filename"}), 400
        
        filepath = os.path.join(MP3_FOLDER, filename)
        
        # Check if file exists
        if not os.path.exists(filepath) or not filepath.endswith('.mp3'):
            return jsonify({"error": "File not found"}), 404
        
        logger.info(f"Downloading: {filename}")
        
        # Create response with send_file
        response = make_response(send_file(
            filepath,
            mimetype='audio/mpeg',
            as_attachment=True,
            download_name=filename
        ))
        
        # Handle Unicode characters in filename using RFC 5987 encoding
        # Create ASCII-safe fallback filename for older clients
        try:
            # Try to encode filename as ASCII for basic support
            filename.encode('ascii')
            safe_filename = filename
        except UnicodeEncodeError:
            # If filename contains non-ASCII characters, create a sanitized version
            import urllib.parse
            safe_filename = "download.mp3"
            # Use RFC 5987 encoding for the filename* parameter
            encoded_filename = urllib.parse.quote(filename.encode('utf-8'), safe='')
            response.headers['Content-Disposition'] = f'attachment; filename="{safe_filename}"; filename*=UTF-8\'\'{encoded_filename}'
        else:
            # ASCII-safe filename
            response.headers['Content-Disposition'] = f'attachment; filename="{safe_filename}"'
        
        # Set additional headers for iOS compatibility
        response.headers['Cache-Control'] = 'public, max-age=86400'
        response.headers['Content-Type'] = 'audio/mpeg'
        response.headers['Accept-Ranges'] = 'bytes'
        response.headers['Content-Length'] = str(os.path.getsize(filepath))
        
        return response
    except Exception as e:
        logger.error(f"Download error: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/open-library-folder')
def open_library_folder():
    """Open the library folder in file explorer"""
    try:
        import subprocess
        import platform
        
        if not os.path.exists(MP3_FOLDER):
            return jsonify({"error": "Folder does not exist"}), 404
        
        # Open folder based on OS
        system = platform.system()
        if system == 'Windows':
            os.startfile(MP3_FOLDER)
        elif system == 'Darwin':  # macOS
            subprocess.Popen(['open', MP3_FOLDER])
        else:  # Linux
            subprocess.Popen(['xdg-open', MP3_FOLDER])
        
        logger.info(f"Opened folder: {MP3_FOLDER}")
        return jsonify({"success": True, "message": "Folder opened"})
    except Exception as e:
        logger.error(f"Error opening folder: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/library-ui')
def library_ui():
    """HTML page for downloading files to iPhone"""
    try:
        # Get local IP address
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        
        # Generate the HTML page
        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Download Library - Stellar</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <style>
        body {{ background-color: #121212; color: #e5e5e5; }}
        .glass {{ background: rgba(255, 255, 255, 0.05); backdrop-filter: blur(10px); }}
        .song-item:hover {{ background: rgba(255, 255, 255, 0.1); }}
        .sort-btn {{ padding: 0.5rem 1rem; border-radius: 0.5rem; border: 1px solid #444; background: #1f2937; cursor: pointer; margin-right: 0.5rem; transition: all 0.2s; }}
        .sort-btn.active {{ background: #16a34a; color: black; border-color: #16a34a; }}
        .sort-btn:hover {{ background: #374151; }}
        .sort-btn:disabled {{ opacity: 0.45; cursor: not-allowed; }}
        ::-webkit-scrollbar {{ width: 8px; }}
        ::-webkit-scrollbar-thumb {{ background: #333; border-radius: 10px; }}
    </style>
</head>
<body class="flex flex-col h-screen">

    <!-- Header -->
    <header class="p-6 border-b border-gray-800 glass">
        <div class="flex items-center justify-between mb-4">
            <h1 class="text-3xl font-bold text-green-500">
                <i class="fa-solid fa-download mr-2"></i>Download Library
            </h1>
            <a href="/" class="bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded-lg transition flex items-center gap-2">
                <i class="fa-solid fa-arrow-left"></i>
                <span>Back to Search</span>
            </a>
        </div>
        <p class="text-gray-400 mb-4">Transfer MP3s to your iPhone via WiFi</p>
        <div class="p-3 bg-blue-900 bg-opacity-30 rounded-lg border border-blue-700">
            <p class="text-sm"><i class="fa-solid fa-info-circle mr-2"></i>
            <strong>Connection Info:</strong> Access this library from your iPhone at:</p>
            <p class="font-mono text-green-400 mt-2">http://{local_ip}:5000/library-ui</p>
            <p class="text-xs text-gray-400 mt-2">Make sure your iPhone is on the same WiFi network</p>
        </div>
    </header>

    <!-- Sort Controls -->
    <div class="px-6 py-4 border-b border-gray-800 bg-gray-900 bg-opacity-50 flex items-center justify-between">
        <div class="flex items-center gap-4">
            <span class="text-gray-400 font-medium">Sort by:</span>
            <button class="sort-btn active" onclick="setSortBy('name')">
                <i class="fa-solid fa-arrow-a-z mr-2"></i>Name
            </button>
            <button class="sort-btn" onclick="setSortBy('date')">
                <i class="fa-solid fa-calendar mr-2"></i>Date Added
            </button>
        </div>
        <button class="bg-purple-600 hover:bg-purple-700 text-white font-bold py-2 px-4 rounded-lg transition flex items-center gap-2" onclick="openFolder()">
            <i class="fa-solid fa-folder-open"></i>
            <span>Open Folder</span>
        </button>
    </div>

    <!-- Main Content -->
    <main class="flex-1 overflow-y-auto p-6">
        <div id="library-container" class="space-y-3">
            <div class="text-center text-gray-500 py-8">
                <i class="fa-solid fa-spinner fa-spin text-2xl mb-2"></i>
                <p>Loading library...</p>
            </div>
        </div>
        <div id="pagination-container" class="flex items-center justify-center gap-4 mt-4"></div>
    </main>

    <!-- Stats Footer -->
    <footer class="p-4 border-t border-gray-800 glass">
        <p class="text-sm text-gray-400">
            <strong id="file-count">0</strong> files | <strong id="total-size">0</strong> MB
        </p>
    </footer>

    <script>
        let currentSort = 'name';
        let allFiles = [];
        let currentPage = 1;
        const recordsPerPage = 10;
        
        function setSortBy(sortBy) {{
            currentSort = sortBy;
            currentPage = 1;
            // Update UI
            document.querySelectorAll('.sort-btn').forEach(btn => btn.classList.remove('active'));
            event.target.closest('.sort-btn').classList.add('active');
            renderLibrary();
        }}
        
        function getSortedFiles() {{
            let sorted = [...allFiles];
            if (currentSort === 'date') {{
                sorted.sort((a, b) => new Date(b.date_added || 0) - new Date(a.date_added || 0));
            }} else {{
                sorted.sort((a, b) => a.title.localeCompare(b.title));
            }}
            return sorted;
        }}
        
        function formatDate(dateStr) {{
            if (!dateStr) return 'Unknown';
            try {{
                const date = new Date(dateStr);
                return date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], {{hour: '2-digit', minute:'2-digit'}});
            }} catch {{
                return 'Unknown';
            }}
        }}
        
        function renderLibrary() {{
            const container = document.getElementById('library-container');
            const pagination = document.getElementById('pagination-container');
            const sorted = getSortedFiles();
            
            if (sorted.length === 0) {{
                container.innerHTML = '<div class="text-center text-gray-500 py-8"><i class="fa-solid fa-inbox text-2xl mb-2"></i><p>No songs downloaded yet</p></div>';
                pagination.innerHTML = '';
                return;
            }}

            const totalPages = Math.ceil(sorted.length / recordsPerPage);
            currentPage = Math.min(Math.max(currentPage, 1), totalPages);
            const startIndex = (currentPage - 1) * recordsPerPage;
            const pageFiles = sorted.slice(startIndex, startIndex + recordsPerPage);
            
            let html = '';
            pageFiles.forEach(file => {{
                const sizeStr = file.size_mb < 1 ? (file.size / 1024).toFixed(1) + ' KB' : file.size_mb + ' MB';
                const thumbnail = file.thumbnail ? `<img src="${{file.thumbnail}}" class="w-16 h-16 rounded object-cover shadow-lg" onerror="this.src='data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%2264%22 height=%2264%22%3E%3Crect fill=%22%23333%22 width=%2264%22 height=%2264%22/%3E%3Ctext x=%2232%22 y=%2240%22 text-anchor=%22middle%22 fill=%22%23666%22 font-size=%2224%22%3E♪%3C/text%3E%3C/svg%3E'">` : '<div class="w-16 h-16 bg-gray-700 rounded flex items-center justify-center"><i class="fa-solid fa-music text-2xl text-gray-500"></i></div>';
                
                html += `
                <div class="glass rounded-lg p-4 song-item flex items-center justify-between">
                    <div class="flex items-center flex-1 gap-4">
                        ${{thumbnail}}
                        <div class="flex-1">
                            <p class="font-semibold text-white">${{file.title}}</p>
                            <p class="text-xs text-gray-400">
                                <i class="fa-solid fa-calendar mr-1"></i>${{formatDate(file.date_added)}} 
                                <span class="mx-2">•</span>
                                <i class="fa-solid fa-compact-disc mr-1"></i>${{sizeStr}}
                            </p>
                        </div>
                    </div>
                    <div class="flex gap-2">
                        <button class="bg-green-500 hover:bg-green-600 text-black font-bold py-2 px-3 rounded-lg transition text-sm" onclick="downloadFile('${{file.name}}')">
                            <i class="fa-solid fa-download mr-1"></i>Download
                        </button>
                        <button class="bg-red-500 hover:bg-red-600 text-white font-bold py-2 px-3 rounded-lg transition text-sm" onclick="deleteFile('${{file.name}}')">
                            <i class="fa-solid fa-trash mr-1"></i>Delete
                        </button>
                    </div>
                </div>
                `;
            }});
            
            container.innerHTML = html;
            pagination.innerHTML = `
                <button class="sort-btn" onclick="changePage(-1)" ${{currentPage === 1 ? 'disabled' : ''}}>
                    <i class="fa-solid fa-chevron-left mr-1"></i>Previous
                </button>
                <span class="text-sm text-gray-400">Page ${{currentPage}} of ${{totalPages}}</span>
                <button class="sort-btn" onclick="changePage(1)" ${{currentPage === totalPages ? 'disabled' : ''}}>
                    Next<i class="fa-solid fa-chevron-right ml-1"></i>
                </button>
            `;
        }}

        function changePage(delta) {{
            currentPage += delta;
            renderLibrary();
        }}
        
        async function loadLibrary() {{
            try {{
                const response = await fetch('/library');
                const files = await response.json();
                
                if (!Array.isArray(files)) {{
                    document.getElementById('library-container').innerHTML = 
                        '<div class="text-red-500"><i class="fa-solid fa-exclamation-circle mr-2"></i>Error loading library</div>';
                    return;
                }}
                
                allFiles = files;
                let totalSize = 0;
                files.forEach(f => totalSize += f.size_mb);
                
                renderLibrary();
                document.getElementById('file-count').textContent = files.length;
                document.getElementById('total-size').textContent = totalSize.toFixed(1);
            }} catch (error) {{
                console.error('Error:', error);
                document.getElementById('library-container').innerHTML = 
                    '<div class="text-red-500"><i class="fa-solid fa-exclamation-triangle mr-2"></i>Failed to load library: ' + error.message + '</div>';
            }}
        }}
        
        function downloadFile(filename) {{
            const url = '/download/' + encodeURIComponent(filename);
            window.location.href = url;
        }}
        
        async function openFolder() {{
            try {{
                const response = await fetch('/open-library-folder');
                const data = await response.json();
                
                if (data.success) {{
                    alert('Folder opened');
                }} else {{
                    alert('Error: ' + data.error);
                }}
            }} catch (error) {{
                console.error('Error:', error);
                alert('Failed to open folder: ' + error.message);
            }}
        }}
        
        function deleteFile(filename) {{
            if (!confirm('Are you sure you want to delete this file?')) return;
            
            const url = '/delete/' + encodeURIComponent(filename);
            fetch(url, {{ method: 'DELETE' }})
                .then(response => response.json())
                .then(data => {{
                    if (data.success) {{
                        alert('File deleted successfully');
                        loadLibrary();
                    }} else {{
                        alert('Error deleting file: ' + data.error);
                    }}
                }})
                .catch(error => {{
                    console.error('Error:', error);
                    alert('Failed to delete file: ' + error.message);
                }});
        }}
        
        // Load library on page load
        loadLibrary();
        
        // Refresh library every 5 seconds
        setInterval(loadLibrary, 5000);
    </script>

</body>
</html>
        """
        return html
    except Exception as e:
        logger.error(f"Library UI error: {str(e)}")
        return f"<h1>Error: {str(e)}</h1>", 500


@app.route('/api/server-info')
def server_info():
    """Get server connection information for iPhone"""
    try:
        # Get local IP address
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        
        return jsonify({
            'status': 'online',
            'local_ip': local_ip,
            'port': 5000,
            'library_url': f'http://{local_ip}:5000/library-ui',
            'api_url': f'http://{local_ip}:5000/library'
        })
    except Exception as e:
        logger.error(f"Server info error: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/delete/<path:filename>', methods=['DELETE'])
def delete_file(filename):
    """Delete MP3 file from library"""
    try:
        # Security: prevent directory traversal
        if '..' in filename or filename.startswith('/'):
            return jsonify({"error": "Invalid filename"}), 400
        
        filepath = os.path.join(DOWNLOAD_FOLDER, filename)
        
        # Check if file exists and is MP3
        if not os.path.exists(filepath) or not filepath.endswith('.mp3'):
            return jsonify({"error": "File not found"}), 404
        
        # Delete the file
        os.remove(filepath)
        logger.info(f"Deleted file: {filename}")
        
        return jsonify({"success": True, "message": f"Deleted {filename}"}), 200
    
    except Exception as e:
        logger.error(f"Delete error: {str(e)}")
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
