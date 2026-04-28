Bank acc Management

use case details:
actors   Account holder(customer),Bank Teller, System(auto-scheduler for intrest/charges)
preconditions customer has a valid bank acc , acc is active and not frozen customer is authenticated via pin/otp
trigger customer initates a transaction deposit withdrawal or transfers
main flow 1: customer authenticates
          2: system displays account balance and options
          3: customer selects transactions type and amount 
          4: system validates sufficient balance(for withdrawl/transfer)
          5: Transaction is processed and balance is updated
          6: Transaction record saved with timestamp
          7: confirmation sent to customer

Alternate flow A1: Insufficient balance -> show insufficient funds offer overdraft if eligible.
               A2: Transfer to external bank -> route via NEFT/IMPS , show processing time
               A3: Large amount withdrawl -> require manager approval above 1,00,000

Exception Flow E1: wrong pin 3 times -> account Temporarily locked for 24 hrs 
               E2: system timeout during transfer  -> transaction rolled back amount not debited 
               E3: invalid account number in transfer -> beneficiery not found error

post conditions: Account balancr updated - Transactions record stored. Notifications sent Mini- statement updated.

Non-funtional Transactions must be ACID-compliant balance updated must be atomic
response time <3 seconds. system must support 10,000 concurrent transactions 



Class Design 
class           Attributes                          Methode
Account         accountNumber,holderNAMe,           deposit(),withdrawl(),getBalance(),freeze()
                balance,accountType,status,pin

Transactions    txnid fromaccount toAccount,        execute(), rollback(), getReciept()
                amount, type, timestamp,status

customer        customerId,name,phone,accounts[]    authenticate(),viewstatement(),addbeneficiery()

bank            bankcode,name,branches[]            createAccount(), closeAccount(),calculateintrest()

ministatement   accountNumber, transactions[]       generate(),filebydate(),exporttopdf()

