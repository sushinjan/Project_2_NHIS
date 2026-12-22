
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from datetime import datetime
import math
import ast
import operator



# Font settings
TITLE_FONT = ("Arial", 20, "bold")
DISPLAY_FONT = ("Arial", 24, "bold")
BUTTON_FONT = ("Arial", 15, "bold")
TAB_FONT = ("Arial", 12, "bold")
LABEL_FONT = ("Arial", 12)
INPUT_FONT = ("Arial", 13)
RESULT_FONT = ("Arial", 14, "bold")


# ==================================================
# MAIN WINDOW
# ==================================================

root = tk.Tk()
root.title("Python Scientific Calculator")
root.geometry("1000x850")
root.minsize(850, 700)
root.resizable(True, True)

heading = tk.Label(
    root,
    text="UTILITY SCIENTIFIC CALCULATOR",
    font=("Arial", 23, "bold"),
    fg="blue"
)
heading.pack(pady=12)

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=10, pady=10)

calculator_tab = ttk.Frame(notebook)
bmi_tab = ttk.Frame(notebook)
currency_tab = ttk.Frame(notebook)
measurement_tab = ttk.Frame(notebook)

notebook.add(calculator_tab, text="Scientific Calculator")
notebook.add(bmi_tab, text="BMI")
notebook.add(currency_tab, text="Currency")
notebook.add(measurement_tab, text="Measurement")

# ==================================
# NEW FINANCIAL CALCULATOR TABS
# ==================================

emi_tab = ttk.Frame(notebook)
bill_tab = ttk.Frame(notebook)
interest_tab = ttk.Frame(notebook)

notebook.add(emi_tab, text="EMI Calculator")
notebook.add(bill_tab, text="GST Bill")
notebook.add(interest_tab, text="Bank Interest")

# ==================================================
# SCIENTIFIC CALCULATOR
# ==================================================

def create_calculator_button(parent, text, command):
    return tk.Button(
        parent,
        text=text,
        width=7,
        height=1,
        font=BUTTON_FONT,
        relief=tk.RAISED,
        bd=2,
        command=command
    )


entry = tk.Entry(
    calculator_tab,
    font=("Arial", 23),
    justify="right",
    bd=8
)
entry.pack(fill="x", padx=10, pady=15)

angle_mode = "DEG"


# Clear complete equation
def clear_display():
    entry.delete(0, tk.END)


# Delete last character
def delete_last():
    current = entry.get()
    entry.delete(0, tk.END)
    entry.insert(0, current[:-1])


# Insert number or operator
def add_to_display(value):
    entry.insert(tk.END, value)



# ==========================================
# DEGREE AND RADIAN MODE
# ==========================================

def set_angle_mode(mode):
    global angle_mode

    angle_mode = mode
    angle_label.config(text="Angle Mode: " + angle_mode)


def calculate_sin(x):
    if angle_mode == "DEG":
        x = math.radians(x)
    return math.sin(x)


def calculate_cos(x):
    if angle_mode == "DEG":
        x = math.radians(x)
    return math.cos(x)


def calculate_tan(x):
    if angle_mode == "DEG":
        x = math.radians(x)

    if abs(math.cos(x)) < 1e-12:
        raise ValueError("Tangent is undefined")

    return math.tan(x)


def calculate_cot(x):
    if angle_mode == "DEG":
        x = math.radians(x)

    sine = math.sin(x)
    if abs(sine) < 1e-12:
        raise ValueError("Cotangent is undefined")

    return math.cos(x) / sine


def factorial_value(x):
    if x < 0 or x != math.floor(x):
        raise ValueError("Factorial requires a non-negative integer")

    return math.factorial(int(x))


scientific_functions = {
    "sin": calculate_sin,
    "cos": calculate_cos,
    "tan": calculate_tan,
    "cot": calculate_cot,
    "sqrt": math.sqrt,
    "log": math.log10,
    "ln": math.log,
    "abs": abs,
    "factorial": factorial_value
}


# Allowed arithmetic operators
allowed_operators = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod
}


