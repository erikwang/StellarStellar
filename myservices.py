import os
import yt_dlp
from flask import Flask, request, jsonify, send_file, render_template

app = Flask(__name__)
DOWNLOAD_FOLDER = 'downloads'

if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/search', methods=['GET'])
def search_song():
    query = request.args.get('q')
    ydl_opts = {'quiet': True, 'extract_flat': True, 'force_generic_extractor': True}

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch5:{query}", download=False)
            entries = info.get('entries', [])
            songs = []
            for entry in entries:
                v_id = entry.get('id')
                songs.append({
                    'id': v_id,
                    'title': entry.get('title'),
                    'thumbnail': entry.get('thumbnails', [{}])[0].get('url', ''),
                    'url': f"https://www.youtube.com/watch?v={v_id}"  # Added URL
                })
            return jsonify(songs)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/stream/<video_id>')
def stream_audio(video_id):
    file_path = os.path.join(DOWNLOAD_FOLDER, f"{video_id}.mp3")
    if os.path.exists(file_path):
        return send_file(file_path, mimetype="audio/mpeg")

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(DOWNLOAD_FOLDER, video_id),
        'ffmpeg_location': './bin',  # Ensure your ffmpeg folder is here
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'quiet': True
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([f"https://www.youtube.com/watch?v={video_id}"])
    return send_file(file_path, mimetype="audio/mpeg")


if __name__ == '__main__':
    app.run(debug=True, port=5000)