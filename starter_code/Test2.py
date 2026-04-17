# Extra edge case tests beyond the provided 15
# Covers hidden test territory based on the grammar and rules

# ---- SCOPING EDGE CASES ----

# EC1: variable used in for loop range before declared
test_input_ec1 = """
for i in 1 .. 10 loop
    Put(i);
end loop;
"""
expected_output_ec1 = "Invalid"

# EC2: for loop iterator declared in outer scope as Integer (valid)
test_input_ec2 = """
var i : Integer;
for i in 1 .. 5 loop
    Put(i);
end loop;
"""
expected_output_ec2 = """
Block([
    Decl(Identifier(i),Type(Integer),None),
    ForLoop(Identifier(i),Integer(1),Integer(5),
        Block([Put(Identifier(i))])
    )
])
"""

# EC3: for loop iterator declared as Boolean (invalid)
test_input_ec3 = """
var i : Boolean;
for i in 1 .. 5 loop
    Put(i);
end loop;
"""
expected_output_ec3 = "Invalid"

# EC4: nested scopes three levels deep, inner var not visible outside
test_input_ec4 = """
var x : Integer := 1;
if x > 0 then
    var y : Integer := 2;
    if y > 0 then
        var z : Integer := 3;
        Put(z);
    end if;
    Put(y);
end if;
Put(x);
"""
expected_output_ec4 = """
Block([
    Decl(Identifier(x),Type(Integer),Integer(1)),
    If(Comparison(Identifier(x),>,Integer(0)),
        Block([
            Decl(Identifier(y),Type(Integer),Integer(2)),
            If(Comparison(Identifier(y),>,Integer(0)),
                Block([
                    Decl(Identifier(z),Type(Integer),Integer(3)),
                    Put(Identifier(z))
                ]),
                None),
            Put(Identifier(y))
        ]),
        None),
    Put(Identifier(x))
])
"""

# EC5: variable from inner scope used after block ends
test_input_ec5 = """
if True then
    var secret : Integer := 42;
end if;
Put(secret);
"""
expected_output_ec5 = "Invalid"

# EC6: re-declaration in same outer scope
test_input_ec6 = """
var a : Integer;
var b : Boolean;
var a : Boolean;
"""
expected_output_ec6 = "Invalid"

# ---- TYPE CHECKING EDGE CASES ----

# EC7: arithmetic on a Boolean variable
test_input_ec7 = """
var b : Boolean := True;
var x : Integer := b + 1;
"""
expected_output_ec7 = "Invalid"

# EC8: or on Integer operands
test_input_ec8 = """
var x : Integer := 1;
var y : Integer := 2;
var z : Boolean := x or y;
"""
expected_output_ec8 = "Invalid"

# EC9: and on mixed operands
test_input_ec9 = """
var x : Integer := 1;
var b : Boolean := True;
var z : Boolean := b and x;
"""
expected_output_ec9 = "Invalid"

# EC10: comparison on Boolean operands
test_input_ec10 = """
var b1 : Boolean := True;
var b2 : Boolean := False;
var result : Boolean := b1 > b2;
"""
expected_output_ec10 = "Invalid"

# EC11: assigning comparison result to Integer
test_input_ec11 = """
var x : Integer := 1;
var y : Integer := 2;
var z : Integer := x > y;
"""
expected_output_ec11 = "Invalid"

# EC12: valid complex boolean expression
test_input_ec12 = """
var a : Integer;
var b : Integer;
var c : Boolean;
c := (a + 1) > (b * 2);
"""
expected_output_ec12 = """
Block([
    Decl(Identifier(a),Type(Integer),None),
    Decl(Identifier(b),Type(Integer),None),
    Decl(Identifier(c),Type(Boolean),None),
    Assign(Identifier(c),Comparison(Term([Identifier(a),+,Integer(1)]),>,Factor([Identifier(b),*,Integer(2)])))
])
"""

# EC13: while loop with integer condition (invalid)
test_input_ec13 = """
var x : Integer := 5;
while x loop
    x := x - 1;
end loop;
"""
expected_output_ec13 = "Invalid"

