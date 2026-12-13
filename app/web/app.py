from tools.weather import get_weather
from tools.location import get_city_from_coordinates
from flask import Flask, render_template, jsonify, request

from agent import (
    run_weather_agent,
    create_cloud_conversation,
    get_all_cloud_conversations,
    get_cloud_conversation_history
)


# ==========================================
# FLASK APPLICATION
# ==========================================

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static"
)


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():

    return render_template("index.html")


# ==========================================
# HEALTH CHECK API
# ==========================================

@app.route("/api/health")
def health_check():

    return jsonify({
        "status": "success",
        "message": "Weather AI Agent Flask backend is running!"
    })

# ==========================================
# GPS LOCATION API
# ==========================================

@app.route("/api/location", methods=["POST"])
def detect_location():

    data = request.get_json(silent=True) or {}

    latitude = data.get("latitude")
    longitude = data.get("longitude")

    if latitude is None or longitude is None:
        return jsonify({
            "status": "error",
            "message": "Latitude and longitude are required."
        }), 400

    try:

        latitude = float(latitude)
        longitude = float(longitude)

        if not (-90 <= latitude <= 90):
            raise ValueError("Invalid latitude")

        if not (-180 <= longitude <= 180):
            raise ValueError("Invalid longitude")

        location = get_city_from_coordinates(
            latitude,
            longitude
        )

        return jsonify({
            "status": "success",
            "location": location
        })

    except ValueError as error:

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400

    except Exception as error:

        print("[LOCATION API ERROR]", error)

        return jsonify({
            "status": "error",
            "message": "Unable to detect your location."
        }), 502
# ==========================================
# CURRENT WEATHER API
# ==========================================

@app.route("/api/weather", methods=["GET"])
def current_weather():

    city = request.args.get("city", "").strip()

    if not city:
        return jsonify({
            "status": "error",
            "message": "Please provide a city name."
        }), 400

    try:

        weather = get_weather(city)

        return jsonify({
            "status": "success",
            "weather": weather
        })

    except Exception as error:

        print("[WEATHER API ERROR]", error)

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve weather data."
        }), 502

# ==========================================
# CHAT API
# ==========================================

@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    question = data.get("message", "")

    if not isinstance(question, str):
        return jsonify({
            "status": "error",
            "message": "Message must be text."
        }), 400

    question = question.strip()

    conversation_id = data.get("conversation_id")
    detected_city = data.get("detected_city")

    # Validate detected GPS city
    if detected_city is not None:

        if not isinstance(detected_city, str) or len(detected_city) > 100:
            return jsonify({
                "status": "error",
                "message": "Invalid detected city."
            }), 400

        detected_city = detected_city.strip() or None

    if not question:
        return jsonify({
            "status": "error",
            "message": "Please enter a message."
        }), 400

    if conversation_id is not None:

        if (
            isinstance(conversation_id, bool)
            or not isinstance(conversation_id, int)
            or conversation_id <= 0
        ):
            return jsonify({
                "status": "error",
                "message": "Invalid conversation ID."
            }), 400

    try:

        if conversation_id is None:
            conversation_id = create_cloud_conversation()

        answer = run_weather_agent(
            question,
            conversation_id,
            memory_backend="supabase",
            detected_city=detected_city
        )

        return jsonify({
            "status": "success",
            "conversation_id": conversation_id,
            "answer": (
                answer[0]["text"]
                if isinstance(answer, list)
                and answer
                and isinstance(answer[0], dict)
                and "text" in answer[0]
                else str(answer)
              )
          })


    except Exception as error:

        error_message = str(error).upper()

        print("[FLASK ERROR]", error)

        if (
            "RESOURCE_EXHAUSTED" in error_message
            or "QUOTA EXCEEDED" in error_message
            or "429" in error_message
        ):
            return jsonify({
                "status": "error",
                "message": (
                    "The AI service has reached its usage limit. "
                    "Please try again later."
                )
            }), 503

        return jsonify({
            "status": "error",
            "message": "Unable to process your message."
        }), 500


# ==========================================
# CONVERSATIONS API
# ==========================================

@app.route("/api/conversations", methods=["GET"])
def conversations():

    try:

        conversation_list = get_all_cloud_conversations()

        return jsonify({
            "status": "success",
            "conversations": conversation_list
        })

    except Exception as error:

        print("[FLASK ERROR]", error)

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve conversations."
        }), 500


# ==========================================
# GET SPECIFIC CONVERSATION
# ==========================================

@app.route("/api/conversations/<int:conversation_id>", methods=["GET"])
def conversation_history(conversation_id):

    try:

        history = get_cloud_conversation_history(
            conversation_id
        )

        return jsonify({
            "status": "success",
            "conversation_id": conversation_id,
            "messages": history
        })

    except Exception as error:

        print("[FLASK ERROR]", error)

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve conversation history."
        }), 500


# ==========================================
# RUN FLASK APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True,
        port=5000
    )
