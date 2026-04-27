"""Basic Octet Encoding Rules (OER) C source code codec generator.

"""
from operator import itemgetter

import bitstruct
import textwrap

from .utils import ENCODER_AND_DECODER_STRUCTS
from .utils import Generator
from .utils import camel_to_snake_case
from .utils import is_user_type
from .utils import indent_lines
from .utils import dedent_lines
from .utils import canonical
from .oer_functions import functions
from ...codecs import oer


def get_encoded_real_lengths(type_):
    pass


def get_sequence_optionals(type_):
    pass


def get_sequence_extension_bit(type_):
    pass


def get_sequence_present_mask_length(optionals, extension_bit):
    pass


def get_length_determinant_length(length):
    pass


def add_encoded_lengths(lengths):
    pass


def encoded_lengths_as_string(lengths):
    pass


def get_sequence_additions_mask_length(additions):
    pass


def format_null_inner():
    pass


class _Generator(Generator):

    def __init__(self, namespace):
        super(_Generator, self).__init__(namespace)
        self.additional_helpers = {}

    def format_real(self, type_):
        pass

    def get_enumerated_value_length(self, value):
        pass

    def get_enumerated_values(self, type_):
        pass

    def get_choice_members(self, type_):
        pass

    def format_default(self, type_):
        pass

    def format_type(self, type_, checker):
        pass

    def get_encoded_type_lengths(self, type_, checker):
        pass

    def generate_type_declaration_process(self, type_, checker):
        pass

    def format_integer_inner(self, checker):
        pass

    def format_bit_string_inner(self, checker):
        pass

    def get_encoded_integer_lengths(self, checker):
        pass

    def format_boolean_inner(self):
        pass

    def format_real_inner(self, type_):
        pass

    def format_sequence_inner(self, type_, checker):
        pass

    def format_sequence_additions(self, type_, checker):
        pass

    def get_encoded_sequence_lengths(self, type_, checker):
        pass

    def format_octet_string_inner(self, checker):
        pass

    def get_encoded_octet_string_lengths(self, type_, checker):
        pass

    def format_user_type_inner(self, type_name, module_name):
        pass

    def format_choice_inner(self, type_, checker):
        pass

    def get_encoded_choice_lengths(self, type_, checker):
        pass

    def format_enumerated_inner(self, type_):
        pass

    def get_encoded_enumerated_length(self, type_):
        pass

    def format_sequence_of_inner(self, type_, checker):
        pass

    def get_encoded_sequence_of_lengths(self, type_, checker):
        pass

    def format_type_inner(self, type_, checker):
        pass

    def generate_definition_inner_process(self, type_, checker):
        pass

    def is_complex_user_type(self, type_):
        pass

    def is_buffer_type(self, type_):
        pass

    def generate_helpers(self, definitions):
        pass


def generate(compiled, namespace):
    pass
