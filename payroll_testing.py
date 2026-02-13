# Week 4 - Core Payroll Module Testing
# Python Intern Task
# Developed by: Nataraja M

def calculate_salary(basic_salary, overtime_hours, bonus):
    try:
        # Validation
        if basic_salary < 0 or overtime_hours < 0 or bonus < 0:
            raise ValueError("Salary, overtime hours, and bonus must not be negative.")

        overtime_rate = 200      # Per hour
        tax_rate = 0.10          # 10% tax

        overtime_pay = overtime_hours * overtime_rate
        gross_salary = basic_salary + overtime_pay + bonus
        tax = gross_salary * tax_rate
        net_salary = gross_salary - tax

        return {
            "Basic Salary": basic_salary,
            "Overtime Pay": overtime_pay,
            "Bonus": bonus,
            "Gross Salary": gross_salary,
            "Tax Deduction": tax,
            "Net Salary": net_salary
        }

    except TypeError:
        return "Error: Please enter numeric values only."
    except ValueError as e:
        return f"Error: {e}"


# ---------------- TEST CASES ---------------- #
print("========== Test Case 1: Normal Salary ==========")
print(calculate_salary(20000, 5, 3000))
print("========== Test Case 2: No Overtime ==========")
print(calculate_salary(25000, 0, 2000))
print("========== Test Case 3: No Bonus ==========")
print(calculate_salary(18000, 4, 0))
print("========== Test Case 4: High Salary ==========")
print(calculate_salary(100000, 10, 20000))
print("========== Test Case 5: Negative Input ==========")
print(calculate_salary(-20000, 5, 3000))
print("========== Test Case 6: Wrong Data Type ==========")
print(calculate_salary(20000, "five", 3000))