# EC14: if condition is integer (invalid)
test_input_ec14 = """
var x : Integer := 1;
if x then
    Put(x);
end if;
"""
expected_output_ec14 = "Invalid"

# EC15: valid for loop with expressions as range bounds
test_input_ec15 = """
var i : Integer;
var start : Integer := 1;
var stop : Integer := 10;
for i in start .. stop loop
    Put(i);
end loop;
"""
expected_output_ec15 = """
Block([
    Decl(Identifier(i),Type(Integer),None),
    Decl(Identifier(start),Type(Integer),Integer(1)),
    Decl(Identifier(stop),Type(Integer),Integer(10)),
    ForLoop(Identifier(i),Identifier(start),Identifier(stop),
        Block([Put(Identifier(i))])
    )
])
"""

# EC16: for loop with Boolean range bounds (invalid)
test_input_ec16 = """
var i : Integer;
for i in True .. False loop
    Put(i);
end loop;
"""
expected_output_ec16 = "Invalid"

# EC17: decl initializer uses undeclared variable
test_input_ec17 = """
var x : Integer := y;
"""
expected_output_ec17 = "Invalid"

# EC18: assign to undeclared variable
test_input_ec18 = """
x := 5;
"""
expected_output_ec18 = "Invalid"

# EC19: Put with undeclared variable
test_input_ec19 = """
Put(x);
"""
expected_output_ec19 = "Invalid"

# EC20: valid mod operation
test_input_ec20 = """
var x : Integer := 10;
var y : Integer := 3;
var z : Integer;
z := x mod y;
"""
expected_output_ec20 = """
Block([
    Decl(Identifier(x),Type(Integer),Integer(10)),
    Decl(Identifier(y),Type(Integer),Integer(3)),
    Decl(Identifier(z),Type(Integer),None),
    Assign(Identifier(z),Factor([Identifier(x),mod,Identifier(y)]))
])
"""

# EC21: mod on Boolean operands (invalid)
test_input_ec21 = """
var b : Boolean := True;
var x : Integer := b mod 2;
"""
expected_output_ec21 = "Invalid"

# EC22: triple nested shadow variable
test_input_ec22 = """
var x : Integer := 1;
while x > 0 loop
    var x : Boolean := True;
    if x then
        var x : Integer := 99;
        Put(x);
    end if;
end loop;
"""
expected_output_ec22 = """
Block([
    Decl(Identifier(x),Type(Integer),Integer(1)),
    WhileLoop(Comparison(Identifier(x),>,Integer(0)),
        Block([
            Decl(Identifier(x),Type(Boolean),Boolean(True)),
            If(Identifier(x),
                Block([
                    Decl(Identifier(x),Type(Integer),Integer(99)),
                    Put(Identifier(x))
                ]),
                None)
        ])
    )
])
"""

# EC23: empty if block (valid)
test_input_ec23 = """
var b : Boolean := True;
if b then
end if;
"""
expected_output_ec23 = """
Block([
    Decl(Identifier(b),Type(Boolean),Boolean(True)),
    If(Identifier(b),Block([]),None)
])
"""

# EC24: multiple assignments to same variable with correct type
test_input_ec24 = """
var x : Integer := 0;
x := 1;
x := 2;
x := x + 1;
"""
expected_output_ec24 = """
Block([
    Decl(Identifier(x),Type(Integer),Integer(0)),
    Assign(Identifier(x),Integer(1)),
    Assign(Identifier(x),Integer(2)),
    Assign(Identifier(x),Term([Identifier(x),+,Integer(1)]))
])
"""

# EC25: Put with a full boolean expression
test_input_ec25 = """
var a : Integer := 3;
var b : Integer := 5;
Put(a < b);
"""
expected_output_ec25 = """
Block([
    Decl(Identifier(a),Type(Integer),Integer(3)),
    Decl(Identifier(b),Type(Integer),Integer(5)),
    Put(Comparison(Identifier(a),<,Identifier(b)))
])
"""