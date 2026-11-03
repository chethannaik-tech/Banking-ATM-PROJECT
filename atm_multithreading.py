import threading
import time

class ATM:
    def __init__(self, balance=10000):
        self.balance = balance
        self.lock = threading.Lock()

    def check_balance(self):
        with self.lock:
            print(f"\nCurrent Balance: Rs.{self.balance}")

    def deposit(self, amount):
        with self.lock:
            if amount > 0:
                self.balance += amount
                print(f"\nRs.{amount} deposited successfully.")
                print(f"Available Balance: Rs.{self.balance}")
            else:
                print("\nInvalid amount!")

    def withdraw(self, amount):
        with self.lock:
            if amount <= 0:
                print("\nInvalid amount!")
            elif amount <= self.balance:
                self.balance -= amount
                print(f"\nRs.{amount} withdrawn successfully.")
                print(f"Available Balance: Rs.{self.balance}")
            else:
                print("\nInsufficient Balance!")


def run_transaction(atm, operation, amount=None):
    if operation == "deposit":
        atm.deposit(amount)
    elif operation == "withdraw":
        atm.withdraw(amount)
    elif operation == "balance":
        atm.check_balance()


def main():
    atm = ATM()

    while True:
        print("\n====== BANK ATM SYSTEM ======")
        print("1. Check Balance")
        print("2. Deposit Money")
        print("3. Withdraw Money")
        print("4. Concurrent Transaction Demo")
        print("5. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            thread = threading.Thread(
                target=run_transaction,
                args=(atm, "balance")
            )

        elif choice == "2":
            try:
                amount = float(input("Enter deposit amount: "))
            except ValueError:
                print("Please enter a valid number!")
                continue

            thread = threading.Thread(
                target=run_transaction,
                args=(atm, "deposit", amount)
            )

        elif choice == "3":
            try:
                amount = float(input("Enter withdrawal amount: "))
            except ValueError:
                print("Please enter a valid number!")
                continue

            thread = threading.Thread(
                target=run_transaction,
                args=(atm, "withdraw", amount)
            )

        elif choice == "4":
            print("\nStarting concurrent transactions...")

            threads = [
                threading.Thread(
                    target=run_transaction,
                    args=(atm, "deposit", 1000)
                ),
                threading.Thread(
                    target=run_transaction,
                    args=(atm, "withdraw", 500)
                ),
                threading.Thread(
                    target=run_transaction,
                    args=(atm, "deposit", 2000)
                ),
                threading.Thread(
                    target=run_transaction,
                    args=(atm, "withdraw", 1000)
                )
            ]

            for t in threads:
                t.start()

            for t in threads:
                t.join()

            print("\nAll transactions completed.")
            continue

        elif choice == "5":
            print("\nThank you for using ATM!")
            break

        else:
            print("\nInvalid choice! Try again.")
            continue

        thread.start()
        thread.join()


if __name__ == "__main__":
    main()