# Safely evaluate a mathematical expression
def safe_calculate(expression):

    def evaluate(node):

        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if type(node.value) in (int, float):
                return node.value
            raise ValueError("Invalid number")

        if isinstance(node, ast.BinOp):
            op_type = type(node.op)

            if op_type not in allowed_operators:
                raise ValueError("Invalid operator")

            left = evaluate(node.left)
            right = evaluate(node.right)

            return allowed_operators[op_type](left, right)

        if isinstance(node, ast.UnaryOp):
            value = evaluate(node.operand)

            if isinstance(node.op, ast.UAdd):
                return value

            if isinstance(node.op, ast.USub):
                return -value

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Invalid function")

            name = node.func.id

            if name not in scientific_functions:
                raise ValueError("Invalid function")

            if len(node.args) != 1 or node.keywords:
                raise ValueError("Invalid arguments")

            argument = evaluate(node.args[0])
            return scientific_functions[name](argument)

        raise ValueError("Invalid expression")

    tree = ast.parse(expression, mode="eval")
    result = evaluate(tree.body)

    if isinstance(result, complex) or not math.isfinite(result):
        raise ValueError("Invalid result")

    return result


# Calculate equation
def calculate():
    try:
        calculation = entry.get()
        result = safe_calculate(calculation.replace("^", "**"))

        entry.delete(0, tk.END)
        entry.insert(0, str(result))
        add_history(calculation, result)

    except ZeroDivisionError:
        clear_display()
        entry.insert(0, "Cannot divide by zero")

    except Exception:
        clear_display()
        entry.insert(0, "Error")


# Apply a function to the current displayed number
def apply_function(function, history_name=None):
    try:
        calculation = entry.get().strip()
        number = float(calculation)
        result = function(number)

        if isinstance(result, complex) or not math.isfinite(result):
            raise ValueError("Invalid result")

        entry.delete(0, tk.END)
        entry.insert(0, str(result))
        if history_name is not None:
            add_history(f"{history_name}({calculation})", result)

    except ZeroDivisionError:
        clear_display()
        entry.insert(0, "Cannot divide by zero")

    except Exception:
        clear_display()
        entry.insert(0, "Error")


# Calculator functions
def percentage():
    apply_function(lambda x: x / 100)

def square():
    apply_function(lambda x: x ** 2)

def square_root():
    apply_function(math.sqrt)

def reciprocal():
    apply_function(lambda x: 1 / x)

def plus_minus():
    apply_function(lambda x: -x)

def absolute_value():
    apply_function(abs)

def apply_trig_function(name, function):
    if not entry.get().strip():
        add_to_display(name + "(")
        return

    apply_function(function)

def sine():
    apply_trig_function("sin", calculate_sin)

def cosine():
    apply_trig_function("cos", calculate_cos)

def tangent():
    apply_trig_function("tan", calculate_tan)

def cotangent():
    apply_trig_function("cot", calculate_cot)

def logarithm():
    apply_function(math.log10, "log")

def natural_log():
    apply_function(math.log, "ln")

def factorial():
    apply_function(factorial_value)

# ==============================
# MEMORY FUNCTIONS
# ==============================

memory = 0
mrc_armed = False

def get_display_number():
    try:
        return float(entry.get())
    except ValueError:
        return None

def memory_add():
    global memory, mrc_armed
    value = get_display_number()
    if value is not None:
        memory += value
        mrc_armed = False

def memory_subtract():
    global memory, mrc_armed
    value = get_display_number()
    if value is not None:
        memory -= value
        mrc_armed = False

def memory_recall_clear():
    global memory, mrc_armed

    if mrc_armed:
        memory = 0
        entry.delete(0, tk.END)
        entry.insert(0, "0")
        mrc_armed = False
    else:
        entry.delete(0, tk.END)
        entry.insert(0, str(memory))
        mrc_armed = True

# ==============================
# CUBE FUNCTION
# ==============================

def cube_number():
    global mrc_armed
    value = get_display_number()

    if value is not None:
        entry.delete(0, tk.END)
        entry.insert(0, str(value ** 3))
        mrc_armed = False


# Mouse button function
def button_click(value):

    if value == "=":
        calculate()

    elif value == "C":
        entry.delete(0, tk.END)

    else:
        entry.insert(tk.END, value)


# Handle calculator keyboard shortcuts. The Entry widget handles typed
# characters and Backspace itself.
def keyboard_input(event):

    if event.keysym in ("Return", "KP_Enter"):
        calculate()
        return "break"

    elif event.keysym == "Escape":
        clear_display()
        return "break"

# ==============================
# CALCULATION HISTORY
# ==============================

history_records = []

