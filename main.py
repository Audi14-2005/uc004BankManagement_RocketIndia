import json
from datetime import datetime, timedelta
import os
import random
# the bank class
class Bank:
    def __init__(self, bankCode, name):
        self.bankCode = bankCode
        self.name = name
        self.branches = []
        self.accounts = []

    def addBranch(self, branchName):
        self.branches.append(branchName)
        return f"Branch {branchName} added."

    def createAccount(self, accountDetails):
        if accountDetails['accountType'] == 'savings':
            new_account = SavingsAccount(**accountDetails)
        elif accountDetails['accountType'] == 'current':
            new_account = CurrentAccount(**accountDetails)
        else:
            new_account = Account(**accountDetails)
        self.accounts.append(new_account)
        return f"Account {new_account.accountNumber} created."

    def closeAccount(self, accountNumber):
        for account in self.accounts:
            if account.accountNumber == accountNumber and account.status == 'active':
                account.status = 'closed'
                self.accounts.remove(account)
                return f"Account {accountNumber} closed."
        return "Account not found or already closed."

    def calculateInterest(self, interest_rate):
        for account in self.accounts:
            if account.status == 'active' and not (account.locked_until and datetime.now() < account.locked_until):
                interest = account.balance * interest_rate
                account.balance += interest
                txn = Transaction(f"INT-{account.accountNumber}", account.accountNumber, None, interest, "interest")
                account.transactions.append(txn)
                print(txn.execute())
        return f"Interest calculated and added to accounts."
#account class
class Account:
    def __init__(self, accountNumber, holderName, balance, accountType, status='active', pin=None):
        self.accountNumber = accountNumber
        self.holderName = holderName
        self.balance = balance
        self.accountType = accountType
        self.status = status
        self.pin = pin
        self.failed_pin_attempts = 0
        self.locked_until = None
        self.transactions = []
        self.is_external = False

    def deposit(self, amount, transaction_id=None):
        if amount > 0:
            self.balance += amount
            txn_id = transaction_id if transaction_id else f"DEP-{self.accountNumber}-{len(self.transactions)+1}"
            txn = Transaction(txn_id, self.accountNumber, None, amount, "deposit")
            self.transactions.append(txn)
            return f"Deposited {amount}. New Balance: {self.balance}"
        return "Invalid deposit amount."

    def withdrawl(self, amount):
        if self.status != 'active':
            return "Account is not active."
        if self.locked_until and datetime.now() < self.locked_until:
            return f"Account locked until {self.locked_until}. Try again later."
        if amount > 100000:
            approval = input("Large withdrawal (>100000) requires manager approval. Approved? (yes/no): ")
            if approval.lower() != 'yes':
                return "Withdrawal denied: manager approval required."
        if amount > 0 and self.balance >= amount:
            self.balance -= amount
            txn = Transaction(f"WDL-{self.accountNumber}-{len(self.transactions)+1}", self.accountNumber, None, amount, "withdrawal")
            self.transactions.append(txn)
            return f"Withdrew {amount}. New Balance: {self.balance}"
        elif self.balance < amount:
            return f"Insufficient funds. Available balance: {self.balance}"
        return "Invalid withdrawal amount."

    def getBalance(self):
        return self.balance

    def freeze(self):
        if self.status == 'active':
            self.status = 'frozen'
            return f"Account {self.accountNumber} has been frozen."
        return "Account is already frozen."

    def transfer(self, toAccount, amount):
        if self.status != 'active' or toAccount.status != 'active':
            return "One or both accounts are not active."
        if self.locked_until and datetime.now() < self.locked_until:
            return f"Account locked until {self.locked_until}. Try again later."
        if not toAccount:
            return "Beneficiary account not found."
        if amount > 0 and self.balance >= amount:  #checking amount is not null
            try:
                simulate_timeout = random.choice([True, False]) if amount > 50000 else False
                if simulate_timeout:
                    raise TimeoutError("System timeout during transfer")
                self.balance -= amount
                toAccount.balance += amount
                txn = Transaction(f"TRF-{self.accountNumber}-{len(self.transactions)+1}", self.accountNumber, toAccount.accountNumber, amount, "transfer")
                self.transactions.append(txn)
                toAccount.transactions.append(txn)
                if toAccount.is_external:
                    return f"Transferred {amount} to external account {toAccount.accountNumber} via NEFT. Processing time: 2 hours. New Balance: {self.balance}"
                return f"Transferred {amount} to account {toAccount.accountNumber}. New Balance: {self.balance}"
            except TimeoutError:
                txn.rollback()
                return "Transfer failed: system timeout. Transaction rolled back."
        elif self.balance < amount:
            return f"Insufficient funds. Available balance: {self.balance}"
        return "Invalid transfer amount."

class SavingsAccount(Account):
    def __init__(self, accountNumber, holderName, balance, accountType, status='active', pin=None):
        super().__init__(accountNumber, holderName, balance, accountType, status, pin)
        self.daily_withdrawal_limit = 50000

    def withdrawl(self, amount):
        if amount > self.daily_withdrawal_limit:
            return f"Daily withdrawal limit exceeded. Limit: {self.daily_withdrawal_limit}"
        return super().withdrawl(amount)

