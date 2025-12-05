"""
SAZ Language Compiler - Abstract Syntax Tree (AST) Node Definitions
"""

from dataclasses import dataclass
from typing import List, Optional, Any
from abc import ABC, abstractmethod


class ASTNode(ABC):
    """Base class for all AST nodes"""
    @abstractmethod
    def __repr__(self):
        pass


# Program Structure
@dataclass
class Program(ASTNode):
    statements: List[ASTNode]
    
    def __repr__(self):
        return f"Program({len(self.statements)} statements)"


# Statements
@dataclass
class VarDecl(ASTNode):
    var_type: str  # 'int', 'float', 'char'
    name: str
    init_value: Optional['Expression'] = None
    
    def __repr__(self):
        init = f" = {self.init_value}" if self.init_value else ""
        return f"VarDecl({self.var_type} {self.name}{init})"


@dataclass
class Assignment(ASTNode):
    name: str
    value: 'Expression'
    
    def __repr__(self):
        return f"Assignment({self.name} = {self.value})"


@dataclass
class IfStmt(ASTNode):
    condition: 'Expression'
    then_block: List[ASTNode]
    else_block: Optional[List[ASTNode]] = None
    
    def __repr__(self):
        else_part = f" else {len(self.else_block)}" if self.else_block else ""
        return f"IfStmt(if {self.condition} then {len(self.then_block)}{else_part})"


@dataclass
class ForStmt(ASTNode):
    init: Optional[ASTNode]  # Can be VarDecl or Assignment
    condition: Optional['Expression']
    update: Optional[ASTNode]  # Assignment
    body: List[ASTNode]
    
    def __repr__(self):
        return f"ForStmt(init={self.init}, cond={self.condition}, update={self.update})"


@dataclass
class FuncDecl(ASTNode):
    name: str
    params: List[tuple]  # List of (type, name) tuples
    body: List[ASTNode]
    
    def __repr__(self):
        params_str = ", ".join([f"{t} {n}" for t, n in self.params])
        return f"FuncDecl({self.name}({params_str}))"


@dataclass
class ReturnStmt(ASTNode):
    value: Optional['Expression'] = None
    
    def __repr__(self):
        val = f" {self.value}" if self.value else ""
        return f"ReturnStmt({val})"


@dataclass
class LogStmt(ASTNode):
    expression: 'Expression'
    
    def __repr__(self):
        return f"LogStmt({self.expression})"


@dataclass
class ScanStmt(ASTNode):
    var_name: str
    
    def __repr__(self):
        return f"ScanStmt({self.var_name})"


@dataclass
class Comment(ASTNode):
    text: str
    
    def __repr__(self):
        return f"Comment('{self.text}')"


# Expressions
class Expression(ASTNode):
    """Base class for all expressions"""
    pass


@dataclass
class BinaryOp(Expression):
    left: Expression
    operator: str  # +, -, *, /, %, ==, !=, <, >, <=, >=, &&, ||
    right: Expression
    
    def __repr__(self):
        return f"BinaryOp({self.left} {self.operator} {self.right})"


@dataclass
class UnaryOp(Expression):
    operator: str  # -, !
    operand: Expression
    
    def __repr__(self):
        return f"UnaryOp({self.operator}{self.operand})"


@dataclass
class NumberLiteral(Expression):
    value: int
    
    def __repr__(self):
        return f"NumberLiteral({self.value})"


@dataclass
class FloatLiteral(Expression):
    value: float
    
    def __repr__(self):
        return f"FloatLiteral({self.value})"


@dataclass
class CharLiteral(Expression):
    value: str
    
    def __repr__(self):
        return f"CharLiteral('{self.value}')"


@dataclass
class StringLiteral(Expression):
    value: str
    
    def __repr__(self):
        return f"StringLiteral(\"{self.value}\")"


@dataclass
class Identifier(Expression):
    name: str
    
    def __repr__(self):
        return f"Identifier({self.name})"


