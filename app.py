from flask import Flask, render_template
from models import initialize_database
from routes import blueprints
from peewee import fn
from models.loan import Loan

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
    rankings = (
        Loan
        .select(Loan.book, fn.COUNT(Loan.id).alias('count'))
        .group_by(Loan.book)
        .order_by(fn.COUNT(Loan.id).desc())
        .limit(3)
    )

    labels = [item.book for item in rankings]
    counts = [item.count for item in rankings]

    return render_template(
        'index.html',
        labels=labels,
        counts=counts
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
