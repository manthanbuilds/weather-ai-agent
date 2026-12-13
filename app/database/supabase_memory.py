
from database.supabase_client import supabase


# 1. CREATE NEW CONVERSATION
def create_cloud_conversation():

    result = (
        supabase
        .table("conversations")
        .insert({})
        .execute()
    )

    conversation_id = result.data[0]["id"]

    print(f"[SUPABASE] Conversation created: {conversation_id}")

    return conversation_id


# 2. SAVE MESSAGE
def save_cloud_message(conversation_id, role, content):

    result = (
        supabase
        .table("messages")
        .insert({
            "conversation_id": conversation_id,
            "role": role,
            "content": content
        })
        .execute()
    )

    print(f"[SUPABASE] {role} message saved!")

    return result.data


# 3. GET CONVERSATION HISTORY
def get_cloud_conversation_history(conversation_id):

    result = (
        supabase
        .table("messages")
        .select("role, content, created_at")
        .eq("conversation_id", conversation_id)
        .order("id")
        .execute()
    )

    return result.data


# 4. GET ALL CONVERSATIONS
def get_all_cloud_conversations():

    result = (
        supabase
        .table("conversations")
        .select("id, created_at")
        .order("id", desc=True)
        .execute()
    )

    return result.data
