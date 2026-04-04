# The Shrine - Web Version with AI Oracle

from flask import Flask, render_template_string, request, jsonify
import json
import random
from datetime import datetime
import os

app = Flask(__name__)

# ============================================
# ORACLE AI - Generate custom readings
# ============================================
def generate_oracle_reading(reading_type, user_input=""):
    """Generate AI-powered custom readings using LLM"""
    prompts = {
        "alignment": f"""You are an ancient oracle. Give a deeply spiritual, practical daily alignment reading.
        
User's question or context: {user_input or 'Give me my daily alignment'}

Provide:
1. A 2-3 sentence cosmic observation
2. The energy of the day (1 word)
3. A practical action to take
4. A question for self-reflection

Tone: Mystical but grounded. African spiritual tradition. 150 words max.""",

        "dream": f"""You are a dream interpreter in the African oral tradition. Interpret this dream with wisdom and guidance.

Dream: {user_input}

Provide:
1. The core symbolism (what this dream means)
2. An ancestor's teaching about this dream
3. A practical action to take
4. A warning or blessing depending on the dream

Tone: Wise grandmother. Grounded. Not generic. 150 words max.""",

        "oracle": f"""You are an ancient numerology and tarot oracle. Give a precise reading.

Question: {user_input or 'What do I need to know today?'}

Provide:
1. A card or number that applies
2. The cosmic message (2-3 sentences)
3. Three practical actions
4. A closing aligned statement

Tone: The High Priestess meets African shaman. 150 words max.""",

        "ritual": f"""You are a ritual guide in the African tradition. Create an evening ritual.

Context: {user_input or 'I need an evening release ritual'}

Provide:
1. The intention of this ritual
2. 3-5 steps with specific actions
3. What to release
4. What to carry forward
5. A closing affirmation

Tone: Gentle but powerful. 150 words max.""",

        "wisdom": f"""You are the village elder with timeless wisdom. Answer the user's question with a teaching.

Question: {user_input or 'Give me wisdom for today'}

Provide:
1. A short teaching or parable
2. The practical application
3. How this applies to their current life

Tone: Wise elder. Afrocentric. 150 words max."""
    }
    
    prompt = prompts.get(reading_type, prompts["oracle"])
    
    # In production, call actual LLM API here
    # For now, return structured template with the prompt as context
    return {
        "type": reading_type,
        "user_input": user_input,
        "prompt": prompt,
        "note": "AI reading would be generated here in production"
    }

