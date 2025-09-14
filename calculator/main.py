#!/usr/bin/env python3

import sys
from pkg.calculator import Calculator
from pkg.render import format_json_output

def main():
    if len(sys.argv) != 2:
        print("Usage: python main.py '<expression>'")
        sys.exit(1)

    expression = sys.argv[1]
    calculator = Calculator()

    try:
        result = calculator.evaluate(expression)
        to_print = format_json_output(expression, result)
        print(to_print)
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()