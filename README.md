# 🔥 RageBait Programming Language - FINAL VERSION

**The MOST INTENSE language that compiles to ASSEMBLY!**

## 🎯 ULTIMATE Keywords

| Keyword | Type | Meaning | Example |
|---------|------|---------|---------|
| `rageint` | Type | Integer | `rageint x = 10;` |
| `ragefloat` | Type | Float | `ragefloat pi = 3.14;` |
| `ragechar` | Type | Character | `ragechar c = 'A';` |
| `summon` | Function | Declare function | `summon func() \ /` |
| `trigger` | Control | If statement | `trigger (x>5) \ /` |
| `drama` | Control | Else statement | `drama \ /` |
| `doomloop` | Control | Loop | `doomloop (;;) \ /` |
| `blast` | Function | Return | `blast value;` |
| `expose` | I/O | Output | `expose("text");` |
| `probe` | I/O | Input | `probe(var);` |
| `~` | Comment | Single-line | `~ comment` |
| `~~` | Comment | Multi-line | `~~ comment ~~` |
| `\` | Block | Start | Start of code block |
| `/` | Block | End | End of code block |

## 🚀 Quick Example

```ragebait
\
    ~ RageBait program
    rageint fury_level = 100;
    
    summon amplify_rage(rageint base) \
        blast base * 2;
    /
    
    rageint amplified = amplify_rage(fury_level);
    
    trigger (amplified > 150) \
        expose("MAXIMUM RAGE ACHIEVED!");
    / drama \
        expose("Rage level insufficient");
    /
    
    doomloop (rageint i = 0; i < 10; i = i + 1) \
        expose(i);
    /
/
```

## 💥 What Makes RageBait ULTIMATE?

### 1. **Compiles to Assembly** ⚡
Not Python. Not C. **PURE x86-64 ASSEMBLY CODE!**

### 2. **Rage-Themed Keywords** 🔥
Every keyword screams intensity:
- **rageint** - Integers fueled by rage
- **summon** - Summon functions from the void
- **trigger** - Conditions that trigger reactions
- **drama** - Because there's always drama
- **doomloop** - Loops that spiral into doom
- **blast** - Blast your return values
- **expose** - Expose your data to the world
- **probe** - Probe into user inputs

### 3. **Block Delimiters** 💣
`\` starts the chaos, `/` ends it!

## 📖 Complete Language Reference

### Data Types

**rageint** - Integers (rage-powered)
```ragebait
rageint anger = 100;
rageint count = 0;
```

**ragefloat** - Floating-point (measured fury)
```ragebait
ragefloat intensity = 98.6;
ragefloat pi = 3.14159;
```

**ragechar** - Characters (chaotic symbols)
```ragebait
ragechar symbol = '!';
ragechar grade = 'F';
```

### Functions (SUMMONED)

```ragebait
summon function_name(rageint param1, ragefloat param2) \
    ~ Function body
    blast result;
/
```

Example:
```ragebait
summon calculate_fury(rageint base, rageint multiplier) \
    rageint total = base * multiplier;
    blast total;
/

rageint my_fury = calculate_fury(10, 5);
```

### Conditionals (TRIGGERED)

**trigger/drama** - The explosive if/else
```ragebait
trigger (condition) \
    expose("Condition triggered!");
/ drama \
    expose("Drama ensues");
/
```

Nested triggers:
```ragebait
trigger (x > 10) \
    trigger (y > 5) \
        expose("DOUBLE TRIGGER!");
    / drama \
        expose("Single trigger");
    /
/ drama \
    expose("No trigger");
/
```

### Loops (DOOMLOOP)

**doomloop** - Loop into doom!
```ragebait
doomloop (rageint i = 0; i < 10; i = i + 1) \
    expose(i);
/
```

Infinite doom (use with EXTREME caution!):
```ragebait
doomloop (rageint i = 0; i < 999999; i = i + 1) \
    expose("ENDLESS DOOM!");
/
```

### I/O Operations

**expose** - Expose output to the world
```ragebait
expose("THIS IS RAGEBAIT!");
expose(variable_name);
```

**probe** - Probe for input
```ragebait
rageint user_input;
probe(user_input);
expose("You entered:");
expose(user_input);
```

### Comments

**Single-line** - Quick rage notes
```ragebait
~ This is a single-line comment
rageint x = 5;  ~ Inline comment
```

**Multi-line** - Extended rants
```ragebait
~~ This is a multi-line comment
   spanning multiple lines
   for longer explanations ~~
