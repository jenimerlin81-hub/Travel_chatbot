from flask import Flask, render_template, request, jsonify
from google import genai
from dotenv import load_dotenv
import os
import json


# =========================================================
# 1. LOAD ENVIRONMENT VARIABLES
# =========================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("ERROR: GEMINI_API_KEY not found in .env file")

else:
    print("Gemini API key loaded successfully")


# =========================================================
# 2. CREATE GEMINI CLIENT
# =========================================================

client = None

if API_KEY:
    try:
        client = genai.Client(
            api_key=API_KEY
        )

        print("Gemini client created successfully")

    except Exception as e:
        print("Gemini client error:", repr(e))


# =========================================================
# 3. CREATE FLASK APP
# =========================================================

app = Flask(__name__)


# =========================================================
# 4. LOAD TRAVEL DATA
# =========================================================

try:

    with open(
        "data/travel_data.json",
        "r",
        encoding="utf-8"
    ) as file:

        travel_data = json.load(file)

    print("Travel data loaded successfully")

except Exception as e:

    print("Travel data error:", repr(e))

    travel_data = {
        "destinations": {}
    }


# =========================================================
# 5. GREETING LIST
# =========================================================

greetings = [
    "hi",
    "hii",
    "hiii",
    "hello",
    "hey",
    "hai",
    "good morning",
    "good afternoon",
    "good evening",
    "good night"
]


# =========================================================
# 6. CHECK GREETING
# =========================================================

def is_greeting(message):

    message = message.lower().strip()

    return message in greetings


# =========================================================
# 7. GREETING RESPONSE
# =========================================================

def greeting_response(message):

    message = message.lower().strip()

    if message == "good morning":

        return (
            "Good morning! ☀️ "
            "How can I help you with your travel plans? 🌍"
        )

    elif message == "good afternoon":

        return (
            "Good afternoon! 😊 "
            "How can I help you with your travel plans? 🌍"
        )

    elif message == "good evening":

        return (
            "Good evening! 🌆 "
            "How can I help you with your travel plans? 🌍"
        )

    elif message == "good night":

        return (
            "Good night! 🌙 "
            "Have a wonderful journey! 🌍"
        )

    else:

        return (
            "Hello! 👋 Welcome to Travel Guide Chatbot. 🌍 "
            "How can I help you with your travel plans?"
        )


# =========================================================
# 8. TRAVEL KEYWORDS
# =========================================================

travel_keywords = [

    # General travel
    "travel",
    "trip",
    "tour",
    "tourism",
    "tourist",
    "destination",
    "place",
    "places",
    "visit",
    "famous",

    # Planning
    "plan",
    "planning",
    "itinerary",
    "budget",
    "cost",
    "price",
    "expense",
    "vacation",
    "holiday",
    "days trip",
    "day trip",

    # Stay
    "hotel",
    "stay",
    "resort",
    "accommodation",
    "room",

    # Food
    "food",
    "eat",
    "eating",
    "restaurant",
    "cuisine",

    # Transport
    "transport",
    "transportation",
    "bus",
    "train",
    "flight",
    "airport",
    "taxi",
    "cab",
    "car",
    "metro",

    # Climate
    "weather",
    "climate",
    "season",
    "temperature",
    "rain",
    "summer",
    "winter",
    "cool",
    "cold",
    "hot",

    # Nature
    "nature",
    "mountain",
    "mountains",
    "hill",
    "hills",
    "beach",
    "forest",
    "waterfall",
    "lake",

    # Activities
    "adventure",
    "trekking",
    "trek",
    "camping",
    "shopping",
    "photography",
    "boating",

    # Culture
    "culture",
    "festival",
    "temple",
    "historical",
    "history",
    "heritage",

    # Travel documents
    "visa",
    "passport",

    # Tamil Nadu
    "tamil nadu",
    "tamilnadu",
    "chennai",
    "ooty",
    "udhagamandalam",
    "kodaikanal",
    "madurai",
    "rameswaram",
    "mahabalipuram",
    "mamallapuram",
    "kanyakumari",
    "thanjavur",

    # Kerala
    "kerala",
    "munnar",
    "kochi",
    "alleppey",
    "alappuzha",
    "wayanad",

    # Goa
    "goa"
]


# =========================================================
# 9. CHECK WHETHER QUESTION IS TRAVEL RELATED
# =========================================================

def is_travel_question(message):

    message = message.lower().strip()

    # Check keywords
    for keyword in travel_keywords:

        if keyword in message:
            return True

    # Check destination names from JSON
    destinations = travel_data.get(
        "destinations",
        {}
    )

    for destination in destinations:

        if destination.lower() in message:

            return True

    return False


# =========================================================
# 10. GENERATE GEMINI TRAVEL RESPONSE
# =========================================================

