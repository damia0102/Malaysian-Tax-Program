"""functions.py - helper functions for the Malaysian Tax Input Program (Year of Assessment 2026)."""

import pandas as pd

# File names used to store data
USERS_FILE = "users.csv"
RECORDS_FILE = "tax_records.csv"

# Tax rules for Year of Assessment 2026
YEAR_OF_ASSESSMENT = 2026
REBATE_AMOUNT = 400.00
REBATE_LIMIT = 35000.00

# Column names for the CSV files
USER_COLUMNS = ["User ID", "IC Number"]
RECORD_COLUMNS = [
    "User ID", "Test Case ID", "Year of Assessment", "Annual Income",
    "Total Tax Relief", "Chargeable Income", "Tax Before Rebate",
    "Tax Rebate", "Final Tax Payable",
]

# Each tuple is (upper limit of the band, tax rate for that band)
TAX_BANDS = [
    (5000, 0.00),
    (20000, 0.01),
    (35000, 0.03),
    (50000, 0.06),
    (70000, 0.11),
    (100000, 0.19),
    (400000, 0.25),
    (600000, 0.26),
    (2000000, 0.28),
    (float("inf"), 0.30),
]

# Each tuple is (test case ID, annual income, total tax relief)
TEST_CASES = [
    ("T01", 9000, 9000),
    ("T02", 40000, 9000),
    ("T03", 65000, 14000),
    ("T04", 120000, 18000),
    ("T05", 83000, 12000),
]


def validate_user_id(user_id):
    """Check that the User ID is not empty and has no spaces. Returns True or False."""
    if len(user_id) == 0 or " " in user_id:
        return False
    return True


def validate_ic(ic_number):
    """Check that the IC number has exactly 12 digits. Returns True or False."""
    if ic_number.isdigit() and len(ic_number) == 12:
        return True
    return False


def get_password(ic_number):
    """Return the password, which is the last four digits of the IC number."""
    return ic_number[-4:]


def get_number(prompt):
    """Keep asking the user until a valid number (not negative) is entered."""
    while True:
        text = input(prompt).replace(",", "").strip()
        try:
            value = float(text)
        except ValueError:
            # The user typed letters or symbols instead of a number
            print("Invalid input. Please enter a number (e.g. 50000).")
            continue
        if value < 0:
            print("Value cannot be negative. Please try again.")
            continue
        return value


def dataframe_to_list(df):
    """Convert a DataFrame into a list of dictionaries (one dictionary per row)."""
    rows = []
    for i in df.index:
        row = {}
        for column in df.columns:
            row[column] = df.loc[i, column]
        rows.append(row)
    return rows


def load_users():
    """Read users.csv and return the users as a list of dictionaries.

    Returns an empty list if the file is missing or cannot be read.
    """
    try:
        df = pd.read_csv(USERS_FILE, dtype=str)
    except FileNotFoundError:
        # No users registered yet
        return []
    except pd.errors.EmptyDataError:
        print("Problem reading users.csv.")
        return []
    return dataframe_to_list(df)


def user_exists(user_id):
    """Check whether a User ID is already registered. Returns True or False."""
    for user in load_users():
        if user["User ID"].lower() == user_id.lower():
            return True
    return False


def register_user(user_id, ic_number):
    """Register a new user and save to users.csv.

    Returns a tuple (success, message).
    """
    if not validate_user_id(user_id):
        return False, "User ID cannot be empty or contain spaces."
    if not validate_ic(ic_number):
        return False, "IC number must be exactly 12 digits."
    if user_exists(user_id):
        return False, "User ID already exists. Please choose another."
    # Add the new user to the list of dictionaries, then save it using pandas
    users = load_users()
    users.append({"User ID": user_id, "IC Number": ic_number})
    df = pd.DataFrame(users, columns=USER_COLUMNS)
    df.to_csv(USERS_FILE, index=False)
    return True, "Registration successful. Your password is the last 4 digits of your IC."


def authenticate_user(user_id, password):
    """Check the User ID and password (last 4 digits of IC). Returns True or False."""
    for user in load_users():
        if user["User ID"].lower() == user_id.lower():
            if get_password(user["IC Number"]) == password:
                return True
    return False


def calculate_chargeable_income(annual_income, total_relief):
    """Chargeable income = annual income - total tax relief (cannot be negative)."""
    chargeable = annual_income - total_relief
    if chargeable < 0:
        chargeable = 0.0
    return chargeable


def calculate_tax_before_rebate(chargeable_income):
    """Calculate tax using progressive rates. Each rate only applies to its own band."""
    tax = 0.0
    lower = 0.0
    for upper, rate in TAX_BANDS:
        if chargeable_income > lower:
            # Find how much of the income falls inside this band
            if chargeable_income < upper:
                amount_in_band = chargeable_income - lower
            else:
                amount_in_band = upper - lower
            tax = tax + amount_in_band * rate
        lower = upper
    return round(tax, 2)


