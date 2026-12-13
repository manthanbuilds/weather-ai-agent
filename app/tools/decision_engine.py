
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate

from tools.gemini import llm


# Define the structure of the AI decision
class WeatherDecision(BaseModel):

    recommendation: str = Field(
        description="The main recommendation for the user"
    )

    reasoning: str = Field(
        description="Why this recommendation makes sense"
    )

    actions: list[str] = Field(
        description="Practical actions the user can take"
    )

    confidence: str = Field(
        description="Confidence level: low, moderate, or high"
    )

    limitations: list[str] = Field(
        description="Important missing information or uncertainty"
    )


# Create the AI reasoning prompt
prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an intelligent weather decision assistant.

        Analyse the supplied weather data and user's question.

        Make practical recommendations using the available data.

        Do not invent weather information.
        Do not assume missing information.
        Clearly mention limitations when data is insufficient.

        Consider the user's actual question before recommending
        an action.
        """
    ),
    (
        "human",
        """
        Weather information:
        {weather}

        User question:
        {question}

        Analyse the situation and return a structured decision.
        """
    )
])


# Connect Gemini with structured output
structured_llm = llm.with_structured_output(WeatherDecision)

# Build the decision engine
decision_chain = prompt | structured_llm


def make_weather_decision(weather, question):

    result = decision_chain.invoke({
        "weather": weather,
        "question": question
    })

    return result
