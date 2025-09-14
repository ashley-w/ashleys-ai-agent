import sys

def calculate(expression):
    expression = expression.replace(' ', '')
    terms = expression.split('+')
    result = 0
    for term in terms:
        if '*' in term:
            factors = term.split('*')
            term_result = 1
            for factor in factors:
                term_result *= float(factor)
            result += term_result
        else:
            result += float(term)
    return result

if __name__ == '__main__':
    if len(sys.argv) > 1:
        expression = sys.argv[1]
        result = calculate(expression)
        print(result)
    else:
        print("Please provide an expression as a command-line argument.")