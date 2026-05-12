from flasgger import Swagger
from flask import Flask, request, jsonify
from groq import Groq
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Get API Key
api_key = os.getenv("GROQ_API_KEY")

# Initialize Groq Client
client = Groq(api_key=api_key)

# Create Flask App
app = Flask(__name__)

# Swagger Initialization
Swagger(app)

# Fictional / Private Persons (Mock MCP Data)
fictional_people = {

    "adithya shaiva": {
        "linkedin": "Adithya enjoys playing cricket and learning new technologies.",
        "instagram": "Watching movies, cricket highlights, and fun reels.",
        "facebook": "Sleeping, entertainment, and spending time with friends.",
        "resume": "Interested in cricket, movies, and relaxing activities."
    },

    "rahul sharma": {
        "linkedin": "Rahul enjoys photography and coding.",
        "instagram": "Traveling and gaming.",
        "facebook": "Music and cooking.",
        "resume": "Interested in cricket and cycling."
    }

}


# Home Route
@app.route("/")
def home():
    return jsonify({
        "message": "AI Hobby Extraction Agent Running"
    })


# Ask Route
@app.route("/ask", methods=["POST"])
def ask_agent():
    """
    AI Hobby Extraction API
    ---
    tags:
      - Hobby Extraction
    parameters:
      - name: body
        in: body
        required: true
        schema:
          properties:
            name:
              type: string
              example: Virat Kohli
    responses:
      200:
        description: Returns hobbies/interests
    """

    # Get JSON data
    data = request.get_json()

    # Validate request
    if not data or "name" not in data:
        return jsonify({
            "error": "Please provide a name"
        }), 400

    # Convert to lowercase
    person_name = data["name"].lower()

    # ---------- Fictional Person ----------
    if person_name in fictional_people:

        source_data = fictional_people[person_name]

        combined_context = "\n".join(source_data.values())

        prompt = f"""
You are an AI Hobby Extraction Agent.

Task:
- Read the provided MCP context
- Extract ONLY hobbies/interests
- Ignore education
- Ignore achievements
- Ignore career details
- Ignore skills

Return only bullet points.

Context:
{combined_context}
"""

    # ---------- Any Celebrity in World ----------
    else:

        prompt = f"""
You are an AI Hobby Extraction Agent.

Generate ONLY hobbies/interests for this celebrity/person.

Rules:
- Return hobbies/interests only
- Ignore biography
- Ignore awards
- Ignore education
- Ignore career details

If the person is unknown, return:
'Person information not available'

Return response in bullet points only.

Person Name:
{person_name}
"""

    # Generate AI Response
    try:

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        hobbies = response.choices[0].message.content

        return jsonify({
            "name": person_name,
            "hobbies": hobbies,
            "status": "success"
        })

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500


# Run Flask App
if __name__ == "__main__":
    app.run(debug=True, port=5000)