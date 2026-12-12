# ====================================================
# CPSC 323 - Assignment 3
# RAT26F Compiler
# Instruction Table
# ====================================================

class InstructionTable:

    def __init__(self):
        self.instructions = []
        self.instruction_address = 1
        self.max_instructions = 1000
        self.jump_stack = []

    # Generate a new assembly instruction
    def emit(self, opcode, operand=None):

        if len(self.instructions) >= self.max_instructions:
            raise SyntaxError("Instruction table capacity exceeded.")

        address = self.instruction_address

        self.instructions.append({
            "address": address,
            "opcode": opcode,
            "operand": operand
        })

        self.instruction_address += 1

        return address

    # Return the address of the next instruction
    def next_address(self):
        return self.instruction_address

    # Save a jump instruction address
    def push_jump(self, address):
        self.jump_stack.append(address)

    # Retrieve the most recent jump instruction address
    def pop_jump(self):

        if not self.jump_stack:
            raise SyntaxError("Jump stack is empty.")

        return self.jump_stack.pop()

    # Update the operand of an existing jump instruction
    def backpatch(self, address, target):

        if address < 1 or address >= self.instruction_address:
            raise SyntaxError("Invalid backpatch address.")

        self.instructions[address - 1]["operand"] = target

    # Print the generated assembly code
    def print_instructions(self, output_file=None):

        print("\nAssembly Code", file=output_file)

        for instruction in self.instructions:

            address = instruction["address"]
            opcode = instruction["opcode"]
            operand = instruction["operand"]

            if operand is None:
                operand = ""

            print(
                f"{address:<8}{opcode:<12}{operand}",
                file=output_file
            )