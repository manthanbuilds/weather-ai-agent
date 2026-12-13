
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

from database.memory import (
    create_tables,
    create_conversation,
    save_message,
    get_conversation_history,
    display_conversations,
    get_all_conversations
)


# ==========================================
# REGISTER WEATHER TOOLS
# ==========================================

tools = [
    get_weather_tool,
    get_forecast_tool
]

llm_with_tools = llm.bind_tools(tools)


# Tool registry
tool_map = {
    weather_tool.name: weather_tool
    for weather_tool in tools
}


# ==========================================
# WEATHER AI AGENT
# ==========================================

def run_weather_agent(question, conversation_id):

    # ======================================
    # 1. DETECT USER LOCATION
    # ======================================

    try:
        location = get_user_location()

        detected_city = location["city"]

        print(f"\n[LOCATION] Detected city: {detected_city}")

    except Exception as error:

        detected_city = None

        print(f"\n[LOCATION] Detection failed: {error}")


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

    history = get_conversation_history(conversation_id)

    messages = [
        SystemMessage(content=system_prompt)
    ]

    # Restore previous messages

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
    # 4. ADD CURRENT USER QUESTION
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
    # 5. SAVE USER MESSAGE
    # ======================================

    save_message(
        conversation_id,
        "user",
        question
    )


    # ======================================
    # 6. AGENT EXECUTION LOOP
    # ======================================

    max_iterations = 5

    for iteration in range(max_iterations):

        # Ask Gemini

        response = llm_with_tools.invoke(messages)

        messages.append(response)


        # ==================================
        # 7. CHECK TOOL CALLS
        # ==================================

        if not response.tool_calls:

            content = response.content

            if isinstance(content, list):

                answer = "\n".join(
                    block["text"]
                    for block in content
                    if isinstance(block, dict)
                    and block.get("type") == "text"
                )

            else:

                answer = content


            # Save AI response

            save_message(
                conversation_id,
                "assistant",
                str(answer)
            )

            return answer


        # ==================================
        # 8. EXECUTE REQUESTED TOOLS
        # ==================================

        for tool_call in response.tool_calls:

            tool_name = tool_call["name"]

            tool_args = tool_call["args"]

            tool_id = tool_call["id"]


            print("\n[AGENT] Gemini selected:", tool_name)

            print("[AGENT] Tool arguments:", tool_args)


            selected_tool = tool_map.get(tool_name)


            if selected_tool is None:

                result = f"Error: Unknown tool {tool_name}"


            else:

                try:

                    result = selected_tool.invoke(tool_args)

                except Exception as error:

                    result = f"Tool execution failed: {error}"


            print("[AGENT] Tool execution completed")

            print("[AGENT] Tool result:", result)


            # Send tool result back to Gemini

            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_id
                )
            )


    return "Agent stopped: Maximum tool iterations reached."


# ==========================================
# MAIN APPLICATION
# ==========================================

if __name__ == "__main__":

    create_tables()

    print("\n==============================")
    print("       WEATHER AI AGENT")
    print("==============================")

    print("\n1. Start a new conversation")
    print("2. Resume previous conversation")

    choice = input("\nEnter your choice (1 or 2): ").strip()

    if choice == "1":

        conversation_id = create_conversation()

        print(f"\n[MEMORY] New conversation ID: {conversation_id}")

    elif choice == "2":

        display_conversations()

        try:
            conversation_id = int(
                input("\nEnter conversation ID to resume: ").strip()
            )

            available_ids = [
                conversation[0]
                for conversation in get_all_conversations()
            ]

            if conversation_id not in available_ids:
                print("Invalid conversation ID.")
                exit()

            print(f"\n[MEMORY] Resuming conversation: {conversation_id}")

        except ValueError:
            print("Please enter a valid numeric ID.")
            exit()

    else:
        print("Invalid choice.")
        exit()

    while True:

        question = input(
            "\nAsk your question (exit to quit): "
        ).strip()

        if question.lower() == "exit":
            print("\nGoodbye!")
            break

        if not question:
            print("Please enter a question.")
            continue

        try:
            answer = run_weather_agent(question, conversation_id)

            print("\nAI RESPONSE:")
            print(answer)

        except Exception as error:
            print("\nAgent error:", error)
