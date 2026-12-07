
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

        # Save the identifier here
        identifier = self._lexeme()
        self.match("identifier")

        # Check if the identifier was declared here
        if not self.symbol_table.lookup_symbol(identifier):
            raise SyntaxError(
                f"Identifier '{identifier}' used before declaration"
            )
        
        self.match("=")
        self.expression()  # R25
        self.match(";")

    # R18: <If> ::= if ( <Condition> ) <Statement> <If Prime>
    def if_statement(self):
        self.print_rule(
            "<If> -> if ( <Condition> ) <Statement> <If Prime>"
        )
        self.match("if")
        self.match("(")
        self.condition()  # R23
        self.match(")")
        self.statement()  # R15
        self.if_prime()   # R39

    # R20: <Print> ::= put ( <Expression> ) ;
    def print_statement(self):
        self.print_rule("<Print> -> put ( <Expression> ) ;")
        self.match("put")
        self.match("(")
        self.expression()  # R25
        self.match(")")
        self.match(";")

    # R21: <Scan> ::= get ( <IDs> ) ;
    def scan_statement(self):
        self.print_rule("<Scan> -> get ( <IDs> ) ;")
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
        self.match("(")
        self.condition()  # R23
        self.match(")")
        self.statement()  # R15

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
        lexeme = self._lexeme()

        if lexeme == "fi":
            self.print_rule("<If Prime> -> fi")
            self.match("fi")

        elif lexeme == "else":
            self.print_rule(
                "<If Prime> -> else <Statement> fi"
            )
            self.match("else")
            self.statement()  # R15
            self.match("fi")

        else:
            raise SyntaxError(
                f"Expected fi or else, but found {lexeme}"
            )
