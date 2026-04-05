# KenyaPredict - Kenyan Politics Prediction Market
# MVP: Flask API + Web UI + Telegram Bot

import os
import sqlite3
import json
import time
import threading
import random
from datetime import datetime
from flask import Flask, request, jsonify, render_template_string
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# ============================================
# CONFIG
# ============================================
BOT_TOKEN = os.getenv("KENYAPREDICT_BOT_TOKEN", "")
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}" if BOT_TOKEN else ""

STARTING_BALANCE = 1000  # Play money

# ============================================
# DATABASE
# ============================================
def init_db():
    conn = sqlite3.connect("kenya_predict.db")
    c = conn.cursor()
    
    # Users
    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        telegram_id INTEGER UNIQUE,
        username TEXT,
        balance REAL DEFAULT 1000,
        created_at TEXT
    )""")
    
    # Markets
    c.execute("""CREATE TABLE IF NOT EXISTS markets (
        id INTEGER PRIMARY KEY,
        question TEXT,
        category TEXT,
        yes_odds REAL DEFAULT 0.5,
        no_odds REAL DEFAULT 0.5,
        total_volume REAL DEFAULT 0,
        status TEXT DEFAULT 'open',
        resolved TEXT,
        end_date TEXT,
        created_at TEXT
    )""")
    
    # Trades
    c.execute("""CREATE TABLE IF NOT EXISTS trades (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        market_id INTEGER,
        side TEXT,
        amount REAL,
        price REAL,
        profit REAL,
        created_at TEXT
    )""")
    
    conn.commit()
    
    # Seed markets if empty
    c.execute("SELECT COUNT(*) FROM markets")
    if c.fetchone()[0] == 0:
        seed_markets = [
            ("Will Raila Odinga run for President in 2027?", "2027 Election"),
            ("Will President Ruto complete his full term?", "Government"),
            ("Will there be a Cabinet reshuffle before Dec 2026?", "Politics"),
            ("Will UDA win the Baringo by-election?", "By-elections"),
            ("Will there be protests in Nairobi before June 2026?", "Politics"),
            ("Will Kenya join EAC in 2026?", "Foreign Affairs"),
        ]
        for q, cat in seed_markets:
            c.execute("""INSERT INTO markets (question, category, end_date, created_at)
                VALUES (?, ?, ?, ?)""", (q, cat, "2026-12-31", datetime.now().isoformat()))
    
    conn.commit()
    conn.close()

init_db()

# ============================================
# USER HELPERS
# ============================================
def get_or_create_user(telegram_id, username="Anonymous"):
    conn = sqlite3.connect("kenya_predict.db")
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,))
    user = c.fetchone()
    
    if not user:
        c.execute("""INSERT INTO users (telegram_id, username, balance, created_at)
            VALUES (?, ?, ?, ?)""", (telegram_id, username, STARTING_BALANCE, datetime.now().isoformat()))
        conn.commit()
        c.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,))
        user = c.fetchone()
    
    conn.close()
    return user

def update_balance(user_id, amount):
    conn = sqlite3.connect("kenya_predict.db")
    c = conn.cursor()
    c.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (amount, user_id))
    conn.commit()
    conn.close()

# ============================================
# MARKET HELPERS
# ============================================
def get_markets(status=None):
    conn = sqlite3.connect("kenya_predict.db")
    c = conn.cursor()
    if status:
        c.execute("SELECT * FROM markets WHERE status = ? ORDER BY created_at DESC", (status,))
    else:
        c.execute("SELECT * FROM markets ORDER BY created_at DESC")
    markets = c.fetchall()
    conn.close()
    return markets

def get_market(market_id):
    conn = sqlite3.connect("kenya_predict.db")
    c = conn.cursor()
    c.execute("SELECT * FROM markets WHERE id = ?", (market_id,))
    market = c.fetchone()
    conn.close()
    return market

def update_odds(market_id):
    """Update odds based on trading volume"""
    conn = sqlite3.connect("kenya_predict.db")
    c = conn.cursor()
    
    c.execute("SELECT SUM(amount) FROM trades WHERE market_id = ? AND side = 'yes'", (market_id,))
    yes_vol = c.fetchone()[0] or 0
    
    c.execute("SELECT SUM(amount) FROM trades WHERE market_id = ? AND side = 'no'", (market_id,))
    no_vol = c.fetchone()[0] or 0
    
    total = yes_vol + no_vol
    if total > 0:
        yes_odds = 0.5 + (yes_vol / total) * 0.4  # Range 0.5-0.9
        no_odds = 1 - yes_odds
        c.execute("UPDATE markets SET yes_odds = ?, no_odds = ?, total_volume = ? WHERE id = ?",
            (round(yes_odds, 2), round(no_odds, 2), round(total, 2), market_id))
        conn.commit()
    
    conn.close()

def resolve_market(market_id, outcome):
    """Resolve a market: outcome = 'yes' or 'no'"""
    conn = sqlite3.connect("kenya_predict.db")
    c = conn.cursor()
    
    c.execute("UPDATE markets SET status = 'closed', resolved = ? WHERE id = ?", (outcome, market_id))
    
    # Calculate profits
    c.execute("SELECT id, user_id, side, amount, price FROM trades WHERE market_id = ?", (market_id,))
    trades = c.fetchall()
    
    for trade_id, user_id, side, amount, price in trades:
        if (outcome == "yes" and side == "yes") or (outcome == "no" and side == "no"):
            profit = amount * (1 - price)  # Win: get $1 per share minus cost
        else:
            profit = -amount * price  # Lose: lose the cost
        c.execute("UPDATE trades SET profit = ? WHERE id = ?", (profit, trade_id))
        c.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (profit, user_id))
    
    conn.commit()
    conn.close()

# ============================================
# TELEGRAM BOT
# ============================================
def send_message(chat_id, text, parse_mode="Markdown", reply_markup=None):
    if not API_URL:
        print(f"[KenyaPredict] {text}")
        return
    url = f"{API_URL}/sendMessage"
    data = {"chat_id": chat_id, "text": text, "parse_mode": parse_mode}
    if reply_markup:
        data["reply_markup"] = reply_markup
    try:
        requests.post(url, json=data, timeout=10)
    except Exception as e:
        print(f"TG Error: {e}")

def main_menu_keyboard():
    return {
        "keyboard": [
            [{"text": "📊 Markets"}, {"text": "💼 Portfolio"}],
            [{"text": "🏆 Leaderboard"}, {"text": "❓ Help"}],
        ],
        "resize_keyboard": True
    }

def markets_keyboard():
    markets = get_markets("open")
    keyboard = [[{"text": f"{m[1][:40]}...", "callback_data": f"market_{m[0]}"}] for m in markets[:5]]
    keyboard.append([{"text": "🔙 Back"}])
    return {"inline_keyboard": keyboard}

# ============================================
# TELEGRAM HANDLERS
# ============================================
def handle_start(chat_id, username):
    user = get_or_create_user(chat_id, username)
    send_message(chat_id, f"""🏛️ *KenyaPredict*

