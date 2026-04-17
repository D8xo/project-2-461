import Parser as p
import Test2
import traceback


class Verifier2:
    def run_test(self, test_name, test_input, expected_output):
        print(f"--- Running {test_name} ---")
        try:
            lexer = p.Lexer(test_input)
            tokens = lexer.tokenize()
            parser = p.Parser(tokens)
            ast = parser.parse()
            ast_string = ast.to_string()

            ast_string_clean = self.clean_string(ast_string)
            expected_output_string_clean = self.clean_string(expected_output)

            if ast_string_clean == expected_output_string_clean:
                print(f"{test_name} passed.\n")
                return True
            else:
                print(f"{test_name} failed.")
                print("Expected:", expected_output_string_clean)
                print("Got:     ", ast_string_clean)
                print()
                return False
        except Exception as e:
            print(f"{test_name} failed with an exception: {e}")
            traceback.print_exc()
            print("--------------------")
            return False

    def clean_string(self, s: str) -> str:
        return s.replace(" ", "").replace("\n", "")


if __name__ == "__main__":
    verifier = Verifier2()
    test_cases = [
        ("EC1  - for loop iterator undeclared",               Test2.test_input_ec1,  Test2.expected_output_ec1),
        ("EC2  - for loop iterator declared as Integer",      Test2.test_input_ec2,  Test2.expected_output_ec2),
        ("EC3  - for loop iterator declared as Boolean",      Test2.test_input_ec3,  Test2.expected_output_ec3),
        ("EC4  - three levels deep nested scopes",            Test2.test_input_ec4,  Test2.expected_output_ec4),
        ("EC5  - inner scope var used after block ends",      Test2.test_input_ec5,  Test2.expected_output_ec5),
        ("EC6  - re-declaration in same outer scope",         Test2.test_input_ec6,  Test2.expected_output_ec6),
        ("EC7  - arithmetic on Boolean variable",             Test2.test_input_ec7,  Test2.expected_output_ec7),
        ("EC8  - or on Integer operands",                     Test2.test_input_ec8,  Test2.expected_output_ec8),
        ("EC9  - and on mixed operands",                      Test2.test_input_ec9,  Test2.expected_output_ec9),
        ("EC10 - comparison on Boolean operands",             Test2.test_input_ec10, Test2.expected_output_ec10),
        ("EC11 - assigning comparison result to Integer",     Test2.test_input_ec11, Test2.expected_output_ec11),
        ("EC12 - valid complex boolean expression",           Test2.test_input_ec12, Test2.expected_output_ec12),
        ("EC13 - while condition is Integer",                 Test2.test_input_ec13, Test2.expected_output_ec13),
        ("EC14 - if condition is Integer",                    Test2.test_input_ec14, Test2.expected_output_ec14),
        ("EC15 - for loop with variable range bounds",        Test2.test_input_ec15, Test2.expected_output_ec15),
        ("EC16 - for loop with Boolean range bounds",         Test2.test_input_ec16, Test2.expected_output_ec16),
        ("EC17 - decl initializer uses undeclared variable",  Test2.test_input_ec17, Test2.expected_output_ec17),
        ("EC18 - assign to undeclared variable",              Test2.test_input_ec18, Test2.expected_output_ec18),
        ("EC19 - Put with undeclared variable",               Test2.test_input_ec19, Test2.expected_output_ec19),
        ("EC20 - valid mod operation",                        Test2.test_input_ec20, Test2.expected_output_ec20),
        ("EC21 - mod on Boolean operand",                     Test2.test_input_ec21, Test2.expected_output_ec21),
        ("EC22 - triple nested shadow variable",              Test2.test_input_ec22, Test2.expected_output_ec22),
        ("EC23 - empty if block",                             Test2.test_input_ec23, Test2.expected_output_ec23),
        ("EC24 - multiple assignments same variable",         Test2.test_input_ec24, Test2.expected_output_ec24),
        ("EC25 - Put with comparison expression",             Test2.test_input_ec25, Test2.expected_output_ec25),
    ]

    passed = 0
    total = len(test_cases)
    for test_name, test_input, expected_output in test_cases:
        result = verifier.run_test(test_name, test_input, expected_output)
        if result == True:
            passed += 1
        else:
            pass

    print(f"===== {passed}/{total} edge case tests passed =====")