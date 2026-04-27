"""Unaligned Packed Encoding Rules (UPER) Rust source code codec generator.

"""

from .utils import ENCODER_AND_DECODER_STRUCTS
from .utils import ENCODER_ABORT
from .utils import DECODER_ABORT
from .utils import Generator
from .utils import is_user_type
from .utils import indent_lines
from .utils import dedent_lines
from .utils import make_camel_case
from ...codecs import uper


ENCODER_INIT = '''\
    fn new(dst: &'a mut [u8]) -> Encoder {
        Encoder {
            size: 8 * dst.len(),
            buf: dst,
            pos: 0,
            error: None
        }
    }\
'''

ENCODER_GET_RESULT = '''
    fn get_result(&self) -> Result<usize, Error> {
        if self.error.is_none() {
            return Ok((self.pos + 7) / 8);
        } else {
            return Err(self.error.unwrap());
        }
    }\
'''

ENCODER_ALLOC = '''
    fn alloc(&mut self, size: usize) -> Result<usize, ()> {
        if self.pos + size <= self.size {
            let pos = self.pos;
            self.pos += size;
            Ok(pos)
        } else {
            self.abort(Error::OutOfMemory);
            Err(())
        }
    }\
'''

ENCODER_APPEND_BIT = '''
    fn append_bit(&mut self, value: u8) {
        if let Ok(pos) = self.alloc(1) {
            if pos % 8 == 0 {
                self.buf[pos / 8] = 0;
            }

            self.buf[pos / 8] |= value << (7 - (pos % 8));
        }
    }\
'''

ENCODER_APPEND_BYTES = '''
    fn append_bytes(&mut self, buf: &[u8]) {
        if let Ok(pos) = self.alloc(8 * buf.len()) {
            let byte_pos = pos / 8;
            let pos_in_byte = pos % 8;

            if pos_in_byte == 0 {
                self.buf.get_mut(byte_pos..byte_pos + buf.len())
                    .unwrap()
                    .copy_from_slice(buf.get(0..buf.len()).unwrap());
            } else {
                for i in 0..buf.len() {
                    self.buf[byte_pos + i] |= buf[i] >> pos_in_byte;
                    self.buf[byte_pos + i + 1] = buf[i] << (8 - pos_in_byte);
                }
            }
        }
    }\
'''

ENCODER_APPEND_U8 = '''
    fn append_u8(&mut self, value: u8) {
        self.append_bytes(&value.to_be_bytes());
    }\
'''

ENCODER_APPEND_U16 = '''
    fn append_u16(&mut self, value: u16) {
        self.append_bytes(&value.to_be_bytes());
    }\
'''

ENCODER_APPEND_U32 = '''
    fn append_u32(&mut self, value: u32) {
        self.append_bytes(&value.to_be_bytes());
    }\
'''

ENCODER_APPEND_U64 = '''
    fn append_u64(&mut self, value: u64) {
        self.append_bytes(&value.to_be_bytes());
    }\
'''

ENCODER_APPEND_I8 = '''
    fn append_i8(&mut self, value: i8) {
        self.append_u8((value as u8).wrapping_add(128));
    }\
'''

ENCODER_APPEND_I16 = '''
    fn append_i16(&mut self, value: i16) {
        self.append_u16((value as u16).wrapping_add(32768));
    }\
'''

ENCODER_APPEND_I32 = '''
    fn append_i32(&mut self, value: i32) {
        self.append_u32((value as u32).wrapping_add(2147483648));
    }\
'''

ENCODER_APPEND_I64 = '''
    fn append_i64(&mut self, value: i64) {
        self.append_u64((value as u64).wrapping_add(9223372036854775808));
    }\
'''

ENCODER_APPEND_BOOL = '''
    fn append_bool(&mut self, value: bool) {
        self.append_bit(value as u8);
    }\
'''

ENCODER_APPEND_NON_NEGATIVE_BINARY_INTEGER = '''
    fn append_non_negative_binary_integer(&mut self, value: u64, size: usize) {
        for i in 0..size {
            self.append_bit((value >> (size - i - 1)) as u8 & 1);
        }
    }\
'''

DECODER_INIT = '''
    fn new(src: &'a[u8]) -> Decoder {
        Decoder {
            buf: src,
            size: 8 * src.len(),
            pos: 0,
            error: None
        }
    }\
'''

