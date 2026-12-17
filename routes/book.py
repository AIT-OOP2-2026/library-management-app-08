from flask import Blueprint, render_template, request, redirect, url_for
from models import Book, Loan

book_bp = Blueprint('book', __name__, url_prefix='/books')
GENRES = ['文学・小説', 'ビジネス・経済', 'コンピュータ・IT', '実用・趣味', 'その他']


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