class CurrentAccount(Account):
    def __init__(self, accountNumber, holderName, balance, accountType, status='active', pin=None):
        super().__init__(accountNumber, holderName, balance, accountType, status, pin)
        self.overdraft_limit = 100000

    def withdrawl(self, amount):
        if amount > 0 and (self.balance + self.overdraft_limit) >= amount:
            overdraft_used = amount - self.balance if amount > self.balance else 0
            self.balance -= amount
            txn = Transaction(f"WDL-{self.accountNumber}-{len(self.transactions)+1}", self.accountNumber, None, amount, "withdrawal")
            self.transactions.append(txn)
            return f"Withdrew {amount}. Overdraft used: {overdraft_used}. New Balance: {self.balance}"
        return super().withdrawl(amount)

class Transaction:
    def __init__(self, txnId, fromAccount, toAccount=None, amount=0, type=""):
        self.txnId = txnId
        self.fromAccount = fromAccount
        self.toAccount = toAccount
        self.amount = amount
        self.type = type
        self.timestamp = datetime.now()
        self.status = 'completed'

    def execute(self):
        if self.type == 'transfer':
            return f"Transferred {self.amount} from {self.fromAccount} to {self.toAccount}."
        elif self.type == 'deposit':
            return f"Deposited {self.amount} for account {self.fromAccount}."
        elif self.type == 'withdrawal':
            return f"Withdrew {self.amount} for account {self.fromAccount}."
        elif self.type == 'interest':
            return f"Interest of {self.amount} added to account {self.fromAccount}."

    def rollback(self):
        if self.status == 'completed':
            self.status = 'rolled back'
            return f"Transaction {self.txnId} rolled back."
        return "Transaction is already rolled back."

    def getReceipt(self):
        receipt = (f"Transaction ID: {self.txnId}\n"
                   f"From Account: {self.fromAccount}\n"
                   f"To Account: {self.toAccount}\n"
                   f"Amount: {self.amount}\n"
                   f"Type: {self.type.capitalize()}\n"
                   f"Timestamp: {self.timestamp}\n"
                   f"Status: {self.status}")
        return receipt

class Customer:
    def __init__(self, customerId, name, phone):
        self.customerId = customerId
        self.name = name
        self.phone = phone
        self.accounts = []

    def authenticate(self, pin, accountNumber):
        for account in self.accounts:
            if account.accountNumber == accountNumber:
                if account.locked_until and datetime.now() < account.locked_until:
                    return False, f"Account locked until {account.locked_until}"
                if account.pin == pin:
                    account.failed_pin_attempts = 0
                    return True, "Authentication successful."
                else:
                    account.failed_pin_attempts += 1
                    if account.failed_pin_attempts >= 3:
                        account.locked_until = datetime.now() + timedelta(hours=24)
                        return False, f"Wrong PIN 3 times. Account locked for 24 hours."
                    return False, f"Wrong PIN. Attempts left: {3 - account.failed_pin_attempts}"
        return False, "Account not found for this customer."

    def viewStatement(self, accountNumber):
        for account in self.accounts:
            if account.accountNumber == accountNumber:
                mini_stmt = Ministatement(accountNumber)
                mini_stmt.transactions = account.transactions
                return mini_stmt.generate()
        return "Account not found."

    def addBeneficiary(self, beneficiaryDetails):
        pass

class Ministatement:
    def __init__(self, accountNumber):
        self.accountNumber = accountNumber
        self.transactions = []

    def generate(self):
        mini_statement = f"Mini Statement for Account: {self.accountNumber}\n"
        for transaction in self.transactions[-5:]:
            mini_statement += (f"Txn ID: {transaction.txnId}\n"
                               f"Amount: {transaction.amount}\n"
                               f"Type: {transaction.type.capitalize()}\n"
                               f"Timestamp: {transaction.timestamp}\n\n")
        return mini_statement

    def fileByDate(self, dateRange):
        filtered_transactions = [t for t in self.transactions if t.timestamp.date() in dateRange]
        return self.generate(filtered_transactions)