def add_history(calculation, result):
    record = f"{calculation} = {result}"

    history_records.append(record)

    history_list.insert(tk.END, record)

def clear_history():
    history_records.clear()
    history_list.delete(0, tk.END)


history_frame = tk.Frame(calculator_tab)
history_frame.pack(fill="x", padx=10, pady=(0, 5))

history_title = tk.Label(
    history_frame,
    text="Calculation History",
    font=("Arial", 11, "bold")
)
history_title.pack(anchor="w", pady=(0, 3))

history_controls = tk.Frame(history_frame)
history_controls.pack(fill="x")

history_list = tk.Listbox(
    history_controls,
    font=LABEL_FONT,
    width=35,
    height=3
)
history_list.pack(side="left", fill="x", expand=True)

clear_history_button = create_calculator_button(
    history_controls,
    "Clear",
    clear_history
)
clear_history_button.pack(side="right", padx=(5, 0))


# Button layout
buttons = [
    ("7", 1, 0), ("8", 1, 1), ("9", 1, 2),
    ("/", 1, 3), ("Clear", 1, 4), ("DEL", 1, 5),

    ("4", 2, 0), ("5", 2, 1), ("6", 2, 2),
    ("*", 2, 3), ("(", 2, 4), (")", 2, 5),

    ("1", 3, 0), ("2", 3, 1), ("3", 3, 2),
    ("-", 3, 3), ("%", 3, 4), ("±", 3, 5),

    ("0", 4, 0), (".", 4, 1), ("=", 4, 2),
    ("+", 4, 3), ("xʸ", 4, 4),

    ("1/x", 5, 0), ("|x|", 5, 1),
    ("sin", 5, 2), ("cos", 5, 3),
    ("tan", 5, 4), ("cot", 5, 5),

    ("log", 6, 0), ("ln", 6, 1),
    ("n!", 6, 2), ("π", 6, 3),
    ("e", 6, 4), ("mod", 6, 5)
]

button_frame = tk.Frame(calculator_tab)
button_frame.pack(pady=5)

for text, row, col in buttons:

    if text == "Clear":
        command = clear_display
    elif text == "DEL":
        command = delete_last
    elif text == "=":
        command = calculate
    elif text == "%":
        command = percentage
    elif text == "±":
        command = plus_minus
    elif text == "1/x":
        command = reciprocal
    elif text == "|x|":
        command = absolute_value
    elif text == "sin":
        command = sine
    elif text == "cos":
        command = cosine
    elif text == "tan":
        command = tangent
    elif text == "cot":
        command = cotangent
    elif text == "log":
        command = logarithm
    elif text == "ln":
        command = natural_log
    elif text == "n!":
        command = factorial
    elif text == "π":
        command = lambda: add_to_display(str(math.pi))
    elif text == "e":
        command = lambda: add_to_display(str(math.e))
    elif text == "xʸ":
        command = lambda: add_to_display("**")
    elif text == "mod":
        command = lambda: add_to_display("%")
    else:
        command = lambda value=text: add_to_display(value)

    create_calculator_button(button_frame, text, command).grid(
        row=row,
        column=col,
        padx=3,
        pady=3
    )


memory_controls = [
    ("M+", memory_add, 0),
    ("M-", memory_subtract, 2),
    ("MRC", memory_recall_clear, 4)
]

for text, command, col in memory_controls:
    create_calculator_button(button_frame, text, command).grid(
        row=0,
        column=col,
        padx=3,
        pady=3
    )

bottom_controls = [
    ("x³", cube_number),
    ("x²", square),
    ("√", square_root),
    ("DEG", lambda: set_angle_mode("DEG")),
    ("RAD", lambda: set_angle_mode("RAD"))
]

for col, (text, command) in enumerate(bottom_controls):
    create_calculator_button(button_frame, text, command).grid(
        row=7,
        column=col,
        padx=3,
        pady=3
    )

angle_label = tk.Label(
    calculator_tab,
    text="Angle Mode: DEG",
    font=("Arial", 11, "bold")
)
angle_label.pack(pady=(0, 5))


# ==================================================
# BMI CALCULATOR
# ==================================================

tk.Label(
    bmi_tab,
    text="BMI CALCULATOR",
    font=("Arial", 20, "bold")
).pack(pady=25)

