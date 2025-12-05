# 🔥 RageBait Keyword Reference

## Complete Keyword Mapping

### Data Types

| RageBait | Traditional | Description |
|----------|-------------|-------------|
| `rage` | `int` | Integer values - for counting fury |
| `fury` | `float` | Floating-point values - measured fury |
| `chaos` | `char` | Single character - pure chaos |

**Examples:**
```ragebait
rage anger_level = 100;
fury temperature = 98.6;
chaos symbol = '!';
```

---

### Control Flow

| RageBait | Traditional | Description |
|----------|-------------|-------------|
| `explode` | `if` | Conditional statement - condition explodes |
| `calm` | `else` | Alternative path - surprisingly calm |
| `spiral` | `for`/`while` | Loop - spirals out of control |

**Examples:**
```ragebait
explode (x > 10) \
    scream("BIG NUMBER!");
/ calm \
    scream("Small number");
/

spiral (rage i = 0; i < 10; i = i + 1) \
    scream(i);
/
```

---

### Functions

| RageBait | Traditional | Description |
|----------|-------------|-------------|
| `unleash` | `function`/`def` | Function declaration - unleash power |
| `exhaust` | `return` | Return statement - exhaust the result |

**Examples:**
```ragebait
unleash calculate(rage x, rage y) \
    rage result = x + y;
    exhaust result;
/
```

---

### Input/Output

| RageBait | Traditional | Description |
|----------|-------------|-------------|
| `scream` | `print`/`log` | Output - scream to the world |
| `absorb` | `input`/`scan` | Input - absorb data |

**Examples:**
```ragebait
scream("HELLO WORLD!");
scream(variable_name);

rage user_input;
absorb(user_input);
```

---

### Comments

| RageBait | Traditional | Description |
|----------|-------------|-------------|
| `~` | `//` or `#` | Single-line comment |
| `~~` ... `~~` | `/* */` | Multi-line comment |

**Examples:**
```ragebait
~ This is a single-line comment

~~ This is a
   multi-line
   comment ~~
```

---

### Delimiters

| RageBait | Traditional | Description |
|----------|-------------|-------------|
| `\` | `{` | Block start |
| `/` | `}` | Block end |

**Examples:**
```ragebait
\
    ~ Program code here
/

explode (condition) \
    ~ Then block
/ calm \
    ~ Else block
/
```

---

### Operators

#### Arithmetic
| Operator | Meaning |
|----------|---------|
| `+` | Addition |
| `-` | Subtraction |
| `*` | Multiplication |
| `/` | Division |
| `%` | Modulo |

#### Comparison
| Operator | Meaning |
|----------|---------|
| `==` | Equal to |
| `!=` | Not equal to |
| `<` | Less than |
| `>` | Greater than |
| `<=` | Less than or equal |
| `>=` | Greater than or equal |

#### Logical
| Operator | Meaning |
|----------|---------|
| `&&` | AND |
| `||` | OR |
| `!` | NOT |

#### Assignment
| Operator | Meaning |
|----------|---------|
| `=` | Assignment |

---

## Keyword Etymology (Why These Names?)

### **rage** (int)
Integers are the foundation of computational fury - counting, measuring, accumulating RAGE!

### **fury** (float)
Floats measure intensity with precision - fury that can't be contained in whole numbers.

### **chaos** (char)
Single characters are unpredictable fragments of text - pure CHAOS!

### **unleash** (function)
Functions don't just run - they UNLEASH their power upon your program!

### **explode** (if)
Conditions don't check - they EXPLODE into action when true!

### **calm** (else)
After the explosion, there's an unexpected moment of calm...

### **spiral** (loop)
Loops don't iterate - they SPIRAL, potentially out of control!

### **exhaust** (return)
Functions don't return - they EXHAUST their results after intense computation!

### **scream** (output)
Output doesn't print - it SCREAMS into the void!

### **absorb** (input)
Input doesn't read - it ABSORBS data from the environment!

---

## Migration Guide

Converting from traditional languages to RageBait:

### From C/Java/C++
```c
// Traditional C
int x = 10;
if (x > 5) {
    printf("Greater");
} else {
    printf("Less");
}
```

```ragebait
~ RageBait
rage x = 10;
explode (x > 5) \
    scream("Greater");
/ calm \
    scream("Less");
/
```

### From Python
```python
# Traditional Python
def calculate(a, b):
    return a + b

result = calculate(5, 3)
print(result)
```

```ragebait
~ RageBait
unleash calculate(rage a, rage b) \
    exhaust a + b;
/

rage result = calculate(5, 3);
scream(result);
```

### From JavaScript
```javascript
// Traditional JavaScript
for (let i = 0; i < 10; i++) {
    console.log(i);
}
```

```ragebait
~ RageBait
spiral (rage i = 0; i < 10; i = i + 1) \
    scream(i);
/
```

---

## Reserved Keywords List

All RageBait reserved keywords:

1. `rage` - integer type
2. `fury` - float type
3. `chaos` - character type
4. `unleash` - function declaration
5. `explode` - if statement
6. `calm` - else statement
7. `spiral` - loop
8. `exhaust` - return
9. `scream` - output
10. `absorb` - input

**Note:** These keywords cannot be used as variable or function names!

---

## Common Patterns

### Counter Loop
```ragebait
spiral (rage count = 0; count < limit; count = count + 1) \
    ~ loop body
/
```

### Conditional Chain
```ragebait
explode (condition1) \
    ~ first case
/ calm \
    explode (condition2) \
        ~ second case
    / calm \
        ~ default case
    /
/
```

### Function with Multiple Returns
```ragebait
unleash check_value(rage x) \
    explode (x < 0) \
        exhaust 0;
    /
    exhaust x;
/
```

---

## Syntax Quick Reference

```ragebait
\
    ~ Variables
    rage integer_var = 42;
    fury float_var = 3.14;
    chaos char_var = 'X';
    
    ~ Function
    unleash function_name(rage param) \
        exhaust param * 2;
    /
    
    ~ Conditional
    explode (condition) \
        scream("True");
    / calm \
        scream("False");
    /
    
    ~ Loop
    spiral (rage i = 0; i < 10; i = i + 1) \
        scream(i);
    /
    
    ~ I/O
    scream("Output");
    absorb(input_variable);
/
```

---

**Remember:** In RageBait, code isn't just executed - it's UNLEASHED! 🔥