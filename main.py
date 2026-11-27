"""main.py - main program for the Malaysian Tax Input Program (Year of Assessment 2026)."""

import functions as fn

def register_menu():
    """Ask for a User ID and IC number, then register the new user."""
    print("\n--- REGISTER ---")
    user_id = input("Enter new User ID: ").strip()
    ic_number = input("Enter 12-digit IC number (no dashes): ").strip()
    success, message = fn.register_user(user_id, ic_number)
    print(message)


def login_menu():
    """Let the user try to log in up to 3 times.

    Returns the User ID if login is successful, otherwise None.
    """
    print("\n--- LOGIN ---")
    for attempt in range(1, 4):
        user_id = input("User ID: ").strip()
        password = input("Password (last 4 digits of IC): ").strip()
        if fn.authenticate_user(user_id, password):
            print("Login successful. Welcome, {}!".format(user_id))
            return user_id
        print("Incorrect User ID or password. Attempt {}/3.".format(attempt))
    print("Too many failed attempts.")
    return None


def calculate_menu(user_id):
    """Ask for income and tax relief, calculate the tax, and optionally save it."""
    print("\n--- CALCULATE INCOME TAX (YA 2026) ---")
    income = fn.get_number("Annual income (RM): ")
    relief = fn.get_number("Total eligible tax relief (RM, include RM9,000 individual relief): ")
    results = fn.calculate_tax(income, relief)         # list of results
    record = fn.create_record(user_id, results)        # list -> dictionary
    fn.display_result(record)
    if input("Save this record? (y/n): ").strip().lower() == "y":
        if fn.save_records([record]):
            print("Record saved to tax_records.csv.")


def tax_system(user_id):
    """Menu shown after login. Repeats until the user chooses Logout."""
    while True:
        print("\n===== TAX SYSTEM (User: {}) =====".format(user_id))
        print("1. Calculate income tax")
        print("2. View my saved records")
        print("3. Run & save 5 test cases (T01-T05)")
        print("4. View all saved records")
        print("5. Logout")
        choice = input("Choose (1-5): ").strip()
        if choice == "1":
            calculate_menu(user_id)
        elif choice == "2":
            fn.display_records(fn.get_user_records(user_id))
        elif choice == "3":
            records = fn.run_test_cases(user_id)
            print("\nList of dictionaries:")
            for rec in records:
                print(rec)
            print("\nPandas DataFrame:")
            print(fn.records_to_dataframe(records).to_string(index=False))
            print("\nSaved to tax_records.csv. Retrieved from file:")
            fn.display_records(fn.load_records())
        elif choice == "4":
            fn.display_records(fn.load_records())
        elif choice == "5":
            print("Logged out.")
            break
        else:
            print("Invalid choice. Enter 1-5.")


def main():
    """Main menu: Register, Login or Exit. Repeats until the user exits."""
    while True:
        print("\n===== MALAYSIAN TAX INPUT PROGRAM =====")
        print("1. Register")
        print("2. Login")
        print("3. Exit")
        choice = input("Choose (1-3): ").strip()
        if choice == "1":
            register_menu()
        elif choice == "2":
            user_id = login_menu()
            if user_id:
                tax_system(user_id)
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Enter 1-3.")


# Run the program only when this file is run directly
if __name__ == "__main__":
    main()