tk.Label(bmi_tab, text="Weight (kg):").pack()
weight_entry = tk.Entry(bmi_tab, font=("Arial", 14))
weight_entry.pack(pady=7)

tk.Label(bmi_tab, text="Height (cm):").pack()
height_entry = tk.Entry(bmi_tab, font=("Arial", 14))
height_entry.pack(pady=7)

bmi_result = tk.Label(
    bmi_tab,
    text="BMI result will appear here",
    font=("Arial", 14)
)
bmi_result.pack(pady=20)


def calculate_bmi():
    try:
        weight = float(weight_entry.get())
        height = float(height_entry.get()) / 100

        if weight <= 0 or height <= 0:
            raise ValueError

        bmi = weight / (height ** 2)

        if bmi < 18.5:
            category = "Underweight"
        elif bmi < 25:
            category = "Normal weight"
        elif bmi < 30:
            category = "Overweight"
        else:
            category = "Obesity range"

        bmi_result.config(
            text=f"BMI: {bmi:.2f}\nCategory: {category}"
        )

    except ValueError:
        bmi_result.config(text="Enter valid positive numbers")


tk.Button(
    bmi_tab,
    text="Calculate BMI",
    command=calculate_bmi,
    font=("Arial", 12)
).pack(pady=10)


# ==================================================
# CURRENCY CONVERTER
# ==================================================

tk.Label(
    currency_tab,
    text="CURRENCY CONVERTER",
    font=("Arial", 20, "bold")
).pack(pady=20)

tk.Label(currency_tab, text="Enter Amount:").pack()
amount_entry = tk.Entry(currency_tab, font=("Arial", 14))
amount_entry.pack(pady=7)

currencies = ["INR", "USD", "EUR", "GBP", "JPY"]

tk.Label(currency_tab, text="From Currency:").pack()
from_currency = ttk.Combobox(
    currency_tab,
    values=currencies,
    state="readonly"
)
from_currency.set("INR")
from_currency.pack(pady=7)

tk.Label(currency_tab, text="To Currency:").pack()
to_currency = ttk.Combobox(
    currency_tab,
    values=currencies,
    state="readonly"
)
to_currency.set("USD")
to_currency.pack(pady=7)

currency_result = tk.Label(
    currency_tab,
    text="Conversion result will appear here",
    font=("Arial", 14)
)
currency_result.pack(pady=20)

# Sample rates only; not live exchange rates
rates = {
    "INR": 1.0,
    "USD": 0.012,
    "EUR": 0.011,
    "GBP": 0.0095,
    "JPY": 1.80
}


def convert_currency():
    try:
        amount = float(amount_entry.get())

        if amount < 0:
            raise ValueError

        source = from_currency.get()
        target = to_currency.get()

        result = amount / rates[source] * rates[target]

        currency_result.config(
            text=f"Result: {result:.2f} {target}\nSample rates only"
        )

    except ValueError:
        currency_result.config(text="Enter a valid amount")


tk.Button(
    currency_tab,
    text="Convert Currency",
    command=convert_currency,
    font=("Arial", 12)
).pack(pady=10)

temperature_tab = ttk.Frame(notebook)

notebook.add(
    temperature_tab,
    text="Temperature"
)


def convert_temperature():

    try:
        value = float(temp_entry.get())

        conversion = temp_choice.get()

        formulas = {
            "Celsius to Fahrenheit":
                value * 9/5 + 32,

            "Fahrenheit to Celsius":
                (value - 32) * 5/9,

            "Celsius to Kelvin":
                value + 273.15,

            "Kelvin to Celsius":
                value - 273.15,

            "Fahrenheit to Kelvin":
                (value - 32) * 5/9 + 273.15,

            "Kelvin to Fahrenheit":
                (value - 273.15) * 9/5 + 32
        }

        result = formulas[conversion]

        absolute_zero = {
            "Celsius to Fahrenheit": -273.15,
            "Fahrenheit to Celsius": -459.67,
            "Celsius to Kelvin": -273.15,
            "Kelvin to Celsius": 0,
            "Fahrenheit to Kelvin": -459.67,
            "Kelvin to Fahrenheit": 0
        }
        if value < absolute_zero[conversion]:
            raise ValueError

        temp_result.config(
            text=f"Result: {result:.2f}"
        )

    except (ValueError, KeyError):
        messagebox.showerror(
            "Error",
            "Enter a valid temperature"
        )


