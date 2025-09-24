
from flask import Flask, render_template, request, redirect, url_for
import uuid
WALLETS = {
    'polygon': [
        {'address': '0xAa7bD4566dbC5610BC42a8391936737c443a88ce', 'private_key': 'PRIVATE_KEY_POLYGON_1'},
        {'address': '0x4E07e375015E35222775d848319AEC35eF5cdd40', 'private_key': 'PRIVATE_KEY_POLYGON_2'}
    ],
    'trc20': [
        {'address': 'TCEXcDQ85vm5CrzryEoBkDcaxqnzywbrKt', 'private_key': 'PRIVATE_KEY_TRC20_1'},
        {'address': '0x4E07e375015E35222775d848319AEC35eF5cdd40', 'private_key': 'PRIVATE_KEY_TRC20_2'}
    ],
    'bep20': [
        {'address': '0xAa7bD4566dbC5610BC42a8391936737c443a88ce', 'private_key': 'PRIVATE_KEY_BEP20_1'},
        {'address': '0x4E07e375015E35222775d848319AEC35eF5cdd40', 'private_key': 'PRIVATE_KEY_BEP20_2'}
    ]

app = Flask(__name__)

users = {}
referrals = {}

def create_user(name, referral_code=None):
    user_id = str(uuid.uuid4())
    activation_code = str(uuid.uuid4()).split('-')[0]
    users[user_id] = {'name': name, 'activated': False, 'activation_code': activation_code, 'balance': 0, 'referrals': []}
    if referral_code:
        ref_user_id = None
        for uid, u in users.items():
            if u['activation_code'] == referral_code:
                ref_user_id = uid
                break
        if ref_user_id:
            users[ref_user_id]['referrals'].append(user_id)
            referrals[user_id] = {'referrer': ref_user_id, 'percent': 10}
    return user_id, activation_code

def activate_user(user_id, code):
    if users[user_id]['activation_code'] == code:
        users[user_id]['activated'] = True
        return True
    return False

def process_payment(user_id, amount):
    users[user_id]['balance'] += amount
    if user_id in referrals:
        ref_id = referrals[user_id]['referrer']
        bonus = amount * referrals[user_id]['percent'] / 100
        users[ref_id]['balance'] += bonus

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        ref_code = request.form.get('referral_code')
        user_id, act_code = create_user(name, referral_code=ref_code)
        return f"تم التسجيل! كود التفعيل الخاص بك: {act_code}"
    return render_template('register.html')

@app.route('/activate', methods=['POST'])
def activate():
    user_id = request.form['user_id']
    code = request.form['activation_code']
    if activate_user(user_id, code):
        return redirect(url_for('profile', user_id=user_id))
    return "كود التفعيل خاطئ!"

@app.route('/profile/<user_id>')
def profile(user_id):
    user = users.get(user_id)
    if not user:
        return "المستخدم غير موجود"
    return render_template('profile.html', user=user)

@app.route('/pay/<user_id>', methods=['GET', 'POST'])
def pay(user_id):
    if request.method == 'POST':
        amount = float(request.form['amount'])
        network = request.form['network']
        # هنا يتم دمج web3.py وTronAPI للتحويل المباشر
        process_payment(user_id, amount)
        return redirect(url_for('profile', user_id=user_id))
    return render_template('pay.html', user_id=user_id, networks=['polygon','trc20','bep20'])

# صفحة لوحة تحكم المدير
@app.route('/admin')
def admin():
    key = request.args.get('key')
    if key == 'qwertyuiop0987654321':  # استبدل بكلمة مرور قوية خاصة بك
        return f"<h2>لوحة تحكم المدير</h2><pre>{users}</pre><hr><pre>{referrals}</pre>"
    return "غير مصرح"

if __name__ == '__main__':
    app.run(debug=True)