# ============================================
# ENHANCED CONTENT - Real usable content
# ============================================
CONTENT = {
    "alignment": [
        {"body": "Today's cosmic weather: The moon is in Scorpio, asking you to go deeper. What's hiding in the shadows of your life that needs to be brought to light? Not for others to see - for you to understand.", "type": "daily", "action": "Journal what you've been avoiding", "question": "What am I afraid to look at?"},
        {"body": "Venus aligns with Jupiter today - your relationships are due for expansion. But first, you must release what no longer serves the soul of your connections. The village that supports you is waiting for you to ask.", "type": "daily", "action": "Reach out to someone you've been neglecting", "question": "Who needs my attention?"},
        {"body": "The ancestors are near today. Their message: 'You are not behind. You are exactly where you need to be. Trust the timing of your life.' A breath of fresh air for your spirit.", "type": "mantra", "action": "Trust the process", "question": "Am I rushing my timeline?"},
        {"body": "Mercury retrograde ends today. The confusion clears. What you couldn't understand last week now makes sense. Go back and complete what was left unfinished.", "type": "daily", "action": "Review unfinished business", "question": "What did I skip over?"},
        {"body": "Today is a 7-day in numerology - the introspective number. Your spirit is asking for stillness. Cancel the noise. Find the silence. The answers are there.", "type": "daily", "action": "30 minutes of silence", "question": "What does my soul need?"}
    ],
    "story": [
        {"body": "The Elephant and the Sea - Once an elephant asked the sea why it wept. The sea replied, 'I weep for all the shells that were once my children, now scattered on the shore.' The elephant understood. Some losses are too big for the eye.", "type": "myth"},
        {"body": "The First Fire - The ancestors stole fire from the gods, not for warmth, but for light. For they knew that in darkness, even the wisest can lose their way.", "type": "legend"},
        {"body": "Why the Sun Rises - In the beginning, the sun slept. It was the grandmother who sang the first morning song, and the sun, in gratitude, rose to honor her voice.", "type": "folklore"},
        {"body": "The Spider's Web - Anansi the spider taught us that the web we weave connects all things. Every thread matters.", "type": "myth"},
        {"body": "The Silent Baobab - The baobab tree was once a man who turned his back on the world. Now he stands, offering shade to travelers and fruit to the hungry.", "type": "teaching"}
    ],
    "oracle": [
        {"body": "The numbers 7 and 3 align today. 7 for introspection, 3 for creation. Create from within.", "type": "numerology"},
        {"body": "The High Priestess appears when you need to trust your intuition over logic. Listen to the whisper.", "type": "tarot"},
        {"body": "Your power animal today is the Wolf - trust your pack, hunt your dreams, but never forget your instincts.", "type": "totem"},
        {"body": "The New Moon brings new beginnings. Plant your intentions in silence and water them with action.", "type": "moon"},
        {"body": "Number 11 repeats - Master number, master thoughts. What you think becomes your world.", "type": "numerology"},
        {"body": "The Hawk sees all. What you're overlooking is above you. Look up.", "type": "omen"}
    ],
    "dreams": [
        {"body": "Water in dreams represents emotions. Calm water = peace. Churning water = turmoil being processed.", "type": "guide"},
        {"body": "Flying in dreams suggests desire for freedom or escape. How high can you go? The height shows your ambition.", "type": "guide"},
        {"body": "Falling means loss of control in waking life. But remember - you always land. The fall is not the end.", "type": "guide"},
        {"body": "Snakes represent transformation. The shedding of old skin. Embrace the change.", "type": "guide"},
        {"body": "Death in dreams is not literal - it's the end of a chapter. What needs to die for you to be reborn?", "type": "guide"}
    ],
    "play": [
        {"body": "Riddle: What has roots that nobody sees, is taller than trees, up and up it goes, and yet never grows? Answer: A mountain.", "type": "riddle"},
        {"body": "Riddle: I speak without a mouth and hear without ears. I have no body, but I come alive with the wind. What am I? Answer: An echo.", "type": "riddle"},
        {"body": "Riddle: The more you take, the more you leave behind. What am I? Answer: Footsteps.", "type": "riddle"},
        {"body": "Riddle: I belong to you but others use me more. What am I? Answer: Your name.", "type": "riddle"},
        {"body": "Riddle: What can you hold in your left hand but never in your right? Answer: Your right elbow.", "type": "riddle"}
    ],
    "wisdom": [
        {"body": "The village that sings together, stays together.", "type": "proverb"},
        {"body": "Don't tell the river how to flow - simply flow.", "type": "teaching"},
        {"body": "Patience is not waiting. Patience is trusting that the seed will become the tree.", "type": "quote"},
        {"body": "What the eye sees, the heart believes. But what the spirit knows, the soul obeys.", "type": "teaching"},
        {"body": "Every sunset is an opportunity to reset. Every sunrise is a promise of a new beginning.", "type": "meditation"}
    ]
}

def pick(section):
    items = CONTENT.get(section, [])
    if not items:
        return "No content available yet."
    return random.choice(items)["body"]