Welcome to the Kenyan Political Prediction Market!

You have *${user[3]:.2f}* in virtual currency.

Predict Kenya's political future and win!

Choose:""", reply_markup=main_menu_keyboard())

def handle_markets(chat_id):
    markets = get_markets("open")
    if not markets:
        send_message(chat_id, "No open markets.")
        return
    
    text = "📊 *Open Markets*\n\n"
    for m in markets:
        text += f"*{m[0]}.* {m[1][:50]}...\n"
        text += f"   Yes: {m[3]:.0%} | No: {m[4]:.0%}\n"
        text += f"   Volume: ${m[5]:.0f}\n\n"
    
    send_message(chat_id, text)

def handle_portfolio(chat_id):
    user = get_or_create_user(chat_id)
    conn = sqlite3.connect("kenya_predict.db")
    c = conn.cursor()
    
    c.execute("""SELECT m.question, t.side, t.amount, t.price, t.profit
        FROM trades t JOIN markets m ON t.market_id = m.id
        WHERE t.user_id = ? ORDER BY t.created_at DESC LIMIT 10""", (user[0],))
    trades = c.fetchall()
    conn.close()
    
    if not trades:
        send_message(chat_id, "💼 No trades yet.")
        return
    
    text = f"💼 *Your Portfolio*\n\nBalance: ${user[3]:.2f}\n\n"
    for q, side, amt, price, profit in trades:
        emoji = "✅" if profit and profit > 0 else "❌" if profit and profit < 0 else "⏳"
        text += f"{emoji} {side.upper()} ${amt:.0f} @ {price:.0%}\n"
        text += f"   {q[:40]}...\n"
        if profit:
            text += f"   PnL: ${profit:.2f}\n"
        text += "\n"
    
    send_message(chat_id, text)

def handle_leaderboard(chat_id):
    conn = sqlite3.connect("kenya_predict.db")
    c = conn.cursor()
    
    c.execute("""SELECT username, balance FROM users ORDER BY balance DESC LIMIT 10""")
    users = c.fetchall()
    conn.close()
    
    text = "🏆 *Leaderboard*\n\n"
    for i, (username, balance) in enumerate(users, 1):
        medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
        text += f"{medal} {username}: ${balance:.2f}\n"
    
    send_message(chat_id, text)

def handle_help(chat_id):
    text = """❓ *How to Use*