@dataclass
class FuncCall(Expression):
    name: str
    args: List[Expression]
    
    def __repr__(self):
        args_str = ", ".join([str(arg) for arg in self.args])
        return f"FuncCall({self.name}({args_str}))"


# Utility function to print AST
def print_ast(node: ASTNode, indent: int = 0):
    """Pretty print AST with indentation"""
    prefix = "  " * indent
    
    if isinstance(node, Program):
        print(f"{prefix}Program:")
        for stmt in node.statements:
            print_ast(stmt, indent + 1)
    
    elif isinstance(node, VarDecl):
        init = f" = {node.init_value}" if node.init_value else ""
        print(f"{prefix}VarDecl: {node.var_type} {node.name}{init}")
        if node.init_value:
            print_ast(node.init_value, indent + 1)
    
    elif isinstance(node, Assignment):
        print(f"{prefix}Assignment: {node.name} =")
        print_ast(node.value, indent + 1)
    
    elif isinstance(node, IfStmt):
        print(f"{prefix}IfStmt:")
        print(f"{prefix}  Condition:")
        print_ast(node.condition, indent + 2)
        print(f"{prefix}  Then:")
        for stmt in node.then_block:
            print_ast(stmt, indent + 2)
        if node.else_block:
            print(f"{prefix}  Else:")
            for stmt in node.else_block:
                print_ast(stmt, indent + 2)
    
    elif isinstance(node, ForStmt):
        print(f"{prefix}ForStmt:")
        if node.init:
            print(f"{prefix}  Init:")
            print_ast(node.init, indent + 2)
        if node.condition:
            print(f"{prefix}  Condition:")
            print_ast(node.condition, indent + 2)
        if node.update:
            print(f"{prefix}  Update:")
            print_ast(node.update, indent + 2)
        print(f"{prefix}  Body:")
        for stmt in node.body:
            print_ast(stmt, indent + 2)
    
    elif isinstance(node, FuncDecl):
        params_str = ", ".join([f"{t} {n}" for t, n in node.params])
        print(f"{prefix}FuncDecl: {node.name}({params_str})")
        for stmt in node.body:
            print_ast(stmt, indent + 1)
    
    elif isinstance(node, ReturnStmt):
        print(f"{prefix}ReturnStmt:")
        if node.value:
            print_ast(node.value, indent + 1)
    
    elif isinstance(node, LogStmt):
        print(f"{prefix}LogStmt:")
        print_ast(node.expression, indent + 1)
    
    elif isinstance(node, ScanStmt):
        print(f"{prefix}ScanStmt: {node.var_name}")
    
    elif isinstance(node, BinaryOp):
        print(f"{prefix}BinaryOp: {node.operator}")
        print_ast(node.left, indent + 1)
        print_ast(node.right, indent + 1)
    
    elif isinstance(node, UnaryOp):
        print(f"{prefix}UnaryOp: {node.operator}")
        print_ast(node.operand, indent + 1)
    
    elif isinstance(node, NumberLiteral):
        print(f"{prefix}NumberLiteral: {node.value}")
    
    elif isinstance(node, FloatLiteral):
        print(f"{prefix}FloatLiteral: {node.value}")
    
    elif isinstance(node, CharLiteral):
        print(f"{prefix}CharLiteral: '{node.value}'")
    
    elif isinstance(node, StringLiteral):
        print(f"{prefix}StringLiteral: \"{node.value}\"")
    
    elif isinstance(node, Identifier):
        print(f"{prefix}Identifier: {node.name}")
    
    elif isinstance(node, FuncCall):
        print(f"{prefix}FuncCall: {node.name}")
        for arg in node.args:
            print_ast(arg, indent + 1)
    
    elif isinstance(node, Comment):
        print(f"{prefix}Comment: {node.text}")
    
    else:
        print(f"{prefix}{node}")