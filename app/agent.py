
# ==========================================
# IMPORTS
# ==========================================

from tools.location import get_user_location

from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage,
    ToolMessage
)

from tools.gemini import llm

from tools.weather_tools import (
    get_weather_tool,
    get_forecast_tool
)

# SQLite memory
from database.memory import (
    create_tables,
    create_conversation,
    save_message,
    get_conversation_history,
    display_conversations,
    get_all_conversations
)

# Supabase memory
from database.supabase_memory import (
    create_cloud_conversation,
    save_cloud_message,
    get_cloud_conversation_history,
    get_all_cloud_conversations
)


# ==========================================
# REGISTER WEATHER TOOLS
# ==========================================

tools = [
    get_weather_tool,
    get_forecast_tool
]

llm_with_tools = llm.bind_tools(tools)

tool_map = {
    weather_tool.name: weather_tool
    for weather_tool in tools
}


# ==========================================
# MEMORY BACKEND HELPERS
# ==========================================

def get_memory_history(conversation_id, memory_backend):

    if memory_backend == "sqlite":

        return get_conversation_history(conversation_id)

    elif memory_backend == "supabase":

        cloud_history = get_cloud_conversation_history(
            conversation_id
        )

        return [
            (
                item["role"],
                item["content"],
                item["created_at"]
            )
            for item in cloud_history
        ]

    else:

        raise ValueError("Invalid memory backend selected")


def save_memory_message(conversation_id, role, content, memory_backend):

    if memory_backend == "sqlite":

        save_message(
            conversation_id,
            role,
            content
        )

    elif memory_backend == "supabase":

        save_cloud_message(
            conversation_id,
            role,
            content
        )

    else:

        raise ValueError("Invalid memory backend selected")


# ==========================================
# WEATHER AI AGENT
# ==========================================


def run_weather_agent(
    question,
    conversation_id,
    memory_backend="sqlite",
    detected_city=None
):

    # ======================================
    # 1. USE BROWSER GPS LOCATION
    # ======================================

    if detected_city:
        print(f"\n[LOCATION] Browser GPS city: {detected_city}")
    else:
        print("\n[LOCATION] GPS city unavailable")

    # ======================================
    # 2. SYSTEM PROMPT
    # ======================================

    system_prompt = """
    You are a helpful Weather AI Agent.

    Your responsibilities:

    1. CURRENT WEATHER:
       If the user asks about current weather,
       use get_weather_tool.

    2. WEATHER FORECAST:
       If the user asks about tomorrow or future weather,
       use get_forecast_tool.

    3. TOOL USAGE:
       Always use the appropriate weather tool
       for weather-related questions.

    4. LOCATION RULES:
       If the user explicitly mentions a city,
       always use that city.

       If the user says here, my city, or near me,
       use the automatically detected city.

       Never replace an explicitly requested city
       with the detected city.

       If location is unavailable, ask the user
       to provide a city.

    5. ACCURACY:
       Never invent weather information.
       Only report data returned by the weather tools.

    6. RAIN PREDICTION:
       Explain rain probability as a percentage.
       Do not guarantee that it will or will not rain.

    7. GENERAL QUESTIONS:
       If the user asks a non-weather question,
       answer normally without using weather tools.

    8. MEMORY:
       Use previous conversation messages
       to understand the user's context.

       Do not invent information that is not
       present in the conversation history.

    9. COMMUNICATION:
       Use simple English.
       Keep answers clear and practical.
    """

    # ======================================
    # 3. RETRIEVE PREVIOUS CONVERSATION
    # ======================================

    history = get_memory_history(
        conversation_id,
        memory_backend
    )

    messages = [
        SystemMessage(content=system_prompt)
    ]

    # ======================================
    # 4. ADD CONVERSATION HISTORY
    # ======================================

    for role, content, timestamp in history:

        if role == "user":
            messages.append(
                HumanMessage(content=content)
            )

        elif role == "assistant":
            messages.append(
                AIMessage(content=content)
            )

    # ======================================
    # 5. ADD CURRENT USER QUESTION + GPS
    # ======================================

    messages.append(
        HumanMessage(
            content=f"""
            User's question: {question}

            Automatically detected city:
            {detected_city or "Unavailable"}

            If the user says here, my city, or near me,
            use the detected city when available.

            If unavailable, ask the user for their city.
            """
        )
    )

    # ======================================
    # 6. SAVE USER MESSAGE
    # ======================================

    save_memory_message(
        conversation_id,
        "user",
        question,
        memory_backend
    )

    # ======================================
    # 7. AGENT EXECUTION LOOP
    # ======================================

    max_iterations = 5

    for iteration in range(max_iterations):

        response = llm_with_tools.invoke(messages)

        messages.append(response)

        # ==================================
        # 8. CHECK TOOL CALLS
        # ==================================

        if not response.tool_calls:

            answer = response.content

            save_memory_message(
                conversation_id,
                "assistant",
                answer,
                memory_backend
            )

            return answer

        # ==================================
        # 9. EXECUTE TOOLS
        # ==================================

        for tool_call in response.tool_calls:

            selected_tool = next(
                (
                    tool for tool in tools
                    if tool.name == tool_call["name"]
                ),
                None
            )

            if selected_tool is None:
                tool_result = "Requested tool is unavailable."

            else:
                try:
                    tool_result = selected_tool.invoke(
                        tool_call["args"]
                    )

                except Exception as error:
                    tool_result = f"Tool execution failed: {error}"

            messages.append(
                ToolMessage(
                    content=str(tool_result),
                    tool_call_id=tool_call["id"]
                )
            )

    raise RuntimeError(
        "Agent exceeded maximum tool execution iterations."
    )
