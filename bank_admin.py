from models import *
from datetime import datetime

def admin_menu():
    bank, customers = load_data()
    
    if bank.bankCode == "B123" and not bank.accounts:
        print("No bank setup found. Let's create the bank first.")
        bank_code = input("Enter bank code: ")
        bank_name = input("Enter bank name: ")
        bank = Bank(bank_code, bank_name)
        print(f"Bank {bank_name} created with code {bank_code}.")

    while True:
        print("\n=== Bank Teller Admin Menu ===")
        print("1. Add Branch")
        print("2. Create New Customer Account")
        print("3. View All Customers")
        print("4. View All Accounts")
        print("5. Save and Exit")
        
        choice = input("Enter your choice: ")
        
        if choice == '1':
            branch_name = input("Enter branch name: ")
            print(bank.addBranch(branch_name))
        
        elif choice == '2':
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
                print(f"Customer {customer_name} created with ID {customer_id}.")
            
            acc_details = {
                'accountNumber': acc_num,
                'holderName': name,
                'balance': balance,
                'accountType': acc_type,
                'pin': pin
            }
            print(bank.createAccount(acc_details))
            customers[customer_id].accounts.append(bank.accounts[-1])
        
        elif choice == '3':
            if not customers:
                print("No customers found.")
            else:
                for cid, cust in customers.items():
                    print(f"ID: {cid}, Name: {cust.name}, Phone: {cust.phone}")
        
        elif choice == '4':
            if not bank.accounts:
                print("No accounts found.")
            else:
                for acc in bank.accounts:
                    print(f"Acc Num: {acc.accountNumber}, Holder: {acc.holderName}, Balance: {acc.balance}, Type: {acc.accountType}, Status: {acc.status}")
        
        elif choice == '5':
            save_data(bank, customers)
            print("Data saved. Exiting admin menu...")
            break
        
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    admin_menu()
