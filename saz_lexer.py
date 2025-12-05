"""
SAZ Language Compiler - Lexical Analyzer (Lexer)
Phase 1: Tokenization
"""

import re
from enum import Enum, auto
from dataclasses import dataclass
from typing import List, Optional


class TokenType(Enum):
    # Delimiters
    BACKSLASH = auto()
    FORWARDSLASH = auto()
    
    # Keywords - ULTIMATE RageBait themed
    RAGEINT = auto()      # int type
    RAGEFLOAT = auto()    # float type
    RAGECHAR = auto()     # char type
    SUMMON = auto()       # function declaration
    TRIGGER = auto()      # if statement
    DRAMA = auto()        # else statement
    DOOMLOOP = auto()     # loop
    BLAST = auto()        # return
    EXPOSE = auto()       # output/log
    PROBE = auto()        # input/scan
    
    # Identifiers and Literals
    IDENTIFIER = auto()
    NUMBER = auto()
    FLOAT_NUM = auto()
    CHAR_LITERAL = auto()
    STRING_LITERAL = auto()
    
    # Operators
    PLUS = auto()
    MINUS = auto()
    MULTIPLY = auto()
    DIVIDE = auto()
    MODULO = auto()
    ASSIGN = auto()
    EQ = auto()
    NEQ = auto()
    LT = auto()
    GT = auto()
    LTE = auto()
    GTE = auto()
    AND = auto()
    OR = auto()
    NOT = auto()
    
    # Punctuation
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    SEMICOLON = auto()
    COMMA = auto()
    
    # Special
    COMMENT = auto()
    EOF = auto()
    NEWLINE = auto()


@dataclass
class Token:
    type: TokenType
    value: str
    line: int
    column: int
    
    def __repr__(self):
        return f"Token({self.type.name}, '{self.value}', {self.line}:{self.column})"


