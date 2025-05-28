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

2. Create and activate a virtual environment:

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