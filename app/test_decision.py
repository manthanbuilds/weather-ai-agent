
from tools.weather import get_weather
from tools.decision_engine import make_weather_decision


def main():

    print("\n==============================")
    print("   WEATHER DECISION ENGINE")
    print("==============================")

    city = input("\nEnter city: ").strip()

    if not city:
        print("City cannot be empty.")
        return

    try:
        weather = get_weather(city)

        print("\nWeather information:")
        print(weather)

        question = input(
            "\nWhat do you want to know? "
        ).strip()

        if not question:
            print("Please enter a question.")
            return

        print("\nAnalysing your question...")

        decision = make_weather_decision(
            weather,
            question
        )

        print("\n========== AI DECISION ==========")
        print("Recommendation:", decision.recommendation)
        print("Reasoning:", decision.reasoning)

        print("\nActions:")
        for action in decision.actions:
            print("-", action)

        print("\nConfidence:", decision.confidence)

        print("\nLimitations:")
        for limitation in decision.limitations:
            print("-", limitation)

        print("=================================")

    except Exception as e:
        print("\nError:", e)


if __name__ == "__main__":
    main()