def load_data():
    if os.path.exists("bank_data.txt"):
        with open("bank_data.txt", 'r') as f:
            data = json.load(f)
        bank = Bank(data['bank']['bankCode'], data['bank']['name'])
        bank.branches = data['bank'].get('branches', [])
        accounts = {}
        for acc_data in data['accounts']:
            if acc_data['accountType'] == 'savings':
                acc = SavingsAccount(acc_data['accountNumber'], acc_data['holderName'], acc_data['balance'], acc_data['accountType'], acc_data['status'], acc_data['pin'])
            elif acc_data['accountType'] == 'current':
                acc = CurrentAccount(acc_data['accountNumber'], acc_data['holderName'], acc_data['balance'], acc_data['accountType'], acc_data['status'], acc_data['pin'])
            else:
                acc = Account(acc_data['accountNumber'], acc_data['holderName'], acc_data['balance'], acc_data['accountType'], acc_data['status'], acc_data['pin'])
            acc.failed_pin_attempts = acc_data.get('failed_pin_attempts', 0)
            locked_until_str = acc_data.get('locked_until', None)
            if locked_until_str:
                acc.locked_until = datetime.fromisoformat(locked_until_str)
            else:
                acc.locked_until = None
            acc.is_external = acc_data.get('is_external', False)
            bank.accounts.append(acc)
            accounts[acc.accountNumber] = acc
        customers = {}
        for cid, c_data in data['customers'].items():
            cust = Customer(cid, c_data['name'], c_data['phone'])
            customers[cid] = cust
            for acc_num in c_data['accountNumbers']:
                if acc_num in accounts:
                    cust.accounts.append(accounts[acc_num])
        return bank, customers
    return Bank("B123", "ABC Bank"), {}

def save_data(bank, customers):
    data = {
        'bank': {
            'bankCode': bank.bankCode,
            'name': bank.name,
            'branches': bank.branches
        },
        'accounts': []
    }
    for acc in bank.accounts:
        acc_data = {
            'accountNumber': acc.accountNumber,
            'holderName': acc.holderName,
            'balance': acc.balance,
            'accountType': acc.accountType,
            'status': acc.status,
            'pin': acc.pin,
            'failed_pin_attempts': acc.failed_pin_attempts,
            'locked_until': acc.locked_until.isoformat() if acc.locked_until else None,
            'is_external': acc.is_external
        }
        data['accounts'].append(acc_data)
    data['customers'] = {}
    for cid, cust in customers.items():
        data['customers'][cid] = {
            'name': cust.name,
            'phone': cust.phone,
            'accountNumbers': [acc.accountNumber for acc in cust.accounts]
        }
    with open("bank_data.txt", 'w') as f:
        json.dump(data, f, indent=2)

def menu():
    bank, customers = load_data()
    current_customer = None
    current_account = None

    while True:
        if not current_customer:
            print("\n=== Login ===")
            customer_id = input("Enter customer ID: ")
            if customer_id not in customers:
                print("Customer not found.")
                continue
            account_num = input("Enter account number: ")
            pin = input("Enter PIN: ")
            cust = customers[customer_id]
            auth_success, msg = cust.authenticate(pin, account_num)
            print(msg)
            if auth_success:
                current_customer = cust
                for acc in cust.accounts:
                    if acc.accountNumber == account_num:
                        current_account = acc
                        break
                print(f"Welcome {current_customer.name}")
                print(f"Account Balance: {current_account.getBalance()}")
            continue

        print("\n=== Bank Management System ===")
        print("1. Deposit")
        print("2. Withdraw")
        print("3. Transfer")
        print("4. Check Balance")
        print("5. View Statement")
        print("6. Calculate Interest")
        print("7. Add Branch (Bank Teller)")
        print("8. Create Account (Bank Teller)")
        print("9. Logout")
        print("10. Save and Exit")

        choice = input("Enter your choice: ")

        if choice == '1':
            amount = float(input("Enter deposit amount: "))
            print(current_account.deposit(amount))

        elif choice == '2':
            amount = float(input("Enter withdrawal amount: "))
            print(current_account.withdrawl(amount))

        elif choice == '3':
            to_acc_num = input("Enter recipient account number: ")
            amount = float(input("Enter transfer amount: "))
            to_account = None
            for acc in bank.accounts:
                if acc.accountNumber == to_acc_num:
                    to_account = acc
                    break
            if to_account:
                print(current_account.transfer(to_account, amount))
            else:
                print("Beneficiary account not found.")

        elif choice == '4':
            print(f"Balance: {current_account.getBalance()}")

        elif choice == '5':
            print(current_customer.viewStatement(current_account.accountNumber))

        elif choice == '6':
            interest_rate = float(input("Enter interest rate (as decimal): "))
            print(bank.calculateInterest(interest_rate))

        elif choice == '7':
            branch_name = input("Enter branch name: ")
            print(bank.addBranch(branch_name))

        elif choice == '8':
            acc_num = input("Enter account number: ")
            name = input("Enter holder name: ")
            balance = float(input("Enter initial balance: "))
            acc_type = input("Enter account type (savings/current): ")
            pin = input("Enter PIN: ")
            customer_id = input("Enter customer ID: ")
            customer_name = input("Enter customer name: ")
            phone = input("Enter phone: ")
            if customer_id not in customers:
                customers[customer_id] = Customer(customer_id, customer_name, phone)
            acc_details = {
                'accountNumber': acc_num,
                'holderName': name,
                'balance': balance,
                'accountType': acc_type,
                'pin': pin
            }
            print(bank.createAccount(acc_details))
            customers[customer_id].accounts.append(bank.accounts[-1])

        elif choice == '9':
            current_customer = None
            current_account = None
            print("Logged out.")

        elif choice == '10':
            save_data(bank, customers)
            print("Data saved. Exiting...")
            break

        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    menu()
