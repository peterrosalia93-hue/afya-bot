import json
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / 'data'
DATA_DIR.mkdir(exist_ok=True)


def _path(name: str) -> Path:
    return DATA_DIR / name


def load_json(name: str, default):
    p = _path(name)
    if not p.exists():
        return default
    try:
        return json.loads(p.read_text(encoding='utf-8'))
    except Exception:
        return default


def save_json(name: str, value):
    _path(name).write_text(json.dumps(value, indent=2), encoding='utf-8')


def ensure_user(user_id: str):
    users = load_json('users.json', {})
    if user_id not in users:
        users[user_id] = {
            'id': user_id,
            'created_at': datetime.now().isoformat(),
            'credit_balance': 0,
            'preferred_modules': [],
            'interaction_count': 0,
            'last_seen_at': None,
        }
        save_json('users.json', users)
    return users[user_id]


def touch_user(user_id: str):
    users = load_json('users.json', {})
    user = users.get(user_id) or ensure_user(user_id)
    user['interaction_count'] = int(user.get('interaction_count', 0)) + 1
    user['last_seen_at'] = datetime.now().isoformat()
    users[user_id] = user
    save_json('users.json', users)
    return user


def get_credit_balance(user_id: str) -> int:
    users = load_json('users.json', {})
    return int(users.get(user_id, {}).get('credit_balance', 0))


def add_credits(user_id: str, amount: int, reason: str):
    users = load_json('users.json', {})
    user = users.get(user_id) or ensure_user(user_id)
    user['credit_balance'] = int(user.get('credit_balance', 0)) + int(amount)
    users[user_id] = user
    save_json('users.json', users)

    ledger = load_json('credit_ledger.json', [])
    ledger.append({
        'user_id': user_id,
        'amount': amount,
        'reason': reason,
        'timestamp': datetime.now().isoformat(),
    })
    save_json('credit_ledger.json', ledger)


def get_or_create_referral(user_id: str) -> str:
    refs = load_json('referrals.json', {})
    if user_id in refs:
        return refs[user_id]['code']
    code = f'SHR{str(abs(hash(user_id)))[:6]}'
    refs[user_id] = {'code': code, 'created_at': datetime.now().isoformat()}
    save_json('referrals.json', refs)
    return code


def submit_contribution(user_id: str, kind: str, payload: str):
    queue = load_json('contributions.json', [])
    queue.append({
        'id': f'contrib-{len(queue)+1}',
        'user_id': user_id,
        'type': kind,
        'payload': payload,
        'status': 'submitted',
        'timestamp': datetime.now().isoformat(),
    })
    save_json('contributions.json', queue)
    return queue[-1]