DECODER_GET_RESULT = '''
    fn get_result(&self) -> Result<usize, Error> {
        if self.error.is_none() {
            Ok((self.pos + 7) / 8)
        } else {
            Err(self.error.unwrap())
        }
    }\
'''

DECODER_FREE = '''
    fn free(&mut self, size: usize) -> Result<usize, ()> {
        if self.pos + size <= self.size {
            let pos = self.pos;
            self.pos += size;
            Ok(pos)
        } else {
            self.abort(Error::OutOfData);
            Err(())
        }
    }\
'''

DECODER_READ_BIT = '''
    fn read_bit(&mut self) -> u8 {
        if let Ok(pos) = self.free(1) {
            (self.buf[pos / 8] >> (7 - (pos % 8))) & 1
        } else {
            0
        }
    }\
'''

DECODER_READ_BYTES = '''
    fn read_bytes(&mut self, buf: &mut [u8]) {
        if let Ok(pos) = self.free(8 * buf.len()) {
            let byte_pos = pos / 8;
            let pos_in_byte = pos % 8;

            if pos_in_byte == 0 {
                buf.copy_from_slice(
                    self.buf.get(byte_pos..byte_pos + buf.len()).unwrap());
            } else {
                for i in 0..buf.len() {
                    buf[i] = self.buf[byte_pos + i] << pos_in_byte;
                    buf[i] |= self.buf[byte_pos + i + 1] >> (8 - pos_in_byte);
                }
            }
        }
    }\
'''

DECODER_READ_U8 = '''
    fn read_u8(&mut self) -> u8 {
        let mut buf = [0; 1];

        self.read_bytes(&mut buf);

        u8::from_be_bytes(buf)
    }\
'''

DECODER_READ_U16 = '''
    fn read_u16(&mut self) -> u16 {
        let mut buf = [0; 2];

        self.read_bytes(&mut buf);

        u16::from_be_bytes(buf)
    }\
'''

DECODER_READ_U32 = '''
    fn read_u32(&mut self) -> u32 {
        let mut buf = [0; 4];

        self.read_bytes(&mut buf);

        u32::from_be_bytes(buf)
    }\
'''

DECODER_READ_U64 = '''
    fn read_u64(&mut self) -> u64 {
        let mut buf = [0; 8];

        self.read_bytes(&mut buf);

        u64::from_be_bytes(buf)
    }\
'''

DECODER_READ_I8 = '''
    fn read_i8(&mut self) -> i8 {
        self.read_u8().wrapping_sub(128) as i8
    }\
'''

DECODER_READ_I16 = '''
    fn read_i16(&mut self) -> i16 {
        self.read_u16().wrapping_sub(32768) as i16
    }\
'''

DECODER_READ_I32 = '''
    fn read_i32(&mut self) -> i32 {
        self.read_u32().wrapping_sub(2147483648) as i32
    }\
'''

DECODER_READ_I64 = '''
    fn read_i64(&mut self) -> i64 {
        self.read_u64().wrapping_sub(9223372036854775808) as i64
    }\
'''

DECODER_READ_BOOL = '''
    fn read_bool(&mut self) -> bool {
        self.read_bit() != 0
    }\
'''

DECODER_READ_NON_NEGATIVE_BINARY_INTEGER = '''
    fn read_non_negative_binary_integer(&mut self, size: usize) -> u64 {
        let mut value: u64 = 0;

        for _ in 0..size {
            value <<= 1;
            value |= self.read_bit() as u64;
        }

        value
    }\
'''


def does_bits_match_range(number_of_bits, minimum, maximum):
    pass


class _Generator(Generator):

    def format_real(self):
        pass

    def get_enumerated_values(self, type_):
        pass

    def get_choice_members(self, type_):
        pass

    def format_type(self, type_, checker):
        pass

    def generate_type_declaration_process(self, type_, checker):
        pass

    def generate_definition_inner_process(self, type_, checker):
        pass

    def format_integer_inner(self, type_, checker):
        pass

    def format_boolean_inner(self):
        pass

    def format_real_inner(self):
        pass

    def format_sequence_inner(self, type_, checker):
        pass

    def format_octet_string_inner(self, type_, checker):
        pass

    def format_user_type_inner(self):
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

    def generate_encoder(self, definitions):
        pass

    def generate_decoder(self, definitions):
        pass

    def generate_helpers(self, definitions):
        pass


def generate(compiled):
    pass