def calculate_rebate(chargeable_income):
    """Return the RM400 rebate if chargeable income is RM35,000 or less, else 0."""
    if chargeable_income <= REBATE_LIMIT:
        return REBATE_AMOUNT
    return 0.0


def calculate_final_tax(tax_before_rebate, rebate):
    """Final tax payable = tax before rebate - rebate (cannot be negative)."""
    final_tax = tax_before_rebate - rebate
    if final_tax < 0:
        final_tax = 0.0
    return round(final_tax, 2)


def calculate_tax(annual_income, total_relief):
    """Run the full tax calculation and return the results as a list."""
    chargeable = calculate_chargeable_income(annual_income, total_relief)
    tax_before = calculate_tax_before_rebate(chargeable)
    rebate = calculate_rebate(chargeable)
    final_tax = calculate_final_tax(tax_before, rebate)
    return [annual_income, total_relief, chargeable, tax_before, rebate, final_tax]


def create_record(user_id, results, test_case_id=""):
    """Convert the list of results into a dictionary with meaningful keys."""
    # Unpack the list into separate variables
    annual_income, relief, chargeable, tax_before, rebate, final_tax = results
    record = {
        "User ID": user_id,
        "Test Case ID": test_case_id,
        "Year of Assessment": YEAR_OF_ASSESSMENT,
        "Annual Income": annual_income,
        "Total Tax Relief": relief,
        "Chargeable Income": chargeable,
        "Tax Before Rebate": tax_before,
        "Tax Rebate": rebate,
        "Final Tax Payable": final_tax,
    }
    return record


def records_to_dataframe(records):
    """Convert a list of dictionaries into a pandas DataFrame."""
    return pd.DataFrame(records, columns=RECORD_COLUMNS)


def display_result(record):
    """Print one tax calculation clearly, in RM with 2 decimal places."""
    print("\n----------- TAX CALCULATION RESULT -----------")
    print("Year of Assessment : {}".format(record["Year of Assessment"]))
    print("Annual Income      : RM{:,.2f}".format(record["Annual Income"]))
    print("Total Tax Relief   : RM{:,.2f}".format(record["Total Tax Relief"]))
    print("Chargeable Income  : RM{:,.2f}".format(record["Chargeable Income"]))
    print("Tax Before Rebate  : RM{:,.2f}".format(record["Tax Before Rebate"]))
    print("Tax Rebate         : RM{:,.2f}".format(record["Tax Rebate"]))
    print("Final Tax Payable  : RM{:,.2f}".format(record["Final Tax Payable"]))
    print("----------------------------------------------")


def load_records():
    """Read tax_records.csv into a DataFrame.

    Returns an empty DataFrame if the file is missing or cannot be read.
    """
    try:
        df = pd.read_csv(RECORDS_FILE, dtype={"User ID": str, "Test Case ID": str},
                         keep_default_na=False)
    except FileNotFoundError:
        # File does not exist yet, so start with an empty table
        return pd.DataFrame(columns=RECORD_COLUMNS)
    except pd.errors.EmptyDataError:
        print("Problem reading tax_records.csv.")
        return pd.DataFrame(columns=RECORD_COLUMNS)
    return df


def save_records(new_records):
    """Add new records to tax_records.csv while keeping the old records.

    If a test case (e.g. T01) was already saved for the same user,
    the old one is replaced so it is not saved twice.
    """
    old_records = dataframe_to_list(load_records())
    kept_records = []
    for old in old_records:
        replaced = False
        for new in new_records:
            if new["Test Case ID"] != "":
                if old["User ID"] == new["User ID"] and old["Test Case ID"] == new["Test Case ID"]:
                    replaced = True
        if not replaced:
            kept_records.append(old)
    # Combine old and new records, then convert the list of dictionaries to a DataFrame
    all_records = kept_records + new_records
    df = records_to_dataframe(all_records)
    try:
        df.to_csv(RECORDS_FILE, index=False)
        return True
    except PermissionError:
        print("Cannot write to tax_records.csv. Close it if it is open in Excel.")
        return False


def get_user_records(user_id):
    """Return a DataFrame with only the records that belong to one user."""
    user_records = []
    for record in dataframe_to_list(load_records()):
        if record["User ID"].lower() == user_id.lower():
            user_records.append(record)
    return records_to_dataframe(user_records)


def display_records(df):
    """Print a DataFrame of records, or a message if there are none."""
    if df.empty:
        print("\nNo saved tax records found.")
    else:
        print("\n" + df.to_string(index=False))


def run_test_cases(user_id):
    """Calculate test cases T01 to T05, save them to tax_records.csv, and return them."""
    records = []
    for case_id, income, relief in TEST_CASES:
        results = calculate_tax(income, relief)                # list
        record = create_record(user_id, results, case_id)      # dictionary
        records.append(record)
    save_records(records)                                      # DataFrame -> CSV
    return records
