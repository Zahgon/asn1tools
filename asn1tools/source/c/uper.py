"""Unaligned Packed Encoding Rules (UPER) C source code codec generator.

"""
import textwrap

from .utils import ENCODER_AND_DECODER_STRUCTS
from .utils import Generator
from .utils import camel_to_snake_case
from .utils import is_user_type
from .utils import indent_lines
from .utils import dedent_lines
from .utils import canonical
from .uper_functions import functions
from ...codecs import uper


def does_bits_match_range(number_of_bits, minimum, maximum):
    pass


class _Generator(Generator):

    def format_real(self):
        pass

    def get_enumerated_values(self, type_):
        pass

    def get_choice_members(self, type_):
        pass

    def format_default(self, type_):
        pass

    def format_type(self, type_, checker):
        pass

    def generate_type_declaration_process(self, type_, checker):
        pass

    def generate_definition_inner_process(self, type_, checker):
        pass

    def format_integer_inner(self, type_, checker):
        pass

    def format_bit_string_inner(self, type_, checker):
        pass

    def format_boolean_inner(self):
        pass

    def format_real_inner(self):
        pass

    def format_sequence_inner(self, type_, checker):
        pass

    def format_octet_string_inner(self, type_, checker):
        pass

    def format_user_type_inner(self, type_name, module_name):
        pass

    def format_choice_inner(self, type_, checker):
        pass

    def format_enumerated_inner(self, type_):
        pass

    def format_null_inner(self):
        pass

    def format_sequence_of_inner(self, type_, checker):
        pass

    def format_type_inner(self, type_, checker):
        pass

    def is_complex_user_type(self, type_):
        pass

    def is_buffer_type(self, type_):
        pass

    def generate_helpers(self, definitions):
        pass


def generate(compiled, namespace):
    pass