tk.Label(
    temperature_tab,
    text="Enter Temperature"
).pack(pady=5)

temp_entry = tk.Entry(temperature_tab)
temp_entry.pack()

temp_choice = ttk.Combobox(
    temperature_tab,
    values=[
        "Celsius to Fahrenheit",
        "Fahrenheit to Celsius",
        "Celsius to Kelvin",
        "Kelvin to Celsius",
        "Fahrenheit to Kelvin",
        "Kelvin to Fahrenheit"
    ],
    state="readonly"
)

temp_choice.set("Celsius to Fahrenheit")
temp_choice.pack(pady=10)

tk.Button(
    temperature_tab,
    text="Convert Temperature",
    command=convert_temperature
).pack(pady=10)

temp_result = tk.Label(
    temperature_tab,
    text="Temperature Result",
    font=("Arial", 16)
)

temp_result.pack(pady=10)


length_tab = ttk.Frame(notebook)

notebook.add(
    length_tab,
    text="Length"
)


def convert_length():

    try:
        value = float(length_entry.get())

        if value < 0:
            raise ValueError

        conversion = length_choice.get()

        factors = {
            "Kilometres to metres": 1000,
            "Metres to kilometres": 0.001,
            "Metres to centimetres": 100,
            "Centimetres to metres": 0.01,
            "Centimetres to millimetres": 10,
            "Millimetres to centimetres": 0.1,
            "Inches to centimetres": 2.54,
            "Feet to metres": 0.3048,
            "Metres to feet": 3.28084,
            "Miles to kilometres": 1.60934
        }

        result = value * factors[conversion]

        length_result.config(
            text=f"Result: {result:.4f}"
        )

    except (ValueError, KeyError):
        messagebox.showerror(
            "Error",
            "Enter a valid length"
        )


tk.Label(
    length_tab,
    text="Enter Length"
).pack(pady=5)

length_entry = tk.Entry(length_tab)
length_entry.pack()

length_choice = ttk.Combobox(
    length_tab,
    values=[
        "Kilometres to metres",
        "Metres to kilometres",
        "Metres to centimetres",
        "Centimetres to metres",
        "Centimetres to millimetres",
        "Millimetres to centimetres",
        "Inches to centimetres",
        "Feet to metres",
        "Metres to feet",
        "Miles to kilometres"
    ],
    state="readonly"
)

length_choice.set("Metres to feet")
length_choice.pack(pady=10)

tk.Button(
    length_tab,
    text="Convert Length",
    command=convert_length
).pack(pady=10)

length_result = tk.Label(
    length_tab,
    text="Length Result",
    font=("Arial", 16)
)

length_result.pack(pady=10)


area_tab = ttk.Frame(notebook)

notebook.add(
    area_tab,
    text="Area"
)


def convert_area():

    try:
        value = float(area_entry.get())

        if value < 0:
            raise ValueError

        conversion = area_choice.get()

        # All factors convert into square metres
        factors = {
            "Square metres to square feet":
                (1, 0.09290304),

            "Square feet to square metres":
                (0.09290304, 1),

            "Square metres to square centimetres":
                (1, 0.0001),

            "Square centimetres to square metres":
                (0.0001, 1),

            "Square metres to square kilometres":
                (1, 1000000),

            "Square kilometres to square metres":
                (1000000, 1),

            "Hectares to square metres":
                (10000, 1),

            "Acres to square metres":
                (4046.8564224, 1)
        }

        from_factor, to_factor = factors[conversion]

        result = value * from_factor / to_factor

        area_result.config(
            text=f"Result: {result:.4f}"
        )

    except (ValueError, KeyError):
        messagebox.showerror(
            "Error",
            "Enter a valid area"
        )


tk.Label(
    area_tab,
    text="Enter Area"
).pack(pady=5)

area_entry = tk.Entry(area_tab)
area_entry.pack()

area_choice = ttk.Combobox(
    area_tab,
    values=[
        "Square metres to square feet",
        "Square feet to square metres",
        "Square metres to square centimetres",
        "Square centimetres to square metres",
        "Square metres to square kilometres",
        "Square kilometres to square metres",
        "Hectares to square metres",
        "Acres to square metres"
    ],
    width=38,
    state="readonly"
)

area_choice.set("Square metres to square feet")
area_choice.pack(pady=10)


tk.Button(
    area_tab,
    text="Convert Area",
    command=convert_area
).pack(pady=10)

