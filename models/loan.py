from peewee import DateTimeField, Model, CharField, IntegerField
from .db import db
from .user import User


class Loan(Model):
    member = CharField()
    book = CharField()
    loan_date = DateTimeField()
    due_date = DateTimeField()
    status = CharField(default='貸出中')
    

    class Meta:
        database = db