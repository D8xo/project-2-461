from ASTNodeDefs import *
from typing import List, Tuple, Union
import re

"""
This is the skeleton code for the Parser with a Lexer
Feel free to modify anything in this file as needed
To run tests, use Verify.py
"""


class Lexer:
    """
    The Lexer (also known as a tokenizer or scanner) is responsible for breaking
    the raw source code string into a stream of meaningful tokens.
    """

    def __init__(self, code: str):
        self.code = code
        self.tokens: List[Tuple[str, str]] = []  # List of (token_type, token_value)
        self.token_specs = [
            ("ASSIGN", r":="),
            ("COLON", r":"),
            ("SEMICOLON", r";"),
            ("RANGE", r"\.\."),
            ("LE", r"<="),
            ("GE", r">="),
            ("NE", r"/="),
            # single comp
            ("LT", r"<"),
            ("GT", r">"),
            ("EQ", r"="),
            # punc
            ("LPAREN", r"\("),
            ("RPAREN", r"\)"),
            # math
            ("PLUS", r"\+"),
            ("MINUS", r"-"),
            ("TIMES", r"\*"),
            ("DIVIDE", r"/"),
            # key
            ("INTEGER", r"[0-9]+"),
            ("IDENT", r"[A-Za-z_][A-Za-z0-9_]*"),
            # white
            ("SKIP", r"[ \t\r\n]+"),
            # edge case
            ("MISMATCH", r"."),
        ]
        self.token_regex = re.compile(
            "|".join(f"(?P<{pair[0]}>{pair[1]})" for pair in self.token_specs)
        )

    def tokenize(self) -> List[Tuple[str, str]]:
        """
        Tokenizes the input code into a list of tokens.
        Each token is represented as a tuple (token_type, token_value).
        """
        #keyword swap for IDENT tokens
        kw_words: List[str] = []
        kw_types: List[str] = []

        kw_words.append("if")
        kw_types.append("IF")
        kw_words.append("then")
        kw_types.append("THEN")
        kw_words.append("else")
        kw_types.append("ELSE")
        kw_words.append("end")
        kw_types.append("END")
        kw_words.append("while")
        kw_types.append("WHILE")
        kw_words.append("for")
        kw_types.append("FOR")
        kw_words.append("in")
        kw_types.append("IN")
        kw_words.append("loop")
        kw_types.append("LOOP")
        kw_words.append("Put")
        kw_types.append("PUT")
        kw_words.append("True")
        kw_types.append("TRUE")
        kw_words.append("False")
        kw_types.append("FALSE")
        kw_words.append("and")
        kw_types.append("AND")
        kw_words.append("or")
        kw_types.append("OR")
        kw_words.append("mod")
        kw_types.append("MOD")
        kw_words.append("var")
        kw_types.append("VAR")
        kw_words.append("Integer")
        kw_types.append("INTEGER_TYPE")
        kw_words.append("Boolean")
        kw_types.append("BOOLEAN_TYPE")

        self.tokens = []

        for mo in self.token_regex.finditer(self.code):
            kind = mo.lastgroup
            value = mo.group()
            if kind == "SKIP":
                continue
            elif kind == "MISMATCH":
                raise RuntimeError(f"Unexpected character: {value}")
            else: # check if IDENT is actually a keyword or special identifier
                if kind == "IDENT":
                    new_type = "IDENT"
                    i = 0
                    while i < len(kw_words):
                        if kw_words[i] == value:
                            new_type = kw_types[i]
                            break
                        i += 1
                    self.tokens.append((new_type, value))
                else:
                    self.tokens.append((kind, value))

        self.tokens.append(("EOF", ""))  # End-of-file token
        return self.tokens


