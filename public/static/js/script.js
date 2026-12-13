
// =====================================
// 1. GET HTML ELEMENTS
// =====================================

const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const chatMessages = document.getElementById("chatMessages");
const sendBtn = document.getElementById("sendBtn");
const newChatBtn = document.getElementById("newChatBtn");
const conversationList = document.getElementById("conversationList");

// Current conversation ID
let currentConversationId = null;

// GPS detected city
let detectedCity = null;



// =====================================
// 2. DISPLAY A MESSAGE
// =====================================

function addMessage(message, sender) {

    const messageElement = document.createElement("div");

    messageElement.className =
        sender === "user"
            ? "assistant-message user-message"
            : "assistant-message";

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = sender === "user" ? "You" : "✦";

    const content = document.createElement("div");
    content.className = "message-content";

    const name = document.createElement("strong");
    name.textContent = sender === "user" ? "You" : "Weather AI";

    const text = document.createElement("p");
    text.textContent = message;

    content.appendChild(name);
    content.appendChild(text);

    messageElement.appendChild(avatar);
    messageElement.appendChild(content);

    chatMessages.appendChild(messageElement);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// =====================================
// 3. LOAD CONVERSATIONS FROM FLASK
// =====================================

async function loadConversations() {

    try {

        const response = await fetch("/api/conversations");
        const data = await response.json();

        if (!response.ok || data.status !== "success") {
            throw new Error("Unable to load conversations.");
        }

        conversationList.innerHTML = "";

        if (!data.conversations || data.conversations.length === 0) {

            conversationList.textContent =
                "Your conversations will appear here.";

            return;
        }

        data.conversations.forEach(function(conversation) {

            const item = document.createElement("div");

            item.className = "conversation-item";
            item.textContent = "Conversation #" + conversation.id;

            item.setAttribute("role", "button");
            item.setAttribute("tabindex", "0");

            item.addEventListener("click", function() {
                loadConversation(conversation.id);
            });

            item.addEventListener("keydown", function(event) {

                if (event.key === "Enter" || event.key === " ") {
                    event.preventDefault();
                    loadConversation(conversation.id);
                }

            });

            conversationList.appendChild(item);

        });

    } catch (error) {

        console.error("[HISTORY ERROR]", error);

        conversationList.textContent =
            "Unable to load conversations.";

    }

}


// =====================================
// 4. LOAD A SPECIFIC CONVERSATION
// =====================================

async function loadConversation(conversationId) {

    try {

        const response = await fetch(
            `/api/conversations/${conversationId}`
        );

        const data = await response.json();

        if (!response.ok || data.status !== "success") {
            throw new Error("Unable to load conversation history.");
        }

        currentConversationId = conversationId;

        chatMessages.innerHTML = "";

        if (!data.messages || data.messages.length === 0) {

            addMessage(
                "This conversation has no messages yet.",
                "assistant"
            );

            return;
        }

        data.messages.forEach(function(message) {

            addMessage(message.content, message.role);

        });

    } catch (error) {

        console.error("[HISTORY ERROR]", error);

        addMessage(
            "Unable to load this conversation: " + error.message,
            "assistant"
        );

    }

}


// =====================================
// 5. SEND MESSAGE TO FLASK BACKEND
// =====================================

async function sendMessage(message) {

    try {

        sendBtn.disabled = true;

        const response = await fetch("/api/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message,
                conversation_id: currentConversationId,
                detected_city: detectedCity
            })

        });

        const data = await response.json();

        if (!response.ok || data.status !== "success") {

            throw new Error(
                data.message || "Unable to get AI response."
            );

        }

        // Save conversation ID
        currentConversationId = data.conversation_id;

        // Display AI response
        addMessage(data.answer, "assistant");

        // Refresh sidebar history
        await loadConversations();

    } catch (error) {

        console.error("[CHAT ERROR]", error);

        addMessage(
            "Sorry, something went wrong: " + error.message,
            "assistant"
        );

    } finally {

        sendBtn.disabled = false;
        messageInput.focus();

    }

}


// =====================================
// 6. HANDLE CHAT SUBMISSION
// =====================================

chatForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const message = messageInput.value.trim();

    if (!message || sendBtn.disabled) {
        return;
    }

    // Display user's message
    addMessage(message, "user");

    // Clear input
    messageInput.value = "";

    // Send to Flask
    await sendMessage(message);

});


// =====================================
// 7. SUGGESTED QUESTIONS
// =====================================

const suggestionButtons =
    document.querySelectorAll(".suggestion-btn");

suggestionButtons.forEach(function(button) {

    button.addEventListener("click", function() {

        messageInput.value = button.textContent.trim();

        messageInput.focus();

    });

});


// =====================================
// 8. NEW CHAT BUTTON
// =====================================

newChatBtn.addEventListener("click", function() {

    // Reset current conversation
    currentConversationId = null;

    // Clear chat window
    chatMessages.innerHTML = "";

    // Display welcome message
    addMessage(
        "Hello! I'm your Weather AI Agent. " +
        "How can I help you today?",
        "assistant"
    );

    // Clear input
    messageInput.value = "";

    messageInput.focus();

});


// =====================================
// 9. INITIALIZATION
// =====================================

console.log("Weather AI Agent frontend initialized!");

loadConversations();

// =====================================
//  GPS LOCATION DETECTION
// =====================================

async function detectBrowserLocation() {

    return new Promise((resolve, reject) => {

        if (!navigator.geolocation) {
            reject(new Error("Geolocation is not supported."));
            return;
        }

        navigator.geolocation.getCurrentPosition(

            async (position) => {

                try {

                    const latitude = position.coords.latitude;
                    const longitude = position.coords.longitude;

                    console.log("[GPS] Coordinates detected");

                    const response = await fetch("/api/location", {

                        method: "POST",

                        headers: {
                            "Content-Type": "application/json"
                        },

                        body: JSON.stringify({
                            latitude: latitude,
                            longitude: longitude
                        })

                    });

                    const data = await response.json();

                    if (!response.ok || data.status !== "success") {
                        throw new Error(data.message || "Location unavailable");
                    }

                    console.log("[GPS] City detected:", data.location.city);

                    resolve(data.location.city);

                } catch (error) {

                    reject(error);

                }

            },

            (error) => {

                reject(error);

            },

            {
                enableHighAccuracy: false,
                timeout: 10000,
                maximumAge: 300000
            }

        );

    });

}

// =====================================
// 10. CURRENT WEATHER
// =====================================

async function loadCurrentWeather(city = "Pune") {

    try {

        const response = await fetch(
            `/api/weather?city=${encodeURIComponent(city)}`
        );

        const data = await response.json();

        if (!response.ok || data.status !== "success") {
            throw new Error(data.message || "Weather unavailable");
        }

        const weather = data.weather;

        document.getElementById("weatherTemperature").textContent =
            `${weather.temperature}°C`;

        document.getElementById("weatherCondition").textContent =
            weather.description;

        document.getElementById("locationName").textContent =
            weather.city;

        document.getElementById("weatherHumidity").textContent =
            `${weather.humidity}%`;

        document.getElementById("weatherWind").textContent =
            `${weather.wind_speed} km/h`;

        document.getElementById("weatherRain").textContent =
            "Unavailable";

        console.log("[WEATHER] Current weather loaded:", weather);

    } catch (error) {

        console.error("[WEATHER ERROR]", error);

        document.getElementById("weatherCondition").textContent =
            "Unable to load weather";

    }

}


// =====================================
// LOAD WEATHER USING BROWSER GPS
// =====================================

async function initializeWeather() {

    try {

        console.log("[GPS] Requesting location permission...");

        const city = await detectBrowserLocation();

        console.log("[GPS] Loading weather for:", city);

        await loadCurrentWeather(city);
        detectedCity = city;
        console.log("[GPS] Loading weather for:", city);

        await loadCurrentWeather(city);

    } catch (error) {

        console.warn("[GPS] Location unavailable:", error);

        console.log("[WEATHER] Using Pune as fallback");

        await loadCurrentWeather("Pune");

    }

}

initializeWeather();