📊 Markets - View prediction markets
💼 Portfolio - Your trades & PnL
🏆 Leaderboard - Top traders

*How Trading Works:*
- Each share costs current odds price
- If you're right, win $1 per share
- If wrong, lose your stake

Good luck! 🏛️"""
    send_message(chat_id, text, reply_markup=main_menu_keyboard())

def handle_trade(chat_id, market_id, side, amount):
    user = get_or_create_user(chat_id)
    market = get_market(market_id)
    
    if not market or market[5] != "open":
        send_message(chat_id, "Market not available.")
        return
    
    price = market[3] if side == "yes" else market[4]
    cost = amount * price
    
    if cost > user[3]:
        send_message(chat_id, f"Insufficient balance. Need ${cost:.2f}, have ${user[3]:.2f}")
        return
    
    # Execute trade
    conn = sqlite3.connect("kenya_predict.db")
    c = conn.cursor()
    c.execute("""INSERT INTO trades (user_id, market_id, side, amount, price, profit, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (user[0], market_id, side, amount, price, 0, datetime.now().isoformat()))
    conn.commit()
    c.execute("UPDATE users SET balance = balance - ? WHERE id = ?", (cost, user[0]))
    conn.commit()
    conn.close()
    
    update_odds(market_id)
    
    send_message(chat_id, f"✅ *Trade Placed!*\n\n{side.upper()} ${amount} @ {price:.0%}\nCost: ${cost:.2f}\n\nMarket: {market[1][:40]}...")

def process_telegram_message(chat_id, text, username="User"):
    text = text.lower().strip()
    
    if text == "/start" or text == "help":
        handle_start(chat_id, username)
    elif text == "📊 markets":
        handle_markets(chat_id)
    elif text == "💼 portfolio":
        handle_portfolio(chat_id)
    elif text == "🏆 leaderboard":
        handle_leaderboard(chat_id)
    elif text == "❓ help":
        handle_help(chat_id)
    elif text.startswith("buy "):
        # Format: buy [market_id] [yes/no] [amount]
        parts = text.split()
        if len(parts) >= 4:
            try:
                market_id = int(parts[1])
                side = parts[2].lower()
                amount = float(parts[3])
                handle_trade(chat_id, market_id, side, amount)
            except:
                send_message(chat_id, "Format: buy [market_id] [yes/no] [amount]")
        else:
            send_message(chat_id, "Format: buy 1 yes 10")
    else:
        send_message(chat_id, "Use menu or /start")

# ============================================
# POLLING FOR TELEGRAM
# ============================================
LAST_UPDATE_ID = 0

def poll_telegram():
    global LAST_UPDATE_ID
    print("[Polling] KenyaPredict bot started...")
    
    while True:
        try:
            url = f"{API_URL}/getUpdates?timeout=30"
            if LAST_UPDATE_ID > 0:
                url += f"&offset={LAST_UPDATE_ID + 1}"
            
            resp = requests.get(url, timeout=35).json()
            
            if resp.get("ok"):
                for update in resp.get("result", []):
                    LAST_UPDATE_ID = update["update_id"]
                    
                    if "message" in update:
                        msg = update["message"]
                        chat_id = msg["chat"]["id"]
                        text = msg.get("text", "")
                        username = msg.get("from", {}).get("username", "User")
                        process_telegram_message(chat_id, text, username)
            
        except Exception as e:
            print(f"[Polling] Error: {e}")
            time.sleep(3)

