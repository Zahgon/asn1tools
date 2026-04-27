import re

from ...errors import Error


TYPE_DECLARATION_FMT = '''\
/// Type {type_name} in module {module_name}.
{members}
'''

DEFINITION_FMT = '''
impl {module_name}{type_name} {{
    pub fn encode(&mut self, mut dst: &mut [u8]) -> Result<usize, Error> {{
        let mut encoder = Encoder::new(&mut dst);

        self.encode_inner(&mut encoder);

        encoder.get_result()
    }}

    pub fn decode(&mut self, src: &[u8]) -> Result<usize, Error> {{
        let mut decoder = Decoder::new(&src);

        self.decode_inner(&mut decoder);

        decoder.get_result()
    }}

    fn encode_inner(&mut self, encoder: &mut Encoder) {{
{encode_body}\
    }}

    fn decode_inner(&mut self, decoder: &mut Decoder) {{
{decode_body}\
    }}
}}
'''

ENCODER_AND_DECODER_STRUCTS = '''\
#[derive(Debug, PartialEq, Copy, Clone)]
pub enum Error {
    BadChoice,
    BadEnum,
    BadLength,
    OutOfData,
    OutOfMemory
}

struct Encoder<'a> {
    buf: &'a mut [u8],
    size: usize,
    pos: usize,
    error: Option<Error>
}

struct Decoder<'a> {
    buf: &'a[u8],
    size: usize,
    pos: usize,
    error: Option<Error>
}
'''

ENCODER_ABORT = '''
    fn abort(&mut self, error: Error) {
        if self.error.is_none() {
            self.error = Some(error);
        }
    }\
'''

DECODER_ABORT = '''
    fn abort(&mut self, error: Error) {
        if self.error.is_none() {
            self.error = Some(error);
        }
    }\
'''


class _MembersBacktracesContext(object):

    def __init__(self, backtraces, member_name):
        self.backtraces = backtraces
        self.member_name = member_name

    def __enter__(self):
        pass

    def __exit__(self, *args):
        pass


class _UserType(object):

    def __init__(self,
                 type_name,
                 module_name,
                 type_code,
                 used_user_types):
        self.type_name = type_name
        self.module_name = module_name
        self.type_code = type_code
        self.used_user_types = used_user_types


class Generator(object):

    def __init__(self):
        self.namespace = 'a'
        self.asn1_members_backtrace = []
        self.c_members_backtrace = []
        self.module_name = None
        self.type_name = None
        self.helper_lines = []
        self.base_variables = set()
        self.used_suffixes_by_base_variables = {}
        self.encode_variable_lines = []
        self.decode_variable_lines = []
        self.used_user_types = []

    def reset_type(self):
        pass

    @property
    def module_name_snake(self):
        pass

    @property
    def type_name_snake(self):
        pass

    def type_length(self, minimum, maximum):
        # Make sure it fits in 64 bits.
        pass

    def format_type_name(self, minimum, maximum):
        pass

    @property
    def location(self):
        pass

    def location_inner(self, default='value', end=''):
        pass

    def location_error(self):
        pass

    def members_backtrace_push(self, member_name):
        pass

    def asn1_members_backtrace_push(self, member_name):
        pass

    def c_members_backtrace_push(self, member_name):
        pass

    def get_member_checker(self, checker, name):
        pass

    def add_unique_variable(self, name):
        pass

    def error(self, message):
        pass

    def format_integer(self, checker):
        pass

    def format_boolean(self):
        pass

    def format_octet_string(self, checker):
        pass

    def format_sequence(self, type_, checker):
        pass

    def format_sequence_of(self, type_, checker):
        pass

    def format_enumerated(self, type_):
        pass

    def format_choice(self, type_, checker):
        pass

    def format_user_type(self, type_name, module_name):
        pass

    def format_sequence_inner_member(self,
                                     member,
                                     checker,
                                     default_condition_by_member_name):
        pass

    def generate_type_declaration(self, compiled_type):
        pass

    def generate_definition(self, compiled_type):
        pass

    def generate(self, compiled):
        pass

    def format_type(self, type_, checker):
        raise NotImplementedError('To be implemented by subclasses.')

    def format_type_inner(self, type_, checker):
        raise NotImplementedError('To be implemented by subclasses.')

    def get_enumerated_values(self, type_):
        raise NotImplementedError('To be implemented by subclasses.')

    def get_choice_members(self, type_):
        raise NotImplementedError('To be implemented by subclasses.')

    def generate_type_declaration_process(self, type_, checker):
        raise NotImplementedError('To be implemented by subclasses.')

    def generate_definition_inner_process(self, type_, checker):
        raise NotImplementedError('To be implemented by subclasses.')

    def generate_helpers(self, definitions):
        raise NotImplementedError('To be implemented by subclasses.')


def canonical(value):
    """Replace anything but 'a-z', 'A-Z' and '0-9' with '_'.

    """
    pass


def camel_to_snake_case(value):
    pass


def make_camel_case(value):
    pass


def join_lines(lines, suffix):
    pass


def is_user_type(type_):
    pass


def strip_blank_lines(lines):
    pass


def indent_lines(lines, width=4):
    pass


def dedent_lines(lines, width=4):
    pass


def sort_user_types_by_used_user_types(user_types):
    pass


def is_inline_member_lines(member_lines):
    pass