area_result = tk.Label(
    area_tab,
    text="Area Result",
    font=("Arial", 16)
)

area_result.pack(pady=10)


# ==================================================
# SIZE MEASUREMENT CONVERTER
# ==================================================

tk.Label(
    measurement_tab,
    text="SIZE MEASUREMENT",
    font=("Arial", 20, "bold")
).pack(pady=20)

tk.Label(measurement_tab, text="Measurement Type:").pack()

category = ttk.Combobox(
    measurement_tab,
    values=["Length / Height", "Weight"],
    state="readonly"
)
category.set("Length / Height")
category.pack(pady=7)

tk.Label(measurement_tab, text="Enter Value:").pack()
measurement_entry = tk.Entry(measurement_tab, font=("Arial", 14))
measurement_entry.pack(pady=7)

tk.Label(measurement_tab, text="From Unit:").pack()
from_unit = ttk.Combobox(measurement_tab, state="readonly")
from_unit.pack(pady=7)

tk.Label(measurement_tab, text="To Unit:").pack()
to_unit = ttk.Combobox(measurement_tab, state="readonly")
to_unit.pack(pady=7)

measurement_result = tk.Label(
    measurement_tab,
    text="Measurement result will appear here",
    font=("Arial", 14)
)
measurement_result.pack(pady=20)

units = {
    "Length / Height": {
        "mm": 0.001,
        "cm": 0.01,
        "m": 1,
        "km": 1000,
        "inch": 0.0254,
        "feet": 0.3048
    },
    "Weight": {
        "g": 0.001,
        "kg": 1,
        "lb": 0.45359237
    }
}


def update_units(event=None):
    selected = category.get()
    unit_list = list(units[selected].keys())

    from_unit["values"] = unit_list
    to_unit["values"] = unit_list

    from_unit.set(unit_list[0])
    to_unit.set(unit_list[1])


def convert_measurement():
    try:
        value = float(measurement_entry.get())
        if value < 0:
            raise ValueError

        source = from_unit.get()
        target = to_unit.get()

        result = (
            value * units[category.get()][source]
            / units[category.get()][target]
        )

        measurement_result.config(
            text=f"Result: {result:.4f} {target}"
        )

    except (ValueError, KeyError):
        measurement_result.config(text="Enter a valid measurement")


category.bind("<<ComboboxSelected>>", update_units)

tk.Button(
    measurement_tab,
    text="Convert Measurement",
    command=convert_measurement,
    font=("Arial", 12)
).pack(pady=10)

update_units()


# ==================================
# EMI CALCULATOR
# ==================================

def calculate_emi():

    try:
        principal = float(emi_amount.get())
        annual_rate = float(emi_rate.get())
        years = float(emi_years.get())

        if principal <= 0 or annual_rate < 0 or years <= 0:
            raise ValueError

        monthly_rate = annual_rate / 1200
        months = int(round(years * 12))

        if monthly_rate == 0:
            emi = principal / months
        else:
            emi = (
                principal * monthly_rate *
                (1 + monthly_rate) ** months
            ) / (
                (1 + monthly_rate) ** months - 1
            )

        total_payment = emi * months
        total_interest = total_payment - principal

        emi_result.config(
            text=f"Monthly EMI: ₹{emi:,.2f}\n"
                 f"Total Interest: ₹{total_interest:,.2f}\n"
                 f"Total Payment: ₹{total_payment:,.2f}"
        )

    except ValueError:
        messagebox.showerror(
            "Input Error",
            "Enter valid positive loan details."
        )


# EMI INPUT FIELDS

ttk.Label(emi_tab, text="Loan Amount (₹)").grid(
    row=0, column=0, padx=10, pady=10, sticky="w"
)

emi_amount = ttk.Entry(emi_tab)
emi_amount.grid(row=0, column=1, padx=10, pady=10)

ttk.Label(emi_tab, text="Annual Interest Rate (%)").grid(
    row=1, column=0, padx=10, pady=10, sticky="w"
)

emi_rate = ttk.Entry(emi_tab)
emi_rate.grid(row=1, column=1, padx=10, pady=10)

ttk.Label(emi_tab, text="Loan Tenure (Years)").grid(
    row=2, column=0, padx=10, pady=10, sticky="w"
)

emi_years = ttk.Entry(emi_tab)
emi_years.grid(row=2, column=1, padx=10, pady=10)

