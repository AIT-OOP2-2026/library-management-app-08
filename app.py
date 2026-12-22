from flask import Flask, render_template
from peewee import fn
from models import initialize_database, Loan, User
from routes import blueprints

app = Flask(__name__)
app.secret_key = 'g08'

# データベースの初期化
initialize_database()

# 各Blueprintをアプリケーションに登録
for blueprint in blueprints:
    app.register_blueprint(blueprint)

# ホームページのルート
@app.route('/')
def index():
    # 1. 本のランキング（#8）
    rankings = (
        Loan
        .select(Loan.book, fn.COUNT(Loan.id).alias('count'))
        .group_by(Loan.book)
        .order_by(fn.COUNT(Loan.id).desc())
        .limit(3)
    )
    labels = [item.book for item in rankings]
    counts = [item.count for item in rankings]

    # 2. 会員ランキング TOP3
    member_id_map = {u.name: u.member_id for u in User.select()}
    top_loans = (
        Loan
        .select(Loan.member, fn.COUNT(Loan.id).alias('count'))
        .group_by(Loan.member)
        .order_by(fn.COUNT(Loan.id).desc())
        .limit(3)
    )

    rows = list(top_loans)
    max_count = rows[0].count if rows else 1  # 1位の冊数を100%の基準にする

    ranking = []
    for i, row in enumerate(rows, start=1):
        member_id = member_id_map.get(row.member, '不明')
        percent = round(row.count / max_count * 100)
        ranking.append({
            'rank': i,
            'name': row.member,
            'member_id': member_id,
            'count': row.count,
            'percent': percent,
        })

    return render_template(
        'index.html',
        labels=labels,
        counts=counts,
        ranking=ranking,
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
