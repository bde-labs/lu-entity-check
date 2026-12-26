import hashlib
import os
from pathlib import Path
import subprocess
import unittest
from unittest import mock

from lu_entity_check.cli import WEIGHTS, judge, main

ROOT = Path(__file__).resolve().parent.parent
SUCCESS = b"lu-entity-check "
USAGE = b"usage: lu-entity-check <file>\n"
HELP = b"lu-entity-check <file>\nCheck one saved Luxembourg entity identifier.\n"


class TestCLI(unittest.TestCase):
    def assert_pass(self, raw):
        self.assertEqual(judge(raw), (0, SUCCESS + raw.rstrip(b"\n") + b"\n"))

    def assert_error(self, raw, error):
        self.assertEqual(judge(raw), (1, b"error " + error + b"\n"))

    def process(self, *args, module="lu_entity_check.cli"):
        return subprocess.run(["python3", "-B", "-m", module, *args], cwd=ROOT, capture_output=True)

    def assert_process(self, args, code, out, err=b"", module="lu_entity_check.cli"):
        result = self.process(*args, module=module)
        self.assertEqual((result.returncode, result.stdout, result.stderr), (code, out, err))

    def assert_products(self, body, expected, total):
        products = [(digit - 48) * weight for digit, weight in zip(body, WEIGHTS)]
        self.assertEqual(products, expected)
        self.assertEqual(sum(products), total)

    def assert_endings(self, body, required):
        for digit in range(10):
            raw = body + bytes([48 + digit])
            with self.subTest(raw=raw):
                if digit == required:
                    self.assert_pass(raw)
                else:
                    self.assert_error(raw, b"bad-check")

    def test_weights(self):
        self.assertEqual(WEIGHTS, (5, 4, 3, 2, 7, 6, 5, 4, 3, 2))

    def test_zero_products(self):
        self.assert_products(b"0000000000", [0] * 10, 0)

    def test_zero_only_digit_zero(self):
        self.assert_endings(b"0000000000", 0)

    def test_sum_eleven_products(self):
        self.assert_products(b"0000000014", [0] * 8 + [3, 8], 11)
        self.assertEqual(divmod(11, 11), (1, 0))

    def test_scout_remainder_two_products(self):
        self.assert_products(b"0000000001", [0] * 9 + [2], 2)
        self.assertEqual(11 - 2 % 11, 9)

    def test_scout_remainder_two_only_digit_nine(self):
        self.assert_endings(b"0000000001", 9)

    def test_remainder_one_products(self):
        self.assert_products(b"0000000006", [0] * 9 + [12], 12)
        self.assertEqual(divmod(12, 11), (1, 1))

    def test_remainder_one_all_endings(self):
        self.assert_endings(b"0000000006", None)

    def test_goal_remainder_five_products(self):
        self.assert_products(b"1000000000", [5] + [0] * 9, 5)
        self.assertEqual(11 - 5 % 11, 6)

    def test_small_remainder_nine_products(self):
        self.assert_products(b"0000000013", [0] * 8 + [3, 6], 9)
        self.assertEqual(11 - 9 % 11, 2)

    def test_second_digit_products(self):
        self.assert_products(b"1100000000", [5, 4] + [0] * 8, 9)
        self.assertEqual(11 - 9 % 11, 2)

    def test_reversed_weights_sum(self):
        total = sum((b - 48) * w for b, w in zip(b"0000000001", (2, 3, 4, 5, 6, 7, 2, 3, 4, 5)))
        self.assertEqual((total, total % 11, 11 - total % 11), (5, 5, 6))

    def test_reversed_digit_fails(self):
        self.assert_error(b"00000000016", b"bad-check")
        self.assert_pass(b"00000000019")

    def test_each_locked_body_only_required_digit(self):
        for body, digit in [(b"0000000000", 0), (b"0000000014", 0), (b"0000000001", 9), (b"0000000007", 8), (b"0000000002", 7), (b"0000000008", 6), (b"1000000000", 6), (b"0000000003", 5), (b"0000000009", 4), (b"0000000004", 3), (b"0000000013", 2), (b"1100000000", 2), (b"0000000005", 1), (b"0000000006", None)]:
            self.assert_endings(body, digit)

    def test_zero_pass(self):
        self.assert_pass(b'00000000000\n')

    def test_zero_pass_without_lf(self):
        self.assert_pass(b'00000000000')

    def test_sum_eleven_pass(self):
        self.assert_pass(b'00000000140')

    def test_scout_remainder_two_pass(self):
        self.assert_pass(b'00000000019\n')

    def test_scout_remainder_two_pass_without_lf(self):
        self.assert_pass(b'00000000019')

    def test_goal_remainder_five_pass(self):
        self.assert_pass(b'10000000006')

    def test_small_remainder_three_pass(self):
        self.assert_pass(b'00000000078')

    def test_small_remainder_four_pass(self):
        self.assert_pass(b'00000000027')

    def test_small_remainder_five_pass(self):
        self.assert_pass(b'00000000086')

    def test_small_remainder_six_pass(self):
        self.assert_pass(b'00000000035')

    def test_small_remainder_seven_pass(self):
        self.assert_pass(b'00000000094')

    def test_small_remainder_eight_pass(self):
        self.assert_pass(b'00000000043')

    def test_small_remainder_nine_pass(self):
        self.assert_pass(b'00000000132')

    def test_small_remainder_ten_pass(self):
        self.assert_pass(b'00000000051')

    def test_second_digit_pass(self):
        self.assert_pass(b'11000000002')

    def test_zero_bad(self):
        self.assert_error(b'00000000001', b'bad-check')

    def test_sum_eleven_bad(self):
        self.assert_error(b'00000000141', b'bad-check')

    def test_scout_remainder_two_bad(self):
        self.assert_error(b'00000000012', b'bad-check')

    def test_goal_remainder_five_bad(self):
        self.assert_error(b'10000000000', b'bad-check')

    def test_small_remainder_three_bad(self):
        self.assert_error(b'00000000070', b'bad-check')

    def test_small_remainder_four_bad(self):
        self.assert_error(b'00000000020', b'bad-check')

    def test_small_remainder_five_bad(self):
        self.assert_error(b'00000000080', b'bad-check')

    def test_small_remainder_six_bad(self):
        self.assert_error(b'00000000030', b'bad-check')

    def test_small_remainder_seven_bad(self):
        self.assert_error(b'00000000090', b'bad-check')

    def test_small_remainder_eight_bad(self):
        self.assert_error(b'00000000040', b'bad-check')

    def test_small_remainder_nine_bad(self):
        self.assert_error(b'00000000130', b'bad-check')

    def test_small_remainder_ten_bad(self):
        self.assert_error(b'00000000050', b'bad-check')

    def test_second_digit_old_check(self):
        self.assert_error(b'11000000006', b'bad-check')

    def test_empty_bad_length(self):
        self.assert_error(b'', b'bad-length')

    def test_lone_lf_bad_length(self):
        self.assert_error(b'\n', b'bad-length')

    def test_one_digit_bad_length(self):
        self.assert_error(b'0', b'bad-length')

    def test_ten_digits_bad_length(self):
        self.assert_error(b'0000000001', b'bad-length')

    def test_twelve_digits_bad_length(self):
        self.assert_error(b'000000000190', b'bad-length')

    def test_thirteen_digits_bad_length(self):
        self.assert_error(b'0000000000000', b'bad-length')

    def test_sixty_four_digits_bad_length(self):
        self.assert_error(b'1111111111111111111111111111111111111111111111111111111111111111', b'bad-length')

    def test_sixty_three_digits_plus_lf_bad_length(self):
        self.assert_error(b'111111111111111111111111111111111111111111111111111111111111111\n', b'bad-length')

    def test_valid_plus_padding_bad_length(self):
        self.assert_error(b'0000000001900000000000000000000000000000000000000000000000000000', b'bad-length')

    def test_valid_plus_padding_and_lf_bad_length(self):
        self.assert_error(b'000000000190000000000000000000000000000000000000000000000000000\n', b'bad-length')

    def test_sixty_four_letters_bad_char(self):
        self.assert_error(b'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA', b'bad-char')

    def test_short_letter_bad_char(self):
        self.assert_error(b'A', b'bad-char')

    def test_lu_prefix_bad_char(self):
        self.assert_error(b'LU00000000019', b'bad-char')

    def test_lu_lowercase_bad_char(self):
        self.assert_error(b'lu00000000019', b'bad-char')

    def test_space_bad_char(self):
        self.assert_error(b'0000000001 9', b'bad-char')

    def test_dot_bad_char(self):
        self.assert_error(b'000000000.19', b'bad-char')

    def test_hyphen_bad_char(self):
        self.assert_error(b'000000000-19', b'bad-char')

    def test_letter_in_digits_bad_char(self):
        self.assert_error(b'0000000001A', b'bad-char')

    def test_separators_not_stripped(self):
        self.assert_error(b'0000 0000019', b'bad-char')

    def test_second_lf_bad_char(self):
        self.assert_error(b'00000000019\n\n', b'bad-char')

    def test_crlf_bad_char(self):
        self.assert_error(b'00000000019\r\n', b'bad-char')

    def test_bare_cr_bad_char(self):
        self.assert_error(b'00000000019\r', b'bad-char')

    def test_tab_bad_char(self):
        self.assert_error(b'\t00000000019', b'bad-char')

    def test_nul_bad_char(self):
        self.assert_error(b'00000000019\x00', b'bad-char')

    def test_en_dash_bad_char(self):
        self.assert_error(b'\xe2\x80\x930000000019', b'bad-char')

    def test_fullwidth_digit_bad_char(self):
        self.assert_error(b'\xef\xbc\x910000000019', b'bad-char')

    def test_bom_bad_char(self):
        self.assert_error(b'\xef\xbb\xbf00000000019', b'bad-char')

    def test_sixty_five_digits_too_large(self):
        self.assert_error(b'11111111111111111111111111111111111111111111111111111111111111111', b'too-large')

    def test_sixty_five_spaces_too_large(self):
        self.assert_error(b'                                                                 ', b'too-large')

    def test_valid_plus_padding_too_large(self):
        self.assert_error(b'00000000019000000000000000000000000000000000000000000000000000000', b'too-large')

    def test_sixty_four_digits_plus_lf_too_large(self):
        self.assert_error(b'1111111111111111111111111111111111111111111111111111111111111111\n', b'too-large')

    def test_no_args_usage(self):
        self.assert_process([], 2, b"", USAGE)

    def test_two_paths_usage(self):
        self.assert_process(["samples/missing.txt", "samples/clean.txt"], 2, b"", USAGE)

    def test_unknown_flag_usage(self):
        self.assert_process(["--nope"], 2, b"", USAGE)

    def test_double_dash_usage(self):
        self.assert_process(["--"], 2, b"", USAGE)

    def test_short_unknown_usage(self):
        self.assert_process(["-n"], 2, b"", USAGE)

    def test_newline_in_flag_usage(self):
        self.assert_process(["-\n"], 2, b"", USAGE)

    def test_help_short(self):
        self.assert_process(["-h"], 0, HELP)

    def test_help_long(self):
        self.assert_process(["--help"], 0, HELP)

    def test_help_with_path_is_usage(self):
        self.assert_process(["-h", "samples/clean.txt"], 2, b"", USAGE)

    def test_dash_is_filename(self):
        self.assert_process(["-"], 1, b"error unreadable\n")

    def test_module_main_clean(self):
        self.assert_process(["samples/clean.txt"], 0, b"lu-entity-check 00000000019\n", module="lu_entity_check")

    def test_module_cli_clean(self):
        self.assert_process(["samples/clean.txt"], 0, b"lu-entity-check 00000000019\n")

    def test_module_main_usage(self):
        self.assert_process([], 2, b"", USAGE, module="lu_entity_check")

    def test_module_cli_usage(self):
        self.assert_process([], 2, b"", USAGE)

    def test_import_does_not_run_main(self):
        result = subprocess.run(["python3", "-B", "-c", "import lu_entity_check.cli; import lu_entity_check.__main__"], cwd=ROOT, capture_output=True)
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, b"", b""))

    def test_clean_sample_stdout(self):
        result = self.process("samples/clean.txt")
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, b"lu-entity-check 00000000019\n", b""))
        self.assertEqual(hashlib.md5(result.stdout).hexdigest(), "bd76e93e6e17dee992160ce8ae766f59")

    def test_failing_sample_stdout(self):
        result = self.process("samples/failing.txt")
        self.assertEqual((result.returncode, result.stdout, result.stderr), (1, b"error bad-check\n", b""))
        self.assertEqual(hashlib.md5(result.stdout).hexdigest(), "de7b50bd37fe82697068743acd95f631")

    def test_missing_path_unreadable(self):
        self.assert_process(["samples/missing.txt"], 1, b"error unreadable\n")

    def test_directory_unreadable(self):
        self.assert_process(["tests"], 1, b"error unreadable\n")

    def test_dot_git_path_unreadable(self):
        self.assert_process([".git"], 1, b"error unreadable\n")

    def test_open_oserror_unreadable(self):
        with mock.patch("lu_entity_check.cli.os.open", side_effect=PermissionError) as opened, mock.patch("lu_entity_check.cli.os.read") as read, mock.patch("sys.stdout") as stdout:
            self.assertEqual(main(["path"]), 1)
            opened.assert_called_once_with("path", os.O_RDONLY)
            read.assert_not_called()
            stdout.buffer.write.assert_called_once_with(b"error unreadable\n")

    def test_read_oserror_unreadable(self):
        with mock.patch("lu_entity_check.cli.os.open", return_value=42), mock.patch("lu_entity_check.cli.os.read", side_effect=IsADirectoryError) as read, mock.patch("lu_entity_check.cli.os.close") as close, mock.patch("sys.stdout") as stdout:
            self.assertEqual(main(["path"]), 1)
            read.assert_called_once_with(42, 65)
            close.assert_called_once_with(42)
            stdout.buffer.write.assert_called_once_with(b"error unreadable\n")

    def test_gitdir_text_bad_char(self):
        with mock.patch("lu_entity_check.cli.os.open", return_value=42), mock.patch("lu_entity_check.cli.os.read", return_value=b"gitdir: unused\n") as read, mock.patch("lu_entity_check.cli.os.close") as close, mock.patch("sys.stdout") as stdout:
            self.assertEqual(main(["path"]), 1)
            read.assert_called_once_with(42, 65)
            close.assert_called_once_with(42)
            stdout.buffer.write.assert_called_once_with(b"error bad-char\n")

    def test_check_script_is_offline(self):
        path = ROOT / "check"
        self.assertTrue(os.access(path, os.X_OK))
        content = path.read_bytes()
        self.assertIn(b"python3 -B", content)
        self.assertNotIn(b"mktemp", content)

    def test_packaging_metadata(self):
        content = (ROOT / "pyproject.toml").read_text()
        for item in ['name = "lu-entity-check"', 'version = "0.1.0"', 'build-backend = "setuptools.build_meta"', 'description = "Check one saved Luxembourg entity identifier offline."', 'requires-python = ">=3.9"', 'license = "MIT"', 'lu-entity-check = "lu_entity_check.cli:main"', 'Homepage = "https://github.com/bde-labs/lu-entity-check"', 'Issues = "https://github.com/bde-labs/lu-entity-check/issues"', '"setuptools>=77"', 'packages = ["lu_entity_check"]']:
            with self.subTest(item=item):
                self.assertIn(item, content)

    def test_readme_text(self):
        content = (ROOT / "README.md").read_bytes()
        self.assertEqual(len(content), 2101)
        self.assertEqual(hashlib.md5(content).hexdigest(), "5bcedf936a0e636d2638cdf1038b59af")
        self.assertEqual(content.splitlines()[0], b"A saved Luxembourg entity identifier is eleven digits. The eleventh digit is 0 when the remainder is 0, and it is 11 minus the remainder when that remainder is 2 through 10.")
