"""
RageBait Language Compiler - Assembly Code Generator
Generates x86-64 Assembly (NASM syntax) from AST
"""

from saz_ast import *
from typing import List, Dict


class AssemblyCodeGenerator:
    """Generates x86-64 assembly code from RageBait AST"""
    
    def __init__(self):
        self.code: List[str] = []
        self.data_section: List[str] = []
        self.bss_section: List[str] = []
        self.label_counter = 0
        self.string_counter = 0
        self.var_offsets: Dict[str, int] = {}  # Variable name -> stack offset
        self.current_offset = 0
        self.strings: Dict[str, str] = {}  # String value -> label
        
    def new_label(self, prefix="L") -> str:
        """Generate a new unique label"""
        label = f"{prefix}{self.label_counter}"
        self.label_counter += 1
        return label
    
    def new_string_label(self, string_value: str) -> str:
        """Get or create a label for a string constant"""
        if string_value in self.strings:
            return self.strings[string_value]
        
        label = f"str_{self.string_counter}"
        self.string_counter += 1
        self.strings[string_value] = label
        self.data_section.append(f"    {label} db '{string_value}', 0")
        return label
    
    def emit(self, code: str, indent=1):
        """Emit a line of assembly code"""
        if indent > 0:
            self.code.append("    " * indent + code)
        else:
            self.code.append(code)
    
    def emit_comment(self, comment: str):
        """Emit a comment"""
        self.code.append(f"    ; {comment}")
    
    def generate(self, node: ASTNode) -> str:
        """
        Main entry point for code generation
        Returns the complete assembly code as a string
        """
        self.code = []
        self.data_section = []
        self.bss_section = []
        
        # Add standard data section items (for Linux syscalls, no C library)
        self.data_section.append("section .data")
        self.data_section.append("    newline db 10, 0           ; Newline character")
        
        # Generate code
        self.emit("section .text", 0)
        self.emit("global _start", 0)
        self.emit("", 0)
        
        self.visit(node)
        
        # Add print_string helper function (uses syscall, not printf)
        self.emit("", 0)
        self.emit("; Helper function: print string", 0)
        self.emit("print_string:", 0)
        self.emit("push rbp")
        self.emit("mov rbp, rsp")
        self.emit("mov rsi, rdi        ; String address in rsi")
        self.emit("; Calculate string length")
        self.emit("xor rdx, rdx        ; Length counter")
        self.emit(".len_loop:", 0)
        self.emit("cmp byte [rsi+rdx], 0")
        self.emit("je .len_done")
        self.emit("inc rdx")
        self.emit("jmp .len_loop")
        self.emit(".len_done:", 0)
        self.emit("mov rax, 1          ; sys_write")
        self.emit("mov rdi, 1          ; stdout")
        self.emit("mov rsi, [rbp+16]   ; String address")
        self.emit("syscall")
        self.emit("pop rbp")
        self.emit("ret")
        
        # Add print_int helper function (uses syscall, not printf)
        self.emit("", 0)
        self.emit("; Helper function: print integer", 0)
        self.emit("print_int:", 0)
        self.emit("push rbp")
        self.emit("mov rbp, rsp")
        self.emit("sub rsp, 32         ; Space for string conversion")
        self.emit("mov rax, rdi        ; Number to print")
        self.emit("lea rsi, [rbp-1]    ; End of buffer")
        self.emit("mov byte [rsi], 10  ; Newline")
        self.emit("dec rsi")
        self.emit("mov rbx, 10         ; Divisor")
        self.emit(".convert_loop:", 0)
        self.emit("xor rdx, rdx")
        self.emit("div rbx")
        self.emit("add dl, '0'         ; Convert to ASCII")
        self.emit("mov [rsi], dl")
        self.emit("dec rsi")
        self.emit("test rax, rax")
        self.emit("jnz .convert_loop")
        self.emit("inc rsi             ; Point to first digit")
        self.emit("; Print the string")
        self.emit("mov rax, 1          ; sys_write")
        self.emit("mov rdi, 1          ; stdout")
        self.emit("lea rdx, [rbp-1]")
        self.emit("sub rdx, rsi")
        self.emit("inc rdx             ; Include newline")
        self.emit("syscall")
        self.emit("add rsp, 32")
        self.emit("pop rbp")
        self.emit("ret")
        
        # Combine all sections
        result = []
        result.extend(self.data_section)
        result.append("")
        if self.bss_section:
            result.extend(self.bss_section)
            result.append("")
        result.extend(self.code)
        
        return "\n".join(result)
    
    def visit(self, node: ASTNode):
        """Dispatch to appropriate visit method"""
        method_name = f'visit_{node.__class__.__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)
    
    def generic_visit(self, node: ASTNode):
        """Default visitor"""
        pass
    
    def visit_Program(self, node: Program):
        """Generate code for entire program"""
        self.emit("_start:", 0)
        self.emit("push rbp")
        self.emit("mov rbp, rsp")
        self.emit_comment("RageBait program starts here")
        
        for stmt in node.statements:
            self.visit(stmt)
        
        self.emit_comment("Exit program")
        self.emit("mov rax, 60      ; sys_exit")
        self.emit("xor rdi, rdi     ; exit code 0")
        self.emit("syscall")
    
    def visit_VarDecl(self, node: VarDecl):
        """
        Generate variable declaration
        Allocate space on stack (only if not already allocated)
        """
        self.emit_comment(f"Declare variable: {node.var_type} {node.name}")
        
        # Check if variable already has stack space allocated
        if node.name not in self.var_offsets:
            # Allocate stack space (8 bytes for all types)
            self.current_offset += 8
            self.var_offsets[node.name] = self.current_offset
        
        # Initialize or reinitialize the variable
        if node.init_value:
            # Evaluate initialization expression
            self.visit(node.init_value)
            # Result is in rax, store to variable
            self.emit(f"mov qword [rbp-{self.var_offsets[node.name]}], rax")
        else:
            # Initialize to 0
            self.emit(f"mov qword [rbp-{self.var_offsets[node.name]}], 0")
    
    def visit_Assignment(self, node: Assignment):
        """Generate assignment"""
        self.emit_comment(f"Assignment: {node.name}")
        self.visit(node.value)
        if node.name in self.var_offsets:
            self.emit(f"mov qword [rbp-{self.var_offsets[node.name]}], rax")
        else:
            self.emit_comment(f"ERROR: Undefined variable {node.name}")
    
    def visit_IfStmt(self, node: IfStmt):
        """Generate if statement"""
        else_label = self.new_label("else")
        end_label = self.new_label("endif")
        
        self.emit_comment("If statement")
        self.visit(node.condition)
        self.emit("cmp rax, 0")
        
        if node.else_block:
            self.emit(f"je {else_label}")
        else:
            self.emit(f"je {end_label}")
        
        # Then block
        for stmt in node.then_block:
            self.visit(stmt)
        
        if node.else_block:
            self.emit(f"jmp {end_label}")
            self.emit(f"{else_label}:", 0)
            for stmt in node.else_block:
                self.visit(stmt)
        
        self.emit(f"{end_label}:", 0)
    
    def visit_ForStmt(self, node: ForStmt):
        """Generate loop (doomloop)"""
        loop_start = self.new_label("loop_start")
        loop_end = self.new_label("loop_end")
        
        self.emit_comment("Doomloop")
        
        # Initialization
        if node.init:
            self.visit(node.init)
        
        self.emit(f"{loop_start}:", 0)
        
        # Condition
        if node.condition:
            self.visit(node.condition)
            self.emit("cmp rax, 0")
            self.emit(f"je {loop_end}")
        
        # Body
        for stmt in node.body:
            self.visit(stmt)
        
        # Update
        if node.update:
            self.visit(node.update)
        
        self.emit(f"jmp {loop_start}")
        self.emit(f"{loop_end}:", 0)
    
    def visit_FuncDecl(self, node: FuncDecl):
        """Generate function - simplified version"""
        self.emit_comment(f"Function: {node.name}")
        self.emit(f"{node.name}:", 0)
        self.emit("push rbp")
        self.emit("mov rbp, rsp")
        
        # Function body
        for stmt in node.body:
            self.visit(stmt)
        
        self.emit("pop rbp")
        self.emit("ret")
    
    def visit_ReturnStmt(self, node: ReturnStmt):
        """Generate return statement"""
        if node.value:
            self.visit(node.value)
        self.emit("pop rbp")
        self.emit("ret")
    
    def visit_LogStmt(self, node: LogStmt):
        """Generate output statement using syscalls (no C library)"""
        self.emit_comment("Expose (print)")
        
        # Determine type and call appropriate helper
        if isinstance(node.expression, StringLiteral):
            str_label = self.new_string_label(node.expression.value)
            # Print string using syscall
            self.emit("mov rax, 1          ; sys_write")
            self.emit("mov rdi, 1          ; stdout")
            self.emit(f"lea rsi, [rel {str_label}]")
            # Calculate length
            self.emit("xor rdx, rdx")
            self.emit(f".strlen_{str_label}:", 0)
            self.emit(f"cmp byte [rel {str_label}+rdx], 0")
            self.emit(f"je .strlen_done_{str_label}")
            self.emit("inc rdx")
            self.emit(f"jmp .strlen_{str_label}")
            self.emit(f".strlen_done_{str_label}:", 0)
            self.emit("syscall")
            # Print newline
            self.emit("mov rax, 1")
            self.emit("mov rdi, 1")
            self.emit("lea rsi, [rel newline]")
            self.emit("mov rdx, 1")
            self.emit("syscall")
        else:
            # Print integer
            self.visit(node.expression)
            self.emit("mov rdi, rax        ; Number to print")
            self.emit("call print_int")
    
    def visit_ScanStmt(self, node: ScanStmt):
        """Generate input statement using syscalls"""
        self.emit_comment(f"Probe (scan) into {node.var_name}")
        if node.var_name in self.var_offsets:
            # Read from stdin using syscall
            self.emit("mov rax, 0          ; sys_read")
            self.emit("mov rdi, 0          ; stdin")
            self.emit(f"lea rsi, [rbp-{self.var_offsets[node.var_name]}]")
            self.emit("mov rdx, 8          ; Read 8 bytes")
            self.emit("syscall")
            self.emit_comment("Note: Input is read as string, conversion needed")
    
    def visit_BinaryOp(self, node: BinaryOp) -> str:
        """Generate binary operation"""
        self.emit_comment(f"Binary op: {node.operator}")
        
        # Evaluate left operand
        self.visit(node.left)
        self.emit("push rax")
        
        # Evaluate right operand
        self.visit(node.right)
        self.emit("mov rbx, rax")
        self.emit("pop rax")
        
        # Perform operation
        if node.operator == '+':
            self.emit("add rax, rbx")
        elif node.operator == '-':
            self.emit("sub rax, rbx")
        elif node.operator == '*':
            self.emit("imul rax, rbx")
        elif node.operator == '/':
            self.emit("xor rdx, rdx")
            self.emit("idiv rbx")
        elif node.operator == '%':
            self.emit("xor rdx, rdx")
            self.emit("idiv rbx")
            self.emit("mov rax, rdx")
        elif node.operator == '==':
            self.emit("cmp rax, rbx")
            self.emit("sete al")
            self.emit("movzx rax, al")
        elif node.operator == '!=':
            self.emit("cmp rax, rbx")
            self.emit("setne al")
            self.emit("movzx rax, al")
        elif node.operator == '<':
            self.emit("cmp rax, rbx")
            self.emit("setl al")
            self.emit("movzx rax, al")
        elif node.operator == '>':
            self.emit("cmp rax, rbx")
            self.emit("setg al")
            self.emit("movzx rax, al")
        elif node.operator == '<=':
            self.emit("cmp rax, rbx")
            self.emit("setle al")
            self.emit("movzx rax, al")
        elif node.operator == '>=':
            self.emit("cmp rax, rbx")
            self.emit("setge al")
            self.emit("movzx rax, al")
        elif node.operator == '&&':
            self.emit("and rax, rbx")
        elif node.operator == '||':
            self.emit("or rax, rbx")
    
    def visit_UnaryOp(self, node: UnaryOp):
        """Generate unary operation"""
        self.visit(node.operand)
        
        if node.operator == '-':
            self.emit("neg rax")
        elif node.operator == '!':
            self.emit("cmp rax, 0")
            self.emit("sete al")
            self.emit("movzx rax, al")
    
    def visit_NumberLiteral(self, node: NumberLiteral):
        """Generate number literal"""
        self.emit(f"mov rax, {node.value}")
    
    def visit_FloatLiteral(self, node: FloatLiteral):
        """Generate float literal - simplified as integer for now"""
        self.emit(f"mov rax, {int(node.value)}")
        self.emit_comment(f"Original float: {node.value}")
    
    def visit_CharLiteral(self, node: CharLiteral):
        """Generate char literal"""
        self.emit(f"mov rax, {ord(node.value)}")
    
    def visit_StringLiteral(self, node: StringLiteral):
        """Generate string literal"""
        str_label = self.new_string_label(node.value)
        self.emit(f"lea rax, [rel {str_label}]")
    
    def visit_Identifier(self, node: Identifier):
        """Generate identifier reference"""
        if node.name in self.var_offsets:
            self.emit(f"mov rax, qword [rbp-{self.var_offsets[node.name]}]")
        else:
            self.emit_comment(f"ERROR: Undefined variable {node.name}")
            self.emit("mov rax, 0")
    
    def visit_FuncCall(self, node: FuncCall):
        """Generate function call"""
        self.emit_comment(f"Call function: {node.name}")
        # Simplified - just call the function
        self.emit(f"call {node.name}")
    
    def visit_Comment(self, node: Comment):
        """Generate comment"""
        self.emit_comment(node.text)


# Test assembly generation
if __name__ == "__main__":
    from saz_lexer import Lexer
    from saz_parser import Parser
    
    test_code = r"""
\
    ~ Simple test
    rageint x = 10;
    rageint y = 20;
    rageint sum = x + y;
    expose(sum);
/
"""
    
    print("Generating Assembly Code...")
    lexer = Lexer(test_code)
    tokens = lexer.tokenize()
    
    parser = Parser(tokens)
    ast = parser.parse()
    
    asm_gen = AssemblyCodeGenerator()
    asm_code = asm_gen.generate(ast)
    
    print("\n" + "="*60)
    print("GENERATED ASSEMBLY CODE")
    print("="*60)
    print(asm_code)