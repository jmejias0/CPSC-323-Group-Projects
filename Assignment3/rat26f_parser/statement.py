
# ====================================================
# CPSC 323 - Assignment 3
# RAT26F Recursive Descent Parser
# Statement-related grammar rules
# ====================================================

class StatementRules:

    # R14: <Statement List> ::= <Statement> <Statement List Prime>
    def statement_list(self):
        self.print_rule(
            "<Statement List> -> <Statement> <Statement List Prime>"
        )
        self.statement()             # R15
        self.statement_list_prime()  # R35

    # R15: <Statement> ::= <Compound> | <Assign> | <If>
    #                    | <Print> | <Scan> | <While>
    def statement(self):
        lexeme = self._lexeme()

        if lexeme == "{":
            self.print_rule("<Statement> -> <Compound>")
            self.compound()  # R16

        elif self._type() == "identifier":
            self.print_rule("<Statement> -> <Assign>")
            self.assign()  # R17

        elif lexeme == "if":
            self.print_rule("<Statement> -> <If>")
            self.if_statement()  # R18

        elif lexeme == "put":
            self.print_rule("<Statement> -> <Print>")
            self.print_statement()  # R20

        elif lexeme == "get":
            self.print_rule("<Statement> -> <Scan>")
            self.scan_statement()  # R21

        elif lexeme == "while":
            self.print_rule("<Statement> -> <While>")
            self.while_statement()  # R22

        else:
            raise SyntaxError(
                f"Expected statement, but found {self.current_token()}"
            )

    # R16: <Compound> ::= { <Statement List> }
    def compound(self):
        self.print_rule("<Compound> -> { <Statement List> }")
        self.match("{")
        self.statement_list()  # R14
        self.match("}")

    # R17: <Assign> ::= <Identifier> = <Expression> ;
    def assign(self):
        self.print_rule("<Assign> -> <Identifier> = <Expression> ;")

        identifier = self._lexeme()

        # Check if the identifier was declared
        if not self.symbol_table.lookup_symbol(identifier):
            raise SyntaxError(
                f"Identifier '{identifier}' used before declaration."
            )

        self.match("identifier")

        identifier_type = self.symbol_table.get_type(identifier)
        address = self.symbol_table.get_address(identifier)

        self.match("=")

        # Evaluate the expression and obtain its data type
        expression_type = self.expression()  # R25

        # Check that both data types match
        if identifier_type != expression_type:
            raise SyntaxError(
                f"Type mismatch: cannot assign {expression_type} "
                f"to {identifier_type} variable '{identifier}'."
            )

        self.match(";")

        # Store the result in memory
        self.instructions.emit("POPM", address)

   # R18: <If> ::= if ( <Condition> ) <Statement> <If Prime>
    def if_statement(self):
        self.print_rule(
            "<If> -> if ( <Condition> ) <Statement> <If Prime>"
        )

        self.match("if")
        self.match("(")

        self.condition()  # R23

        self.match(")")

        # Jump if the condition is false
        jump_address = self.instructions.emit("JUMPZ")
        self.instructions.push_jump(jump_address)

        # Generate instructions for the if body
        self.statement()  # R15

        self.if_prime()   # R39

   # R20: <Print> ::= put ( <Expression> ) ;
    def print_statement(self):
        self.print_rule(
            "<Print> -> put ( <Expression> ) ;"
        )

        self.match("put")
        self.match("(")

        self.expression()  # R25

        self.match(")")
        self.match(";")

        # Display the result
        self.instructions.emit("STDOUT")

    # R21: <Scan> ::= get ( <IDs> ) ;
    def scan_statement(self):
        self.print_rule(
            "<Scan> -> get ( <IDs> ) ;"
        )

        self.match("get")
        self.match("(")

        self.ids()  # R13

        self.match(")")
        self.match(";")

    # R22: <While> ::= while ( <Condition> ) <Statement>
    def while_statement(self):
        self.print_rule(
            "<While> -> while ( <Condition> ) <Statement>"
        )

        self.match("while")

        # Save the starting address of the loop
        loop_address = self.instructions.emit("LABEL")

        self.match("(")
        self.condition()  # R23
        self.match(")")

        # Generate a conditional jump to exit the loop
        exit_jump = self.instructions.emit("JUMPZ")
        self.instructions.push_jump(exit_jump)

        # Process the body of the while loop
        self.statement()  # R15

        # Jump back to the beginning of the loop
        self.instructions.emit("JUMP", loop_address)

        # Retrieve the conditional jump address
        exit_jump = self.instructions.pop_jump()

        # Backpatch the jump to the instruction after the loop
        self.instructions.backpatch(
            exit_jump,
            self.instructions.next_address()
        )

    # R35: <Statement List Prime> ::= <Statement List> | <Empty>
    def statement_list_prime(self):
        lexeme = self._lexeme()

        if self._type() == "identifier" or lexeme in (
            "{", "if", "put", "get", "while"
        ):
            self.print_rule(
                "<Statement List Prime> -> <Statement List>"
            )
            self.statement_list()  # R14

        else:
            self.print_rule("<Statement List Prime> -> <Empty>")
            self.empty()  # R29 

    # R39: <If Prime> ::= fi | else <Statement> fi
    def if_prime(self):

        if self._lexeme() == "fi":

            self.print_rule("<If Prime> -> fi")
            self.match("fi")

            # Patch the false jump to the next instruction
            jump_address = self.instructions.pop_jump()

            self.instructions.backpatch(
                jump_address,
                self.instructions.next_address()
            )

        elif self._lexeme() == "else":

            self.print_rule("<If Prime> -> else <Statement> fi")

            self.match("else")

            # Jump over the else body when the condition is true
            end_jump = self.instructions.emit("JUMP")

            # Patch the original false jump to the else body
            false_jump = self.instructions.pop_jump()

            self.instructions.backpatch(
                false_jump,
                self.instructions.next_address()
            )

            self.instructions.push_jump(end_jump)

            # Generate instructions for the else body
            self.statement()  # R15

            self.match("fi")

            # Patch the jump to the end of the if-else
            end_jump = self.instructions.pop_jump()

            self.instructions.backpatch(
                end_jump,
                self.instructions.next_address()
            )

        else:
            raise SyntaxError(
                f"Expected 'else' or 'fi', but found {self._lexeme()}"
            )
