from flask import Flask, render_template, request
import assemblyai as aai

import time
import tempfile  
app = Flask(__name__)
import os
aai.settings.api_key = os.getenv("ASSEMBLYAI_API_KEY")
@app.route('/FILE')
def FILE_page():
     return render_template("FILE.html")

@app.route('/', methods=['GET', 'POST'])
def ind():
    transcript_text = None

    if request.method == 'POST':
        if 'audio' not in request.files:
            return "No audio file uploaded", 400

        audio_file = request.files['audio']

        
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(audio_file.filename)[1]) as tmp_file:
            file_path = tmp_file.name
            audio_file.save(file_path)

        try:
            
            config = aai.TranscriptionConfig(speech_model=aai.SpeechModel.universal)
            transcriber = aai.Transcriber(config=config)

           
            transcript = transcriber.transcribe(file_path)

            
            while transcript.status not in ("completed", "error"):
                time.sleep(2)
                transcript = transcriber.get_transcription(transcript.id)

            if transcript.status == "error":
                transcript_text = f"Transcription failed: {transcript.error}"
            else:
                transcript_text = transcript.text

        finally:
           
            if os.path.exists(file_path):
                os.remove(file_path)

    return render_template('index.html', transcript=transcript_text)

if __name__ == '__main__':
    app.run(debug=True)    