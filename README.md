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

1. Clone the repository:
```bash
git clone https://github.com/yourusername/podcast-generator.git
cd podcast-generator
```

2. Create and activate a virtual environment:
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