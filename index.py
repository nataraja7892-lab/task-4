import pandas as pd
import sys

# CSV file paths
EMPLOYEE_CSV = "zenvy_employees.csv"
ATTENDANCE_CSV = "zenvy_attendance.csv"
PREVIOUS_PAYROLL_CSV = "zenvy_payroll.csv"
OUTPUT_CSV = "generated_payroll_report.csv"

# Constants
PROVIDENT_FUND_RATE = 0.10
STANDARD_TAX_RATE = 0.05
HIGH_INCOME_TAX_RATE = 0.08
OVERTIME_PAY_RATE = 200
ATTENDANCE_BONUS = 1000


# Helper Functions
def load_data(file_path):
    try:
        dataframe = pd.read_csv(file_path)
        print(f"Loaded {file_path} ({len(dataframe)} records)")
        return dataframe
    except FileNotFoundError:
        print(f"Error: {file_path} not found.")
        sys.exit()
    except Exception as error:
        print(f"Error reading {file_path}: {error}")
        sys.exit()


def check_required_columns(dataframe, required_columns, file_name):
    for column in required_columns:
        if column not in dataframe.columns:
            print(f"Column '{column}' missing in {file_name}")
            sys.exit()


def convert_to_numeric(series, column_name):
    return pd.to_numeric(series, errors='coerce').fillna(0)


# Load files
employee_df = load_data(EMPLOYEE_CSV)
attendance_df = load_data(ATTENDANCE_CSV)
previous_payroll_df = load_data(PREVIOUS_PAYROLL_CSV)

# Validate required columns
check_required_columns(
    employee_df,
    ["employee_id", "employee_name", "department", "base_salary"],
    EMPLOYEE_CSV
)

check_required_columns(
    attendance_df,
    ["employee_id", "working_days", "present_days", "overtime_hours"],
    ATTENDANCE_CSV
)

check_required_columns(
    previous_payroll_df,
    ["employee_id", "net_salary"],
    PREVIOUS_PAYROLL_CSV
)

# Merge employee and attendance data
try:
    payroll_data = pd.merge(employee_df, attendance_df, on="employee_id", how="inner")
    print(f"Loaded data successfully ({len(payroll_data)} employees)")
except Exception as error:
    print("Error merging data:", error)
    sys.exit()

# Data cleaning
payroll_data["base_salary"] = convert_to_numeric(payroll_data["base_salary"], "base_salary")
payroll_data["working_days"] = convert_to_numeric(payroll_data["working_days"], "working_days")
payroll_data["present_days"] = convert_to_numeric(payroll_data["present_days"], "present_days")
payroll_data["overtime_hours"] = convert_to_numeric(payroll_data["overtime_hours"], "overtime_hours")

# Remove invalid working days
payroll_data = payroll_data[payroll_data["working_days"] > 0]

# Adjust invalid attendance
payroll_data.loc[
    payroll_data["present_days"] > payroll_data["working_days"],
    "present_days"
] = payroll_data["working_days"]

# Payroll calculations
payroll_data["daily_salary"] = payroll_data["base_salary"] / payroll_data["working_days"]
payroll_data["earned_salary"] = payroll_data["daily_salary"] * payroll_data["present_days"]
payroll_data["overtime_pay"] = payroll_data["overtime_hours"] * OVERTIME_PAY_RATE

# Bonus calculation
payroll_data["bonus"] = payroll_data["present_days"].apply(
    lambda days: ATTENDANCE_BONUS if days > 20 else 0
)

payroll_data["gross_salary"] = (
    payroll_data["earned_salary"] +
    payroll_data["overtime_pay"] +
    payroll_data["bonus"]
)

# Tax slab logic
payroll_data["tax"] = payroll_data["gross_salary"].apply(
    lambda salary: salary * HIGH_INCOME_TAX_RATE if salary > 60000 else salary * STANDARD_TAX_RATE
)

payroll_data["pf"] = payroll_data["gross_salary"] * PROVIDENT_FUND_RATE

payroll_data["total_deductions"] = payroll_data["tax"] + payroll_data["pf"]
payroll_data["net_salary"] = payroll_data["gross_salary"] - payroll_data["total_deductions"]

# Round values
payroll_data["gross_salary"] = payroll_data["gross_salary"].round(2)
payroll_data["net_salary"] = payroll_data["net_salary"].round(2)
payroll_data["total_deductions"] = payroll_data["total_deductions"].round(2)

# Payroll validation
salary_comparison = pd.merge(
    payroll_data[["employee_id", "net_salary"]],
    previous_payroll_df[["employee_id", "net_salary"]],
    on="employee_id",
    how="left",
    suffixes=("_new", "_old")
)

salary_comparison["difference"] = (
    salary_comparison["net_salary_new"] -
    salary_comparison["net_salary_old"]
)

updated_records = salary_comparison[salary_comparison["difference"] != 0]

print("Payroll validation completed")
print("Changed salary records:", len(updated_records))

# Summary report
print("\nPayroll Summary Report:")
print("Total Employees Processed :", len(payroll_data))
print("Total Gross Salary        :", round(payroll_data["gross_salary"].sum(), 2))
print("Total Net Salary          :", round(payroll_data["net_salary"].sum(), 2))
print("Total Tax Collected       :", round(payroll_data["tax"].sum(), 2))
print("Total PF Collected        :", round(payroll_data["pf"].sum(), 2))
print("Highest Salary            :", round(payroll_data["net_salary"].max(), 2))
print("Lowest Salary             :", round(payroll_data["net_salary"].min(), 2))
print("Average Salary            :", round(payroll_data["net_salary"].mean(), 2))

# Final output
final_report = payroll_data[
    [
        "employee_id",
        "employee_name",
        "department",
        "gross_salary",
        "total_deductions",
        "net_salary"
    ]
]

try:
    final_report.to_csv(OUTPUT_CSV, index=False)
    print(f"\nFinal payroll report saved as '{OUTPUT_CSV}'")
except Exception as error:
    print("Error saving payroll file:", error)

print("\nPayroll Processing Completed Successfully")