class Parser:
    def __init__(self, tokens: List[Tuple[str, str]]):
        self.tokens = tokens
        self.pos = 0  # Current position in the token list
        self.init_scope_stack()
    
    def init_scope_stack(self): #paralell list , each scope is two parll list one for name and type
        self.scope_names_stack = []
        self.scope_types_stack = []
    
    def push_scope(self): #new empty scope onto stack
        self.scope_names_stack.append([])
        self.scope_types_stack.append([])
    
    def pop_scope(self): #remove top scope from stack
        self.scope_names_stack.pop()
        self.scope_types_stack.pop()
    
    def declare_variable(self, var_name, var_type): # check if declared in curr scope 
        top_names = self.scope_names_stack[len(self.scope_names_stack) - 1]
        already_there = False
        check_i = 0
        while check_i < len(top_names):
            if top_names[check_i] == var_name:
                already_there = True
            check_i += 1
        if not already_there:
            top_names.append(var_name)
            top_types = self.scope_types_stack[len(self.scope_types_stack) - 1]
            top_types.append(var_type)
        else:
            raise RuntimeError(f"Variable {var_name} already declared in current scope")
    
    def lookup_var(self, var_name): #search from top to bottom stack
        found_type = None
        stack_i = len(self.scope_names_stack) - 1
        while stack_i >= 0 and found_type is None:
            names_at_level = self.scope_names_stack[stack_i]
            types_at_level = self.scope_types_stack[stack_i]
            name_i = 0
            while name_i < len(names_at_level):
                if names_at_level[name_i] == var_name:
                    found_type = types_at_level[name_i]
                    break
                name_i += 1
            stack_i -= 1
        return found_type

    def current_token(self) -> Tuple[str, str]:
        # Returns the current token without consuming it
        if len(self.tokens) == 0:
            return ("EOF", "")
        if self.pos < 0:
            self.pos = 0
        if self.pos >= len(self.tokens):
            return ("EOF", "")
        return self.tokens[self.pos]

    def advance(self) -> None:
        # Advances to the next token
        self.pos += 1

    def expect(self, token_type: str) -> Tuple[str, str]:
        # Consumes the current token if it matches the expected type and returns it
        current_type, current_value = self.current_token()
        if current_type == token_type:
            self.advance()
            return (current_type, current_value)
        else:
            raise RuntimeError(
                f"Expected token type {token_type}, got type {current_type}"
            )

    def parse(self) -> ASTNode:
        result = None
        try:
            block = self.parse_block()
            self.expect("EOF")
            result = block
        except RuntimeError:
            result = Error()
        return result

    def parse_block(self) -> Block:
        self.push_scope()
        stmt_list = []
        stop_names = []
        stop_names.append("ELSE")
        stop_names.append("END")
        stop_names.append("EOF")
        keep_going = True

        while keep_going:
            now_token = self.current_token()
            now_type = now_token[0]
            found_stop = False
            check_index = 0

            while check_index < len(stop_names):
                if now_type == stop_names[check_index]:
                    found_stop = True
                check_index += 1

            if not found_stop:
                next_stmt = self.parse_statement()
                stmt_list.append(next_stmt)
            else:
                keep_going = False
        self.pop_scope()
        return Block(stmt_list)
            

    def parse_statement(self) -> Union[Assign, Put, If, WhileLoop, ForLoop]:
        now_token = self.current_token()
        now_type = now_token[0]
        stmt_answer = None

        if now_type == "IDENT":
            stmt_answer = self.parse_assign()
        else:
            if now_type == "PUT":
                stmt_answer = self.parse_put()
            else:
                if now_type == "IF":
                    stmt_answer = self.parse_if()
                else:
                    if now_type == "WHILE":
                        stmt_answer = self.parse_while()
                    else:
                        if now_type == "FOR":
                            stmt_answer = self.parse_for()
                        else:
                            if now_type == "VAR":
                                stmt_answer = self.parse_decl()
                            else:
                                raise RuntimeError(f"Unexpected token type in statement: {now_type}")

        return stmt_answer

    #extra parsing

    def parse_assign(self) -> Assign:
        ident_token = self.expect("IDENT")
        ident_name = ident_token[1]
        ident_node = Identifier(ident_name)
        var_type = self.lookup_var(ident_name)

        if var_type == None:
            raise RuntimeError(f"Variable {ident_name} not declared in any scope")
        else:
            pass
        self.expect("ASSIGN")
        expr_node = self.parse_expr()
        expr_type = self.get_type(expr_node)
        if expr_type != var_type:
            raise RuntimeError(f"Type mismatch in assignment: variable {ident_name} of type {var_type} cannot be assigned expression of type {expr_type}")
        self.expect("SEMICOLON")

        return Assign(ident_node, expr_node)
    
    def parse_type(self):
        now_token = self.current_token()
        now_type = now_token[0]
        type_answer = None
        if now_type == "INTEGER_TYPE":
            self.expect("INTEGER_TYPE")
            type_answer = Type("Integer")
        else:
            if now_type == "BOOLEAN_TYPE":
                self.expect("BOOLEAN_TYPE")
                type_answer = Type("Boolean")
            else:
                raise RuntimeError(f"Unexpected token type in type declaration: {now_type}")
        return type_answer
    
    def parse_decl(self):
        self.expect("VAR")
        ident_token = self.expect("IDENT")
        ident_name = ident_token[1]
        ident_node = Identifier(ident_name)
        self.expect("COLON")
        type_node = self.parse_type()
        declared_type = type_node.type_name
        init_val = None
        now_tok = self.current_token()
        now_tok_type = now_tok[0]
        if now_tok_type == "ASSIGN":
            self.expect("ASSIGN")
            init_val = self.parse_expr()
            init_type = self.get_type(init_val)
            if init_type != declared_type:
                raise RuntimeError(f"Type mismatch in variable declaration: declared {declared_type}, got {init_type}")

        self.declare_variable(ident_name, declared_type)
        self.expect("SEMICOLON")
        return Decl(ident_node, type_node, init_val) 

    def parse_put(self) -> Put:
        self.expect("PUT")
        self.expect("LPAREN")
        inside_expr = self.parse_expr()
        expr_type = self.get_type(inside_expr)
        if expr_type == None:
            raise RuntimeError(f"Invalid expression in Put statement")
        self.expect("RPAREN")
        self.expect("SEMICOLON")
        return Put(inside_expr)
 
    def parse_if(self) -> If:
        self.expect("IF")
        condition_node = self.parse_expr()
        cond_type = self.get_type(condition_node)
        if cond_type != "Boolean":
            raise RuntimeError(f"Type mismatch in if condition: expected Boolean, got {cond_type}")
        self.expect("THEN")
        then_block = self.parse_block()
        else_block = None
        token_after_then = self.current_token()
        token_type_after_then = token_after_then[0]

        if token_type_after_then == "ELSE":
            self.expect("ELSE")
            else_block = self.parse_block()

        self.expect("END")
        self.expect("IF")
        self.expect("SEMICOLON")

        return If(condition_node, then_block, else_block)
    
    def parse_while(self) -> WhileLoop:
        self.expect("WHILE")
        condition_holder = self.parse_expr()
        cond_type = self.get_type(condition_holder)

        if cond_type != "Boolean":
            raise RuntimeError(f"Type mismatch in while condition: expected Boolean, got {cond_type}")

        self.expect("LOOP")
        block_holder = self.parse_block()
        self.expect("END")
        self.expect("LOOP")
        self.expect("SEMICOLON")
        return WhileLoop(condition_holder, block_holder)

    def parse_for(self) -> ForLoop:
        self.expect("FOR")
        loop_ident_token = self.expect("IDENT")
        loop_ident_name = loop_ident_token[1]
        loop_ident_node = Identifier(loop_ident_name)
        iter_type = self.lookup_var(loop_ident_name)

        if iter_type == None:
            raise RuntimeError(f"Loop iterator {loop_ident_name} not declared")
        if iter_type != "Integer":
            raise RuntimeError(f"Loop iterator {loop_ident_name} must be Integer, got {iter_type}")

        self.expect("IN")
        start_expr_node = self.parse_expr()
        start_type = self.get_type(start_expr_node)

        if start_type != "Integer":
            raise RuntimeError(f"Loop start expression must be Integer, got {start_type}")

        self.expect("RANGE")
        end_expr_node = self.parse_expr()
        end_type = self.get_type(end_expr_node)

        if end_type != "Integer":
            raise RuntimeError(f"Loop end expression must be Integer, got {end_type}")

        self.expect("LOOP")
        loop_block_node = self.parse_block()
        self.expect("END")
        self.expect("LOOP")
        self.expect("SEMICOLON")
        return ForLoop(loop_ident_node, start_expr_node, end_expr_node, loop_block_node)
    
    def parse_expr(self) -> ASTNode:
        piece_list = []
        first_piece = self.parse_conjunction()
        piece_list.append(first_piece)

        while self.current_token()[0] == "OR":
            self.expect("OR")
            piece_list.append(self.parse_conjunction())

        if len(piece_list) == 1:
            return piece_list[0]
        else:
            return Or(piece_list)

    def parse_conjunction(self) -> ASTNode:
        piece_list = []
        first_piece = self.parse_comparison()
        piece_list.append(first_piece)

        while self.current_token()[0] == "AND":
            self.expect("AND")
            piece_list.append(self.parse_comparison())

        if len(piece_list) == 1:
            return piece_list[0]
        else:
            return And(piece_list)

    def parse_comparison(self) -> ASTNode:
        left_side = self.parse_term()
        now_type = self.current_token()[0]

        if now_type == "EQ":
            operator_text = "="
            self.expect("EQ")
            right_side = self.parse_term()
            return Comparison(left_side, operator_text, right_side)
        else:
            if now_type == "NE":
                operator_text = "/="
                self.expect("NE")
                right_side = self.parse_term()
                return Comparison(left_side, operator_text, right_side)
            else:
                if now_type == "LT":
                    operator_text = "<"
                    self.expect("LT")
                    right_side = self.parse_term()
                    return Comparison(left_side, operator_text, right_side)
                else:
                    if now_type == "GT":
                        operator_text = ">"
                        self.expect("GT")
                        right_side = self.parse_term()
                        return Comparison(left_side, operator_text, right_side)
                    else:
                        if now_type == "LE":
                            operator_text = "<="
                            self.expect("LE")
                            right_side = self.parse_term()
                            return Comparison(left_side, operator_text, right_side)
                        else:
                            if now_type == "GE":
                                operator_text = ">="
                                self.expect("GE")
                                right_side = self.parse_term()
                                return Comparison(left_side, operator_text, right_side)
                            else:
                                return left_side

    def parse_term(self) -> ASTNode:
        piece_list = []
        op_list = []
        keep_looping = True

        first_piece = self.parse_factor()
        piece_list.append(first_piece)

        while keep_looping:
            now_token = self.current_token()
            now_type = now_token[0]

            if now_type == "PLUS":
                op_list.append("+")
                self.expect("PLUS")
                piece_list.append(self.parse_factor())
            else:
                if now_type == "MINUS":
                    op_list.append("-")
                    self.expect("MINUS")
                    piece_list.append(self.parse_factor())
                else:
                    keep_looping = False
        
        if len(op_list) == 0:
            result_node = piece_list[0]
        else:
            result_node = Term(piece_list, op_list)

        return result_node

    def parse_factor(self) -> ASTNode:
        piece_list = []
        op_list = []
        keep_looping = True

        first_piece = self.parse_primary()
        piece_list.append(first_piece)

        while keep_looping:
            now_token = self.current_token()
            now_type = now_token[0]

            if now_type == "TIMES":
                op_list.append("*")
                self.expect("TIMES")
                piece_list.append(self.parse_primary())
            else:
                if now_type == "DIVIDE":
                    op_list.append("/")
                    self.expect("DIVIDE")
                    piece_list.append(self.parse_primary())
                else:
                    if now_type == "MOD":
                        op_list.append("mod")
                        self.expect("MOD")
                        piece_list.append(self.parse_primary())
                    else:
                        keep_looping = False
            
        if len(op_list) == 0:
            result_node = piece_list[0]
        else:
            result_node = Factor(piece_list, op_list)

        return result_node

    def parse_primary(self) -> ASTNode:
        now_token = self.current_token()
        now_type = now_token[0]
        now_value = now_token[1]

        if now_type == "INTEGER":
            self.expect("INTEGER")
            primary_node = Integer(now_value)
        else:
            if now_type == "TRUE":
                self.expect("TRUE")
                primary_node = Boolean("True")
            else:
                if now_type == "FALSE":
                    self.expect("FALSE")
                    primary_node = Boolean("False")
                else:
                    if now_type == "IDENT":
                        self.expect("IDENT")
                        name_value = now_value
                        primary_node = Identifier(name_value)
                    else:
                        if now_type == "LPAREN":
                            self.expect("LPAREN")
                            inside_expr = self.parse_expr()
                            self.expect("RPAREN")
                            primary_node = inside_expr
                        else:
                            raise RuntimeError(f"Unexpected token type in primary: {now_type}")

        return primary_node
    
    def get_type(self, node):
        result_type = None

        if isinstance(node, Integer):
            result_type = "Integer"
        else:
            if isinstance(node, Boolean):
                result_type = "Boolean"
            else:
                if isinstance(node, Identifier):
                    found = self.lookup_var(node.name)
                    if found == None:
                        raise RuntimeError(f"Variable {node.name} not declared in any scope")
                    else:
                        result_type = found
                else:
                    if isinstance(node, Or):
                        all_good = True
                        check_i = 0
                        while check_i < len(node.conjunctions):
                            piece_type = self.get_type(node.conjunctions[check_i])
                            if piece_type != "Boolean":
                                all_good = False
                            check_i += 1
                        if all_good == True:
                            result_type = "Boolean"
                        else:
                            raise RuntimeError("Or operands must be Boolean")
                    else:
                        if isinstance(node, And):
                            all_good = True
                            check_i = 0
                            while check_i < len(node.comparisons):
                                piece_type = self.get_type(node.comparisons[check_i])
                                if piece_type != "Boolean":
                                    all_good = False
                                check_i += 1
                            if all_good == True:
                                result_type = "Boolean"
                            else:
                                raise RuntimeError("And operands must be Boolean")
                        else:
                            if isinstance(node, Comparison):
                                left_type = self.get_type(node.left)
                                right_type = self.get_type(node.right)
                                if left_type == "Integer" and right_type == "Integer":
                                    result_type = "Boolean"
                                else:
                                    raise RuntimeError("Comparison operands must be Integer")
                            else:
                                if isinstance(node, Term):
                                    all_good = True
                                    check_i = 0
                                    while check_i < len(node.factors):
                                        piece_type = self.get_type(node.factors[check_i])
                                        if piece_type != "Integer":
                                            all_good = False
                                        check_i += 1
                                    if all_good == True:
                                        result_type = "Integer"
                                    else:
                                        raise RuntimeError("Term operands must be Integer")
                                else:
                                    if isinstance(node, Factor):
                                        all_good = True
                                        check_i = 0
                                        while check_i < len(node.primaries):
                                            piece_type = self.get_type(node.primaries[check_i])
                                            if piece_type != "Integer":
                                                all_good = False
                                            check_i += 1
                                        if all_good == True:
                                            result_type = "Integer"
                                        else:
                                            raise RuntimeError("Factor operands must be Integer")
        return result_type