def generate_travel_response(user_message):

    # Check Gemini client
    if client is None:

        return (
            "Gemini is not connected. "
            "Please check your GEMINI_API_KEY in the .env file."
        )


    # Convert travel JSON data to text
    travel_information = json.dumps(
        travel_data,
        indent=2,
        ensure_ascii=False
    )


    # =====================================================
    # GEMINI PROMPT
    # =====================================================

    prompt = f"""

You are an intelligent Travel Guide Chatbot.

Your ONLY domain is Travel and Tourism.

==================================================
ALLOWED TOPICS
==================================================

You can answer questions about:

1. Tourist places
2. Travel destinations
3. Trip planning
4. Itineraries
5. Hotels
6. Accommodation
7. Food
8. Restaurants
9. Transportation
10. Bus
11. Train
12. Flight
13. Airport
14. Travel budget
15. Travel cost
16. Weather for travel
17. Climate
18. Best season to visit
19. Beaches
20. Mountains
21. Hill stations
22. Nature
23. Adventure
24. Trekking
25. Camping
26. Shopping
27. Culture
28. Festivals
29. Historical places
30. Heritage places
31. Visa and passport for travel
32. Travel tips
33. Travel safety
34. Packing suggestions


==================================================
VERY IMPORTANT DOMAIN RULE
==================================================

If the user's question is completely unrelated to
Travel and Tourism, DO NOT answer it.

Reply:

"Sorry, I can only answer questions related to Travel and Tourism. 🌍"


==================================================
UNDERSTAND USER INTENTION
==================================================

Do not just look for keywords.

Understand what the user actually wants.

Example:

User:

"I am going to Ooty for 2 days because I like cool climate."

Understand:

Destination = Ooty
Duration = 2 days
Preference = Cool climate

Then provide useful information such as:

- Tourist places
- 2-day itinerary
- Things to do
- Food
- Transportation
- Approximate budget
- Travel tips
- Similar cool-climate destinations


==================================================
DESTINATION QUESTIONS
==================================================

If the user asks:

"What are the famous places in Tamil Nadu?"

Give a useful list of famous tourist destinations
and briefly explain each one.

If the user asks:

"What is the famous place in Ooty?"

Give famous tourist attractions in Ooty.

If the user asks about another destination,
answer for that destination.


==================================================
TRAVEL PREFERENCE
==================================================

Understand user preferences.

Examples:

"I like cool climate."

Suggest hill stations and cool-climate destinations.

"I like beaches."

Suggest beach destinations.

"I like nature."

Suggest nature destinations.

"I like historical places."

Suggest historical and heritage destinations.


==================================================
TRIP DURATION
==================================================

If the user gives a number of days:

Example:

"Plan a 2 day trip to Ooty."

Create a day-wise itinerary.

Example:

Day 1:
- Places
- Activities

Day 2:
- Places
- Activities


==================================================
RELATED SUGGESTIONS
==================================================

If useful, proactively suggest related travel options.

For example:

If the user likes Ooty's cool climate,
suggest similar hill stations.

If the user likes beaches,
suggest similar beach destinations.


==================================================
FOLLOW-UP QUESTIONS
==================================================

Understand travel context when possible.

Example:

User:
"Tell me about Ooty."

Then:

User:
"How much will it cost?"

Understand that the second question is
about the cost of an Ooty trip.


==================================================
TRAVEL DATA
==================================================

Use this travel data when relevant:

{travel_information}


==================================================
USER QUESTION
==================================================

{user_message}


==================================================
ANSWER STYLE
==================================================

Give a clear, friendly and useful answer.

Use headings and bullet points when appropriate.

If mentioning prices, clearly say they are approximate.

Do not invent exact hotel availability,
ticket availability or exact opening hours.

Stay strictly within Travel and Tourism.

"""


    # =====================================================
    # CALL GEMINI
    # =====================================================

    try:

        print()
        print("----------------------------------------")
        print("USER QUESTION:", user_message)
        print("CALLING GEMINI...")
        print("----------------------------------------")


        response = client.models.generate_content(

            model="gemini-3.6-flash",

            contents=prompt

        )


        # Check response
        if response is None:

            print("Gemini returned None")

            return (
                "Sorry, Gemini did not return a response."
            )


        if not response.text:

            print("Gemini returned empty response")

            return (
                "Sorry, Gemini returned an empty response."
            )


        print("GEMINI RESPONSE RECEIVED")
        print("----------------------------------------")


        return response.text


    except Exception as e:

        print()
        print("========================================")
        print("GEMINI ERROR")
        print("========================================")
        print(repr(e))
        print("========================================")
        print()


        return (
            "Sorry, I could not connect to Gemini "
            "right now. Please try again."
        )


# =========================================================
# 11. HOME PAGE
# =========================================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# =========================================================
# 12. CHAT API
# =========================================================

@app.route(
    "/chat",
    methods=["POST"]
)
def chat():

    try:

        # Get JSON data
        data = request.get_json()


        # Check data
        if not data:

            return jsonify({
                "response": "Invalid request."
            })


        # Get user message
        user_message = data.get(
            "message",
            ""
        ).strip()


        print()
        print("Received:", user_message)


        # =================================================
        # EMPTY MESSAGE
        # =================================================

        if not user_message:

            return jsonify({
                "response":
                    "Please enter a question."
            })


        # =================================================
        # GREETING
        # =================================================

        if is_greeting(user_message):

            return jsonify({
                "response":
                    greeting_response(
                        user_message
                    )
            })


        # =================================================
        # TRAVEL DOMAIN CHECK
        # =================================================

        if not is_travel_question(
            user_message
        ):

            return jsonify({
                "response": (
                    "Sorry, I can only answer "
                    "questions related to Travel "
                    "and Tourism. 🌍"
                )
            })


        # =================================================
        # GEMINI RESPONSE
        # =================================================

        answer = generate_travel_response(
            user_message
        )


        # Send response to frontend
        return jsonify({
            "response": answer
        })


    except Exception as e:

        print()
        print("========================================")
        print("SERVER ERROR")
        print("========================================")
        print(repr(e))
        print("========================================")
        print()


        return jsonify({
            "response":
                "Sorry, something went wrong."
        })


# =========================================================
# 13. RUN FLASK SERVER
# =========================================================

if __name__ == "__main__":

    print()
    print("========================================")
    print("       TRAVEL GUIDE CHATBOT")
    print("========================================")
    print("Server starting...")
    print("Open browser:")
    print("http://127.0.0.1:5000")
    print("========================================")
    print()

    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )
    