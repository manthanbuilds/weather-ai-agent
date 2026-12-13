
import requests

from tools.weather import get_weather
from tools.decision_engine import make_weather_decision


def main():

    print("\n================================")
    print("       WEATHER AI AGENT")
    print("================================")

    # Step 1: Get city
    city = input("\nEnter city name: ").strip()

    if not city:
        print("Please enter a city name.")
        return

    try:

        # Step 2: Fetch weather information
        weather = get_weather(city)

        print("\n-------- WEATHER REPORT --------")
        print(f"City: {weather['city']}")
        print(f"Temperature: {weather['temperature']} °C")
        print(f"Humidity: {weather['humidity']}%")
        print(f"Condition: {weather['description']}")
        print("--------------------------------")

        # Step 3: Continuous conversation
        while True:

            user_question = input(
                "\nWhat would you like to know about the weather?"
                "\n(Type 'exit' to quit): "
            ).strip()

            if user_question.lower() == "exit":
                print("\nThank you for using Weather AI Agent!")
                break

            if not user_question:
                print("Please enter a question.")
                continue

            # Step 4: LLM Decision Engine
            try:

                print("\n-------- AI DECISION --------")
                print("Analysing weather and your question...")

                decision = make_weather_decision(
                    weather,
                    user_question
                )

                # Step 5: Display structured response
                print("\nRecommendation:")
                print(decision.recommendation)

                print("\nReasoning:")
                print(decision.reasoning)

                print("\nPractical Actions:")

                for action in decision.actions:
                    print("-", action)

                print("\nConfidence:")
                print(decision.confidence)

                print("\nLimitations:")

                for limitation in decision.limitations:
                    print("-", limitation)

                print("\n------------------------------")

            except Exception as error:
                print("\nAI Decision Engine Error:", error)

    except requests.HTTPError as error:
        print("\nWeather API request failed:", error)

    except requests.RequestException as error:
        print("\nConnection error:", error)

    except ValueError as error:
        print("\nConfiguration error:", error)


if __name__ == "__main__":
    main()
