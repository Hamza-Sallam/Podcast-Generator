# 🎙️ Podcast Generator

An AI-powered podcast generator that creates engaging podcasts from any topic or uploaded content. Built with FastAPI, Google Gemini AI, and Google Cloud Text-to-Speech.

## ✨ Features

- **AI-Powered Script Generation**: Uses Google Gemini AI to create professional podcast scripts
- **Multi-Language Support**: Generate podcasts in English, Arabic, Turkish, and more
- **Multiple Voice Options**: Choose from various male and female voices for each language
- **File Upload Support**: Upload PDFs, text files, or other documents as source material
- **Customizable Content**: Control tone, length, and language of generated podcasts
- **High-Quality Audio**: Uses Google Cloud Text-to-Speech for professional audio output
- **RESTful API**: Easy-to-use API endpoints for integration
- **Professional Logging**: Structured logging system for better debugging and monitoring
- **Clean Dependencies**: Optimized requirements with only necessary libraries

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Google Gemini API key
- Google Cloud Text-to-Speech service account
- (Optional) Ngrok auth token for public tunneling

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/podcast-generator.git
   cd podcast-generator
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` file with your credentials:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   GOOGLE_APPLICATION_CREDENTIALS=path/to/your/service-account-key.json
   NGROK_AUTH_TOKEN=your_ngrok_auth_token_here
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

The API will be available at `http://localhost:8000`

## 📚 API Documentation

### Generate Podcast

**Endpoint:** `POST /generate-podcast`

**Parameters:**
- `prompt` (optional): Text description of the podcast topic
- `language` (required): Language for the podcast (e.g., "English", "Arabic", "Turkish", "Auto Detect")
- `speaker1` (required): Voice for speaker 1 (see available voices below)
- `speaker2` (required): Voice for speaker 2 (see available voices below)
- `api_key` (optional): Gemini API key (if not set in environment)
- `file` (optional): Upload file (PDF, TXT, etc.)
- `tone` (optional): Podcast tone (e.g., "educational", "conversational", "engaging")
- `length` (optional): Podcast length ("short", "medium", "long", "2min", etc.)

**Response:**
```json
{
  "script": {
    "topic": "Generated Topic",
    "podcast": [
      {"speaker": 1, "line": "First speaker's line"},
      {"speaker": 2, "line": "Second speaker's line"}
    ]
  },
  "audio_url": "/download-podcast/filename.mp3"
}
```

### Download Podcast

**Endpoint:** `GET /download-podcast/{filename}`

Downloads the generated MP3 audio file.

## 🎤 Available Voices

### English (United States)
- `english-male1`, `english-male2`, `english-male3`
- `english-female1`, `english-female2`, `english-female3`

### Arabic
- `arabic-male1`, `arabic-male2`, `arabic-male3`
- `arabic-female1`, `arabic-female2`, `arabic-female3`

### Turkish
- `turkish-male1`, `turkish-male2`, `turkish-male3`
- `turkish-female1`, `turkish-female2`, `turkish-female3`

## 💡 Usage Examples

### Using cURL

```bash
curl -X POST http://localhost:8000/generate-podcast \
  -F "prompt=The water cycle and its importance" \
  -F "language=English" \
  -F "speaker1=english-male1" \
  -F "speaker2=english-female1" \
  -F "tone=conversational" \
  -F "length=2min"
```

### Using Python

```python
import requests

url = "http://localhost:8000/generate-podcast"
data = {
    "prompt": "Photosynthesis in plants",
    "language": "English",
    "speaker1": "english-male1",
    "speaker2": "english-female1",
    "tone": "conversational",
    "length": "2min"
}

response = requests.post(url, data=data)
result = response.json()

print("Script:", result["script"])
print("Audio URL:", result["audio_url"])
```

### With File Upload

```python
import requests

url = "http://localhost:8000/generate-podcast"
files = {"file": open("lesson_notes.pdf", "rb")}
data = {
    "language": "English",
    "speaker1": "english-male1",
    "speaker2": "english-female1"
}

response = requests.post(url, data=data, files=files)
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GEMINI_API_KEY` | Google Gemini API key | Yes |
| `GOOGLE_APPLICATION_CREDENTIALS` | Path to Google Cloud service account JSON | Yes |
| `NGROK_AUTH_TOKEN` | Ngrok auth token for public tunneling | No |
| `HOST` | Server host (default: 0.0.0.0) | No |
| `PORT` | Server port (default: 8000) | No |

### File Size Limits

- Maximum file upload size: 20MB
- Supported file types: PDF, TXT, and other text-based formats

## 🏗️ Project Structure

```
podcast-generator/
├── app.py                 # Main FastAPI application
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .gitignore            # Git ignore rules
├── podcast_example.json  # Example podcast structure
├── Dockerfile            # Docker configuration
└── README.md             # This file
```

## 🐳 Docker Support

Build and run with Docker:

```bash
# Build the image
docker build -t podcast-generator .

# Run the container
docker run -p 8000:8000 \
  -e GEMINI_API_KEY=your_key \
  -e GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json \
  podcast-generator
```

## 🔒 Security Notes

- Never commit your `.env` file or `cloud.json` to version control
- Keep your API keys secure and rotate them regularly
- The `cloud.json` file contains sensitive credentials and is automatically ignored by git

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Troubleshooting

### Common Issues

1. **"No API key provided" error**
   - Ensure `GEMINI_API_KEY` is set in your `.env` file
   - Verify the API key is valid and has proper permissions

2. **"Google Cloud authentication failed" error**
   - Check that `GOOGLE_APPLICATION_CREDENTIALS` points to a valid service account JSON file
   - Ensure the service account has Text-to-Speech API access

3. **File upload errors**
   - Check file size is under 20MB
   - Verify file format is supported (PDF, TXT, etc.)

4. **Audio generation timeout**
   - Try with shorter text content
   - Check your internet connection for API calls

### Getting Help

- Check the [Issues](https://github.com/yourusername/podcast-generator/issues) page
- Review the API documentation at `http://localhost:8000/docs` when running locally
- Ensure all dependencies are properly installed

## 🌟 Acknowledgments

- Google Gemini AI for script generation
- Google Cloud Text-to-Speech for audio synthesis
- FastAPI for the web framework
- The open-source community for various supporting libraries

---

**Made with ❤️ for content creators and podcast enthusiasts worldwide**