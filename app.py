from google import genai
from google.genai import types
from google.cloud import texttospeech
import json
import uuid
import asyncio
import aiofiles
import os
import time
import mimetypes
import logging
from typing import List, Dict, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
import uvicorn
from starlette.middleware.cors import CORSMiddleware
from pyngrok import ngrok
from dotenv import load_dotenv
from mutagen.mp3 import MP3

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Constants
MAX_FILE_SIZE_MB = 20
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024  # Convert MB to bytes
DEFAULT_API_KEY = os.getenv("GEMINI_API_KEY")

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

class PodcastGenerator:
    def __init__(self):
        # Cache for script generation
        self.script_cache = {}
        # Cache for TTS results
        self.tts_cache = {}
        
        self.voice_mapping = {
            # English (United States)
            "english-male1":   "en-US-Chirp3-HD-Umbriel",  # Old default male
            "english-male2":   "en-US-Chirp3-HD-Achird",
            "english-male3":   "en-US-Chirp3-HD-Alnilam",
            "english-female1": "en-US-Chirp3-HD-Achernar",  # Old default female
            "english-female2": "en-US-Chirp3-HD-Aoede",
            "english-female3": "en-US-Chirp3-HD-Autonoe",

            # Arabic
            "arabic-male1":    "ar-XA-Chirp3-HD-Achird",  # Old default male
            "arabic-male2":    "ar-XA-Chirp3-HD-Orus",
            "arabic-male3":    "ar-XA-Chirp3-HD-Orus",
            "arabic-female1":  "ar-XA-Chirp3-HD-Achernar",  # Old default female
            "arabic-female2":  "ar-XA-Chirp3-HD-Erinome",
            "arabic-female3":  "ar-XA-Chirp3-HD-Vindemiatrix",

            # Turkish
            "turkish-male1":   "tr-TR-Chirp3-HD-Schedar",  # Old default male
            "turkish-male2":   "tr-TR-Chirp3-HD-Sadachbia",
            "turkish-male3":   "tr-TR-Chirp3-HD-Sadaltager",
            "turkish-female1": "tr-TR-Chirp3-HD-Gacrux",  # Old default female
            "turkish-female2": "tr-TR-Chirp3-HD-Vindemiatrix",
            "turkish-female3": "tr-TR-Chirp3-HD-Erinome",
        }
        # Load podcast example from file
        self.example = self._load_example()

    def _load_example(self) -> str:
        example_path = os.path.join(os.path.dirname(__file__), "podcast_example.json")
        try:
            with open(example_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            logger.warning(f"Could not load podcast example from {example_path}: {e}")
            return "{}"

    def _get_voice_id(self, voice_name: str) -> str:
        """Convert display voice name to edge-tts voice ID"""
        if voice_name not in self.voice_mapping:
            raise ValueError(f"Invalid voice name: {voice_name}. Valid voices are: {list(self.voice_mapping.keys())}")
        return self.voice_mapping[voice_name]

    async def generate_script(self, prompt: str, language: str, api_key: Optional[str] = None, file_obj=None, progress=None, tone: Optional[str] = None, length: Optional[str] = None) -> Dict:
        # Use provided API key, environment variable, or raise error
        api_key = api_key or DEFAULT_API_KEY
        if not api_key:
            raise Exception("No API key provided. Please provide a Gemini API key either through the request or set GEMINI_API_KEY environment variable.")

        # Use the loaded example
        example = self.example

        if language == "Auto Detect":
            language_instruction = "- The podcast MUST be in the same language as the user input."
        else:
            language_instruction = f"- The podcast MUST be in {language} language"

        tone_instruction = f"- The podcast should have a {tone} tone." if tone else ""
        
        # Optimize length instruction for faster generation
        if length and "short" in length.lower():
            length_instruction = "- Keep the podcast concise with 15-25 dialogue exchanges."
        elif length and "medium" in length.lower():
            length_instruction = "- Create a podcast with 30-50 dialogue exchanges."
        elif length and "long" in length.lower():
            length_instruction = "- Create a comprehensive podcast with 50-80 dialogue exchanges."
        else:
            length_instruction = f"- The podcast should be {length}." if length else "- Create a podcast with 30-50 dialogue exchanges."

        system_prompt = f"""
You are a professional podcast generator. Your task is to generate an engaging podcast script based on the topic or content provided by the user, which may come from various sources like documents, articles, or direct input.
{language_instruction}
{length_instruction}
{tone_instruction}
- The podcast should have 2 speakers.
- Do not use names for the speakers.
- The podcast should be clear, accurate, and engaging for the target audience.
- Focus on explaining the topic in a way that helps listeners understand and retain the key concepts.
- Use examples, analogies, and questions to make the discussion lively and relatable.
- Adapt the complexity level to the topic and audience - avoid unnecessary complexity, but do not oversimplify important ideas.
- The input text might be disorganized or unformatted, originating from various sources. Ignore any formatting inconsistencies or irrelevant details; your task is to distill the essential points, identify key concepts, and highlight intriguing facts that would be suitable for podcast discussion.
- CRITICAL: Keep the output as valid JSON.
- CRITICAL: In each podcast "line" value (the spoken text), do NOT include ANY of these symbols: double quotes, single quotes, backslashes, square brackets, or curly braces. Use only plain words and basic punctuation: periods, commas, exclamation marks, and question marks.
- CRITICAL: Each "line" must be a simple sentence without embedded quotes or special characters.
- This restriction applies ONLY to the content of each "line"; it does not apply to the JSON syntax itself.
- CRITICAL: Ensure all JSON strings are properly terminated with closing quotes.
- The script must be in JSON format.
Follow this example structure:
{example}
"""
        user_prompt = ""
        if prompt and file_obj:
            user_prompt = f"Please generate a podcast script based on the uploaded file following user input:\n{prompt}"
        elif prompt:
            user_prompt = f"Please generate a podcast script based on the following user input:\n{prompt}"
        else:
            user_prompt = "Please generate a podcast script based on the uploaded file."

        messages = []
        
        # If file is provided, add it to the messages
        if file_obj:
            file_data = await self._read_file_bytes(file_obj)
            mime_type = self._get_mime_type(file_obj.name)
            
            messages.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_bytes(
                            data=file_data,
                            mime_type=mime_type,
                        )
                    ],
                )
            )
        
        # Add text prompt
        messages.append(
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=user_prompt)
                ],
            )
        )

        client = genai.Client(api_key=api_key)

        safety_settings = [
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH",
                "threshold": "BLOCK_NONE"
            }
        ]

        try:
            if progress:
                progress(0.3, "Generating podcast script...")
                
            # Add timeout to the API call
            response = await asyncio.wait_for(
                client.aio.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=messages,
                    config=types.GenerateContentConfig(
                        temperature=0.7,
                        max_output_tokens=4000,
                        response_mime_type="application/json",
                        safety_settings=[
                            types.SafetySetting(
                                category=safety_setting["category"],
                                threshold=safety_setting["threshold"]
                            ) for safety_setting in safety_settings
                        ],
                        system_instruction=system_prompt
                    )
                ),
                timeout=60  # 60 seconds timeout
            )
        except asyncio.TimeoutError:
            raise Exception("The script generation request timed out. Please try again later.")
        except Exception as e:
            if "API key not valid" in str(e):
                raise Exception("Invalid API key. Please provide a valid Gemini API key.")
            elif "rate limit" in str(e).lower():
                raise Exception("Rate limit exceeded for the API key. Please try again later or provide your own Gemini API key.")
            else:
                raise Exception(f"Failed to generate podcast script: {e}")

        logger.info(f"Generated podcast script successfully")
        
        if progress:
            progress(0.4, "Script generated successfully!")
            
        # Try to parse JSON with error handling and cleanup
        try:
            parsed_data = json.loads(response.text)
            
            # Validate the structure
            if not self._validate_podcast_json(parsed_data):
                raise Exception("Generated JSON does not have the expected podcast structure")
            
            return parsed_data
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {e}")
            logger.debug(f"Response text: {response.text}")
            
            # Attempt to clean and fix common JSON issues
            cleaned_text = self._clean_json_response(response.text)
            try:
                parsed_data = json.loads(cleaned_text)
                
                # Validate the cleaned structure
                if not self._validate_podcast_json(parsed_data):
                    raise Exception("Cleaned JSON does not have the expected podcast structure")
                
                logger.info("Successfully cleaned and parsed malformed JSON response")
                return parsed_data
                
            except json.JSONDecodeError as e2:
                # If cleaning didn't work, provide a detailed error message
                error_msg = f"Failed to parse AI response as JSON even after cleaning. "
                error_msg += f"Original error: {e}. Cleaning error: {e2}. "
                error_msg += f"Response preview: {response.text[:500]}..."
                raise Exception(error_msg)
    
    def _clean_json_response(self, text: str) -> str:
        """Clean and fix common JSON formatting issues in AI responses"""
        import re
        
        # Remove any leading/trailing whitespace and non-JSON content
        text = text.strip()
        
        # Find JSON content between first { and last }
        start_idx = text.find('{')
        end_idx = text.rfind('}')
        
        if start_idx == -1 or end_idx == -1:
            return text  # Return as-is if no JSON structure found
            
        json_text = text[start_idx:end_idx + 1]
        
        # More aggressive approach: rebuild the JSON structure
        try:
            # Try to extract the basic structure using regex
            topic_match = re.search(r'"topic":\s*"([^"]*)"', json_text)
            topic = topic_match.group(1) if topic_match else "Generated Podcast"
            
            # Extract all podcast entries more carefully
            podcast_entries = []
            
            # Find all speaker/line pairs with more flexible regex
            entry_pattern = r'\{\s*"speaker":\s*(\d+)\s*,\s*"line":\s*"([^"]*(?:[^"}]+)?)'
            matches = re.finditer(entry_pattern, json_text, re.DOTALL)
            
            for match in matches:
                speaker = int(match.group(1))
                line_content = match.group(2)
                
                # Clean the line content
                line_content = re.sub(r'["\\\[\]{}]', '', line_content)  # Remove problematic chars
                line_content = re.sub(r'\s+', ' ', line_content)  # Normalize whitespace
                line_content = line_content.strip()
                
                # Ensure we have valid content
                if line_content and speaker in [1, 2]:
                    podcast_entries.append({
                        "speaker": speaker,
                        "line": line_content
                    })
            
            # If we didn't find any entries with the first pattern, try a more flexible approach
            if not podcast_entries:
                # Look for lines that contain speaker and line info in any format
                lines = json_text.split('\n')
                current_speaker = None
                current_line = None
                
                for line in lines:
                    line = line.strip()
                    
                    # Look for speaker
                    speaker_match = re.search(r'"speaker":\s*(\d+)', line)
                    if speaker_match:
                        current_speaker = int(speaker_match.group(1))
                    
                    # Look for line content
                    line_match = re.search(r'"line":\s*"([^"]*)', line)
                    if line_match:
                        line_content = line_match.group(1)
                        # Clean the content
                        line_content = re.sub(r'["\\\[\]{}]', '', line_content)
                        line_content = re.sub(r'\s+', ' ', line_content)
                        line_content = line_content.strip()
                        
                        if current_speaker and line_content:
                            podcast_entries.append({
                                "speaker": current_speaker,
                                "line": line_content
                            })
                            current_speaker = None  # Reset for next entry
            
            # Rebuild the JSON structure
            rebuilt_json = {
                "topic": topic,
                "podcast": podcast_entries
            }
            
            return json.dumps(rebuilt_json, indent=2)
            
        except Exception as e:
            logger.error(f"Error in aggressive JSON cleaning: {e}")
            # Fall back to original text if rebuilding fails
            return json_text
    
    def _validate_podcast_json(self, podcast_data: dict) -> bool:
        """Validate that the podcast JSON has the expected structure"""
        try:
            # Check if it has the required keys
            if not isinstance(podcast_data, dict):
                return False
            
            if 'podcast' not in podcast_data:
                return False
            
            if not isinstance(podcast_data['podcast'], list):
                return False
            
            # Check each podcast entry
            for entry in podcast_data['podcast']:
                if not isinstance(entry, dict):
                    return False
                
                if 'speaker' not in entry or 'line' not in entry:
                    return False
                
                if not isinstance(entry['speaker'], int) or entry['speaker'] not in [1, 2]:
                    return False
                
                if not isinstance(entry['line'], str) or not entry['line'].strip():
                    return False
            
            return True
        except Exception:
            return False
    
    async def _read_file_bytes(self, file_obj) -> bytes:
        """Read file bytes from a file object"""
        # Check file size before reading
        if hasattr(file_obj, 'size'):
            file_size = file_obj.size
        else:
            file_size = os.path.getsize(file_obj.name)
            
        if file_size > MAX_FILE_SIZE_BYTES:
            raise Exception(f"File size exceeds the {MAX_FILE_SIZE_MB}MB limit. Please upload a smaller file.")
            
        if hasattr(file_obj, 'read'):
            return file_obj.read()
        else:
            async with aiofiles.open(file_obj.name, 'rb') as f:
                return await f.read()
    
    def _get_mime_type(self, filename: str) -> str:
        """Determine MIME type based on file extension"""
        ext = os.path.splitext(filename)[1].lower()
        if ext == '.pdf':
            return "application/pdf"
        elif ext == '.txt':
            return "text/plain"
        else:
            # Fallback to the default mime type detector
            mime_type, _ = mimetypes.guess_type(filename)
            return mime_type or "application/octet-stream"

    async def tts_generate(self, text: str, speaker: int, speaker1: str, speaker2: str) -> tuple[str, float]:
        temp_filename = f"temp_{uuid.uuid4()}.mp3"
        try:
            # Validate input parameters
            if not text or not text.strip():
                raise ValueError("Text cannot be empty")
            
            if speaker not in [1, 2]:
                raise ValueError(f"Invalid speaker number: {speaker}. Must be 1 or 2.")
            
            if not speaker1 or not speaker2:
                raise ValueError("Both speaker voices must be specified")

            client = texttospeech.TextToSpeechAsyncClient()
            
            # Get voice ID and validate it exists
            voice_id = self._get_voice_id(speaker1 if speaker == 1 else speaker2)
            language_code = '-'.join(voice_id.split('-')[:2])
            
            synthesis_input = texttospeech.SynthesisInput(text=text)
            
            voice = texttospeech.VoiceSelectionParams(
                language_code=language_code,
                name=voice_id
            )
            
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=1.0
            )
            
            # Add timeout to TTS generation
            response = await asyncio.wait_for(
                client.synthesize_speech(
                    input=synthesis_input, voice=voice, audio_config=audio_config
                ),
                timeout=30  # 30 seconds timeout
            )
            
            async with aiofiles.open(temp_filename, "wb") as out:
                await out.write(response.audio_content)
                
            # Verify the file was created and has content
            if not os.path.exists(temp_filename) or os.path.getsize(temp_filename) == 0:
                raise Exception("TTS file was not created or is empty")
            
            # Get duration using mutagen
            audio = MP3(temp_filename)
            duration = audio.info.length
            
            return temp_filename, duration
            
        except asyncio.TimeoutError:
            if os.path.exists(temp_filename):
                os.remove(temp_filename)
            raise Exception("Text-to-speech generation timed out. Please try with a shorter text.")
        except Exception as e:
            if os.path.exists(temp_filename):
                os.remove(temp_filename)
            if "Could not automatically determine credentials" in str(e):
                raise Exception("Google Cloud authentication failed. Please set the GOOGLE_APPLICATION_CREDENTIALS environment variable.")
            raise Exception(f"TTS generation failed: {str(e)}")

    async def combine_audio_files(self, audio_files: List[str], progress=None) -> str:
        if not audio_files:
            raise Exception("No audio files to combine")
            
        if progress:
            progress(0.9, "Combining audio files...")
            
        # Since edge-tts generates MP3 files directly, we can just concatenate them
        output_filename = f"output_{uuid.uuid4()}.mp3"
        
        try:
            with open(output_filename, 'wb') as outfile:
                for audio_file in audio_files:
                    if not os.path.exists(audio_file):
                        raise Exception(f"Audio file {audio_file} does not exist")
                        
                    with open(audio_file, 'rb') as infile:
                        outfile.write(infile.read())
                    os.remove(audio_file)  # Clean up temporary files
            
            # Verify the output file was created and has content
            if not os.path.exists(output_filename):
                raise Exception("Output file was not created")
                
            file_size = os.path.getsize(output_filename)
            if file_size == 0:
                raise Exception("Generated output file is empty")
            
            if progress:
                progress(1.0, "Podcast generated successfully!")
                
            return output_filename
        except Exception as e:
            # Clean up any files that might have been created
            if os.path.exists(output_filename):
                os.remove(output_filename)
            raise Exception(f"Error combining audio files: {str(e)}")

    async def generate_podcast(self, input_text: str, language: str, speaker1: str, speaker2: str, api_key: Optional[str] = None, file_obj=None, progress=None, tone: Optional[str] = None, length: Optional[str] = None) -> tuple[Dict, str]:
        try:
            if progress:
                progress(0.1, "Starting podcast generation...")

            # 1. Generate the script
            podcast_json = await self.generate_script(input_text, language, api_key, file_obj, progress, tone, length)

            # 2. Generate the audio from the script
            # Set a timeout for the audio generation part
            audio_file = await asyncio.wait_for(
                self._generate_podcast_internal(podcast_json, speaker1, speaker2, progress),
                timeout=600  # 10 minutes total timeout
            )
            return podcast_json, audio_file
            
        except asyncio.TimeoutError:
            raise Exception("The podcast generation process timed out. Please try again later.")
        except Exception as e:
            raise Exception(f"Error generating podcast: {str(e)}")
    
    async def _generate_podcast_internal(self, podcast_json: Dict, speaker1: str, speaker2: str, progress=None) -> str:
        if progress:
            progress(0.5, "Converting text to speech...")
        
        # Process TTS in batches for concurrent processing
        audio_files = []
        total_lines = len(podcast_json['podcast'])
        
        # Define batch size to control concurrency
        batch_size = 20  # Increased for faster processing
        
        # Process in batches
        for batch_start in range(0, total_lines, batch_size):
            batch_end = min(batch_start + batch_size, total_lines)
            batch = podcast_json['podcast'][batch_start:batch_end]
            
            # Create tasks for concurrent processing
            tts_tasks = []
            for item in batch:
                tts_task = self.tts_generate(item['line'], item['speaker'], speaker1, speaker2)
                tts_tasks.append(tts_task)
            
            try:
                # Process batch concurrently
                batch_results = await asyncio.gather(*tts_tasks, return_exceptions=True)
                
                # Check for exceptions and handle results
                for i, result in enumerate(batch_results):
                    if isinstance(result, Exception):
                        # Clean up any files already created
                        for file in audio_files:
                            if os.path.exists(file):
                                os.remove(file)
                        raise Exception(f"Error generating speech: {str(result)}")
                    else:
                        temp_filename, duration = result
                        audio_files.append(temp_filename)
                        # Add duration to the corresponding script line
                        podcast_json['podcast'][batch_start + i]['duration'] = duration
                
                # Update progress
                if progress:
                    current_progress = 0.5 + (0.4 * (batch_end / total_lines))
                    progress(current_progress, f"Processed {batch_end}/{total_lines} speech segments...")
            
            except Exception as e:
                # Clean up any files already created
                for file in audio_files:
                    if os.path.exists(file):
                        os.remove(file)
                raise Exception(f"Error in batch TTS generation: {str(e)}")
        
        combined_audio = await self.combine_audio_files(audio_files, progress)
        return combined_audio

