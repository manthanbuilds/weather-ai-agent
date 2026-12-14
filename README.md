# Weather AI Agent 🌦️
## Live Demo

🚀 **Try Weather AI Agent:** https://weather-ai-agent-rose.vercel.app/


An AI-powered weather assistant built with Python, LangChain, and Google Gemini. It allows users to ask natural-language questions about current weather and forecasts, using browser GPS location detection to understand requests such as "What's the weather here?"

## Features

- **AI-powered conversations:** Understands natural-language weather questions using Google Gemini.
- **Current weather:** Retrieves real-time weather information for a requested city.
- **Weather forecasts:** Provides forecast information through weather tools.
- **Browser GPS detection:** Detects the user's location with browser geolocation and reverse geocoding.
- **Location-aware questions:** Understands requests such as "weather here" and "weather near me."
- **Explicit city priority:** Uses a city explicitly mentioned by the user instead of the detected GPS city.
- **Conversation memory:** Supports conversation history using SQLite and Supabase.
- **Web interface:** Interactive weather dashboard and chat interface built with Flask.

## Technology Stack

- Python
- Flask
- LangChain
- Google Gemini API
- OpenWeatherMap API
- SQLite
- Supabase
- HTML, CSS, JavaScript
- Browser Geolocation API
- OpenStreetMap Nominatim reverse geocoding

## Project Structure

```text
weather-ai-agent/
├── .env
├── .gitignore
├── README.md
├── requirements.txt
├── app/
│   ├── main.py
│   ├── agent.py
│   ├── database/
│   │   ├── memory.py
│   │   ├── supabase_client.py
│   │   └── supabase_memory.py
│   ├── tools/
│   │   ├── weather.py
│   │   ├── weather_tools.py
│   │   ├── gemini.py
│   │   ├── location.py
│   │   └── decision_engine.py
│   └── web/
│       ├── app.py
│       ├── templates/
│       └── static/
└── venv/
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd weather-ai-agent
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Add your own API credentials:

```env
GEMINI_API_KEY=your_gemini_api_key
OPENWEATHER_API_KEY=your_openweather_api_key
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
```

Never commit your `.env` file or share your API keys publicly.

### 5. Run the application

From the project root:

```bash
cd app
python -m web.app
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## How It Works

1. The browser requests location permission.
2. GPS coordinates are sent to the Flask backend.
3. Coordinates are reverse-geocoded into a city.
4. The user submits a natural-language question.
5. The LangChain agent uses Google Gemini to understand the request and select the appropriate weather tool.
6. The weather tool retrieves data from the weather API.
7. Conversation history is stored using the configured memory backend.
8. The response is displayed in the chat interface.

## Security

- API credentials are stored in environment variables.
- `.env` and virtual environments are excluded through `.gitignore`.
- Local database files are excluded from Git.
- Backend errors are handled without exposing internal details to users.

## Project Status

Core weather, AI agent, GPS location, conversation memory, and Flask interface functionality have been implemented.

Final validation and deployment preparation are ongoing.

## Future Improvements

- Production deployment
- Improved location fallback
- Enhanced error handling
- More weather-related AI tools
- Improved conversation memory and user experience

## Author

Developed as a personal AI/ML project.
