
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from tools.weather_tools import (
    get_weather_tool,
    get_forecast_tool
)

# Load environment variables
load_dotenv()

# Validate API key
if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("Google API key is missing from .env")

# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.8-flash"
)

# Step 1: Register available tools
weather_tools = [
    get_weather_tool,
    get_forecast_tool
]

# Step 2: Bind tools to Gemini
llm_with_tools = llm.bind_tools(weather_tools)


def ask_gemini(question):

    response = llm.invoke(question)

    content = response.content

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return "\n".join(
            block["text"]
            for block in content
            if isinstance(block, dict)
            and block.get("type") == "text"
        )

    return str(content)


if __name__ == "__main__":

    print("Gemini initialized successfully!")

    print("\nRegistered Weather Tools:")

    for weather_tool in weather_tools:
        print(f"\nTool Name: {weather_tool.name}")
        print(f"Description: {weather_tool.description}")
        print(f"Arguments: {weather_tool.args}")

    print("\nGemini tool binding completed!")
