# ====================================================
# CPSC 323 - Assignment 3
# RAT26F Symbol Table
# Symbol Table Handling
# ====================================================

class SymbolTable:

    def __init__(self):
        self.symbols = {}  # Stores identifiers, memory addresses, and types
        # Initialize memory address here
        self.memory_address = 10000  # Initial memory address

    # Check if an identifier already exists
    def lookup_symbol(self, identifier):
        if identifier in self.symbols:
            return True
        else:
            return False

    
    # Insert a new identifier into the symbol table
    def insert_symbol(self, identifier, data_type):
        if self.lookup_symbol(identifier):
            raise SyntaxError(
                f"Identifier '{identifier}' already exists in the symbol table."
            )
        else:
            # Assign the current memory address to the identifier
            self.symbols[identifier] = {
                "address": self.memory_address,
                "type": data_type
            }

            # Increment the memory address for the next identifier
            self.memory_address += 1

    # Get the type of an identifier
    def get_address(self, identifier):
        if self.lookup_symbol(identifier):
            return self.symbols[identifier]["address"]
        else:
            raise SyntaxError(
                f"Identifier '{identifier}' not found in the symbol table."
            )

    # Get the type of an identifier
    def get_type(self, identifier):
        if self.lookup_symbol(identifier):
            return self.symbols[identifier]["type"]
        else:
            raise SyntaxError(
                f"Identifier '{identifier}' not found in the symbol table."
            )

    # Print all identifiers in the symbol table
    def print_symbol_table(self, output_file=None):
        print("\nSymbol Table", file=output_file)
        print(f"{'Identifier':<15}{'Memory Location':<20}{'Type'}", file=output_file)

        for identifier, info in self.symbols.items():
            print(f"{identifier:<15}{info['address']:<20}{info['type']}",
                file=output_file)