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
FFMPEG_PATH = os.path.join(BASE_DIR, 'bin')

if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)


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
            'Referer': 'https://www.youtube.com/',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        },
        'socket_timeout': 30,
        'retries': 5,
        'no_warnings': False,
        'age_limit': None,
    }

    try:
        logger.info(f"Searching for: {query}")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch5:{query}", download=False)
            entries = info.get('entries', [])
            songs = []
            for entry in entries:
                if entry:
                    v_id = entry.get('id')
                    songs.append({
                        'id': v_id,
                        'title': entry.get('title'),
                        'thumbnail': entry.get('thumbnails', [{}])[0].get('url', ''),
                        'url': f"https://www.youtube.com/watch?v={v_id}"
                    })
            logger.info(f"Found {len(songs)} songs")
            return jsonify(songs)
    except Exception as e:
        logger.error(f"Search error: {str(e)}")
        return jsonify({"error": str(e)}), 500


def sanitize_filename(filename):
    """Remove invalid characters from filename for Windows/Linux compatibility"""
    invalid_chars = r'<>:"/\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    # Also remove leading/trailing spaces
    filename = filename.strip()
    return filename


@app.route('/stream/<video_id>')
def stream_audio(video_id):
    logger.info(f"Downloading video: {video_id}")
    
    # First, extract video info to get the title
    info_opts = {
        'quiet': False,
        'no_warnings': False,
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Referer': 'https://www.youtube.com/',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        },
        'socket_timeout': 30,
    }
    
    try:
        # Extract video info to get the title
        with yt_dlp.YoutubeDL(info_opts) as ydl:
            video_info = ydl.extract_info(f"https://www.youtube.com/watch?v={video_id}", download=False)
            video_title = video_info.get('title', video_id)
    except Exception as e:
        logger.warning(f"Could not extract title, using video_id: {str(e)}")
        video_title = video_id
    
    # Sanitize the title for use as filename
    safe_filename = sanitize_filename(video_title)
    file_path = os.path.join(DOWNLOAD_FOLDER, f"{safe_filename}.mp3")
    
    # Check if file already exists (cached)
    if os.path.exists(file_path):
        logger.info(f"Serving cached file: {file_path}")
        return send_file(file_path, mimetype="audio/mpeg")

    logger.info(f"Downloading: '{video_title}' ({video_id})")
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(DOWNLOAD_FOLDER, safe_filename),
        'ffmpeg_location': FFMPEG_PATH,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Referer': 'https://www.youtube.com/',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        },
        'socket_timeout': 30,
        'retries': 5,
        'quiet': False,
        'no_warnings': False,
        'age_limit': None,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            logger.info(f"Starting download for {video_id}")
            ydl.download([f"https://www.youtube.com/watch?v={video_id}"])
        
        if os.path.exists(file_path):
            logger.info(f"Download successful: {file_path}")
            return send_file(file_path, mimetype="audio/mpeg")
        else:
            logger.error(f"MP3 file not found after download: {file_path}")
            return jsonify({"error": "Failed to convert video to MP3"}), 500
    
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error for {video_id}: {error_msg}")
        if "403" in error_msg or "Forbidden" in error_msg:
            return jsonify({"error": "Video is blocked or unavailable. Try a different video."}), 403
        return jsonify({"error": f"Download failed: {error_msg}"}), 500


@app.route('/library')
def library():
    """List all downloaded MP3 files (for API calls)"""
    try:
        files = []
        if os.path.exists(DOWNLOAD_FOLDER):
            for filename in os.listdir(DOWNLOAD_FOLDER):
                if filename.endswith('.mp3'):
                    filepath = os.path.join(DOWNLOAD_FOLDER, filename)
                    filesize = os.path.getsize(filepath)
                    files.append({
                        'name': filename,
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
        
        filepath = os.path.join(DOWNLOAD_FOLDER, filename)
        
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
        .song-item:hover {{ background: rgba(255, 255, 255, 0.1); transform: translateX(5px); }}
        ::-webkit-scrollbar {{ width: 8px; }}
        ::-webkit-scrollbar-thumb {{ background: #333; border-radius: 10px; }}
    </style>
</head>
<body class="flex flex-col h-screen">

    <!-- Header -->
    <header class="p-6 border-b border-gray-800 glass">
        <h1 class="text-3xl font-bold text-green-500 mb-2">
            <i class="fa-solid fa-download mr-2"></i>Download Library
        </h1>
        <p class="text-gray-400">Transfer MP3s to your iPhone via WiFi</p>
        <div class="mt-4 p-3 bg-blue-900 bg-opacity-30 rounded-lg border border-blue-700">
            <p class="text-sm"><i class="fa-solid fa-info-circle mr-2"></i>
            <strong>Connection Info:</strong> Access this library from your iPhone at:</p>
            <p class="font-mono text-green-400 mt-2">http://{local_ip}:5000/library-ui</p>
            <p class="text-xs text-gray-400 mt-2">Make sure your iPhone is on the same WiFi network</p>
        </div>
    </header>

    <!-- Main Content -->
    <main class="flex-1 overflow-y-auto p-6">
        <div id="library-container" class="grid grid-cols-1 gap-3">
            <div class="text-center text-gray-500 py-8">
                <i class="fa-solid fa-spinner fa-spin text-2xl mb-2"></i>
                <p>Loading library...</p>
            </div>
        </div>
    </main>

    <!-- Stats Footer -->
    <footer class="p-4 border-t border-gray-800 glass">
        <p class="text-sm text-gray-400">
            <strong id="file-count">0</strong> files | <strong id="total-size">0</strong> MB
        </p>
    </footer>

    <script>
        async function loadLibrary() {{
            try {{
                const response = await fetch('/library');
                const files = await response.json();
                
                if (!Array.isArray(files)) {{
                    document.getElementById('library-container').innerHTML = 
                        '<div class="text-red-500"><i class="fa-solid fa-exclamation-circle mr-2"></i>Error loading library</div>';
                    return;
                }}
                
                let totalSize = 0;
                let html = '';
                
                if (files.length === 0) {{
                    html = '<div class="text-center text-gray-500 py-8 col-span-1"><i class="fa-solid fa-inbox text-2xl mb-2"></i><p>No songs downloaded yet</p></div>';
                }} else {{
                    files.forEach(file => {{
                        totalSize += file.size_mb;
                        const sizeStr = file.size_mb < 1 ? (file.size / 1024).toFixed(1) + ' KB' : file.size_mb + ' MB';
                        html += `
                        <div class="glass rounded-lg p-4 song-item flex items-center justify-between cursor-pointer transition-all">
                            <div class="flex-1" onclick="downloadFile('${{file.name}}')">
                                <p class="font-semibold text-white">
                                    <i class="fa-solid fa-music mr-2 text-green-500"></i>${{file.name.replace('.mp3', '')}}
                                </p>
                                <p class="text-sm text-gray-400">${{sizeStr}}</p>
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
                }}
                
                document.getElementById('library-container').innerHTML = html;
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