@app.post("/generate-podcast")
async def generate_podcast_api(
    prompt: Optional[str] = Form(None),
    language: str = Form(...),
    speaker1: str = Form(...),
    speaker2: str = Form(...),
    api_key: Optional[str] = Form(None),
    file: UploadFile = File(None),
    tone: Optional[str] = Form(None),
    length: Optional[str] = Form(None)
):
    file_obj = None
    temp_file = None
    output_file = None
    podcast_script = None
    try:
        if file:
            temp_file = f"temp_{uuid.uuid4()}.txt"
            content = await file.read()
            with open(temp_file, "wb") as f:
                f.write(content)
            file_obj = open(temp_file, "rb")

        # Generate the podcast
        podcast_generator = PodcastGenerator()
        podcast_script, output_file = await podcast_generator.generate_podcast(
            prompt, language, speaker1, speaker2, api_key, file_obj, None, tone, length
        )
        
        if not os.path.exists(output_file):
            raise Exception(f"Output file {output_file} was not created")

        # Clean up temporary files
        if file_obj:
            file_obj.close()
        if temp_file and os.path.exists(temp_file):
            os.remove(temp_file)

        # Return JSON with script and audio download URL
        audio_filename = os.path.basename(output_file)
        return {
            "script": podcast_script,
            "audio_url": f"/download-podcast/{audio_filename}"
        }

    except Exception as e:
        # Log the full error details
        import traceback
        error_details = traceback.format_exc()
        logger.error(f"Error details: {error_details}")

        # Clean up any files that were created
        if file_obj:
            file_obj.close()
        if temp_file and os.path.exists(temp_file):
            os.remove(temp_file)
        if output_file and os.path.exists(output_file):
            os.remove(output_file)

        raise HTTPException(
            status_code=500,
            detail=f"Error generating podcast: {str(e)}\nFull traceback: {error_details}"
        )

