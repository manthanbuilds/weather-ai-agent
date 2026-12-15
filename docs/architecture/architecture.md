# Weather AI Agent — System Architecture

## 1. Overview

Weather AI Agent is an AI-powered weather assistant built with Python, Flask, LangChain, and Google Gemini.

It provides a web-based conversational interface and a separate command-line interface (CLI).

The web application supports natural-language weather questions, current weather information, forecasts, browser-based GPS location detection, and persistent conversation history.

The CLI provides weather information and structured AI-generated recommendations.

## 2. High-Level Architecture

![Weather AI Agent Architecture](architecture.png)

The system consists of the following layers:

1. **Frontend:** HTML, CSS, and JavaScript provide the weather dashboard and chat interface.
2. **Backend:** Flask handles HTTP requests and exposes application APIs.
3. **AI Agent:** LangChain connects Google Gemini with weather tools and conversation history.
4. **Weather Services:** OpenWeatherMap provides current weather and forecast data.
5. **Location Services:** Browser Geolocation API and OpenStreetMap Nominatim support location detection.
6. **Database Layer:** SQLite and Supabase provide conversation storage.

## 3. Project Components

### 3.1 Frontend

Location: `app/web/`

Technologies:
- HTML
- CSS
- JavaScript
- Browser Geolocation API

Main files:
- `templates/index.html` — Web application interface.
- `static/css/style.css` — Interface styling.
- `static/js/script.js` — Frontend application logic.

Responsibilities:
- Display current weather information.
- Accept natural-language questions.
- Send chat requests to Flask.
- Request browser location permission.
- Display AI responses.
- Load and display conversation history.
- Start new conversations.

### 3.2 Flask Backend

Location: `app/web/app.py`

Flask acts as the communication layer between the frontend and backend services.

Main API routes:

| Endpoint | Method | Responsibility |
|---|---|---|
| `/` | GET | Render the web interface |
| `/api/health` | GET | Check backend availability |
| `/api/location` | POST | Convert GPS coordinates into a location |
| `/api/weather` | GET | Retrieve current weather |
| `/api/chat` | POST | Process AI chat requests |
| `/api/conversations` | GET | Retrieve conversation list |
| `/api/conversations/<id>` | GET | Retrieve conversation messages |

The root `app.py` exposes the Flask application for deployment and application loading.

### 3.3 AI Agent

Location: `app/agent.py`

The web AI agent uses:
- LangChain
- Google Gemini
- LangChain tool calling
- Conversation memory

The agent receives a user question and relevant conversation history.

It determines whether a weather tool is required, invokes the selected tool, processes the result, and returns a response.

Available agent tools:

- `get_weather_tool` — Retrieves current weather for a city.
- `get_forecast_tool` — Retrieves forecast information for a city.

The agent also uses the detected browser city when the user asks location-dependent questions without specifying a city.

### 3.4 Weather Services

Location: `app/tools/`

Main files:

- `weather.py` — Communicates with OpenWeatherMap.
- `weather_tools.py` — Exposes weather functions as LangChain tools.
- `gemini.py` — Configures the Gemini language model.
- `decision_engine.py` — Generates structured weather recommendations.
- `location.py` — Handles location lookup and reverse geocoding.

Weather functionality:

- Current weather retrieval.
- Forecast retrieval.
- Temperature, humidity, weather conditions, and wind speed.
- Forecast rain probability.

### 3.5 Location Detection

The web application uses browser-based GPS detection.

Workflow:

1. JavaScript requests permission through the browser Geolocation API.
2. The browser provides latitude and longitude.
3. JavaScript sends coordinates to `/api/location`.
4. Flask validates the coordinates.
5. The location module uses OpenStreetMap Nominatim reverse geocoding.
6. The resolved city is returned to the frontend.
7. The frontend uses the city for weather retrieval and location-aware chat.

If browser location detection fails, the current frontend implementation falls back to Pune.

### 3.6 Database and Conversation Memory

Location: `app/database/`

The project supports two conversation memory backends:

**SQLite**
- Local database storage.
- Stores conversations and messages.
- Implemented in `memory.py`.

**Supabase**
- Cloud database storage.
- Stores conversation records and messages.
- Implemented in `supabase_client.py` and `supabase_memory.py`.

The web chat route uses Supabase for conversation creation, storage, and history retrieval.

The agent also supports selecting SQLite or Supabase as its memory backend.

## 4. Main Application Workflows

### 4.1 Web Chat Workflow

1. User enters a question in the web interface.
2. JavaScript sends a POST request to `/api/chat`.
3. Flask validates the request.
4. Flask creates a cloud conversation when necessary.
5. The request is passed to `run_weather_agent()`.
6. The agent retrieves conversation history.
7. Gemini determines whether to call a weather tool.
8. The selected tool retrieves weather information.
9. The agent generates the final response.
10. Messages are stored in Supabase.
11. Flask returns the response to the frontend.
12. JavaScript displays the response and refreshes conversation history.

### 4.2 Current Weather Workflow

1. Browser location is detected when permission is granted.
2. Coordinates are reverse-geocoded into a city.
3. JavaScript requests `/api/weather`.
4. Flask calls the weather service.
5. OpenWeatherMap returns current weather information.
6. The dashboard displays the retrieved weather data.

### 4.3 CLI Workflow

The CLI entry point is `app/main.py`.

1. User enters a city.
2. The application retrieves current weather.
3. User asks a weather-related question.
4. `make_weather_decision()` invokes the structured decision engine.
5. Gemini generates a structured `WeatherDecision`.
6. The CLI displays the recommendation, reasoning, actions, confidence, and limitations.

The CLI decision-engine workflow is separate from the web agent's tool-calling workflow.

## 5. Technology Stack

| Layer | Technology |
|---|---|
| Programming language | Python |
| Web framework | Flask |
| AI framework | LangChain |
| Language model | Google Gemini |
| Weather provider | OpenWeatherMap |
| Cloud database | Supabase |
| Local database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Browser location | Geolocation API |
| Reverse geocoding | OpenStreetMap Nominatim |
| Data validation | Pydantic |

## 6. Important Implementation Notes

- The web chat route currently selects Supabase as its memory backend.
- The agent supports both SQLite and Supabase memory backends.
- The CLI uses the structured decision engine rather than the web agent's tool-calling loop.
- The current weather dashboard displays rain probability as unavailable.
- Browser GPS requires user permission and a supported browser context.
- The frontend currently uses Pune as its fallback city when location detection fails.

## 7. Security Considerations

- API credentials should be stored in environment variables.
- `.env` files must not be committed to Git.
- Local database files and Python cache files are excluded through `.gitignore`.
- API credentials must never be included in screenshots, logs shared publicly, or source code.
- Flask debug mode should be disabled in production deployments.

## 8. Future Improvements

- Improve location fallback and error handling.
- Avoid duplicate current-weather API requests.
- Add automated tests for API and agent workflows.
- Improve weather decision-making capabilities.
- Expand supported weather tools.
- Improve production monitoring and deployment configuration.