ttk.Button(
    emi_tab,
    text="Calculate EMI",
    command=calculate_emi
).grid(row=3, column=0, columnspan=2, pady=15)

emi_result = ttk.Label(
    emi_tab,
    text="EMI results will appear here",
    font=("Arial", 12, "bold"),
    justify="left"
)

emi_result.grid(
    row=4, column=0, columnspan=2, padx=10, pady=15
)


# ==================================
# GST BILL CALCULATOR
# ==================================

def calculate_bill():

    try:
        customer = customer_name.get().strip()
        product = product_name.get().strip()

        quantity = float(product_quantity.get())
        price = float(product_price.get())
        gst = float(gst_rate.get())

        if not customer or not product:
            raise ValueError("Enter customer and product names.")

        if quantity <= 0 or price < 0:
            raise ValueError("Enter valid quantity and price.")

        if gst < 0:
            raise ValueError("GST cannot be negative.")

        subtotal = quantity * price

        cgst = subtotal * (gst / 2) / 100
        sgst = subtotal * (gst / 2) / 100

        total = subtotal + cgst + sgst

        bill_text = f"""
           GST TAX INVOICE
================================
Date: {datetime.now():%d-%m-%Y %H:%M}

Customer: {customer}
Product: {product}

Quantity: {quantity:g}
Unit Price: ₹{price:,.2f}

--------------------------------
Subtotal: ₹{subtotal:,.2f}

CGST ({gst/2:g}%): ₹{cgst:,.2f}
SGST ({gst/2:g}%): ₹{sgst:,.2f}

Total GST: ₹{cgst + sgst:,.2f}

================================
TOTAL BILL: ₹{total:,.2f}
================================
Thank you for your purchase!
"""

        bill_output.delete("1.0", tk.END)
        bill_output.insert(tk.END, bill_text)

    except ValueError as error:
        messagebox.showerror("Input Error", str(error))


def save_bill():

    bill = bill_output.get("1.0", tk.END).strip()

    if not bill:
        messagebox.showwarning(
            "No Bill",
            "Please generate a bill first."
        )
        return

    filename = filedialog.asksaveasfilename(
        defaultextension=".txt",
        filetypes=[("Text Files", "*.txt")]
    )

    if filename:
        with open(filename, "w", encoding="utf-8") as file:
            file.write(bill)

        messagebox.showinfo(
            "Saved",
            "Bill saved successfully."
        )


# GST INPUT FIELDS

ttk.Label(bill_tab, text="Customer Name").grid(
    row=0, column=0, padx=10, pady=5, sticky="w"
)

customer_name = ttk.Entry(bill_tab)
customer_name.grid(row=0, column=1, padx=10, pady=5)

ttk.Label(bill_tab, text="Product Name").grid(
    row=1, column=0, padx=10, pady=5, sticky="w"
)

product_name = ttk.Entry(bill_tab)
product_name.grid(row=1, column=1, padx=10, pady=5)

ttk.Label(bill_tab, text="Quantity").grid(
    row=2, column=0, padx=10, pady=5, sticky="w"
)

product_quantity = ttk.Entry(bill_tab)
product_quantity.grid(row=2, column=1, padx=10, pady=5)

ttk.Label(bill_tab, text="Price Per Unit (₹)").grid(
    row=3, column=0, padx=10, pady=5, sticky="w"
)

product_price = ttk.Entry(bill_tab)
product_price.grid(row=3, column=1, padx=10, pady=5)

ttk.Label(bill_tab, text="GST Rate").grid(
    row=4, column=0, padx=10, pady=5, sticky="w"
)

gst_rate = ttk.Combobox(
    bill_tab,
    values=["0", "5", "12", "18", "28"],
    state="readonly"
)

gst_rate.set("18")
gst_rate.grid(row=4, column=1, padx=10, pady=5)

ttk.Button(
    bill_tab,
    text="Generate Bill",
    command=calculate_bill
).grid(row=5, column=0, padx=10, pady=10)

ttk.Button(
    bill_tab,
    text="Save Bill",
    command=save_bill
).grid(row=5, column=1, padx=10, pady=10)

bill_output = tk.Text(
    bill_tab,
    height=22,
    width=48,
    font=("Consolas", 10)
)