@app.get("/download-podcast/{filename}")
async def download_podcast(filename: str):
    file_path = os.path.abspath(filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Audio file not found")
    file_size = os.path.getsize(file_path)
    async def file_generator():
        try:
            async with aiofiles.open(file_path, 'rb') as f:
                chunk_size = 8192
                while True:
                    chunk = await f.read(chunk_size)
                    if not chunk:
                        break
                    yield chunk
        finally:
            # Optionally, clean up the file after download
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except Exception as e:
                    logger.error(f"Error cleaning up file {file_path}: {e}")
    return StreamingResponse(
        file_generator(),
        media_type="audio/mpeg",
        headers={
            "Content-Disposition": f"attachment; filename={filename}",
            "Content-Length": str(file_size),
            "Accept-Ranges": "bytes",
            "Connection": "keep-alive",
            "Transfer-Encoding": "chunked"
        }
    )

@app.get("/")
async def root():
    return {"message": "Podcast Generator API versio 2   is running!"}

def main():
    logger.info("Starting Podcast Generator API...")
    
    ngrok_auth_token = os.getenv("NGROK_AUTH_TOKEN")
    if ngrok_auth_token:
        try:
            ngrok.set_auth_token(ngrok_auth_token)
            http_tunnel = ngrok.connect(8000)
            public_url = http_tunnel.public_url
            
            logger.info("="*80)
            logger.info("🚀 PODCAST GENERATOR API")
            logger.info("="*80)
            logger.info(f"🌐 Public URL: {public_url}")
            logger.info(f"📝 API Endpoints:")
            logger.info(f"   • POST {public_url}/generate-podcast")
            logger.info("="*80)
            logger.info("💡 To test the API, you can use tools like Postman or curl")
            logger.info("   Example curl command:")
            logger.info(f'   curl -X POST {public_url}/generate-podcast \\')
            logger.info('   -F "prompt=Your podcast topic" \\')
            logger.info('   -F "language=English" \\')
            logger.info('   -F "speaker1=english-male1" \\')
            logger.info('   -F "speaker2=english-female1" \\')
            logger.info('   -F "tone=conversational" \\')
            logger.info('   -F "length=2min" \\')
            logger.info('   -F "api_key=your_api_key"')
            logger.info("="*80)
        except Exception as e:
            logger.error("="*80)
            logger.error("❌ Error starting ngrok:")
            logger.error(f"Error details: {str(e)}")
    
    # Start the FastAPI server in development mode with auto-reload
    logger.info("Starting FastAPI server...")
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Enable auto-reload
        reload_dirs=["."],  # Watch current directory for changes
        log_level="info"  # Use info level for cleaner logs
    )

if __name__ == "__main__":
    main()
