from sqlalchemy import (
    Column, Integer, String, ForeignKey, Float, Date, Boolean,
    Text, DateTime, create_engine
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from datetime import datetime

Base = declarative_base()

# -----------------------
# Customer & Person Models
# -----------------------
class Customer(Base):
    __tablename__ = "customers"
    customer_id = Column(String, primary_key=True, index=True)
    customer_number = Column(String, unique=True, index=True)
    partner_id = Column(String)
    state = Column(String)
    creation_time = Column(DateTime, default=datetime.utcnow)
    modified_time = Column(DateTime, default=datetime.utcnow)

    person_id = Column(String, ForeignKey("persons.person_id"))
    person = relationship("Person", back_populates="customer")

    deposit_accounts = relationship("DepositAccount", back_populates="customer")
    cards = relationship("Card", back_populates="customer")
    loan_accounts = relationship("LoanAccount", back_populates="customer")
    card_transactions = relationship("CardTransaction", back_populates="customer")
    external_transactions = relationship("ExternalTransaction", back_populates="customer")


class Person(Base):
    __tablename__ = "persons"
    person_id = Column(String, primary_key=True, index=True)
    first_name = Column(String)
    second_name = Column(String)
    last_name = Column(String)
    title = Column(String)
    gender = Column(String)
    nationality = Column(String)
    date_of_birth = Column(String)
    country_of_birth = Column(String)
    creation_time = Column(DateTime, default=datetime.utcnow)
    modified_time = Column(DateTime, default=datetime.utcnow)

    customer = relationship("Customer", back_populates="person")


# -----------------------
# Accounts
# -----------------------
class DepositAccount(Base):
    __tablename__ = "deposit_accounts"
    deposit_account_id = Column(String, primary_key=True, index=True)
    deposit_product_id = Column(String)
    account_number = Column(String, unique=True, index=True)
    currency = Column(String)
    fee_plan_id = Column(String)
    risk_plan_id = Column(String)
    state = Column(String)
    creation_time = Column(DateTime, default=datetime.utcnow)
    modified_time = Column(DateTime, default=datetime.utcnow)

    customer_id = Column(String, ForeignKey("customers.customer_id"))
    customer = relationship("Customer", back_populates="deposit_accounts")

    cards = relationship("CardAccount", back_populates="deposit_account")
    card_transactions = relationship("CardTransaction", back_populates="deposit_account")
    external_transactions = relationship("ExternalTransaction", back_populates="deposit_account")


class LoanAccount(Base):
    __tablename__ = "loan_accounts"
    loan_account_id = Column(String, primary_key=True, index=True)
    loan_product_id = Column(String)
    currency = Column(String)

    customer_id = Column(String, ForeignKey("customers.customer_id"))
    customer = relationship("Customer", back_populates="loan_accounts")


# -----------------------
# Cards
# -----------------------
class Card(Base):
    __tablename__ = "cards"
    card_id = Column(String, primary_key=True, index=True)
    card_product_id = Column(String)
    pan_first_six = Column(String)
    pan_last_four = Column(String)
    embossed_name = Column(String)
    sequence_number = Column(String)
    pin_fail_count = Column(Integer)
    expiry = Column(String)
    state = Column(String)
    creation_time = Column(DateTime, default=datetime.utcnow)
    modified_time = Column(DateTime, default=datetime.utcnow)

    customer_id = Column(String, ForeignKey("customers.customer_id"))
    person_id = Column(String, ForeignKey("persons.person_id"))

    customer = relationship("Customer", back_populates="cards")
    accounts = relationship("CardAccount", back_populates="card")
    transactions = relationship("CardTransaction", back_populates="card")


class CardAccount(Base):
    __tablename__ = "card_accounts"
    id = Column(Integer, primary_key=True, autoincrement=True)
    card_id = Column(String, ForeignKey("cards.card_id"))
    deposit_account_id = Column(String, ForeignKey("deposit_accounts.deposit_account_id"))
    currency = Column(String)
    priority = Column(Integer)

    card = relationship("Card", back_populates="accounts")
    deposit_account = relationship("DepositAccount", back_populates="cards")


# -----------------------
# Transactions
# -----------------------
class CardTransaction(Base):
    __tablename__ = "card_transactions"
    transaction_id = Column(String, primary_key=True, index=True)
    customer_id = Column(String, ForeignKey("customers.customer_id"))
    deposit_account_id = Column(String, ForeignKey("deposit_accounts.deposit_account_id"))
    card_id = Column(String, ForeignKey("cards.card_id"))

    network = Column(String)
    network_reference_id = Column(String)
    category = Column(String)
    type = Column(String)
    event = Column(String)
    direction = Column(String)
    transaction_currency = Column(String)
    transaction_currency_exponent = Column(Integer)
    transaction_amount = Column(Float)

    acquirer_id = Column(String)
    acquirer_country = Column(String)
    merchant_name = Column(String)
    merchant_mcc = Column(String)
    merchant_mid = Column(String)
    terminal_id = Column(String)
    terminal_location = Column(String)

    authorization_code = Column(String)
    status = Column(String)
    response_code = Column(String)
    response_description = Column(String)

    creation_time = Column(DateTime, default=datetime.utcnow)
    modified_time = Column(DateTime, default=datetime.utcnow)

    customer = relationship("Customer", back_populates="card_transactions")
    deposit_account = relationship("DepositAccount", back_populates="card_transactions")
    card = relationship("Card", back_populates="transactions")


class ExternalTransaction(Base):
    __tablename__ = "external_transactions"
    transaction_id = Column(String, primary_key=True, index=True)
    customer_id = Column(String, ForeignKey("customers.customer_id"))
    deposit_account_id = Column(String, ForeignKey("deposit_accounts.deposit_account_id"))

    category = Column(String)
    type = Column(String)
    event = Column(String)
    direction = Column(String)

    currency = Column(String)
    currency_exponent = Column(Integer)
    amount = Column(Float)

    value_date = Column(DateTime)
    status = Column(String)

    creation_time = Column(DateTime, default=datetime.utcnow)
    modified_time = Column(DateTime, default=datetime.utcnow)

    customer = relationship("Customer", back_populates="external_transactions")
    deposit_account = relationship("DepositAccount", back_populates="external_transactions")


# -----------------------
# Database Init
# -----------------------
engine = create_engine("sqlite:///cf_lending_platform.db", echo=True)
SessionLocal = sessionmaker(bind=engine)

Base.metadata.create_all(bind=engine)
