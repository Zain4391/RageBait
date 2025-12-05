"""
SAZ Language Compiler - Main Driver
Complete compilation pipeline
"""

import sys
import argparse
from pathlib import Path

from saz_lexer import Lexer
from saz_parser import Parser
from saz_semantic import SemanticAnalyzer
from saz_asm_codegen import AssemblyCodeGenerator
from saz_ast import print_ast


class SAZCompiler:
    """Main compiler class orchestrating all phases"""
    
    def __init__(self, verbose=False):
        self.verbose = verbose
        self.source_code = ""
        self.tokens = []
        self.ast = None
        self.assembly_code = ""
    
    def compile_file(self, input_file: str, output_file: str = None):
        """Compile a RageBait source file to Assembly"""
        
        # Read source file
        try:
            with open(input_file, 'r') as f:
                self.source_code = f.read()
        except FileNotFoundError:
            print(f"Error: File '{input_file}' not found")
            return False
        except Exception as e:
            print(f"Error reading file: {e}")
            return False
        
        # Compile
        success = self.compile(self.source_code)
        
        if success:
            # Determine output file name
            if output_file is None:
                input_path = Path(input_file)
                output_file = input_path.stem + ".asm"
            
            # Write output
            try:
                with open(output_file, 'w') as f:
                    f.write(self.assembly_code)
                print(f"\n✓ Compilation successful!")
                print(f"✓ Assembly output written to: {output_file}")
                return True
            except Exception as e:
                print(f"Error writing output file: {e}")
                return False
        
        return False
    
    def compile(self, source_code: str) -> bool:
        """
        Main compilation pipeline
        Returns True if compilation successful, False otherwise
        """
        
        print("="*70)
        print("RAGEBAIT COMPILER - Starting Compilation")
        print("="*70)
        
        # Phase 1: Lexical Analysis
        print("\n[Phase 1] Lexical Analysis...")
        try:
            lexer = Lexer(source_code)
            self.tokens = lexer.tokenize()
            print(f"✓ Lexical analysis complete: {len(self.tokens)} tokens generated")
            
            if self.verbose:
                lexer.print_tokens()
        
        except SyntaxError as e:
            print(f"✗ Lexical Error: {e}")
            return False
        except Exception as e:
            print(f"✗ Unexpected error in lexical analysis: {e}")
            return False
        
        # Phase 2: Syntax Analysis
        print("\n[Phase 2] Syntax Analysis (Parsing)...")
        try:
            parser = Parser(self.tokens)
            self.ast = parser.parse()
            print("✓ Syntax analysis complete: AST generated")
            
            if self.verbose:
                print("\nAbstract Syntax Tree:")
                print("-" * 70)
                print_ast(self.ast)
        
        except SyntaxError as e:
            print(f"✗ Syntax Error: {e}")
            return False
        except Exception as e:
            print(f"✗ Unexpected error in syntax analysis: {e}")
            return False
        
        # Phase 3: Semantic Analysis
        print("\n[Phase 3] Semantic Analysis...")
        try:
            analyzer = SemanticAnalyzer()
            if not analyzer.analyze(self.ast):
                print("✗ Semantic analysis failed")
                return False
            print("✓ Semantic analysis complete: No errors found")
        
        except Exception as e:
            print(f"✗ Unexpected error in semantic analysis: {e}")
            return False
        
        # Phase 4 (Optional): Intermediate Representation - Removed for assembly
        
        # Phase 5: Code Generation
        print("\n[Phase 5] Code Generation (Target: x86-64 Assembly)...")
        try:
            asm_gen = AssemblyCodeGenerator()
            self.assembly_code = asm_gen.generate(self.ast)
            print("✓ Code generation complete")
            
            if self.verbose:
                print("\nGenerated Assembly Code:")
                print("-" * 70)
                print(self.assembly_code)
                print("-" * 70)
        
        except Exception as e:
            print(f"✗ Error in code generation: {e}")
            return False
        
        print("\n" + "="*70)
        print("✓ COMPILATION SUCCESSFUL")
        print("="*70)
        
        return True
    
    def run_output(self, output_file: str):
        """Execute the generated Python code"""
        try:
            print(f"\n{'='*70}")
            print(f"Executing generated code: {output_file}")
            print('='*70)
            
            import subprocess
            result = subprocess.run(['python3', output_file], 
                                  capture_output=False, 
                                  text=True)
            
            print('='*70)
            return result.returncode == 0
        
        except Exception as e:
            print(f"Error executing code: {e}")
            return False


def main():
    """Main entry point for SAZ compiler"""
    
    parser = argparse.ArgumentParser(
        description='RageBait Language Compiler - Compiles RageBait code to x86-64 Assembly',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  saz_compiler.py program.saz              # Compile to program.asm
  saz_compiler.py program.saz -o out.asm   # Compile to out.asm
  saz_compiler.py program.saz -v           # Verbose output
        """
    )
    
    parser.add_argument('input_file', 
                       help='RageBait source file to compile')
    
    parser.add_argument('-o', '--output', 
                       help='Output assembly file (default: input_name.asm)')
    
    parser.add_argument('-v', '--verbose', 
                       action='store_true',
                       help='Verbose output (show tokens, AST, assembly)')
    
    args = parser.parse_args()
    
    # Create compiler
    compiler = SAZCompiler(verbose=args.verbose)
    
    # Compile
    success = compiler.compile_file(args.input_file, args.output)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()