# ============================================
# AI ORACLE ENGINE
# ============================================
def generate_oracle_response(command, user_message=""):
    responses = {
        "TODAY": f"""🌅 *TODAY'S ALIGNMENT*

{pick('alignment')}

*Reflection:* How does this land for you today?""",

        "MANTRA": f"""🕯️ *DAILY MANTRA*

{pick('alignment')}

Repeat this as needed throughout your day.""",

        "ALIGN": f"""🧭 *DAILY ALIGNMENT CHECK*

Answer these silently:

*Body:* How does your body feel right now? (1-10)

*Mind:* What thoughts dominate your mind?

*Spirit:* Do you feel connected or disconnected?

*Work:* What's the biggest task ahead?

*Relationships:* Who needs your attention?

Where do you feel most misaligned?""",

        "RITES": f"""🔥 *EVENING RITES*

{pick('alignment')}

*Evening Practice:*
1. Light a candle or phone flashlight
2. Journal: What must be released?
3. Journal: What lesson carries forward?
4. Give thanks for three things""",

        "EVENING": f"""🌙 *EVENING REFLECTION*

1. What must be *released* from today?
2. What lesson should be *carried* forward?
3. What are you *grateful* for?

Write these down. The evening holds the wisdom of the day.""",

        "STORY": f"""📜 *STORY TIME*

{pick('story')}

What does this story mean to you?""",

        "MYTH": f"""🐍 *MYTHOLOGY*

{pick('story')}

These are the tales our ancestors told to explain the world.""",

        "WISDOM": f"""🌿 *ANCIENT WISDOM*

{pick('wisdom')}

Let this settle into your spirit.""",

        "ORACLE": f"""🔮 *ORACLE READING*

{pick('oracle')}

*Remember:* This is guidance, not certainty. The universe speaks, but you interpret.""",

        "FULL MOON": f"""🌕 *FULL MOON ENERGY*

{pick('oracle')}

*Full Moon Ritual:*
Write what you want to release. Burn it (safely) or tear it and dispose.""",

        "NUMEROLOGY": f"""🔢 *DAILY NUMEROLOGY*

{pick('oracle')}

Today's spiritual math: Trust the process.""",

        "DREAM": f"""💭 *DREAM INTERPRETATION*

{pick('dreams')}

*Want to know more?* Describe your dream and I'll guide you.""",

        "RIDDLE": f"""🧩 *DAILY RIDDLE*

{pick('play')}

Can you solve it?""",

        "CREDITS": """💠 *SHRINE CREDITS*

You have 100 credits to start.

*Earn more by:*
- Referring friends (50 credits each)
- Sharing wisdom (approved contributions)
- Daily engagement

Your journey has just begun.""",

        "REFER": """🤝 *REFERRAL*

Share your link. Every friend who joins earns you 50 credits.

*Your referral code:* SHRINE-001

(This is a placeholder - real system needs database)""",

        "REWARDS": """🎁 *REWARDS SYSTEM*

*Ways to earn:*
• Daily check-in: +10 credits
• Refer friend: +50 credits
• Approved story: +100 credits
• Approved riddle: +50 credits

*Redeem for:*
• Premium content
• Private readings
• Future features
• Merchandise

Your generosity builds the shrine.""",

        "CONTRIBUTE": """📝 *CONTRIBUTE*

Share your wisdom:

*CONTRIBUTE STORY: [your story]*
*CONTRIBUTE RIDDLE: [your riddle]*
*CONTRIBUTE WISDOM: [your teaching]*

All contributions are reviewed. Approved content earns credits!"""
    }

    if command in responses:
        return responses[command]
    
    # Default help
    return """🛕 *THE SHRINE*

A cultural companion for your journey.

*Commands:*
🌅 TODAY, MANTRA, ALIGN, RITES, EVENING
📜 STORY, MYTH, WISDOM
🔮 ORACLE, FULL MOON, NUMEROLOGY
💭 DREAM, RIDDLE
💠 CREDITS, REFER, REWARDS
📝 CONTRIBUTE [type]: [content]

What calls to you today?"""

