# ====================================================
# CPSC 323 - Assignment 3
# RAT26F Recursive Descent Parser
# Expression-related grammar rules
# ====================================================

class ExpressionRules:


    # R23: <Condition> ::= <Expression> <Relop> <Expression>
    def condition(self):
        self.print_rule("<Condition> -> <Expression> <Relop> <Expression>")
        left_type = self.expression()   # R25
        operator = self.relop()         # R24
        right_type = self.expression()  # R25

        if left_type != right_type:
            raise SyntaxError(
                f"Type mismatch: cannot compare {left_type} "
                f"with {right_type} using '{operator}'"
            )

        if left_type == "boolean" and operator not in ("==", "!="):
            raise SyntaxError(
                f"Type mismatch: operator '{operator}' cannot be used "
                f"on boolean values"
            )

        instructions = {
            "==": "EQU", "!=": "NEQ", ">": "GRT",
            "<": "LES", ">=": "GEQ", "<=": "LEQ"
        }
        self.instructions.emit(instructions[operator])
        return "boolean"


    # R24: <Relop> ::= == | != | > | < | <= | >=
    def relop(self):
        token = self.current_token()

        if token is not None and token[1] in ("==", "!=", ">", "<", "<=", ">="):
            self.print_rule(f"<Relop> -> {token[1]}")
            self.match(token[1])
            return token[1]
        else:
            raise SyntaxError(f"Expected relop, but found {token}")


    # R25: <Expression> ::= <Term> <Expression Prime>
    def expression(self):
        self.print_rule("<Expression> -> <Term> <Expression Prime>")
        left_type = self.term()                  # R26
        return self.expression_prime(left_type)  # R37


    # R26: <Term> ::= <Factor> <Term Prime>
    def term(self):
        self.print_rule("<Term> -> <Factor> <Term Prime>")
        left_type = self.factor()          # R27
        return self.term_prime(left_type)  # R36


    # R27: <Factor> ::= - <Primary> | <Primary>
    def factor(self):
        if self._lexeme() == "-":
            self.print_rule("<Factor> -> - <Primary>")
            self.match("-")
            self.instructions.emit("PUSHI", 0)
            data_type = self.primary()  # R28

            if data_type != "integer":
                raise SyntaxError(
                    f"Type mismatch: operator '-' needs integer "
                    f"operands, but found {data_type}"
                )

            self.instructions.emit("SUB")
            return "integer"
        else:
            self.print_rule("<Factor> -> <Primary>")

        return self.primary()  # R28

    # R28: <Primary> ::= <Identifier> | <Integer>
    #                  | ( <Expression> ) | true | false
    def primary(self):
        token_type = self._type()
        lexeme = self._lexeme()

        if token_type == "identifier":
            self.print_rule("<Primary> -> <Identifier>")

            # Check if the identifier was declared
            if not self.symbol_table.lookup_symbol(lexeme):
                raise SyntaxError(
                    f"Identifier '{lexeme}' used before declaration."
                )

            self.match("identifier")
            self.instructions.emit(
                "PUSHM", self.symbol_table.get_address(lexeme)
            )
            return self.symbol_table.get_type(lexeme)

        elif token_type == "integer":
            self.print_rule("<Primary> -> <Integer>")
            self.match("integer")
            self.instructions.emit("PUSHI", int(lexeme))
            return "integer"

        elif lexeme == "(":
            self.print_rule("<Primary> -> ( <Expression> )")
            self.match("(")
            data_type = self.expression()  # R25
            self.match(")")
            return data_type

        elif lexeme in ("true", "false"):
            self.print_rule(f"<Primary> -> {lexeme}")
            self.match(lexeme)
            self.instructions.emit("PUSHI", 1 if lexeme == "true" else 0)
            return "boolean"

        else:
            raise SyntaxError(
                f"Expected identifier, integer, '(', true or false, "
                f"but found {lexeme}"
            )

    # R36: <Term Prime> ::= * <Factor> <Term Prime>
    #                    | / <Factor> <Term Prime> | <Empty>
    def term_prime(self, left_type):
        lexeme = self._lexeme()

        if lexeme in ("*", "/"):
            self.print_rule(
                f"<Term Prime> -> {lexeme} <Factor> <Term Prime>"
            )
            self.match(lexeme)
            right_type = self.factor()  # R27

            if left_type != "integer" or right_type != "integer":
                raise SyntaxError(
                    f"Type mismatch: operator '{lexeme}' needs integer "
                    f"operands, but found {left_type} and {right_type}"
                )

            self.instructions.emit("MUL" if lexeme == "*" else "DIV")
            return self.term_prime("integer")  # R36

        else:
            self.print_rule("<Term Prime> -> <Empty>")
            self.empty()  # R29
            return left_type

    # R37: <Expression Prime> ::= + <Term> <Expression Prime>
    #                          | - <Term> <Expression Prime> | <Empty>
    def expression_prime(self, left_type):
        lexeme = self._lexeme()

        if lexeme in ("+", "-"):
            self.print_rule(
                f"<Expression Prime> -> {lexeme} <Term> <Expression Prime>"
            )
            self.match(lexeme)
            right_type = self.term()  # R26

            if left_type != "integer" or right_type != "integer":
                raise SyntaxError(
                    f"Type mismatch: operator '{lexeme}' needs integer "
                    f"operands, but found {left_type} and {right_type}"
                )

            self.instructions.emit("ADD" if lexeme == "+" else "SUB")
            return self.expression_prime("integer")  # R37

        else:
            self.print_rule("<Expression Prime> -> <Empty>")
            self.empty()  # R29
            return left_type