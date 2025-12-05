"""
SAZ Language Compiler - Syntax Analyzer (Parser)
Phase 2: Parsing - Converts tokens to AST

Note: This is a Recursive Descent Parser (top-down).
For a true bottom-up LR parser, we would need to implement
shift-reduce parsing with parser tables.
"""

from saz_lexer import Token, TokenType
from saz_ast import *
from typing import List, Optional


class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = [t for t in tokens if t.type != TokenType.COMMENT]  # Filter out comments
        self.pos = 0
        self.current_token = self.tokens[0] if self.tokens else None
    
    def error(self, message: str):
        if self.current_token:
            raise SyntaxError(
                f"Parse Error at line {self.current_token.line}, "
                f"column {self.current_token.column}: {message}\n"
                f"Got token: {self.current_token}"
            )
        else:
            raise SyntaxError(f"Parse Error: {message}")
    
    def peek(self, offset: int = 0) -> Optional[Token]:
        """Look ahead at tokens"""
        pos = self.pos + offset
        if pos < len(self.tokens):
            return self.tokens[pos]
        return None
    
    def advance(self) -> Token:
        """Move to next token"""
        token = self.current_token
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]
        else:
            self.current_token = None
        return token
    
    def expect(self, token_type: TokenType) -> Token:
        """Consume a token of expected type or raise error"""
        if not self.current_token or self.current_token.type != token_type:
            self.error(f"Expected {token_type.name}, got {self.current_token.type.name if self.current_token else 'EOF'}")
        return self.advance()
    
    def match(self, *token_types: TokenType) -> bool:
        """Check if current token matches any of the given types"""
        if not self.current_token:
            return False
        return self.current_token.type in token_types
    
    def parse(self) -> Program:
        """Entry point: parse the entire program"""
        return self.parse_program()
    
    def parse_program(self) -> Program:
        """
        program → BACKSLASH statement_list FORWARDSLASH
        """
        self.expect(TokenType.BACKSLASH)
        statements = self.parse_statement_list()
        self.expect(TokenType.FORWARDSLASH)
        
        return Program(statements)
    
    def parse_statement_list(self) -> List[ASTNode]:
        """
        statement_list → statement*
        """
        statements = []
        
        while (self.current_token and 
               self.current_token.type != TokenType.FORWARDSLASH):
            stmt = self.parse_statement()
            if stmt:
                statements.append(stmt)
        
        return statements
    
    def parse_statement(self) -> Optional[ASTNode]:
        """
        statement → var_decl | assignment | explode_stmt | spiral_stmt 
                  | unleash_decl | exhaust_stmt | io_stmt
        """
        if not self.current_token:
            return None
        
        # Variable declaration
        if self.match(TokenType.RAGEINT, TokenType.RAGEFLOAT, TokenType.RAGECHAR):
            return self.parse_var_decl()
        
        # Function declaration
        if self.match(TokenType.SUMMON):
            return self.parse_func_decl()
        
        # If statement
        if self.match(TokenType.TRIGGER):
            return self.parse_if_stmt()
        
        # Spiral loop
        if self.match(TokenType.DOOMLOOP):
            return self.parse_doomloop_stmt()
        
        # Return statement
        if self.match(TokenType.BLAST):
            return self.parse_return_stmt()
        
        # I/O statements
        if self.match(TokenType.EXPOSE):
            return self.parse_expose_stmt()
        
        if self.match(TokenType.PROBE):
            return self.parse_probe_stmt()
        
        # Assignment (identifier at start)
        if self.match(TokenType.IDENTIFIER):
            # Check if it's assignment or function call
            if self.peek(1) and self.peek(1).type == TokenType.ASSIGN:
                return self.parse_assignment()
            elif self.peek(1) and self.peek(1).type == TokenType.LPAREN:
                # Function call as statement
                expr = self.parse_primary()
                self.expect(TokenType.SEMICOLON)
                return expr
        
        self.error(f"Unexpected token in statement: {self.current_token.type.name}")
    
    def parse_var_decl(self) -> VarDecl:
        """
        var_decl → type IDENTIFIER (ASSIGN expression)? SEMICOLON
        """
        var_type = self.current_token.value
        self.advance()
        
        name_token = self.expect(TokenType.IDENTIFIER)
        name = name_token.value
        
        init_value = None
        if self.match(TokenType.ASSIGN):
            self.advance()
            init_value = self.parse_expression()
        
        self.expect(TokenType.SEMICOLON)
        
        return VarDecl(var_type, name, init_value)
    
    def parse_assignment(self) -> Assignment:
        """
        assignment → IDENTIFIER ASSIGN expression SEMICOLON
        """
        name = self.current_token.value
        self.advance()
        
        self.expect(TokenType.ASSIGN)
        value = self.parse_expression()
        self.expect(TokenType.SEMICOLON)
        
        return Assignment(name, value)
    
    def parse_if_stmt(self) -> IfStmt:
        """
        explode_stmt → EXPLODE LPAREN expression RPAREN BACKSLASH statement_list FORWARDSLASH
                (CALM BACKSLASH statement_list FORWARDSLASH)?
        """
        self.expect(TokenType.TRIGGER)
        self.expect(TokenType.LPAREN)
        condition = self.parse_expression()
        self.expect(TokenType.RPAREN)
        
        self.expect(TokenType.BACKSLASH)
        then_block = self.parse_statement_list()
        self.expect(TokenType.FORWARDSLASH)
        
        else_block = None
        if self.match(TokenType.DRAMA):
            self.advance()
            self.expect(TokenType.BACKSLASH)
            else_block = self.parse_statement_list()
            self.expect(TokenType.FORWARDSLASH)
        
        return IfStmt(condition, then_block, else_block)
    
    def parse_doomloop_stmt(self) -> ForStmt:
        """
        spiral_stmt → SPIRAL LPAREN spiral_init expression? SEMICOLON spiral_update? RPAREN 
                      BACKSLASH statement_list FORWARDSLASH
        """
        self.expect(TokenType.DOOMLOOP)
        self.expect(TokenType.LPAREN)
        
        # Init (var_decl, assignment, or empty)
        init = None
        if self.match(TokenType.RAGEINT, TokenType.RAGEFLOAT, TokenType.RAGECHAR):
            init = self.parse_var_decl()
        elif self.match(TokenType.IDENTIFIER):
            init = self.parse_assignment()
        elif self.match(TokenType.SEMICOLON):
            self.advance()
        
        # Condition
        condition = None
        if not self.match(TokenType.SEMICOLON):
            condition = self.parse_expression()
        self.expect(TokenType.SEMICOLON)
        
        # Update
        update = None
        if not self.match(TokenType.RPAREN):
            if self.match(TokenType.IDENTIFIER):
                name = self.current_token.value
                self.advance()
                self.expect(TokenType.ASSIGN)
                value = self.parse_expression()
                update = Assignment(name, value)
        
        self.expect(TokenType.RPAREN)
        self.expect(TokenType.BACKSLASH)
        body = self.parse_statement_list()
        self.expect(TokenType.FORWARDSLASH)
        
        return ForStmt(init, condition, update, body)
    
    def parse_func_decl(self) -> FuncDecl:
        """
        unleash_decl → UNLEASH IDENTIFIER LPAREN param_list? RPAREN BACKSLASH statement_list FORWARDSLASH
        """
        self.expect(TokenType.SUMMON)
        name = self.expect(TokenType.IDENTIFIER).value
        
        self.expect(TokenType.LPAREN)
        params = self.parse_param_list()
        self.expect(TokenType.RPAREN)
        
        self.expect(TokenType.BACKSLASH)
        body = self.parse_statement_list()
        self.expect(TokenType.FORWARDSLASH)
        
        return FuncDecl(name, params, body)
    
    def parse_param_list(self) -> List[tuple]:
        """
        param_list → (param (COMMA param)*)?
        param → type IDENTIFIER
        """
        params = []
        
        if self.match(TokenType.RPAREN):
            return params
        
        # First parameter
        if self.match(TokenType.RAGEINT, TokenType.RAGEFLOAT, TokenType.RAGECHAR):
            param_type = self.current_token.value
            self.advance()
            param_name = self.expect(TokenType.IDENTIFIER).value
            params.append((param_type, param_name))
            
            # Additional parameters
            while self.match(TokenType.COMMA):
                self.advance()
                param_type = self.current_token.value
                self.advance()
                param_name = self.expect(TokenType.IDENTIFIER).value
                params.append((param_type, param_name))
        
        return params
    
    def parse_return_stmt(self) -> ReturnStmt:
        """
        exhaust_stmt → EXHAUST expression? SEMICOLON
        """
        self.expect(TokenType.BLAST)
        
        value = None
        if not self.match(TokenType.SEMICOLON):
            value = self.parse_expression()
        
        self.expect(TokenType.SEMICOLON)
        return ReturnStmt(value)
    
    def parse_expose_stmt(self) -> LogStmt:
        """
        scream_stmt → SCREAM LPAREN expression RPAREN SEMICOLON
        """
        self.expect(TokenType.EXPOSE)
        self.expect(TokenType.LPAREN)
        expr = self.parse_expression()
        self.expect(TokenType.RPAREN)
        self.expect(TokenType.SEMICOLON)
        
        return LogStmt(expr)
    
    def parse_probe_stmt(self) -> ScanStmt:
        """
        absorb_stmt → ABSORB LPAREN IDENTIFIER RPAREN SEMICOLON
        """
        self.expect(TokenType.PROBE)
        self.expect(TokenType.LPAREN)
        var_name = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.RPAREN)
        self.expect(TokenType.SEMICOLON)
        
        return ScanStmt(var_name)
    
    # Expression parsing with precedence
    def parse_expression(self) -> Expression:
        """expression → logical_or"""
        return self.parse_logical_or()
    
    def parse_logical_or(self) -> Expression:
        """logical_or → logical_and (OR logical_and)*"""
        left = self.parse_logical_and()
        
        while self.match(TokenType.OR):
            op = self.advance().value
            right = self.parse_logical_and()
            left = BinaryOp(left, op, right)
        
        return left
    
    def parse_logical_and(self) -> Expression:
        """logical_and → equality (AND equality)*"""
        left = self.parse_equality()
        
        while self.match(TokenType.AND):
            op = self.advance().value
            right = self.parse_equality()
            left = BinaryOp(left, op, right)
        
        return left
    
    def parse_equality(self) -> Expression:
        """equality → comparison ((EQ | NEQ) comparison)*"""
        left = self.parse_comparison()
        
        while self.match(TokenType.EQ, TokenType.NEQ):
            op = self.advance().value
            right = self.parse_comparison()
            left = BinaryOp(left, op, right)
        
        return left
    
    def parse_comparison(self) -> Expression:
        """comparison → additive ((LT | GT | LTE | GTE) additive)*"""
        left = self.parse_additive()
        
        while self.match(TokenType.LT, TokenType.GT, TokenType.LTE, TokenType.GTE):
            op = self.advance().value
            right = self.parse_additive()
            left = BinaryOp(left, op, right)
        
        return left
    
    def parse_additive(self) -> Expression:
        """additive → multiplicative ((PLUS | MINUS) multiplicative)*"""
        left = self.parse_multiplicative()
        
        while self.match(TokenType.PLUS, TokenType.MINUS):
            op = self.advance().value
            right = self.parse_multiplicative()
            left = BinaryOp(left, op, right)
        
        return left
    
    def parse_multiplicative(self) -> Expression:
        """multiplicative → unary ((MULTIPLY | DIVIDE | MODULO) unary)*"""
        left = self.parse_unary()
        
        while self.match(TokenType.MULTIPLY, TokenType.DIVIDE, TokenType.MODULO):
            op = self.advance().value
            right = self.parse_unary()
            left = BinaryOp(left, op, right)
        
        return left
    
    def parse_unary(self) -> Expression:
        """unary → (NOT | MINUS) unary | primary"""
        if self.match(TokenType.NOT, TokenType.MINUS):
            op = self.advance().value
            operand = self.parse_unary()
            return UnaryOp(op, operand)
        
        return self.parse_primary()
    
    def parse_primary(self) -> Expression:
        """
        primary → NUMBER | FLOAT_NUM | CHAR_LITERAL | STRING_LITERAL
                | IDENTIFIER | func_call | LPAREN expression RPAREN
        """
        # Numbers
        if self.match(TokenType.NUMBER):
            value = int(self.current_token.value)
            self.advance()
            return NumberLiteral(value)
        
        if self.match(TokenType.FLOAT_NUM):
            value = float(self.current_token.value)
            self.advance()
            return FloatLiteral(value)
        
        # Character literal
        if self.match(TokenType.CHAR_LITERAL):
            value = self.current_token.value
            self.advance()
            return CharLiteral(value)
        
        # String literal
        if self.match(TokenType.STRING_LITERAL):
            value = self.current_token.value
            self.advance()
            return StringLiteral(value)
        
        # Identifier or function call
        if self.match(TokenType.IDENTIFIER):
            name = self.current_token.value
            self.advance()
            
            # Function call
            if self.match(TokenType.LPAREN):
                self.advance()
                args = self.parse_arg_list()
                self.expect(TokenType.RPAREN)
                return FuncCall(name, args)
            
            # Just identifier
            return Identifier(name)
        
        # Parenthesized expression
        if self.match(TokenType.LPAREN):
            self.advance()
            expr = self.parse_expression()
            self.expect(TokenType.RPAREN)
            return expr
        
        self.error(f"Unexpected token in expression: {self.current_token.type.name}")
    
    def parse_arg_list(self) -> List[Expression]:
        """arg_list → (expression (COMMA expression)*)?"""
        args = []
        
        if self.match(TokenType.RPAREN):
            return args
        
        args.append(self.parse_expression())
        
        while self.match(TokenType.COMMA):
            self.advance()
            args.append(self.parse_expression())
        
        return args


# Test the parser
if __name__ == "__main__":
    from saz_lexer import Lexer
    
    test_code = r"""
\
    ~ Variable declarations
    rage x = 10;
    fury pi = 3.14;
    chaos grade = 'A';
    
    ~ Function definition
    unleash add(rage a, rage b) \
        exhaust a + b;
    /
    
    ~ Control flow
    explode (x > 5) \
        scream("x is greater than 5");
    / calm \
        scream("x is 5 or less");
    /
    
    ~ Loop
    spiral (rage i = 0; i < 10; i = i + 1) \
        scream(i);
    /
/
"""
    
    print("="*60)
    print("LEXICAL ANALYSIS")
    print("="*60)
    lexer = Lexer(test_code)
    tokens = lexer.tokenize()
    lexer.print_tokens()
    
    print("\n" + "="*60)
    print("SYNTAX ANALYSIS (AST)")
    print("="*60)
    parser = Parser(tokens)
    ast = parser.parse()
    print_ast(ast)