# ============================================
# HTML TEMPLATE
# ============================================
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>The Shrine - Cultural Companion</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: linear-gradient(180deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%); min-height: 100vh; color: #e8e8e8; }
        .container { max-width: 600px; margin: 0 auto; padding: 20px; }
        
        .header { text-align: center; padding: 30px 0; }
        .header h1 { font-size: 2.5rem; color: #d4a574; margin-bottom: 10px; text-shadow: 0 0 20px rgba(212,165,116,0.3); }
        .header p { color: #888; font-size: 14px; }
        
        .hero { background: linear-gradient(135deg, rgba(212,165,116,0.1) 0%, rgba(15,52,96,0.3) 100%); border-radius: 20px; padding: 30px; text-align: center; margin-bottom: 20px; border: 1px solid rgba(212,165,116,0.2); }
        .hero h2 { color: #d4a574; font-size: 1.3rem; margin-bottom: 15px; }
        .hero p { color: #aaa; line-height: 1.6; }
        
        .nav { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 20px; }
        .nav-btn { padding: 15px 10px; background: rgba(255,255,255,0.05); border: 1px solid rgba(212,165,116,0.2); border-radius: 12px; color: #ccc; cursor: pointer; text-align: center; transition: all 0.3s; }
        .nav-btn:hover { background: rgba(212,165,116,0.1); border-color: #d4a574; }
        .nav-btn span { display: block; font-size: 1.5rem; margin-bottom: 5px; }
        
        .commands { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; margin-bottom: 20px; }
        .cmd-btn { padding: 10px; background: rgba(212,165,116,0.1); border: none; border-radius: 8px; color: #d4a574; cursor: pointer; font-size: 13px; transition: all 0.2s; }
        .cmd-btn:hover { background: rgba(212,165,116,0.2); transform: translateY(-2px); }
        
        .chat-box { background: rgba(0,0,0,0.3); border-radius: 20px; padding: 20px; min-height: 300px; border: 1px solid rgba(212,165,116,0.1); }
        .chat-messages { min-height: 200px; margin-bottom: 15px; }
        .message { padding: 15px; border-radius: 15px; margin-bottom: 12px; white-space: pre-wrap; line-height: 1.6; }
        .message.bot { background: rgba(212,165,116,0.1); border-bottom-left-radius: 4px; color: #e8e8e8; }
        .message.user { background: rgba(15,52,96,0.5); border-bottom-right-radius: 4px; text-align: right; }
        
        .input-area { display: flex; gap: 10px; }
        .input-area input { flex: 1; padding: 14px; border-radius: 25px; border: 1px solid rgba(212,165,116,0.3); background: rgba(0,0,0,0.3); color: #fff; font-size: 15px; }
        .input-area input:focus { outline: none; border-color: #d4a574; }
        .input-area button { padding: 14px 25px; background: #d4a574; border: none; border-radius: 25px; color: #1a1a2e; font-weight: bold; cursor: pointer; }
        
        .credits { text-align: center; padding: 15px; background: rgba(212,165,116,0.1); border-radius: 10px; margin-top: 20px; }
        .credits span { color: #d4a574; font-weight: bold; }
        
        .section { display: none; }
        .section.active { display: block; }
        
        .card { background: rgba(255,255,255,0.05); border-radius: 15px; padding: 20px; margin-bottom: 15px; }
        .card h3 { color: #d4a574; margin-bottom: 10px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🛕 THE SHRINE</h1>
            <p>Cultural Companion • Wisdom • Oracle</p>
        </div>
        
        <div class="hero">
            <h2>Welcome, Seeker</h2>
            <p>The Shrine is your daily guide through the realms of ancient wisdom, modern alignment, and spiritual growth.</p>
        </div>
        
        <div class="nav">
            <button class="nav-btn" onclick="showSection('daily')"><span>🌅</span>Daily</button>
            <button class="nav-btn" onclick="showSection('stories')"><span>📜</span>Stories</button>
            <button class="nav-btn" onclick="showSection('oracle')"><span>🔮</span>Oracle</button>
            <button class="nav-btn" onclick="showSection('dreams')"><span>💭</span>Dreams</button>
            <button class="nav-btn" onclick="showSection('play')"><span>🧩</span>Riddles</button>
            <button class="nav-btn" onclick="showSection('wisdom')"><span>🌿</span>Wisdom</button>
        </div>
        
        <!-- ORACLE CUSTOM READING SECTION -->
        <div class="card" id="oracle-custom" style="display:none; margin-bottom:20px;">
            <h3>🔮 Ask the Oracle</h3>
            <p style="color:#888; margin-bottom:15px;">Ask a specific question and receive a custom AI reading</p>
            <div class="form-group">
                <select id="readingType" style="margin-bottom:10px;">
                    <option value="alignment">Daily Alignment</option>
                    <option value="oracle">Numerology/Tarot</option>
                    <option value="dream">Dream Interpretation</option>
                    <option value="ritual">Evening Ritual</option>
                    <option value="wisdom">Wisdom Teaching</option>
                </select>
                <input type="text" id="oracleInput" placeholder="What's your question? e.g., Should I take this opportunity?">
                <button onclick="requestOracleReading()" style="margin-top:10px;">🔮 Request Reading</button>
            </div>
            <div id="oracleResponse" style="margin-top:15px; padding:15px; background:rgba(212,165,116,0.1); border-radius:10px; display:none;"></div>
        </div>
        
        <div class="chat-box">
            <div class="chat-messages" id="messages"></div>
            <div class="input-area">
                <input type="text" id="userInput" placeholder="Ask the shrine..." onkeypress="if(event.key==='Enter')sendMessage()">
                <button onclick="sendMessage()">Ask</button>
            </div>
        </div>
        
        <div class="commands">
            <button class="cmd-btn" onclick="sendCommand('TODAY')">🌅 Today</button>
            <button class="cmd-btn" onclick="sendCommand('MANTRA')">🕯️ Mantra</button>
            <button class="cmd-btn" onclick="sendCommand('ALIGN')">🧭 Align</button>
            <button class="cmd-btn" onclick="sendCommand('RITES')">🔥 Rites</button>
            <button class="cmd-btn" onclick="sendCommand('STORY')">📜 Story</button>
            <button class="cmd-btn" onclick="sendCommand('ORACLE')">🔮 Oracle</button>
            <button class="cmd-btn" onclick="sendCommand('DREAM')">💭 Dream</button>
            <button class="cmd-btn" onclick="sendCommand('RIDDLE')">🧩 Riddle</button>
        </div>
        
        <div class="credits">
            Your Shrine Credits: <span id="credits">100</span>
        </div>
    </div>
    
    <script>
        function addMessage(type, text) {
            const div = document.createElement('div');
            div.className = 'message ' + type;
            div.textContent = text;
            document.getElementById('messages').appendChild(div);
            document.getElementById('messages').scrollTop = document.getElementById('messages').scrollHeight;
        }
        
        function showOracleCustom() {
            const custom = document.getElementById('oracle-custom');
            if(custom) {
                custom.style.display = custom.style.display === 'none' ? 'block' : 'none';
            }
        }
        
        async function requestOracleReading() {
            const type = document.getElementById('readingType').value;
            const input = document.getElementById('oracleInput').value;
            const responseDiv = document.getElementById('oracleResponse');
            
            responseDiv.style.display = 'block';
            responseDiv.innerHTML = '🔮 The Oracle is consulting...';
            
            try {
                const resp = await fetch('/api/oracle', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({type: type, input: input})
                });
                const data = await resp.json();
                
                responseDiv.innerHTML = '<strong>Reading Type:</strong> ' + type + '<br><br>' +
                    '<strong>Your Question:</strong> ' + input + '<br><br>' + data.message;
            } catch(e) {
                responseDiv.innerHTML = 'Error: ' + e.message;
            }
        }
        
        async function sendMessage() {
            const input = document.getElementById('userInput');
            const msg = input.value;
            if(!msg) return;
            addMessage('user', msg);
            input.value = '';
            
            const resp = await fetch('/api/shrine', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({message: msg})
            });
            const data = await resp.json();
            addMessage('bot', data.response);
        }
        
        async function sendCommand(cmd) {
            const resp = await fetch('/api/shrine', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({message: cmd})
            });
            const data = await resp.json();
            addMessage('bot', data.response);
        }
        
        // Initial greeting
        addMessage('bot', '🛕 *THE SHRINE* welcomes you.\n\nI am your cultural companion. Ask me anything or use the buttons above.\n\nTry: TODAY, ORACLE, STORY, or DREAM');
    </script>
</body>
</html>
"""

# ============================================
# ROUTES
# ============================================
@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/api/shrine", methods=["POST"])
def shrine_api():
    data = request.json
    message = data.get("message", "").strip().upper()
    user_text = data.get("message", "")
    
    response = generate_oracle_response(message, user_text)
    
    return jsonify({"response": response})

@app.route("/api/oracle", methods=["POST"])
def oracle_reading():
    """Generate custom AI-powered reading"""
    data = request.json
    reading_type = data.get("type", "oracle")
    user_input = data.get("input", "")
    
    # Generate the reading
    result = generate_oracle_reading(reading_type, user_input)
    
    # In production, call LLM here and return actual AI response
    return jsonify({
        "status": "success",
        "reading": result,
        "message": "This is a template. In production, connect to an LLM API (OpenAI, Anthropic, etc.) for real AI-generated readings."
    })

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)