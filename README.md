# AI Podcast Generator

An AI-powered podcast generator that creates engaging podcast scripts and converts them into audio using text-to-speech technology.

## Features

- 🤖 AI-powered script generation using Google's Gemini API
- 🎙️ High-quality text-to-speech using Microsoft Edge TTS
- 🌐 RESTful API for easy integration
- 🔄 Support for multiple languages and voices
- 📝 File upload support for script generation
- 🎯 Customizable podcast parameters
- 🔑 Optional API key configuration

## Prerequisites

- Python 3.8 or higher
- Google Gemini API key (optional)
- ngrok (optional, for exposing the API to the internet)

## Installation

### Local Development (Windows/Mac/Linux)

=======
# PodcastGen 🎙️

PodcastGen is an AI-powered tool that generates professional-quality podcasts from text input or documents. It uses Google's Gemini AI for script generation and Microsoft's Edge TTS for natural-sounding voice synthesis.

## Features

- Generate engaging podcast scripts from text or document input
- Support for multiple languages
- Two-speaker conversation format
- Multiple voice options for each speaker
- Support for PDF and TXT file inputs
- Real-time progress tracking
- Beautiful and intuitive Gradio interface

## Prerequisites

- Python 3.7 or higher
- A Gemini API key (optional, but recommended for better performance)

## Installation
1. Clone the repository:
```bash
git clone https://github.com/yourusername/podcast-generator.git
cd podcast-generator
```

1. Create and activate a virtual environment:
```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux/Mac
python -m venv venv
source venv/bin/activate
```

3. Install the required packages:
```bash
pip install -r requirements.txt
```

4. Configure environment variables (optional):
   Create a `.env` file in the project root with the following variables:
   ```
   # Google Gemini API Key (Optional)
   GEMINI_API_KEY=your_api_key_here

   # ngrok Auth Token (Optional, for exposing API to internet)
   NGROK_AUTH_TOKEN=your_ngrok_auth_token_here
   ```

### Linux Server Deployment

1. Connect to your Linux server:
```bash
ssh username@your-server-ip
```

2. Install system dependencies:
```bash
# Update package list
sudo apt update

# Install Python and required system packages
sudo apt install -y python3 python3-pip python3-venv

# Install git if not already installed
sudo apt install -y git
```

3. Clone and set up the project:
```bash
# Clone the repository
git clone https://github.com/yourusername/podcast-generator.git
cd podcast-generator

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt
```

4. Create and configure the environment file:
```bash
# Create .env file
nano .env

# Add your environment variables
GEMINI_API_KEY=your_api_key_here
NGROK_AUTH_TOKEN=your_ngrok_auth_token_here
```

5. Set up the application as a systemd service (recommended for production):
```bash
# Create a systemd service file
sudo nano /etc/systemd/system/podcast-generator.service
```

Add the following content:
```ini
[Unit]
Description=Podcast Generator API
After=network.target

[Service]
User=your-username
WorkingDirectory=/path/to/podcast-generator
Environment="PATH=/path/to/podcast-generator/venv/bin"
ExecStart=/path/to/podcast-generator/venv/bin/python app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

6. Start and enable the service:
```bash
# Reload systemd
sudo systemctl daemon-reload

# Start the service
sudo systemctl start podcast-generator

# Enable the service to start on boot
sudo systemctl enable podcast-generator

# Check the status
sudo systemctl status podcast-generator
```

7. Set up Nginx as a reverse proxy (recommended for production):
```bash
# Install Nginx
sudo apt install -y nginx

# Create Nginx configuration
sudo nano /etc/nginx/sites-available/podcast-generator
```

Add the following configuration:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable the site and restart Nginx:
```bash
sudo ln -s /etc/nginx/sites-available/podcast-generator /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

8. Set up SSL with Let's Encrypt (recommended for production):
```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Obtain SSL certificate
sudo certbot --nginx -d your-domain.com
```

## Usage

1. Start the server:
```bash
# Development mode
python app.py

# Production mode (if using systemd)
sudo systemctl start podcast-generator
```

2. The API will be available at:
   - Local: http://localhost:8000
   - Public (with ngrok): https://xxxx-xx-xx-xxx-xx.ngrok.io
   - Production (with Nginx): https://your-domain.com

3. API Endpoints:
   - `GET /`: Check if the API is running
   - `POST /generate-podcast`: Generate a podcast

