import sys
import typing

# Unlike real Java, here we do not verify the types
def verify(codes: list[str]):
    number = 0
    for i in codes:
        number += 1
        if not i: continue
        args = i.split()
        match args[0]:
            case 'iconst':
                try: int(args[1])
                except ValueError: report_syntax_error(number, f"Expected an integer after 'iconst', but received {args[1]}")
                except IndexError: report_syntax_error(number, f"An integer is expected after 'iconst'")
                if len(args) > 2: report_syntax_error(number, f"Too many arguments, 'iconst' only requires an integer")
            case 'pop':
                simple_single_instruction_error_report('pop', args, number)
            case 'istore':
                try: int(args[1])
                except ValueError: report_syntax_error(number, f"Excepted an integer representing the local variable slot after 'istore', but received {args[1]}")
                except IndexError: report_syntax_error(number, f"No local variable slot specified after 'istore'")
                if len(args) > 2: report_syntax_error(number, f"Too many arguments for 'istore'")
            case "iload":
                try: int(args[1])
                except ValueError: report_syntax_error(number, f"Excepted an integer representing the local variable slot after 'iload', but received {args[1]}")
                except IndexError: report_syntax_error(number, f"No local variable slot specified after 'iload'")
                if len(args) > 2: report_syntax_error(number, f"Too many arguments for 'iload'")
            case unknown:
                report_syntax_error(number, f"Unknown instruction {unknown}")
        
    if compiletime_errors:
        print("Error occured at verification phase:\n")
        for e in compiletime_errors:
            print(e)
        exit()

def simple_single_instruction_error_report(instruction_name: str, args: list[str], number: int):
    if len(args) > 1: report_syntax_error(number, f"'{instruction_name}' accepts no arguments")

def run(codes: list[str]):
    operand_stack: list[typing.Any] = []
    local_vars: list = []
    number = 0
    try:
        for i in codes:
            number += 1
            if not i:
                continue
            args = i.split()
            match args[0]:
                case 'iconst':
                    operand_stack.append(int(args[1]))
                case 'pop':
                    if not operand_stack: raise StackUnderflowException(f"Nothing to 'pop' at this time")
                    operand_stack.pop()
                case 'istore':
                    if not operand_stack: raise StackUnderflowException(f"Nothing to 'istore' at this time")
                    item = operand_stack[-1]
                    if not isinstance(item, int): raise StackTopTypeError(f"Item at the stack top is not an integer")
                    store_local(local_vars, int(args[1]), item)
                    operand_stack.pop()
                case 'iload':
                    try:
                        item = local_vars[int(args[1])]
                        if isinstance(item, EmptyLocal): raise IndexError # Redirect
                        if not isinstance(item, int): raise LocalVariableTypeError(f"Local variable at slot {args[1]} is not an integer")
                        operand_stack.append(item)
                    except IndexError: raise UndefinedVariableException(f"No variable found at slot {args[1]}")
                case _:
                    raise UnknownInstructionException(f"Unknown instruction {args[0]}")
            report(number, operand_stack, local_vars, i)
    except StackGameRuntimeException as e:
        print('-' * 20)
        print(f"Runtime Error: {type(e).__name__}\n[Line {number}] {e}")
        print()
        print(f"Last Instruction: {i}")
        print(f"Operand Stack: {operand_stack}")
        exit()

def report(line: int, operand_stack: list, local_vars: list, last_instruction: str):
    print(f"Line {line}: {last_instruction}")
    print(f"Operand Stack: {operand_stack}")
    print(f"Local vars: {local_vars}")
    print()

def store_local(local_vars: list, index: int, item: typing.Any):
    try:
        local_vars[index] = item
    except IndexError:
        local_vars.extend([EmptyLocal() for _ in range(index - len(local_vars) + 1)])
        store_local(local_vars, index, item)

class EmptyLocal:
    def __repr__(self): return '(empty)'

class StackGameRuntimeException(Exception): ...
class UnknownInstructionException(StackGameRuntimeException): ...
class StackUnderflowException(StackGameRuntimeException): ...
class StackTopTypeError(StackGameRuntimeException): ...
class LocalVariableTypeError(StackGameRuntimeException): ...
class UndefinedVariableException(StackGameRuntimeException): ...

compiletime_errors = []
def report_syntax_error(line: int, info: str):
    compiletime_errors.append(f"[Line {line}] {info}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("File Name not specified.")
        exit()
    f = open(sys.argv[1], 'r')
    codes = f.read().split('\n')
    codes = [i.split('#')[0] for i in codes]
    f.close()
    verify(codes)
    run(codes)