class Lexer:
    def __init__(self, source_code: str):
        self.source = source_code
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: List[Token] = []
        
        # Keywords mapping - ULTIMATE RageBait
        self.keywords = {
            'rageint': TokenType.RAGEINT,
            'ragefloat': TokenType.RAGEFLOAT,
            'ragechar': TokenType.RAGECHAR,
            'summon': TokenType.SUMMON,
            'trigger': TokenType.TRIGGER,
            'drama': TokenType.DRAMA,
            'doomloop': TokenType.DOOMLOOP,
            'blast': TokenType.BLAST,
            'expose': TokenType.EXPOSE,
            'probe': TokenType.PROBE,
        }
    
    def error(self, message: str):
        raise SyntaxError(f"Lexical Error at line {self.line}, column {self.column}: {message}")
    
    def peek(self, offset: int = 0) -> Optional[str]:
        """Look ahead in the source without consuming"""
        pos = self.pos + offset
        if pos < len(self.source):
            return self.source[pos]
        return None
    
    def advance(self) -> Optional[str]:
        """Consume and return the current character"""
        if self.pos >= len(self.source):
            return None
        
        char = self.source[self.pos]
        self.pos += 1
        
        if char == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        
        return char
    
    def skip_whitespace(self):
        """Skip whitespace characters except newlines"""
        while self.peek() and self.peek() in ' \t\r\n':
            self.advance()
    
    def read_comment(self) -> Token:
        """Read a single-line comment starting with ~ or multi-line with ~~"""
        start_line = self.line
        start_col = self.column
        
        self.advance()  # consume first ~
        
        # Check for multi-line comment
        if self.peek() and self.peek() == '~':
            self.advance()  # consume second ~
            comment_text = ""
            
            # Read until we find closing ~~
            while self.peek():
                if self.peek() == '~' and self.peek(1) == '~':
                    self.advance()  # consume first ~
                    self.advance()  # consume second ~
                    break
                comment_text += self.advance()
            
            return Token(TokenType.COMMENT, comment_text.strip(), start_line, start_col)
        else:
            # Single-line comment
            comment_text = ""
            while self.peek() and self.peek() != '\n':
                comment_text += self.advance()
            
            return Token(TokenType.COMMENT, comment_text.strip(), start_line, start_col)
    
    def read_number(self) -> Token:
        """Read integer or float number"""
        start_line = self.line
        start_col = self.column
        
        num_str = ""
        has_dot = False
        
        while self.peek() and (self.peek().isdigit() or self.peek() == '.'):
            if self.peek() == '.':
                if has_dot:
                    self.error("Invalid number: multiple decimal points")
                has_dot = True
            num_str += self.advance()
        
        token_type = TokenType.FLOAT_NUM if has_dot else TokenType.NUMBER
        return Token(token_type, num_str, start_line, start_col)
    
    def read_identifier(self) -> Token:
        """Read identifier or keyword"""
        start_line = self.line
        start_col = self.column
        
        id_str = ""
        while self.peek() and (self.peek().isalnum() or self.peek() in '_:'):
            id_str += self.advance()
        
        # Check if it's a keyword
        token_type = self.keywords.get(id_str, TokenType.IDENTIFIER)
        
        return Token(token_type, id_str, start_line, start_col)
    
    def read_char_literal(self) -> Token:
        """Read character literal 'c'"""
        start_line = self.line
        start_col = self.column
        
        self.advance()  # consume opening '
        
        if not self.peek():
            self.error("Unterminated character literal")
        
        char = self.advance()
        
        if not self.peek() or self.peek() != "'":
            self.error("Unterminated character literal")
        
        self.advance()  # consume closing '
        
        return Token(TokenType.CHAR_LITERAL, char, start_line, start_col)
    
    def read_string_literal(self) -> Token:
        """Read string literal "text" """
        start_line = self.line
        start_col = self.column
        
        self.advance()  # consume opening "
        
        string = ""
        while self.peek() and self.peek() != '"':
            if self.peek() == '\n':
                self.error("Unterminated string literal")
            string += self.advance()
        
        if not self.peek():
            self.error("Unterminated string literal")
        
        self.advance()  # consume closing "
        
        return Token(TokenType.STRING_LITERAL, string, start_line, start_col)
    
    def tokenize(self) -> List[Token]:
        """Main tokenization method"""
        while self.pos < len(self.source):
            self.skip_whitespace()
            
            if self.pos >= len(self.source):
                break
            
            start_line = self.line
            start_col = self.column
            char = self.peek()
            
            # Comments
            if char == '~':
                token = self.read_comment()
                self.tokens.append(token)
                continue
            
            # Block delimiters
            if char == '\\':
                self.advance()
                self.tokens.append(Token(TokenType.BACKSLASH, '\\', start_line, start_col))
                continue
            
            if char == '/':
                # Check if it's division or forward slash delimiter
                if self.peek(1) and self.peek(1) in '=':
                    # It's /= which we don't support, treat as error
                    self.error("Unsupported operator /=")
                else:
                    self.advance()
                    self.tokens.append(Token(TokenType.FORWARDSLASH, '/', start_line, start_col))
                continue
            
            # Numbers
            if char.isdigit():
                self.tokens.append(self.read_number())
                continue
            
            # Identifiers and keywords
            if char.isalpha() or char == '_':
                self.tokens.append(self.read_identifier())
                continue
            
            # Character literals
            if char == "'":
                self.tokens.append(self.read_char_literal())
                continue
            
            # String literals
            if char == '"':
                self.tokens.append(self.read_string_literal())
                continue
            
            # Two-character operators
            if char == '=' and self.peek(1) == '=':
                self.advance()
                self.advance()
                self.tokens.append(Token(TokenType.EQ, '==', start_line, start_col))
                continue
            
            if char == '!' and self.peek(1) == '=':
                self.advance()
                self.advance()
                self.tokens.append(Token(TokenType.NEQ, '!=', start_line, start_col))
                continue
            
            if char == '<' and self.peek(1) == '=':
                self.advance()
                self.advance()
                self.tokens.append(Token(TokenType.LTE, '<=', start_line, start_col))
                continue
            
            if char == '>' and self.peek(1) == '=':
                self.advance()
                self.advance()
                self.tokens.append(Token(TokenType.GTE, '>=', start_line, start_col))
                continue
            
            if char == '&' and self.peek(1) == '&':
                self.advance()
                self.advance()
                self.tokens.append(Token(TokenType.AND, '&&', start_line, start_col))
                continue
            
            if char == '|' and self.peek(1) == '|':
                self.advance()
                self.advance()
                self.tokens.append(Token(TokenType.OR, '||', start_line, start_col))
                continue
            
            # Single-character operators and punctuation
            single_char_tokens = {
                '+': TokenType.PLUS,
                '-': TokenType.MINUS,
                '*': TokenType.MULTIPLY,
                '%': TokenType.MODULO,
                '=': TokenType.ASSIGN,
                '<': TokenType.LT,
                '>': TokenType.GT,
                '!': TokenType.NOT,
                '(': TokenType.LPAREN,
                ')': TokenType.RPAREN,
                '{': TokenType.LBRACE,
                '}': TokenType.RBRACE,
                ';': TokenType.SEMICOLON,
                ',': TokenType.COMMA,
            }
            
            if char in single_char_tokens:
                self.advance()
                self.tokens.append(Token(single_char_tokens[char], char, start_line, start_col))
                continue
            
            # Unknown character
            self.error(f"Unexpected character: '{char}'")
        
        # Add EOF token
        self.tokens.append(Token(TokenType.EOF, '', self.line, self.column))
        return self.tokens
    
    def print_tokens(self):
        """Pretty print all tokens"""
        print("\n" + "="*60)
        print("TOKENS")
        print("="*60)
        for token in self.tokens:
            if token.type != TokenType.COMMENT:  # Skip comments in output
                print(token)
        print("="*60 + "\n")


# Test the lexer
if __name__ == "__main__":
    test_code = r"""
\
    ~ This is a comment
    rageint x = 5;
    ragefloat pi = 3.14;
    ragechar c = 'A';
    
    summon add(rageint a, rageint b) \
        blast a + b;
    /
    
    trigger (x > 3) \
        expose("x is greater than 3");
    / drama \
        expose("x is not greater");
    /
    
    doomloop (rageint i = 0; i < 10; i = i + 1) \
        expose(i);
    /
/
"""
    
    lexer = Lexer(test_code)
    tokens = lexer.tokenize()
    lexer.print_tokens()