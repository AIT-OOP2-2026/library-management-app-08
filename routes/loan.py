from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import Loan,User,Book
from datetime import datetime, timedelta
from peewee import fn

# Blueprintの作成
loan_bp = Blueprint('loan', __name__, url_prefix='/dates')


@loan_bp.route('/')
def list():
    
    # データ取得
    dates = Loan.select()

    return render_template('loan_list.html', title='貸出一覧', items=dates)


@loan_bp.route('/add', methods=['GET', 'POST'])
def add():
    
    if request.method == 'POST':
        
        member = request.form['member']
        book = request.form['book']

        # すでに貸出中か確認
        existing_loan = Loan.select().where(
            (Loan.book == book) &
            (Loan.status == '貸出中')
        ).exists()

        if existing_loan:
            flash('この本はすでに貸出中です。')
            return redirect(url_for('loan.add'))

        loan_date = datetime.now()

        due_date = loan_date + timedelta(days=7)

        Loan.create(member=member,book=book,loan_date=loan_date,due_date=due_date,status='貸出中')
        return redirect(url_for('loan.list'))
    return render_template('loan_add.html', users=User.select(), books=Book.select())    


@loan_bp.route('/edit/<int:loan_id>', methods=['GET', 'POST'])
def edit(loan_id):
    loan = Loan.get_or_none(Loan.id == loan_id)
    if not loan:
        return redirect(url_for('loan.list'))

    if request.method == 'POST':
        member = request.form['member']
        book = request.form['book']
        status = request.form['status']

        # 貸出中に変更する場合だけ確認する
        if status == '貸出中':
            existing_loan = Loan.select().where(
                (Loan.book == book) &
                (Loan.status == '貸出中') &
                (Loan.id != loan_id)
            ).exists()

            if existing_loan:
                flash('この本は既に別の会員に貸し出されています。')
                return redirect(url_for('loan.edit', loan_id=loan_id))

        loan.member = member
        loan.book = book
        loan.status = status
        loan.save()

        return redirect(url_for('loan.list'))

    return render_template('loan_edit.html', loan=loan, users=User.select(), books=Book.select())    

@loan_bp.route('/ranking')
def ranking():
    rankings = (
        Loan
        .select(
            Loan.book,
            fn.COUNT(Loan.id).alias('count')
        )
        .group_by(Loan.book)
        .order_by(fn.COUNT(Loan.id).desc())
    )

    labels = [item.book for item in rankings]
    counts = [item.count for item in rankings]

    return render_template(
        'index.html',
        labels=labels,
        counts=counts
    )