```

## 🏗️ Compiler Architecture

RageBait compiles through 5 phases:

1. **Lexical Analysis** - Tokenize the rage
2. **Syntax Analysis** - Parse the chaos
3. **Semantic Analysis** - Validate the fury
4. **~~IR Generation~~** - Skipped for direct assembly
5. **Assembly Generation** - Generate x86-64 assembly

### Generated Assembly Features:
- ✅ x86-64 NASM syntax
- ✅ Stack-based variable management
- ✅ Printf/scanf for I/O
- ✅ Function calls
- ✅ Control flow (jumps, branches)
- ✅ Arithmetic operations

## 💻 Compiler Usage

### Compile RageBait to Assembly
```bash
python3 saz_compiler.py program.saz
```
**Output:** `program.asm`

### With Custom Output Name
```bash
python3 saz_compiler.py program.saz -o mycode.asm
```

### Verbose Mode (See Everything)
```bash
python3 saz_compiler.py program.saz -v
```

### Assemble and Link (Optional)
```bash
# Assemble with NASM
nasm -f elf64 program.asm -o program.o

# Link
gcc program.o -o program -no-pie

# Run
./program
```

## 📊 Example Programs

### Example 1: Basic Arithmetic

```ragebait
\
    ~ Arithmetic operations
    rageint x = 15;
    rageint y = 25;
    
    summon add(rageint a, rageint b) \
        blast a + b;
    /
    
    rageint sum = add(x, y);
    expose(sum);
/
```

### Example 2: Triggers and Drama

```ragebait
\
    rageint score = 85;
    
    trigger (score >= 90) \
        expose("Grade: A");
    / drama \
        trigger (score >= 80) \
            expose("Grade: B");
        / drama \
            expose("Grade: C");
        /
    /
/
```

### Example 3: The Doomloop

```ragebait
\
    rageint factorial = 1;
    
    doomloop (rageint n = 1; n <= 5; n = n + 1) \
        factorial = factorial * n;
    /
    
    expose("5! =");
    expose(factorial);
/
```

## 🎯 Type System

### Type Compatibility
- `rageint` ← `rageint` ✅
- `ragefloat` ← `ragefloat` ✅
- `ragefloat` ← `rageint` ✅ (widening)
- `rageint` ← `ragechar` ✅ (char to int)
- `rageint` ← `ragefloat` ❌ (precision loss)

## 🔧 Operators

### Arithmetic
```ragebait
a + b   ~ Addition
a - b   ~ Subtraction
a * b   ~ Multiplication
a / b   ~ Division
a % b   ~ Modulo
```

### Comparison
```ragebait
a == b  ~ Equal
a != b  ~ Not equal
a < b   ~ Less than
a > b   ~ Greater than
a <= b  ~ Less or equal
a >= b  ~ Greater or equal
```

### Logical
```ragebait
cond1 && cond2   ~ AND
cond1 || cond2   ~ OR
!condition       ~ NOT
```

## 📦 What You Get

- ✅ Complete lexer with rage keywords
- ✅ Recursive descent parser
- ✅ Full semantic analysis
- ✅ Symbol table management
- ✅ x86-64 assembly code generator
- ✅ Comprehensive error handling
- ✅ Two working test programs
- ✅ Complete documentation

## 🎓 Educational Value

RageBait demonstrates:
- Lexical analysis with themed tokens
- Context-free grammar design
- Parser implementation
- AST construction
- Symbol tables and scoping
- Type systems
- **Direct assembly code generation**
- Complete compilation pipeline

## 🏆 Why RageBait is ULTIMATE

1. **🔥 Memorable Keywords** - You'll never forget `trigger` vs `if`
2. **💪 Compiles to Assembly** - Real machine code!
3. **🎮 Intense** - Every keyword screams power
4. **📚 Educational** - Learn compilation to assembly
5. **🌟 Unique** - Nothing else like it

## 📄 Files Included

- `saz_compiler.py` - Main compiler
- `saz_lexer.py` - Lexical analyzer
- `saz_parser.py` - Parser
- `saz_ast.py` - AST definitions
- `saz_semantic.py` - Semantic analyzer
- `saz_asm_codegen.py` - Assembly generator
- `saz_grammar.txt` - Formal grammar
- `test1.saz` - Test program 1
- `test2.saz` - Test program 2

## 🚀 Quick Reference

```ragebait
\
    ~ Variables
    rageint count = 0;
    ragefloat pi = 3.14;
    ragechar letter = 'A';
    
    ~ Functions
    summon my_function(rageint x) \
        blast x * 2;
    /
    
    ~ Conditionals
    trigger (x > 5) \
        expose("BIG!");
    / drama \
        expose("small");
    /
    
    ~ Loops
    doomloop (rageint i = 0; i < 10; i = i + 1) \
        expose(i);
    /
    
    ~ I/O
    expose("Output");
    probe(input_var);
/
```

---

**RageBait**: Where RAGE meets ASSEMBLY! 🔥💥⚡

*Compiled with FURY, executed at MACHINE SPEED!*