# KenyaPredict - Kenyan Politics Prediction Market

## Project Overview
- **Name:** KenyaPredict
- **Type:** Web Application + Telegram Bot
- **Core:** Prediction market for Kenyan political outcomes - trade on whether events will happen
- **Target Users:** Kenyan political enthusiasts, analysts, bettors (play money initially)

## UI/UX Specification

### Layout
- Single page app with tabs
- Dark theme (political/news vibe)
- Mobile-first responsive

### Pages/Tabs
1. **Markets** - Browse all prediction markets
2. **Trade** - Buy/sell shares on a market
3. **Portfolio** - User's holdings and history
4. **Leaderboard** - Top predictors
5. **Create** - Create new market (admin)

### Visual Design

**Colors:**
- Background: #0d1117 (dark)
- Card: #161b22
- Primary: #58a6ff (blue)
- Success/Yes: #3fb950 (green)
- Danger/No: #f85149 (red)
- Text: #c9d1d9
- Muted: #8b949e

**Typography:**
- Headers: Bold, 18-24px
- Body: 14-16px
- Small: 12px

### Components
- Market cards with odds display
- Trade form (amount + Yes/No)
- Portfolio holdings table
- Leaderboard with rank badges

## Functionality

### Core Features
1. **Markets List** - Show all markets with current odds
2. **Place Trade** - Buy Yes/No shares at current price
3. **View Portfolio** - See your holdings
4. **Settle Market** - Admin resolves markets
5. **Leaderboard** - Top traders by profit

### Data Model
- **Users:** id, username, balance, created_at
- **Markets:** id, question, category, yes_odds, no_odds, total_volume, status (open/closed), resolved, end_date
- **Trades:** id, user_id, market_id, side (yes/no), amount, price, profit, created_at
- **Balances:** Track user virtual balance

### Trading Logic
- Price = 1 - probability (50-99 cents)
- Yes price = yes_odds, No price = no_odds
- If market resolves Yes: Yes pays $1, No pays $0
- If market resolves No: Yes pays $0, No pays $1

### Sample Markets (Seed Data)
1. Will Raila Odinga run for President in 2027? (Category: 2027 Election)
2. Will President Ruto complete his full term? (Category: Government)
3. Will there be a Cabinet reshuffle before Dec 2026? (Category: Politics)
4. Which party will win the Nairobi Gubernatorial race? (Category: Elections)
5. Will Baringo by-election be won by UDA? (Category: By-elections)

## Acceptance Criteria
1. ✅ Can browse markets with live odds
2. ✅ Can place trades (buy Yes or No)
3. ✅ Portfolio shows holdings and PnL
4. ✅ Leaderboard shows top traders
5. ✅ Admin can create and settle markets
6. ✅ Telegram bot for quick trading
7. ✅ Mobile responsive design