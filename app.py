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
from typing import List, Dict, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
import uvicorn
from starlette.middleware.cors import CORSMiddleware
from pyngrok import ngrok
from dotenv import load_dotenv
from mutagen.mp3 import MP3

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
        self.voice_mapping = {
            # English (United States)
            "Male - English (United States)": "en-US-Chirp3-HD-Umbriel",
            "Female - English (United States)": "en-US-Chirp3-HD-Achernar",
            # Arabic
            "Female - Arabic": "ar-XA-Chirp3-HD-Achernar",
            "Male - Arabic": "ar-XA-Chirp3-HD-Achird",
            # Turkish
            "Female - Turkish": "tr-TR-Chirp3-HD-Gacrux",
            "Male - Turkish": "tr-TR-Chirp3-HD-Schedar",
        }

    def _get_voice_id(self, voice_name: str) -> str:
        """Convert display voice name to edge-tts voice ID"""
        if voice_name not in self.voice_mapping:
            raise ValueError(f"Invalid voice name: {voice_name}. Valid voices are: {list(self.voice_mapping.keys())}")
        return self.voice_mapping[voice_name]

    async def generate_script(self, prompt: str, language: str, api_key: Optional[str] = None, file_obj=None, progress=None) -> Dict:
        # Use provided API key, environment variable, or raise error
        api_key = api_key or DEFAULT_API_KEY
        if not api_key:
            raise Exception("No API key provided. Please provide a Gemini API key either through the request or set GEMINI_API_KEY environment variable.")

        example = """
{
    "topic": "AGI",
    "podcast": [
        {
            "speaker": 2,
            "line": "So, AGI, huh? Seems like everyone's talking about it these days."
        },
        {
            "speaker": 1,
            "line": "Yeah, it's definitely having a moment, isn't it?"
        },
        {
            "speaker": 2,
            "line": "It is and for good reason, right? I mean, you've been digging into this stuff, listening to the podcasts and everything. What really stood out to you? What got you hooked?"
        },
        {
            "speaker": 1,
            "line": "Honestly, it's the sheer scale of what AGI could do. We're talking about potentially reshaping well everything."
        },
        {
            "speaker": 2,
            "line": "No kidding, but let's be real. Sometimes it feels like every other headline is either hyping AGI up as this technological utopia or painting it as our inevitable robot overlords."
        },
        {
            "speaker": 1,
            "line": "It's easy to get lost in the noise, for sure."
        },
        {
            "speaker": 2,
            "line": "Exactly. So how about we try to cut through some of that, shall we?"
        },
        {
            "speaker": 1,
            "line": "Sounds like a plan."
        },
        {
            "speaker": 2,
            "line": "Okay, so first things first, AGI, what is it really? And I don't just mean some dictionary definition, we're talking about something way bigger than just a super smart computer, right?"
        },
        {
            "speaker": 1,
            "line": "Right, it's not just about more processing power or better algorithms, it's about a fundamental shift in how we think about intelligence itself."
        },
        {
            "speaker": 2,
            "line": "So like, instead of programming a machine for a specific task, we're talking about creating something that can learn and adapt like we do."
        },
        {
            "speaker": 1,
            "line": "Exactly, think of it this way: Right now, we've got AI that can beat a grandmaster at chess but ask that same AI to, say, write a poem or compose a symphony. No chance."
        },
        {
            "speaker": 2,
            "line": "Okay, I see. So, AGI is about bridging that gap, creating something that can move between those different realms of knowledge seamlessly."
        },
        {
            "speaker": 1,
            "line": "Precisely. It's about replicating that uniquely human ability to learn something new and apply that knowledge in completely different contexts and that's a tall order, let me tell you."
        },
        {
            "speaker": 2,
            "line": "I bet. I mean, think about how much we still don't even understand about our own brains."
        },
        {
            "speaker": 1,
            "line": "That's exactly it. We're essentially trying to reverse-engineer something we don't fully comprehend."
        },
        {
            "speaker": 2,
            "line": "And how are researchers even approaching that? What are some of the big ideas out there?"
        },
        {
            "speaker": 1,
            "line": "Well, there are a few different schools of thought. One is this idea of neuromorphic computing where they're literally trying to build computer chips that mimic the structure and function of the human brain."
        },
        {
            "speaker": 2,
            "line": "Wow, so like actually replicating the physical architecture of the brain. That's wild."
        },
        {
            "speaker": 1,
            "line": "It's pretty mind-blowing stuff and then you've got folks working on something called whole brain emulation."
        },
        {
            "speaker": 2,
            "line": "Okay, and what's that all about?"
        },
        {
            "speaker": 1,
            "line": "The basic idea there is to create a complete digital copy of a human brain down to the last neuron and synapse and run it on a sufficiently powerful computer simulation."
        },
        {
            "speaker": 2,
            "line": "Hold on, a digital copy of an entire brain, that sounds like something straight out of science fiction."
        },
        {
            "speaker": 1,
            "line": "It does, doesn't it? But it gives you an idea of the kind of ambition we're talking about here and the truth is we're still a long way off from truly achieving AGI, no matter which approach you look at."
        },
        {
            "speaker": 2,
            "line": "That makes sense but it's still exciting to think about the possibilities, even if they're a ways off."
        },
        {
            "speaker": 1,
            "line": "Absolutely and those possibilities are what really get people fired up about AGI, right? Yeah."
        },
        {
            "speaker": 2,
            "line": "For sure. In fact, I remember you mentioning something in that podcast about AGI's potential to revolutionize scientific research. Something about supercharging breakthroughs."
        },
        {
            "speaker": 1,
            "line": "Oh, absolutely. Imagine an AI that doesn't just crunch numbers but actually understands scientific data the way a human researcher does. We're talking about potential breakthroughs in everything from medicine and healthcare to material science and climate change."
        },
        {
            "speaker": 2,
            "line": "It's like giving scientists this incredibly powerful new tool to tackle some of the biggest challenges we face."
        },
        {
            "speaker": 1,
            "line": "Exactly, it could be a total game changer."
        },
        {
            "speaker": 2,
            "line": "Okay, but let's be real, every coin has two sides. What about the potential downsides of AGI? Because it can't all be sunshine and roses, right?"
        },
        {
            "speaker": 1,
            "line": "Right, there are definitely valid concerns. Probably the biggest one is the impact on the job market. As AGI gets more sophisticated, there's a real chance it could automate a lot of jobs that are currently done by humans."
        },
        {
            "speaker": 2,
            "line": "So we're not just talking about robots taking over factories but potentially things like, what, legal work, analysis, even creative fields?"
        },
        {
            "speaker": 1,
            "line": "Potentially, yes. And that raises a whole host of questions about what happens to those workers, how we retrain them, how we ensure that the benefits of AGI are shared equitably."
        },
        {
            "speaker": 2,
            "line": "Right, because it's not just about the technology itself, but how we choose to integrate it into society."
        },
        {
            "speaker": 1,
            "line": "Absolutely. We need to be having these conversations now about ethics, about regulation, about how to make sure AGI is developed and deployed responsibly."
        },
        {
            "speaker": 2,
            "line": "So it's less about preventing some kind of sci-fi robot apocalypse and more about making sure we're steering this technology in the right direction from the get-go."
        },
        {
            "speaker": 1,
            "line": "Exactly, AGI has the potential to be incredibly beneficial, but it's not going to magically solve all our problems. It's on us to make sure we're using it for good."
        },
        {
            "speaker": 2,
            "line": "It's like you said earlier, it's about shaping the future of intelligence."
        },
        {
            "speaker": 1,
            "line": "I like that. It really is."
        },
        {
            "speaker": 2,
            "line": "And honestly, that's a responsibility that extends beyond just the researchers and the policymakers."
        },
        {
            "speaker": 1,
            "line": "100%"
        },
        {
            "speaker": 2,
            "line": "So to everyone listening out there I'll leave you with this. As AGI continues to develop, what role do you want to play in shaping its future?"
        },
        {
            "speaker": 1,
            "line": "That's a question worth pondering."
        },
        {
            "speaker": 2,
            "line": "It certainly is and on that note, we'll wrap up this deep dive. Thanks for listening, everyone."
        },
        {
            "speaker": 1,
            "line": "Peace."
        }
    ]
}
        """

        if language == "Auto Detect":
            language_instruction = "- The podcast MUST be in the same language as the user input."
        else:
            language_instruction = f"- The podcast MUST be in {language} language"

        system_prompt = f"""
You are a professional podcast generator. Your task is to generate a professional podcast script based on the user input.
{language_instruction}
- The podcast should have 2 speakers.
- The podcast should be long.
- Do not use names for the speakers.
- The podcast should be interesting, lively, and engaging, and hook the listener from the start.
- The input text might be disorganized or unformatted, originating from sources like PDFs or text files. Ignore any formatting inconsistencies or irrelevant details; your task is to distill the essential points, identify key definitions, and highlight intriguing facts that would be suitable for discussion in a podcast.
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
                    model="gemini-2.0-flash",
                    contents=messages,
                    config=types.GenerateContentConfig(
                        temperature=1,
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

        print(f"Generated podcast script:\n{response.text}")
        
        if progress:
            progress(0.4, "Script generated successfully!")
            
        return json.loads(response.text)
    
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

    async def tts_generate(self, text: str, speaker: int, speaker1: str, speaker2: str) -> (str, float):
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

    async def generate_podcast(self, input_text: str, language: str, speaker1: str, speaker2: str, api_key: Optional[str] = None, file_obj=None, progress=None) -> (Dict, str):
        try:
            if progress:
                progress(0.1, "Starting podcast generation...")

            # 1. Generate the script
            podcast_json = await self.generate_script(input_text, language, api_key, file_obj, progress)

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
        batch_size = 10  # Adjust based on system resources
        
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
    file: UploadFile = File(None)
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
            prompt, language, speaker1, speaker2, api_key, file_obj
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
        print(f"Error details: {error_details}")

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
                    print(f"Error cleaning up file {file_path}: {e}")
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
    return {"message": "Podcast Generator API is running!"}

def main():
    ngrok_auth_token = os.getenv("NGROK_AUTH_TOKEN")
    if ngrok_auth_token:
        try:
            ngrok.set_auth_token(ngrok_auth_token)
            http_tunnel = ngrok.connect(8000)
            public_url = http_tunnel.public_url
            
            print("\n" + "="*80)
            print("🚀 PODCAST GENERATOR API")
            print("="*80)
            print(f"🌐 Public URL: {public_url}")
            print(f"📝 API Endpoints:")
            print(f"   • POST {public_url}/generate-podcast")
            print("="*80)
            print("💡 To test the API, you can use tools like Postman or curl")
            print("   Example curl command:")
            print(f'   curl -X POST {public_url}/generate-podcast \\')
            print('   -F "prompt=Your podcast topic" \\')
            print('   -F "language=English" \\')
            print('   -F "speaker1=Andrew - English (United States)" \\')
            print('   -F "speaker2=Ava - English (United States)" \\')
            print('   -F "api_key=your_api_key"')
            print("="*80 + "\n")
        except Exception as e:
            print("\n" + "="*80)
            print("❌ Error starting ngrok:")
            print(f"Error details: {str(e)}")
    
    # Start the FastAPI server in development mode with auto-reload
    uvicorn.run(
        "app:app",
        host="localhost",
        port=8000,
        reload=True,  # Enable auto-reload
        reload_dirs=["."],  # Watch current directory for changes
        log_level="debug"  # Enable debug logging
    )

if __name__ == "__main__":
    main()