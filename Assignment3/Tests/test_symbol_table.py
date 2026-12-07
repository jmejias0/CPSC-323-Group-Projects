from rat26f_parser.symbol_table import SymbolTable

# Create a new symbol table
table = SymbolTable()

# Insert identifiers
table.insert_symbol("i", "integer")
table.insert_symbol("max", "integer")
table.insert_symbol("sum", "integer")
table.insert_symbol("flag", "boolean")

# Print the symbol table
table.print_symbol_table()

# Test lookup_symbol()
print("\nTesting lookup_symbol():")
print(table.lookup_symbol("i"))
print(table.lookup_symbol("z"))

# Test get_address()
print("\nTesting get_address():")
print(table.get_address("i"))
print(table.get_address("flag"))

# Test get_type()
print("\nTesting get_type():")
print(table.get_type("i"))
print(table.get_type("flag"))

# Test duplicate declaration
print("\nTesting duplicate declaration:")

try:
    table.insert_symbol("i", "boolean")
except SyntaxError as error:
    print(error)

# Test undeclared identifier - address
print("\nTesting undeclared identifier (address):")

try:
    table.get_address("z")
except SyntaxError as error:
    print(error)


# Test undeclared identifier - type
print("\nTesting undeclared identifier (type):")

try:
    table.get_type("z")
except SyntaxError as error:
    print(error)