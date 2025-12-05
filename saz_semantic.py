"""
SAZ Language Compiler - Semantic Analyzer
Phase 3: Semantic Analysis - Type checking, scope resolution, semantic validation
"""

from saz_ast import *
from typing import Dict, List, Optional, Set


class SymbolTable:
    """Symbol table for tracking variables and functions"""
    def __init__(self, parent: Optional['SymbolTable'] = None):
        self.parent = parent
        self.symbols: Dict[str, Dict] = {}  # name -> {type, scope_level, etc.}
    
    def define(self, name: str, symbol_type: str, data_type: str = None):
        """Define a new symbol in current scope"""
        if name in self.symbols:
            return False  # Already defined in this scope
        self.symbols[name] = {
            'symbol_type': symbol_type,  # 'variable' or 'function'
            'data_type': data_type,
        }
        return True
    
    def lookup(self, name: str) -> Optional[Dict]:
        """Look up a symbol in current and parent scopes"""
        if name in self.symbols:
            return self.symbols[name]
        if self.parent:
            return self.parent.lookup(name)
        return None
    
    def lookup_local(self, name: str) -> Optional[Dict]:
        """Look up only in current scope"""
        return self.symbols.get(name)


class SemanticAnalyzer:
    """Performs semantic analysis on the AST"""
    
    def __init__(self):
        self.global_scope = SymbolTable()
        self.current_scope = self.global_scope
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.in_function = False
        self.current_function_return_type = None
    
    def error(self, message: str):
        """Record a semantic error"""
        self.errors.append(f"Semantic Error: {message}")
    
    def warning(self, message: str):
        """Record a semantic warning"""
        self.warnings.append(f"Warning: {message}")
    
    def enter_scope(self):
        """Enter a new scope"""
        self.current_scope = SymbolTable(parent=self.current_scope)
    
    def exit_scope(self):
        """Exit current scope"""
        if self.current_scope.parent:
            self.current_scope = self.current_scope.parent
    
    def analyze(self, node: ASTNode):
        """Main entry point for semantic analysis"""
        self.visit(node)
        
        # Report errors and warnings
        if self.errors:
            print("\n" + "="*60)
            print("SEMANTIC ERRORS")
            print("="*60)
            for error in self.errors:
                print(error)
        
        if self.warnings:
            print("\n" + "="*60)
            print("SEMANTIC WARNINGS")
            print("="*60)
            for warning in self.warnings:
                print(warning)
        
        if not self.errors:
            print("\n" + "="*60)
            print("SEMANTIC ANALYSIS PASSED")
            print("="*60)
        
        return len(self.errors) == 0
    
    def visit(self, node: ASTNode):
        """Dispatch to appropriate visit method"""
        method_name = f'visit_{node.__class__.__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)
    
    def generic_visit(self, node: ASTNode):
        """Default visitor"""
        pass
    
    def visit_Program(self, node: Program):
        """Visit program node"""
        for stmt in node.statements:
            self.visit(stmt)
    
    def visit_VarDecl(self, node: VarDecl):
        """
        Check:
        1. Variable not already declared in current scope
        2. Type is valid
        3. Initial value matches type (if present)
        """
        # Check if already declared in current scope
        if self.current_scope.lookup_local(node.name):
            self.error(f"Variable '{node.name}' already declared in current scope")
            return
        
        # Check valid type
        valid_types = {'rageint', 'ragefloat', 'ragechar'}
        if node.var_type not in valid_types:
            self.error(f"Invalid type '{node.var_type}' for variable '{node.name}'")
            return
        
        # Define in symbol table
        self.current_scope.define(node.name, 'variable', node.var_type)
        
        # Check initialization expression type
        if node.init_value:
            init_type = self.visit(node.init_value)
            if init_type and not self.types_compatible(node.var_type, init_type):
                self.error(
                    f"Type mismatch: Cannot assign {init_type} to {node.var_type} "
                    f"variable '{node.name}'"
                )
    
    def visit_Assignment(self, node: Assignment):
        """
        Check:
        1. Variable is declared
        2. Value type matches variable type
        """
        # Look up variable
        symbol = self.current_scope.lookup(node.name)
        if not symbol:
            self.error(f"Undefined variable '{node.name}'")
            return
        
        if symbol['symbol_type'] != 'variable':
            self.error(f"'{node.name}' is not a variable")
            return
        
        # Check type compatibility
        value_type = self.visit(node.value)
        if value_type and not self.types_compatible(symbol['data_type'], value_type):
            self.error(
                f"Type mismatch: Cannot assign {value_type} to {symbol['data_type']} "
                f"variable '{node.name}'"
            )
    
    def visit_IfStmt(self, node: IfStmt):
        """Check if statement"""
        # Check condition is valid
        cond_type = self.visit(node.condition)
        
        # Enter new scope for then block
        self.enter_scope()
        for stmt in node.then_block:
            self.visit(stmt)
        self.exit_scope()
        
        # Enter new scope for else block if exists
        if node.else_block:
            self.enter_scope()
            for stmt in node.else_block:
                self.visit(stmt)
            self.exit_scope()
    
    def visit_ForStmt(self, node: ForStmt):
        """Check for loop"""
        # Enter new scope for loop
        self.enter_scope()
        
        if node.init:
            self.visit(node.init)
        
        if node.condition:
            self.visit(node.condition)
        
        if node.update:
            self.visit(node.update)
        
        for stmt in node.body:
            self.visit(stmt)
        
        self.exit_scope()
    
    def visit_FuncDecl(self, node: FuncDecl):
        """
        Check:
        1. Function not already declared
        2. Parameters have valid types and unique names
        3. Function body is valid
        """
        # Check if function already declared
        if self.current_scope.lookup_local(node.name):
            self.error(f"Function '{node.name}' already declared")
            return
        
        # Define function in symbol table
        self.current_scope.define(node.name, 'function')
        
        # Enter new scope for function
        self.enter_scope()
        self.in_function = True
        
        # Check parameters
        param_names = set()
        for param_type, param_name in node.params:
            if param_type not in {'rageint', 'ragefloat', 'ragechar'}:
                self.error(f"Invalid parameter type '{param_type}' in function '{node.name}'")
            
            if param_name in param_names:
                self.error(f"Duplicate parameter name '{param_name}' in function '{node.name}'")
            param_names.add(param_name)
            
            # Define parameter as variable
            self.current_scope.define(param_name, 'variable', param_type)
        
        # Check function body
        for stmt in node.body:
            self.visit(stmt)
        
        self.in_function = False
        self.exit_scope()
    
    def visit_ReturnStmt(self, node: ReturnStmt):
        """Check return statement"""
        if not self.in_function:
            self.error("Return statement outside of function")
        
        if node.value:
            self.visit(node.value)
    
    def visit_LogStmt(self, node: LogStmt):
        """Check log statement"""
        self.visit(node.expression)
    
    def visit_ScanStmt(self, node: ScanStmt):
        """Check scan statement"""
        symbol = self.current_scope.lookup(node.var_name)
        if not symbol:
            self.error(f"Undefined variable '{node.var_name}' in scan statement")
        elif symbol['symbol_type'] != 'variable':
            self.error(f"'{node.var_name}' is not a variable")
    
    def visit_BinaryOp(self, node: BinaryOp) -> str:
        """
        Check binary operation and return result type
        """
        left_type = self.visit(node.left)
        right_type = self.visit(node.right)
        
        # Arithmetic operators
        if node.operator in {'+', '-', '*', '/', '%'}:
            if left_type in {'rageint', 'ragefloat'} and right_type in {'rageint', 'ragefloat'}:
                # If either is fury, result is fury
                if left_type == 'ragefloat' or right_type == 'ragefloat':
                    return 'ragefloat'
                return 'rageint'
            else:
                self.error(f"Invalid types for arithmetic operator '{node.operator}': {left_type}, {right_type}")
                return 'rageint'
        
        # Comparison operators
        elif node.operator in {'==', '!=', '<', '>', '<=', '>='}:
            if left_type in {'rageint', 'ragefloat', 'ragechar'} and right_type in {'rageint', 'ragefloat', 'ragechar'}:
                return 'rageint'  # Boolean result (we use rage for bool)
            else:
                self.error(f"Invalid types for comparison operator '{node.operator}': {left_type}, {right_type}")
                return 'rageint'
        
        # Logical operators
        elif node.operator in {'&&', '||'}:
            # Any type can be used in logical context
            return 'rageint'
        
        return 'rageint'
    
    def visit_UnaryOp(self, node: UnaryOp) -> str:
        """Check unary operation and return result type"""
        operand_type = self.visit(node.operand)
        
        if node.operator == '-':
            if operand_type in {'rageint', 'ragefloat'}:
                return operand_type
            else:
                self.error(f"Invalid type for unary minus: {operand_type}")
                return 'rageint'
        
        elif node.operator == '!':
            # Logical NOT - can apply to any type
            return 'rageint'
        
        return 'rageint'
    
    def visit_NumberLiteral(self, node: NumberLiteral) -> str:
        """Return type of number literal"""
        return 'rageint'
    
    def visit_FloatLiteral(self, node: FloatLiteral) -> str:
        """Return type of float literal"""
        return 'ragefloat'
    
    def visit_CharLiteral(self, node: CharLiteral) -> str:
        """Return type of char literal"""
        return 'ragechar'
    
    def visit_StringLiteral(self, node: StringLiteral) -> str:
        """Return type of string literal"""
        return 'string'
    
    def visit_Identifier(self, node: Identifier) -> str:
        """Check identifier and return its type"""
        symbol = self.current_scope.lookup(node.name)
        if not symbol:
            self.error(f"Undefined identifier '{node.name}'")
            return 'rageint'
        
        if symbol['symbol_type'] != 'variable':
            self.error(f"'{node.name}' is not a variable")
            return 'rageint'
        
        return symbol['data_type']
    
    def visit_FuncCall(self, node: FuncCall) -> str:
        """
        Check function call
        1. Function exists
        2. Argument count matches (simplified - we don't track param count in symbol table)
        """
        symbol = self.current_scope.lookup(node.name)
        if not symbol:
            self.error(f"Undefined function '{node.name}'")
            return 'rageint'
        
        if symbol['symbol_type'] != 'function':
            self.error(f"'{node.name}' is not a function")
            return 'rageint'
        
        # Check arguments
        for arg in node.args:
            self.visit(arg)
        
        # We don't track return types, so assume rage
        return 'rageint'
    
    def types_compatible(self, target_type: str, source_type: str) -> bool:
        """
        Check if source type can be assigned to target type
        Simple rules:
        - Same type is always compatible
        - rage can be assigned to fury
        - chaos can be assigned to rage
        """
        if target_type == source_type:
            return True
        
        if target_type == 'ragefloat' and source_type == 'rageint':
            return True
        
        if target_type == 'rageint' and source_type == 'ragechar':
            return True
        
        return False


# Test semantic analyzer
if __name__ == "__main__":
    from saz_lexer import Lexer
    from saz_parser import Parser
    
    test_code = r"""
\
    ~ Test semantic analysis
    int x = 5;
    float y = 3.14;
    char c = 'A';
    
    ~ Valid assignment
    x = 10;
    y = x;  ~ int to float is OK
    
    ~ Invalid assignment (will generate error)
    ~ x = y;  ~ float to int should error
    
    ~ Function
    fu add(int a, int b) \
        int sum = a + b;
        return sum;
    /
    
    ~ Function call
    int result = add(5, 3);
    
    ~ Control flow
    if (x > 5) \
        log("x is greater");
    /
    
    iterate (int i = 0; i < 10; i = i + 1) \
        log(i);
    /
/
"""
    
    print("="*60)
    print("COMPILING SAZ CODE")
    print("="*60)
    
    # Lexical analysis
    lexer = Lexer(test_code)
    tokens = lexer.tokenize()
    
    # Syntax analysis
    parser = Parser(tokens)
    ast = parser.parse()
    
    # Semantic analysis
    analyzer = SemanticAnalyzer()
    analyzer.analyze(ast)