# ============================================
# WEB UI
# ============================================
HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>KenyaPredict - Political Prediction Market</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
               background: #0d1117; color: #c9d1d9; min-height: 100vh; padding: 16px; }
        .container { max-width: 600px; margin: 0 auto; }
        
        h1 { text-align: center; margin-bottom: 20px; font-size: 24px; }
        h1 span { display: block; font-size: 12px; color: #58a6ff; font-weight: normal; }
        
        .balance { background: #161b22; padding: 15px; border-radius: 12px; text-align: center; margin-bottom: 20px; }
        .balance-amount { font-size: 28px; font-weight: bold; color: #3fb950; }
        .balance-label { font-size: 12px; color: #8b949e; }
        
        .tabs { display: flex; gap: 8px; margin-bottom: 20px; flex-wrap: wrap; }
        .tab { flex: 1; padding: 12px 8px; background: #161b22; border: none; border-radius: 8px; 
               cursor: pointer; text-align: center; font-size: 13px; font-weight: bold; color: #8b949e; min-width: 70px; }
        .tab.active { background: #58a6ff; color: #0d1117; }
        
        .card { background: #161b22; border-radius: 12px; padding: 16px; margin-bottom: 12px; }
        .market-question { font-size: 15px; font-weight: bold; margin-bottom: 8px; }
        .market-meta { font-size: 12px; color: #8b949e; margin-bottom: 12px; }
        
        .odds { display: flex; gap: 10px; }
        .odds-btn { flex: 1; padding: 12px; border: none; border-radius: 8px; cursor: pointer; 
                    font-weight: bold; font-size: 14px; text-align: center; }
        .odds-yes { background: #238636; color: white; }
        .odds-no { background: #da3633; color: white; }
        .odds-disabled { opacity: 0.5; cursor: not-allowed; }
        
        .trade-form { display: none; }
        .trade-form.active { display: block; }
        
        .trade-amount { width: 100%; padding: 12px; background: #0d1117; border: 1px solid #30363d; 
                       border-radius: 8px; color: white; font-size: 16px; margin: 10px 0; }
        
        .trade-btn { width: 100%; padding: 14px; background: #58a6ff; color: #0d1117; 
                     border: none; border-radius: 8px; font-weight: bold; font-size: 16px; cursor: pointer; }
        
        .leaderboard-item { display: flex; justify-content: space-between; padding: 10px; 
                           border-bottom: 1px solid #30363d; }
        .leaderboard-rank { font-weight: bold; width: 40px; }
        .leaderboard-user { flex: 1; }
        .leaderboard-balance { color: #3fb950; font-weight: bold; }
        
        .badge { display: inline-block; padding: 2px 8px; border-radius: 12px; font-size: 10px; margin-left: 5px; }
        .badge-election { background: #1f6feb; }
        .badge-govt { background: #8957e5; }
        .badge-politics { background: #f78166; }
        
        .status-open { color: #3fb950; }
        .status-closed { color: #f85149; }
        
        .tab-content { display: none; }
        .tab-content.active { display: block; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🏛️ KenyaPredict<span>Kenyan Political Prediction Market</span></h1>
        
        <div class="balance">
            <div class="balance-amount">${{ balance }}</div>
            <div class="balance-label">Your Balance</div>
        </div>
        
        <div class="tabs">
            <button class="tab active" onclick="showTab('markets')">📊 Markets</button>
            <button class="tab" onclick="showTab('portfolio')">💼 Portfolio</button>
            <button class="tab" onclick="showTab('leaderboard')">🏆 Leaderboard</button>
            <button class="tab" onclick="showTab('create')">➕ Create</button>
        </div>
        
        <!-- MARKETS TAB -->
        <div id="markets" class="tab-content active">
            {% for m in markets %}
            <div class="card">
                <div class="market-question">{{ m.question }}</div>
                <div class="market-meta">
                    <span class="badge badge-{{ 'election' if 'Election' in m.category else 'govt' if 'Government' in m.category else 'politics' }}">{{ m.category }}</span>
                    <span class="status-{{ m.status }}">{{ m.status }}</span>
                    | Vol: ${{ m.total_volume }}
                </div>
                {% if m.status == 'open' %}
                <div class="odds">
                    <button class="odds-btn odds-yes" onclick="showTrade({{ m.id }}, 'yes', {{ m.yes_odds }})">
                        YES {{ (m.yes_odds * 100)|int }}%
                    </button>
                    <button class="odds-btn odds-no" onclick="showTrade({{ m.id }}, 'no', {{ m.no_odds }})">
                        NO {{ (m.no_odds * 100)|int }}%
                    </button>
                </div>
                <div id="trade-{{ m.id }}" class="trade-form">
                    <input type="number" class="trade-amount" id="amount-{{ m.id }}" placeholder="Amount ($)" max="{{ balance }}">
                    <button class="trade-btn" onclick="placeTrade({{ m.id }})">Confirm Trade</button>
                </div>
                {% endif %}
            </div>
            {% endfor %}
        </div>
        
        <!-- PORTFOLIO TAB -->
        <div id="portfolio" class="tab-content">
            {% for t in trades %}
            <div class="card">
                <div class="market-question">{{ t.question }}</div>
                <div class="market-meta">
                    {{ t.side|upper }} ${{ t.amount }} @ {{ (t.price * 100)|int }}%
                </div>
                <div class="status-{{ 'open' if t.profit is none else ('open' if t.status == 'open' else ('closed' if t.profit >= 0 else 'closed')) }}">
                    {% if t.profit is none %}⏳ Pending{% elif t.profit >= 0 %}✅ Won ${{ t.profit }}{% else %}❌ Lost ${{ t.profit }}{% endif %}
                </div>
            </div>
            {% else %}
            <p style="text-align:center;color:#8b949e;padding:20px;">No trades yet</p>
            {% endfor %}
        </div>
        
        <!-- LEADERBOARD TAB -->
        <div id="leaderboard" class="tab-content">
            {% for u in leaderboard %}
            <div class="leaderboard-item">
                <span class="leaderboard-rank">
                    {% if loop.index == 1 %}🥇{% elif loop.index == 2 %}🥈{% elif loop.index == 3 %}🥉{% else %}{{ loop.index }}.{% endif %}
                </span>
                <span class="leaderboard-user">{{ u.username }}</span>
                <span class="leaderboard-balance">${{ u.balance }}</span>
            </div>
            {% endfor %}
        </div>
        
        <!-- CREATE TAB -->
        <div id="create" class="tab-content">
            <div class="card">
                <input type="text" class="trade-amount" id="new-question" placeholder="Question (e.g., Will Ruto...)" style="margin-bottom:10px;">
                <select class="trade-amount" id="new-category">
                    <option value="Election">Election</option>
                    <option value="Government">Government</option>
                    <option value="Politics">Politics</option>
                    <option value="By-elections">By-elections</option>
                    <option value="Foreign Affairs">Foreign Affairs</option>
                </select>
                <button class="trade-btn" onclick="createMarket()">Create Market</button>
            </div>
        </div>
    </div>
    
    <script>
        function showTab(tab) {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            event.target.classList.add('active');
            document.getElementById(tab).classList.add('active');
        }
        
        let currentTrade = null;
        
        function showTrade(marketId, side, odds) {
            document.querySelectorAll('.trade-form').forEach(f => f.classList.remove('active'));
            document.getElementById('trade-' + marketId).classList.add('active');
            currentTrade = { marketId, side, odds };
        }
        
        async function placeTrade(marketId) {
            const amount = document.getElementById('amount-' + marketId).value;
            if (!amount || amount <= 0) { alert('Enter amount'); return; }
            
            const res = await fetch('/api/trade', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ market_id: marketId, side: currentTrade.side, amount: parseFloat(amount) })
            });
            
            if (res.ok) { alert('Trade placed!'); location.reload(); }
            else { alert('Trade failed - check balance'); }
        }
        
        async function createMarket() {
            const question = document.getElementById('new-question').value;
            const category = document.getElementById('new-category').value;
            if (!question) { alert('Enter question'); return; }
            
            const res = await fetch('/api/market', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ question, category })
            });
            
            if (res.ok) { alert('Market created!'); location.reload(); }
        }
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    conn = sqlite3.connect("kenya_predict.db")
    c = conn.cursor()
    
    # Get markets
    c.execute("SELECT * FROM markets ORDER BY created_at DESC")
    markets = c.fetchall()
    markets_list = [{"id": m[0], "question": m[1], "category": m[2], "yes_odds": m[3], 
                     "no_odds": m[4], "total_volume": m[5], "status": m[6]} for m in markets]
    
    # Get user (hardcoded for web - in production use session)
    c.execute("SELECT SUM(balance) FROM users")
    total_balance = c.fetchone()[0] or 0
    
    # Get trades (demo user)
    c.execute("""SELECT m.question, t.side, t.amount, t.price, t.profit, m.status
        FROM trades t JOIN markets m ON t.market_id = m.id
        ORDER BY t.created_at DESC LIMIT 10""")
    trades = [{"question": t[0], "side": t[1], "amount": t[2], "price": t[3], 
               "profit": t[4], "status": t[5]} for t in c.fetchall()]
    
    # Get leaderboard
    c.execute("SELECT username, balance FROM users ORDER BY balance DESC LIMIT 10")
    leaderboard = [{"username": u[0], "balance": u[1]} for u in c.fetchall()]
    
    conn.close()
    
    return render_template_string(HTML, markets=markets_list, balance=1000, 
                                  trades=trades, leaderboard=leaderboard)

# ============================================
# API ROUTES
# ============================================
@app.route("/api/trade", methods=["POST"])
def api_trade():
    data = request.json
    # For web demo, use user_id = 1
    user_id = 1
    
    conn = sqlite3.connect("kenya_predict.db")
    c = conn.cursor()
    
    # Get user balance
    c.execute("SELECT balance FROM users WHERE id = ?", (user_id,))
    balance = c.fetchone()[0]
    
    # Get market
    c.execute("SELECT yes_odds, no_odds, status FROM markets WHERE id = ?", (data["market_id"],))
    market = c.fetchone()
    
    if not market or market[2] != "open":
        return jsonify({"error": "Market not available"}), 400
    
    price = market[0] if data["side"] == "yes" else market[1]
    cost = data["amount"] * price
    
    if cost > balance:
        return jsonify({"error": "Insufficient balance"}), 400
    
    # Execute trade
    c.execute("""INSERT INTO trades (user_id, market_id, side, amount, price, profit, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (user_id, data["market_id"], data["side"], data["amount"], price, 0, datetime.now().isoformat()))
    c.execute("UPDATE users SET balance = balance - ? WHERE id = ?", (cost, user_id))
    conn.commit()
    
    # Update odds
    c.execute("SELECT SUM(amount) FROM trades WHERE market_id = ? AND side = 'yes'", (data["market_id"],))
    yes_vol = c.fetchone()[0] or 0
    c.execute("SELECT SUM(amount) FROM trades WHERE market_id = ? AND side = 'no'", (data["market_id"],))
    no_vol = c.fetchone()[0] or 0
    
    total = yes_vol + no_vol
    if total > 0:
        yes_odds = 0.5 + (yes_vol / total) * 0.4
        c.execute("UPDATE markets SET yes_odds = ?, no_odds = ?, total_volume = ? WHERE id = ?",
            (round(yes_odds, 2), round(1-yes_odds, 2), round(total, 2), data["market_id"]))
        conn.commit()
    
    conn.close()
    
    return jsonify({"ok": True})

@app.route("/api/market", methods=["POST"])
def api_market():
    data = request.json
    conn = sqlite3.connect("kenya_predict.db")
    c = conn.cursor()
    c.execute("""INSERT INTO markets (question, category, end_date, created_at)
        VALUES (?, ?, ?, ?)""", (data["question"], data["category"], "2026-12-31", datetime.now().isoformat()))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

@app.route("/api/resolve", methods=["POST"])
def api_resolve():
    data = request.json
    resolve_market(data["market_id"], data["outcome"])
    return jsonify({"ok": True})

# ============================================
# START
# ============================================
if __name__ == "__main__":
    if BOT_TOKEN:
        threading.Thread(target=poll_telegram, daemon=True).start()
    
    port = int(os.getenv("PORT", 5008))
    print(f"KenyaPredict: http://localhost:{port}")
    app.run(host="0.0.0.0", port=port)