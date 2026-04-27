"""The top level of the ASN.1 tools package contains commonly used
functions and classes, and the command line interface.

"""

import sys
import os
import argparse
import binascii
import logging
from pprint import pformat


try:
    from prompt_toolkit.completion import WordCompleter
    from prompt_toolkit import PromptSession
    from prompt_toolkit.history import FileHistory
    from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
    has_prompt_toolkit = True
except ImportError:
    has_prompt_toolkit = False


from .compiler import compile_dict
from .compiler import compile_string
from .compiler import compile_files
from .compiler import pre_process_dict
from .parser import parse_string
from .parser import parse_files
from .parser import ParseError
from .errors import Error
from .errors import EncodeError
from .errors import DecodeError
from .errors import CompileError
from .errors import ConstraintsError
from . source import c
from . source import rust
from .version import __version__


__author__ = 'Erik Moqvist'


class ArgumentParserError(Error):
    pass


class ArgumentParser(argparse.ArgumentParser):

    def exit(self, status=0, message=None):
        pass

    def error(self, message):
        pass


def _import_module(pyfilepath):
    pass


def _convert_hexstring(input_spec,
                       output_spec,
                       output_codec,
                       type_name,
                       hexstring):
    pass


def _compile_files(specs, input_codec, output_codec, cache_dir):
    pass


def _do_convert(args):
    pass


def _handle_command_compile(line):
    pass


def _handle_command_convert(line, input_spec, output_spec, output_codec):
    pass


def _handle_command_help():
    pass


def _do_shell(_args):
    pass


def _do_parse(args):
    pass


def _do_generate_c_source(args):
    pass


def _do_generate_rust_source(args):
    pass


def _main():
    pass
