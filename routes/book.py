from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from models import Book, Loan

book_bp = Blueprint('book', __name__, url_prefix='/books')
GENRES = ['文学・小説', 'ビジネス・経済', 'コンピュータ・IT', '実用・趣味', 'その他']


def get_genre_ranking():
    # 5ジャンルすべてを0冊で初期化（登録が0件のジャンルも確実に含める）
    counts = {genre: 0 for genre in GENRES}

    for book in Book.select():
        if book.genre in counts:
            counts[book.genre] += 1
        else:
            # 想定外の値や空値が入っていた場合は「その他」にまとめる
            counts['その他'] += 1

    # 登録冊数の多い順（ランキング順）に並び替え
    sorted_items = sorted(counts.items(), key=lambda x: x[1], reverse=True)
    total = sum(counts.values())

    ranking = []
    for rank, (genre, count) in enumerate(sorted_items, start=1):
        ratio = round(count / total * 100, 1) if total > 0 else 0.0
        ranking.append({
            'rank': rank,
            'genre': genre,
            'count': count,
            'ratio': ratio,
        })

    return {
        'labels': [item['genre'] for item in ranking],
        'counts': [item['count'] for item in ranking],
        'ratios': [item['ratio'] for item in ranking],
        'total': total,
        'ranking': ranking,
    }


@book_bp.route('/')
def list():
    books = Book.select()

    # Loanテーブルから status が「貸出中」の本のタイトルだけを取得
    # （「返却済み」になった本はここに入らないので「貸出可」に戻る）
    borrowed_titles = {
        loan.book for loan in Loan.select().where(Loan.status == '貸出中')
    }

    return render_template(
        'book_list.html',
        title='本の一覧',
        items=books,
        borrowed_titles=borrowed_titles
    )


@book_bp.route('/genre-ranking')
def genre_ranking():
    return jsonify(get_genre_ranking())


@book_bp.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        title = request.form['title']
        genre = request.form['genre']
        Book.create(title=title, genre=genre)
        return redirect(url_for('book.list'))

    return render_template('book_add.html', genres=GENRES)


@book_bp.route('/edit/<int:book_id>', methods=['GET', 'POST'])
def edit(book_id):
    book = Book.get_or_none(Book.id == book_id)
    if not book:
        return redirect(url_for('book.list'))

    if request.method == 'POST':
        book.title = request.form['title']
        book.genre = request.form['genre']
        book.save()
        return redirect(url_for('book.list'))

    return render_template('book_edit.html', book=book, genres=GENRES)