bill_output_scrollbar = ttk.Scrollbar(
    bill_tab,
    orient="vertical",
    command=bill_output.yview
)
bill_output.configure(yscrollcommand=bill_output_scrollbar.set)

bill_output.grid(
    row=6, column=0, columnspan=2, padx=10, pady=10, sticky="nsew"
)
bill_output_scrollbar.grid(row=6, column=2, sticky="ns", pady=10)


# ==================================
# BANK INTEREST CALCULATOR
# ==================================

def calculate_interest():

    try:
        principal = float(bank_amount.get())
        rate = float(bank_rate.get())
        years = float(bank_years.get())

        method = interest_type.get()
        frequency = compound_frequency.get()

        if principal <= 0 or rate < 0 or years <= 0:
            raise ValueError

        frequencies = {
            "Annually": 1,
            "Half-Yearly": 2,
            "Quarterly": 4,
            "Monthly": 12
        }
        periods_per_year = frequencies[frequency]

        if method == "Simple Interest":

            interest = principal * rate * years / 100
            maturity = principal + interest
            period_interest = principal * rate / (100 * periods_per_year)
            period_names = {
                "Annually": "year",
                "Half-Yearly": "half-year",
                "Quarterly": "quarter",
                "Monthly": "month"
            }

            interest_result.config(
                text=f"Simple Interest per {period_names[frequency]}: "
                     f"₹{period_interest:,.2f}\n"
                     f"Total Simple Interest: ₹{interest:,.2f}\n"
                     f"Maturity Amount: ₹{maturity:,.2f}"
            )
            return

        else:

            maturity = principal * (
                1 + rate / (100 * periods_per_year)
            ) ** (periods_per_year * years)

            interest = maturity - principal

        interest_result.config(
            text=f"Interest Earned: ₹{interest:,.2f}\n"
                 f"Maturity Amount: ₹{maturity:,.2f}"
        )

    except ValueError:
        messagebox.showerror(
            "Input Error",
            "Enter valid principal, rate and time."
        )


# BANK INPUT FIELDS

ttk.Label(interest_tab, text="Principal Amount (₹)").grid(
    row=0, column=0, padx=10, pady=8, sticky="w"
)

bank_amount = ttk.Entry(interest_tab)
bank_amount.grid(row=0, column=1, padx=10, pady=8)

ttk.Label(interest_tab, text="Annual Interest Rate (%)").grid(
    row=1, column=0, padx=10, pady=8, sticky="w"
)

bank_rate = ttk.Entry(interest_tab)
bank_rate.grid(row=1, column=1, padx=10, pady=8)

ttk.Label(interest_tab, text="Time (Years)").grid(
    row=2, column=0, padx=10, pady=8, sticky="w"
)

bank_years = ttk.Entry(interest_tab)
bank_years.grid(row=2, column=1, padx=10, pady=8)

ttk.Label(interest_tab, text="Interest Method").grid(
    row=3, column=0, padx=10, pady=8, sticky="w"
)

interest_type = ttk.Combobox(
    interest_tab,
    values=["Simple Interest", "Compound Interest"],
    state="readonly"
)

interest_type.set("Simple Interest")
interest_type.grid(row=3, column=1, padx=10, pady=8)

ttk.Label(interest_tab, text="Interest Period / Compounding Frequency").grid(
    row=4, column=0, padx=10, pady=8, sticky="w"
)

compound_frequency = ttk.Combobox(
    interest_tab,
    values=[
        "Annually",
        "Half-Yearly",
        "Quarterly",
        "Monthly"
    ],
    state="readonly"
)

compound_frequency.set("Annually")
compound_frequency.grid(row=4, column=1, padx=10, pady=8)

ttk.Button(
    interest_tab,
    text="Calculate Interest",
    command=calculate_interest
).grid(row=5, column=0, columnspan=2, pady=15)

interest_result = ttk.Label(
    interest_tab,
    text="Interest results will appear here",
    font=("Arial", 12, "bold"),
    justify="left"
)

interest_result.grid(
    row=6, column=0, columnspan=2, padx=10, pady=15
)



# ==================================================
# START APPLICATION
# ==================================================

# Bind calculator shortcuts only while the display has focus.
entry.bind("<Return>", keyboard_input)
entry.bind("<KP_Enter>", keyboard_input)
entry.bind("<Escape>", keyboard_input)

# Focus on calculator display
entry.focus_set()

# Run application
root.mainloop()
