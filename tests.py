from traceback import print_tb
import unittest
from functions.config import content_length
from functions.run_python import run_python_file

class TestGetFilesContent(unittest.TestCase):
    def test_run_calculator_file(self):
        result = run_python_file("calculator", "main.py")
        self.assertIn("STDOUT:", result)
        print(result)

    def test_run_calculator_file_with_args(self):
        result = run_python_file("calculator", "main.py", ["3 + 5"])
        self.assertIn("STDOUT:", result)
        print(result)

    def test_run_tests(self):
        result = run_python_file("calculator", "tests.py")
        self.assertIn("Ran", result)
        self.assertIn("in", result)
        print(result)

    def test_run_file_outside_directory(self):
        result = run_python_file("calculator", "../main.py")
        self.assertIn('Cannot execute \"../main.py\" as it is outside', result)
        print(result)

    def test_run_nonexistent_file(self):
        result = run_python_file("calculator", "nonexistent.py")
        self.assertIn("File \"nonexistent.py\" not found.", result)
        print(result)

    def test_run_text_file(self):
        result = run_python_file("calculator", "lorem.txt")
        self.assertIn('\"lorem.txt\" is not a Python file.', result)
        print(result)

if __name__ == "__main__":
    unittest.main()