4. Example API request using curl:
```bash
# With API key in request
curl -X POST http://localhost:8000/generate-podcast \
-F "prompt=Your podcast topic" \
-F "language=English" \
-F "speaker1=Andrew - English (United States)" \
-F "speaker2=Ava - English (United States)" \
-F "api_key=your_api_key"

# Without API key (if set in environment)
curl -X POST http://localhost:8000/generate-podcast \
-F "prompt=Your podcast topic" \
-F "language=English" \
-F "speaker1=Andrew - English (United States)" \
-F "speaker2=Ava - English (United States)"
```

## Available Voices

- Andrew - English (United States)
- Ava - English (United States)
- Brian - English (United States)
- Emma - English (United States)
- Florian - German (Germany)
- Seraphina - German (Germany)
- Remy - French (France)
- Vivienne - French (France)

## API Parameters

- `prompt` (string): The topic or content for the podcast
- `language` (string): The language for the podcast (e.g., "English", "German", "French")
- `speaker1` (string): Voice for the first speaker
- `speaker2` (string): Voice for the second speaker
- `api_key` (string, optional): Your Google Gemini API key. Can also be set via GEMINI_API_KEY environment variable
- `file` (file, optional): Upload a file to use as content for the podcast

## Response

The API returns an MP3 file containing the generated podcast.

## Error Handling

The API includes comprehensive error handling for:
- Invalid parameters
- File size limits
- API key validation
- TTS generation issues
- Connection problems

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Google Gemini API](https://ai.google.dev/)
- [Microsoft Edge TTS](https://github.com/rany2/edge-tts)
- [FastAPI](https://fastapi.tiangolo.com/)
- [ngrok](https://ngrok.com/)

## API Usage

### Curl Command Examples

1. Generate podcast from a prompt only:
```bash
curl -X POST "http://localhost:8000/generate-podcast" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Discuss the impact of artificial intelligence on modern healthcare",
    "language": "en",
    "voice1": "en-US-GuyNeural",
    "voice2": "en-US-AriaNeural"
  }' \
  --output podcast.mp3
```

2. Generate podcast from a file only:
```bash
curl -X POST "http://localhost:8000/generate-podcast" \
  -F "file=@/path/to/your/script.txt" \
  -F "language=en" \
  -F "voice1=en-US-GuyNeural" \
  -F "voice2=en-US-AriaNeural" \
  --output podcast.mp3
```

3. Generate podcast from both prompt and file:
```bash
curl -X POST "http://localhost:8000/generate-podcast" \
  -F "file=@/path/to/your/script.txt" \
  -F "prompt=Additional context for the podcast" \
  -F "language=en" \
  -F "voice1=en-US-GuyNeural" \
  -F "voice2=en-US-AriaNeural" \
  --output podcast.mp3
```

Note: Replace `localhost:8000` with your actual server address if deployed remotely. 
=======

For Windows:
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate
```

For Mac/Linux:
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate
```

3. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Make sure your virtual environment is activated (you should see `(venv)` in your terminal prompt)

2. Run the application:
```bash
python app.py
```

3. Open your web browser and navigate to the URL shown in the terminal (typically http://localhost:7860)

4. In the web interface:
   - Enter your text in the input box or upload a PDF/TXT file
   - Select your preferred language
   - Choose voices for both speakers
   - (Optional) Enter your Gemini API key if you have one
   - Click "Generate Podcast"

5. Wait for the generation process to complete and download your podcast

## Voice Options

The application supports the following voices:

### English (United States)
- Andrew
- Ava
- Brian
- Emma

### German (Germany)
- Florian
- Seraphina

### French (France)
- Remy
- Vivienne

## Language Support

PodcastGen supports a wide range of languages including:
- English
- German
- French
- Spanish
- Chinese (Mandarin and Cantonese)
- Japanese
- Korean
- And many more...

## API Key

While the application can work without an API key, it's recommended to use your own Gemini API key for:
- Better performance
- Higher rate limits
- More reliable service

You can get a Gemini API key from the [Google AI Studio](https://makersuite.google.com/app/apikey).

## Limitations

- Maximum file size: 20MB
- Processing time may vary depending on input length
- Some languages may have limited voice options

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Google Gemini AI for script generation
- Microsoft Edge TTS for voice synthesis
- Gradio for the web interface 
