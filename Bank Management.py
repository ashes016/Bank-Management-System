class BankAccount:
    def __init__(self, account_no, name, balance=0):
        self.account_no = account_no
        self.name = name
        self.balance = balance

    def deposit(self, amount):
        if amount > 0:
            self.balance += amount
            print(f"₹{amount} deposited successfully.")
        else:
            print("Invalid deposit amount.")

    def withdraw(self, amount):
        if amount <= 0:
            print("Invalid withdrawal amount.")
        elif amount > self.balance:
            print("Insufficient balance.")
        else:
            self.balance -= amount
            print(f"₹{amount} withdrawn successfully.")

    def display(self):
        print("\n----- Account Details -----")
        print("Account Number :", self.account_no)
        print("Account Holder :", self.name)
        print("Balance        : ₹", self.balance)


class Bank:
    def __init__(self):
        self.accounts = {}

    def create_account(self):
        acc_no = input("Enter Account Number: ")

        if acc_no in self.accounts:
            print("Account already exists!")
            return

        name = input("Enter Customer Name: ")
        balance = float(input("Enter Initial Deposit: "))

        self.accounts[acc_no] = BankAccount(acc_no, name, balance)
        print("Account created successfully.")

    def deposit(self):
        acc_no = input("Enter Account Number: ")

        if acc_no in self.accounts:
            amount = float(input("Enter Deposit Amount: "))
            self.accounts[acc_no].deposit(amount)
        else:
            print("Account not found.")

    def withdraw(self):
        acc_no = input("Enter Account Number: ")

        if acc_no in self.accounts:
            amount = float(input("Enter Withdrawal Amount: "))
            self.accounts[acc_no].withdraw(amount)
        else:
            print("Account not found.")

    def check_balance(self):
        acc_no = input("Enter Account Number: ")

        if acc_no in self.accounts:
            self.accounts[acc_no].display()
        else:
            print("Account not found.")

    def display_all(self):
        if not self.accounts:
            print("No accounts available.")
            return

        for account in self.accounts.values():
            account.display()


# Main Program
bank = Bank()

while True:
    print("\n====== BANK MANAGEMENT SYSTEM ======")
    print("1. Create Account")
    print("2. Deposit Money")
    print("3. Withdraw Money")
    print("4. Check Balance")
    print("5. Display All Accounts")
    print("6. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        bank.create_account()

    elif choice == "2":
        bank.deposit()

    elif choice == "3":
        bank.withdraw()

    elif choice == "4":
        bank.check_balance()

    elif choice == "5":
        bank.display_all()

    elif choice == "6":
        print("Thank you for using Bank Management System.")
        break

    else:
        print("Invalid choice! Please try again.")