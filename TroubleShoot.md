# 🔧 Troubleshooting RageBait Loops

## ⚠️ Issue: Loops Only Run Once

If your programs are only running one iteration, here are the possible causes and solutions:

---

## 🎯 **Most Likely Cause: Online Compiler Limitations**

Many online x86-64 assemblers have issues with:
- ❌ Direct Linux syscalls (`syscall` instruction)
- ❌ Position-independent code (`lea rsi, [rel label]`)
- ❌ Custom helper functions
- ❌ Stack frame management

### **Solution: Assemble Locally**

The RageBait assembly is designed for **native Linux x86-64**. Try assembling on your local machine:

```bash
# Install NASM (if not installed)
sudo apt install nasm  # Ubuntu/Debian
brew install nasm      # macOS

# Assemble and link
nasm -f elf64 multiplication_table.asm -o multiplication_table.o
ld multiplication_table.o -o multiplication_table

# Run
./multiplication_table
```

---

## 🧪 **Quick Test Programs**

### **Test 1: Simple Loop Counter**
File: `loop_counter_test.saz`

```ragebait
\
    rageint count = 0;
    rageint i = 1;
    
    doomloop (i = 1; i <= 5; i = i + 1) \
        count = count + 1;
    /
    
    expose("Iterations:");
    expose(count);
/
```

**Expected Output:**
```
Iterations:
5
```

**If you get:**
```
Iterations:
1
```
Then loops are only executing once.

---

### **Test 2: Print Loop Counter**
File: `simple_loop_test.saz`

```ragebait
\
    expose("Start");
    
    rageint i = 1;
    doomloop (i = 1; i <= 3; i = i + 1) \
        expose(i);
    /
    
    expose("End");
/
```

**Expected Output:**
```
Start
1
2
3
End
```

**If you get:**
```
Start
1
End
```
Then the loop is exiting early.

---

## 🔍 **Debugging Steps**

### **Step 1: Check Assembly Structure**

Look for these patterns in your `.asm` file:

```asm
loop_start0:
    ; condition check
    cmp rax, 0
    je loop_end1        ; Exit if false
    
    ; loop body
    
    ; loop update
    add rax, rbx
    mov qword [rbp-X], rax
    
    jmp loop_start0     ; ✅ This MUST be here!
loop_end1:
```

**Missing `jmp loop_start0`?** → Loop won't repeat!

---

### **Step 2: Verify print_int Function**

The `print_int` helper at the end of the `.asm` file should look like:

```asm
print_int:
    push rbp
    mov rbp, rsp
    sub rsp, 32
    mov rax, rdi        ; Number to print
    ; ... conversion code ...
    syscall
    add rsp, 32
    pop rbp
    ret                 ; ✅ Must return!
```

**Missing `ret`?** → Program crashes after first print!

---

### **Step 3: Check Syscall Support**

Your environment must support:
- Linux syscalls (syscall instruction)
- sys_write (rax=1)
- sys_exit (rax=60)

**Test syscall support:**
```asm
section .text
global _start
_start:
    mov rax, 60    ; sys_exit
    xor rdi, rdi   ; exit code 0
    syscall
```

If this doesn't work, your environment doesn't support Linux syscalls.

---

## 💡 **Platform-Specific Issues**

### **Issue: Running on macOS**
macOS uses different syscalls!

**Fix:** Generate for macOS format:
```bash
nasm -f macho64 program.asm -o program.o
ld -macosx_version_min 10.7 -lSystem program.o -o program
```

### **Issue: Running on Windows**
Windows doesn't support Linux syscalls!

**Fix:** Use WSL (Windows Subsystem for Linux):
```bash
wsl
nasm -f elf64 program.asm -o program.o
ld program.o -o program
./program
```

### **Issue: Online Compiler**
Many online compilers have limited syscall support.

**Recommended Online Compilers:**
1. **Compiler Explorer (Godbolt)** - https://godbolt.org/
   - Select "NASM" assembler
   - May have limitations with syscalls

2. **OnlineGDB** - https://www.onlinegdb.com/online_assembly_compiler
   - Better syscall support
   - Try "Assembly (NASM, x86_64 Linux)"

---

## 🔧 **Common Fixes**

### **Fix 1: Stack Alignment**
Add at start of `_start`:
```asm
_start:
    push rbp
    mov rbp, rsp
    and rsp, -16    ; ✅ Align stack to 16 bytes
```

### **Fix 2: Save/Restore Registers**
In loops that call functions:
```asm
loop_start0:
    push rax        ; Save registers
    push rbx
    call print_int
    pop rbx         ; Restore registers
    pop rax
    ; continue loop
```

### **Fix 3: Check Loop Variables**
Ensure loop variables aren't being corrupted:
```asm
; Before loop update
mov rax, qword [rbp-8]  ; Load i
push rax                ; Save it
; ... do work ...
pop rax                 ; Restore it
add rax, 1              ; Update it
mov qword [rbp-8], rax  ; Store it
```

---

## 📊 **Expected vs Actual**

### **multiplication_table.saz**

**Expected:**
```
=== Multiplication Table ===
1
2
3
4
5
---
2
4
6
8
10
---
3
6
9
12
15
---
...
25
---
=== Table Complete ===
```

**If you're getting:**
```
=== Multiplication Table ===
1
---
=== Table Complete ===
```

**Diagnosis:** Only ONE outer loop iteration, inner loop runs ONCE.

**Possible causes:**
1. Online compiler doesn't support syscalls properly
2. `print_int` function crashes
3. Stack corruption
4. Register corruption

---

## ✅ **Verification Checklist**

Before reporting a bug, verify:

- [ ] Using **Linux x86-64** environment (or WSL on Windows)
- [ ] NASM version 2.13+ installed
- [ ] Assembly file has `jmp loop_start` before `loop_end` label
- [ ] `print_int` function ends with `ret`
- [ ] No error messages during assembly (`nasm -f elf64 ...`)
- [ ] No error messages during linking (`ld ...`)
- [ ] Program runs without segfault

---

## 🚀 **Recommended Testing Process**

1. **Compile locally** (not online):
   ```bash
   python saz_compiler.py multiplication_table.saz
   nasm -f elf64 multiplication_table.asm -o multiplication_table.o
   ld multiplication_table.o -o multiplication_table
   ./multiplication_table
   ```

2. **Check exit code**:
   ```bash
   ./multiplication_table
   echo $?  # Should be 0
   ```

3. **Use strace** to see syscalls:
   ```bash
   strace ./multiplication_table 2>&1 | grep write
   ```

4. **Debug with gdb**:
   ```bash
   gdb ./multiplication_table
   (gdb) break loop_start0
   (gdb) run
   (gdb) continue  # Should hit breakpoint multiple times
   ```

---

## 📝 **Report Format**

If loops still don't work after local assembly, provide:

1. **Environment:**
   - OS: Linux/macOS/Windows+WSL
   - NASM version: `nasm -v`
   - Architecture: `uname -m`

2. **Test program:**
   - Which `.saz` file
   - Expected vs actual output

3. **Assembly verification:**
   - Does `jmp loop_start` exist? (grep for it)
   - Does `print_int` have `ret`?

4. **Execution:**
   - Exit code: `echo $?`
   - Segfault? (yes/no)
   - strace output (if available)

---

**TL;DR: Try assembling LOCALLY with nasm + ld on Linux. Online compilers often don't support our syscall-based approach!** 🔥