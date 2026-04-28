File Storage Logic
Uses bank_data.txt (JSON text file) to persist only customer, bank, and account credential data:
oad_data(): Runs on startup. Recreates all Bank/Account/Customer objects from the file if it exists, links customers to their accounts. Creates empty Bank if no file exists.
 save_data(): Runs on "Save and Exit". Serializes all current Bank/Account/Customer data to the text file.

Menu-Driven Operation Logic
menu() runs an infinite loop with 8 options, all actions triggered by user input:
1. Loads existing data on startup.
2. Each option prompts for inputs (account numbers, PINs, amounts):
    Account creation: Creates new Account + Customer objects from input, links them to the Bank.
    Deposit/Withdraw/Transfer/Balance/Statement: Authenticates via PIN, finds the correct Account object, calls its methods.
    Interest: Updates balances of all active accounts.
3. All operations run in-memory. Only final account/customer/bank state is saved to the text file on exit. No transactions/operations are stored in the file.