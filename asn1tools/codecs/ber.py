"""Basic Encoding Rules (BER) codec.

"""

import time
import math
import binascii
from copy import copy
import datetime

from ..parser import EXTENSION_MARKER
from . import BaseType, format_bytes, DecodeError, ErrorWithLocation
from . import EncodeError
from . import DecodeError
from . import format_or
from . import compiler
from . import utc_time_to_datetime
from . import utc_time_from_datetime
from . import generalized_time_to_datetime
from . import generalized_time_from_datetime
from .compiler import enum_values_as_dict
from .compiler import clean_bit_string_value


class Class(object):
    UNIVERSAL        = 0x00
    APPLICATION      = 0x40
    CONTEXT_SPECIFIC = 0x80
    PRIVATE          = 0xc0


class Encoding(object):
    PRIMITIVE   = 0x00
    CONSTRUCTED = 0x20


class Tag(object):
    END_OF_CONTENTS   = 0x00
    BOOLEAN           = 0x01
    INTEGER           = 0x02
    BIT_STRING        = 0x03
    OCTET_STRING      = 0x04
    NULL              = 0x05
    OBJECT_IDENTIFIER = 0x06
    OBJECT_DESCRIPTOR = 0x07
    EXTERNAL          = 0x08
    REAL              = 0x09
    ENUMERATED        = 0x0a
    EMBEDDED_PDV      = 0x0b
    UTF8_STRING       = 0x0c
    RELATIVE_OID      = 0x0d
    SEQUENCE          = 0x10
    SET               = 0x11
    NUMERIC_STRING    = 0x12
    PRINTABLE_STRING  = 0x13
    T61_STRING        = 0x14
    VIDEOTEX_STRING   = 0x15
    IA5_STRING        = 0x16
    UTC_TIME          = 0x17
    GENERALIZED_TIME  = 0x18
    GRAPHIC_STRING    = 0x19
    VISIBLE_STRING    = 0x1a
    GENERAL_STRING    = 0x1b
    UNIVERSAL_STRING  = 0x1c
    CHARACTER_STRING  = 0x1d
    BMP_STRING        = 0x1e
    DATE              = 0x1f
    TIME_OF_DAY       = 0x20
    DATE_TIME         = 0x21


END_OF_CONTENTS_OCTETS = b'\x00\x00'
TAG_MISMATCH = object()


def flatten(l):
    """
    Flatten irregular nested list
    :param l:
    :return:
    """
    if isinstance(l, (list, tuple)):
        return [a for i in l for a in flatten(i)]
    else:
        return [l]


def is_end_of_data(data, offset, end_offset):
    # Detect end of data
    pass


def detect_end_of_contents_tag(data, offset):
    """
    Determine whether end of contents tag is present at offset in data
    :param bytes data:
    :param int offset:
    :return:
    """
    pass


def check_decode_error(asn_type, decoded_value, data, offset):
    """
    Checks if decode result corresponds to TAG_MISMATCH, if so, raise DecodeTagError
    :return:
    """
    pass


class MissingMandatoryFieldError(DecodeError):
    """
    Error for when there is no data for a mandatory field member
    """
    def __init__(self, member, offset):
        super().__init__('{} is missing and has no default value'.format(member),
                         offset=offset,
                         location=member)


class OutOfByteDataError(DecodeError):
    """
    Error for when running out of / missing data missing when attempting to decode
    """
    pass


class MissingDataError(OutOfByteDataError):
    """
    Special variant of OutOfByteDataError for when remaining data length is less than decoded element length
    """
    def __init__(self, message, offset, expected_length, location=None):
        super().__init__(message, offset, location=location)
        self.expected_length = expected_length


class DecodeTagError(DecodeError):
    """
    ASN.1 tag decode error for BER and DER codecs
    """

    def __init__(self, asn_type, data, offset, location=None):
        """

        :param StandardDecodeMixin, Type asn_type: ASN type instance error occurred for
        :param bytes data: ASN data
        :param int offset:
        :param str location: Name of ASN1 element error occurred in
        """
        pass


class NoEndOfContentsTagError(DecodeError):
    """
    Exception for when end-of-contents tag (00) could not be found for indefinite-length field
    """
    pass


def encode_length_definite(length):
    if length <= 127:
        encoded = bytearray([length])
    else:
        encoded = bytearray()

        while length > 0:
            encoded.append(length & 0xff)
            length >>= 8

        encoded.append(0x80 | len(encoded))
        encoded.reverse()

    return encoded


def decode_length(encoded, offset, enforce_definite=True):
    """
    Decode definite or indefinite length of an ASN.1 node
    :param bytes encoded:
    :param int offset:
    :param bool enforce_definite: Whether to raise error if length is indefinite
    :return:
    """
    pass


def encode_signed_integer(number):
    byte_length = (8 + (number + (number < 0)).bit_length()) // 8
    return number.to_bytes(length=byte_length, byteorder='big', signed=True)


def encode_tag(number, flags):
    if number < 31:
        tag = bytearray([flags | number])
    else:
        tag = bytearray([flags | 0x1f])
        encoded = bytearray()

        while number > 0:
            encoded.append(0x80 | (number & 0x7f))
            number >>= 7

        encoded[0] &= 0x7f
        encoded.reverse()
        tag.extend(encoded)

    return tag


def skip_tag(data, offset):
    pass


def read_tag(data, offset):
    pass


def skip_tag_length_contents(data, offset):
    """
    Get offset position at end of node (skip tag, length and contents)
    :param data:
    :param offset:
    :return:
    """
    pass


def encode_real(data):
    if data == float('inf'):
        data = b'\x40'
    elif data == float('-inf'):
        data = b'\x41'
    elif math.isnan(data):
        data = b'\x42'
    elif data == 0.0:
        data = b''
    else:
        if data >= 0:
            negative_bit = 0
        else:
            negative_bit = 0x40
            data *= -1

        mantissa, exponent = math.frexp(abs(data))
        mantissa = int(mantissa * 2 ** 53)
        lowest_set_bit = compiler.lowest_set_bit(mantissa)
        mantissa >>= lowest_set_bit
        mantissa |= (0x80 << (8 * ((mantissa.bit_length() // 8) + 1)))
        mantissa = binascii.unhexlify(hex(mantissa)[4:].rstrip('L'))
        exponent = (52 - lowest_set_bit - exponent)

        if -129 < exponent < 128:
            exponent = [0x80 | negative_bit, ((0xff - exponent) & 0xff)]
        elif -32769 < exponent < 32768:
            exponent = ((0xffff - exponent) & 0xffff)
            exponent = [0x81 | negative_bit, (exponent >> 8), exponent & 0xff]
        else:
            raise NotImplementedError(
                'REAL exponent {} out of range.'.format(exponent))

        data = bytearray(exponent) + mantissa

    return data


def decode_real_binary(control, data):
    pass


def decode_real_special(control):
    pass


def decode_real_decimal(data):
    pass


def decode_real(data):
    pass


def encode_object_identifier(data):
    identifiers = [int(identifier) for identifier in data.split('.')]

    first_subidentifier = (40 * identifiers[0] + identifiers[1])
    encoded_subidentifiers = encode_object_identifier_subidentifier(
        first_subidentifier)

    for identifier in identifiers[2:]:
        encoded_subidentifiers += encode_object_identifier_subidentifier(
            identifier)

    return encoded_subidentifiers


def encode_object_identifier_subidentifier(subidentifier):
    encoded = [subidentifier & 0x7f]
    subidentifier >>= 7

    while subidentifier > 0:
        encoded.append(0x80 | (subidentifier & 0x7f))
        subidentifier >>= 7

    return encoded[::-1]


def decode_object_identifier(data, offset, end_offset):
    pass


def decode_object_identifier_subidentifier(data, offset):
    pass


class Type(BaseType):
    """
    Base type class for BER types
    """
    def __init__(self, name, type_name, number, flags=0):
        """

        :param str name: Name of type instance
        :param str type_name: ASN1 Type name
        :param int number: Tag number
        :param flags:
        """
        pass

    def decode(self, data, offset, values=None):
        """
        Decode type value from byte data
        :param bytearray data: Binary ASN1 data to decode
        :param int offset: Current byte offset
        :param dict values:
        :return: Tuple of (decoded_value, end_offset)
        """
        raise NotImplementedError()

    def encode(self, data, encoded, values=None):
        """
        Encode value into byte data
        :param data: Value to be encoded
        :param bytearray encoded: Existing byte data to add encoded data to
        :param values:
        :return: None (extend 'encoded' bytearray)
        """
        raise NotImplementedError()

    def set_tag(self, number, flags):
        self.tag = encode_tag(number, flags)
        self.tag_len = len(self.tag)

    def format_tag(self):
        """
        Get formatted hex string representation of this type's tag
        :return:
        """
        pass

    def set_size_range(self, minimum, maximum, has_extension_marker):
        pass


class StandardDecodeMixin(object):
    """
    Type class mixin for standard decoding logic
    (single predefined tag to be matched against, then decode length and contents)
    """
    indefinite_allowed = False  # Whether indefinite length encoding is allowed for this type

    def decode(self, data, offset, values=None):
        """
        Implements standard decode logic (single predefined tag to be matched against, then decode length and contents)
        :param bytearray data: Binary ASN1 data to decode
        :param int offset: Current byte offset
        :param dict values:
        :return: Tuple of (decoded_value, end_offset)
        """
        pass

    def decode_content(self, data, offset, length):
        """
        Type-specific logic to decode content
        :param bytearray data: Binary data to decode
        :param int offset: Offset for start of content bytes
        :param int length: Length of content bytes (None if indefinite)
        :return: Tuple of (decoded_value, end_offset)
        """
        raise NotImplementedError('Type {} does not implement decode_content() method'.format(type(self).__name__))


class StandardEncodeMixin(object):
    """
    Type class mixin for standard encoding logic (append tag + length(content) + content)
    """
    def encode(self, data, encoded, values=None):
        """
        Encode value into byte data
        :param data: Value to be encoded
        :param bytearray encoded: Existing byte data to add encoded data to
        :param values:
        :return:
        """
        encoded_data = bytearray(self.encode_content(data, values=values))
        encoded.extend(self.tag + encode_length_definite(len(encoded_data)) + encoded_data)

    def encode_content(self, data, values=None):
        """
        Encode data value into bytearray
        :param data:
        :param values:
        :return:
        """
        raise NotImplementedError()


class PrimitiveOrConstructedType(Type):
    """
    Base type class for types which can be either primitive or constructed (BitString, OctetString, String)
    """

    def __init__(self, name, type_name, number, segment, flags=0):
        pass

    def set_tag(self, number, flags):
        self.tag = encode_tag(number, flags)
        self.constructed_tag = copy(self.tag)
        self.constructed_tag[0] |= Encoding.CONSTRUCTED
        self.tag_len = len(self.tag)

    def decode(self, data, start_offset, values=None):
        """
        Custom decode logic to handle primitive or constructed types
        Return decoded value and new offset
        """
        pass

    def decode_constructed_contents(self, data, offset, length):
        pass

    def decode_primitive_contents(self, data, offset, length):
        raise NotImplementedError('To be implemented by subclasses.')

    def decode_constructed_segments(self, segments):
        raise NotImplementedError('To be implemented by subclasses.')


class StringType(StandardEncodeMixin, PrimitiveOrConstructedType):

    TAG = None
    ENCODING = None

    def __init__(self, name):
        super(StringType, self).__init__(name,
                                         self.__class__.__name__,
                                         self.TAG,
                                         OctetString(name))

    def encode_content(self, data, values=None):
        return data.encode(self.ENCODING)

    def decode_primitive_contents(self, data, offset, length):
        pass

    def decode_constructed_segments(self, segments):
        pass


class MembersType(StandardEncodeMixin, StandardDecodeMixin, Type):
    indefinite_allowed = True

    def __init__(self, name, tag_name, tag, root_members, additions):
        super(MembersType, self).__init__(name,
                                          tag_name,
                                          tag,
                                          Encoding.CONSTRUCTED)
        self.root_members = root_members
        self.additions = additions

    def set_tag(self, number, flags):
        super(MembersType, self).set_tag(number,
                                         flags | Encoding.CONSTRUCTED)

    def encode_content(self, data, values=None):
        encoded_members = bytearray()

        for member in self.root_members:
            self.encode_member(member, data, encoded_members)


        if self.additions:
            self.encode_additions(data, encoded_members)

        return encoded_members

    def encode_additions(self, data, encoded_members):
        try:
            for addition in self.additions:
                encoded_addition = bytearray()

                if isinstance(addition, list):
                    for member in addition:
                        self.encode_member(member, data, encoded_addition)
                else:
                    self.encode_member(addition,
                                       data,
                                       encoded_addition)

                encoded_members.extend(encoded_addition)
        except EncodeError:
            pass

    def encode_member(self, member, data, encoded_members):
        name = member.name

        if name in data:
            value = data[name]
            try:
                if isinstance(member, AnyDefinedBy):
                    member.encode(value, encoded_members, data)
                elif not member.is_default(value):
                    member.encode(value, encoded_members)
            except ErrorWithLocation as e:
                # Add member location
                e.add_location(member)
                raise e
        elif member.optional:
            pass
        elif not member.has_default():
            raise EncodeError("{} member '{}' not found in {}.".format(
                self.__class__.__name__,
                name,
                data))

    def decode_content(self, data, offset, length):

        pass

    def decode_members(self, members, data, values, offset, end_offset, ignore_missing=False):
        """
        Decode values for members from data starting from offset
        Supports member data encoded in different order than members specified
        :param list members: List of member types
        :param bytearray data:
        :param dict values:
        :param int offset:
        :param int end_offset: End offset of member data (None if indefinite length field)
        :param bool ignore_missing: Whether to not raise DecodeError for missing mandatory fields with no defaults
        :return:
        """
        pass

    def __repr__(self):
        pass


class ArrayType(StandardEncodeMixin, StandardDecodeMixin, Type):
    indefinite_allowed = True

    def __init__(self, name, tag_name, tag, element_type):
        super(ArrayType, self).__init__(name,
                                        tag_name,
                                        tag,
                                        Encoding.CONSTRUCTED)
        self.element_type = element_type

    def set_tag(self, number, flags):
        super(ArrayType, self).set_tag(number,
                                       flags | Encoding.CONSTRUCTED)

    def encode_content(self, data, values=None):
        encoded_elements = bytearray()

        for entry in data:
            self.element_type.encode(entry, encoded_elements)

        return encoded_elements

    def decode_content(self, data, offset, length):

        pass

    def __repr__(self):
        pass


class Boolean(StandardEncodeMixin, StandardDecodeMixin, Type):

    def __init__(self, name):
        super(Boolean, self).__init__(name,
                                      'BOOLEAN',
                                      Tag.BOOLEAN)

    def encode_content(self, data, values=None):
        return bytearray([0xff * data])

    def decode_content(self, data, offset, length):

        pass


class Integer(StandardEncodeMixin, StandardDecodeMixin, Type):

    def __init__(self, name):
        super(Integer, self).__init__(name,
                                      'INTEGER',
                                      Tag.INTEGER)

    def encode_content(self, data, values=None):
        return encode_signed_integer(data)

    def decode_content(self, data, offset, length):
        pass


class Real(StandardEncodeMixin, StandardDecodeMixin, Type):

    def __init__(self, name):
        super(Real, self).__init__(name, 'REAL', Tag.REAL)

    def encode_content(self, data, values=None):
        return encode_real(data)

    def decode_content(self, data, offset, length):
        pass


class Null(StandardDecodeMixin, Type):

    def __init__(self, name):
        super(Null, self).__init__(name, 'NULL', Tag.NULL)

    def is_default(self, value):
        return False

    def encode(self, _, encoded):
        encoded.extend(self.tag)
        encoded.append(0)

    def decode_content(self, data, offset, length):
        pass


class BitString(StandardEncodeMixin, PrimitiveOrConstructedType):

    def __init__(self, name, has_named_bits):
        super(BitString, self).__init__(name,
                                        'BIT STRING',
                                        Tag.BIT_STRING,
                                        self)
        self.has_named_bits = has_named_bits

    def is_default(self, value):
        if self.default is None:
            return False

        clean_value = clean_bit_string_value(value,
                                             self.has_named_bits)
        clean_default = clean_bit_string_value(self.default,
                                               self.has_named_bits)

        return clean_value == clean_default

    def encode_content(self, data, values=None):
        number_of_bytes, number_of_rest_bits = divmod(data[1], 8)
        data = bytearray(data[0])

        if number_of_rest_bits == 0:
            data = data[:number_of_bytes]
            number_of_unused_bits = 0
        else:
            last_byte = data[number_of_bytes]
            last_byte &= ((0xff >> number_of_rest_bits) ^ 0xff)
            data = data[:number_of_bytes]
            data.append(last_byte)
            number_of_unused_bits = (8 - number_of_rest_bits)

        return bytearray([number_of_unused_bits]) + data

    def decode_primitive_contents(self, data, offset, length):
        pass

    def decode_constructed_segments(self, segments):
        pass


class OctetString(StandardEncodeMixin, PrimitiveOrConstructedType):

    def __init__(self, name):
        super(OctetString, self).__init__(name,
                                          'OCTET STRING',
                                          Tag.OCTET_STRING,
                                          self)

    def encode_content(self, data, values=None):
        return data

    def decode_primitive_contents(self, data, offset, length):
        pass

    def decode_constructed_segments(self, segments):
        pass


class ObjectIdentifier(StandardEncodeMixin, StandardDecodeMixin, Type):

    def __init__(self, name):
        super(ObjectIdentifier, self).__init__(name,
                                               'OBJECT IDENTIFIER',
                                               Tag.OBJECT_IDENTIFIER)

    def encode_content(self, data, values=None):
        return encode_object_identifier(data)

    def decode_content(self, data, offset, length):

        pass


class Enumerated(StandardEncodeMixin, StandardDecodeMixin, Type):

    def __init__(self, name, values, numeric):
        pass

    def format_names(self):
        return format_or(sorted(list(self.value_to_data.values())))

    def format_values(self):
        return format_or(sorted(list(self.value_to_data)))

    def encode_content(self, data, values=None):
        try:
            value = self.data_to_value[data]
        except KeyError:
            raise EncodeError(
                "Expected enumeration value {}, but got '{}'.".format(
                    self.format_names(),
                    data))

        return encode_signed_integer(value)

    def decode_content(self, data, offset, length):

        pass


class Sequence(MembersType):

    def __init__(self, name, root_members, additions):
        super(Sequence, self).__init__(name,
                                       'SEQUENCE',
                                       Tag.SEQUENCE,
                                       root_members,
                                       additions)


class SequenceOf(ArrayType):

    def __init__(self, name, element_type):
        super(SequenceOf, self).__init__(name,
                                         'SEQUENCE OF',
                                         Tag.SEQUENCE,
                                         element_type)


class Set(MembersType):

    def __init__(self, name, root_members, additions):
        super(Set, self).__init__(name,
                                  'SET',
                                  Tag.SET,
                                  root_members,
                                  additions)


class SetOf(ArrayType):

    def __init__(self, name, element_type):
        super(SetOf, self).__init__(name,
                                    'SET OF',
                                    Tag.SET,
                                    element_type)


class Choice(Type):

    def __init__(self, name, root_members, additions):
        pass

    def add_tags(self, members):
        for member in members:
            tags = self.get_member_tags(member)

            for tag in tags:
                self.tag_to_member[tag] = member

    def get_member_tags(self, member):
        tags = []

        if isinstance(member, Choice):
            tags = self.get_choice_tags(member)
        elif isinstance(member, Recursive):
            if member.inner is None:
                member.choice_parents.append(self)
            else:
                tags = self.get_member_tags(member.inner)
        else:
            tags.append(bytes(member.tag))

            if hasattr(member, 'constructed_tag'):
                tags.append(bytes(member.constructed_tag))

        return tags

    def get_choice_tags(self, choice):
        tags = []

        for member in choice.members:
            tags.extend(self.get_member_tags(member))

        return tags

    def format_tag(self):
        pass

    def format_names(self):
        return format_or(sorted([member.name for member in self.members]))

    def encode(self, data, encoded, values=None):
        try:
            member = self.name_to_member[data[0]]
        except KeyError:
            raise EncodeError(
                "Expected choice {}, but got '{}'.".format(
                    self.format_names(),
                    data[0]))
        try:
            member.encode(data[1], encoded)
        except ErrorWithLocation as e:
            # Add member location
            e.add_location(member)
            raise e

    def decode(self, data, offset, values=None):
        pass

    def __repr__(self):
        pass


class UTF8String(StringType):

    TAG = Tag.UTF8_STRING
    ENCODING = 'utf-8'


class NumericString(StringType):

    TAG = Tag.NUMERIC_STRING
    ENCODING = 'ascii'


class PrintableString(StringType):

    TAG = Tag.PRINTABLE_STRING
    ENCODING = 'ascii'


class IA5String(StringType):

    TAG = Tag.IA5_STRING
    ENCODING = 'ascii'


class VisibleString(StringType):

    TAG = Tag.VISIBLE_STRING
    ENCODING = 'ascii'


class GeneralString(StringType):

    TAG = Tag.GENERAL_STRING
    ENCODING = 'latin-1'


class BMPString(StringType):

    TAG = Tag.BMP_STRING
    ENCODING = 'utf-16-be'


class GraphicString(StringType):

    TAG = Tag.GRAPHIC_STRING
    ENCODING = 'latin-1'


class UniversalString(StringType):

    TAG = Tag.UNIVERSAL_STRING
    ENCODING = 'utf-32-be'


class TeletexString(StringType):

    TAG = Tag.T61_STRING
    ENCODING = 'iso-8859-1'


class ObjectDescriptor(GraphicString):

    TAG = Tag.OBJECT_DESCRIPTOR


class UTCTime(StandardEncodeMixin, StandardDecodeMixin, Type):

    def __init__(self, name):
        super(UTCTime, self).__init__(name,
                                      'UTCTime',
                                      Tag.UTC_TIME)

    def encode_content(self, data, values=None):
        return utc_time_from_datetime(data).encode('ascii')

    def decode_content(self, data, offset, length):

        pass


class GeneralizedTime(StandardEncodeMixin, StandardDecodeMixin, Type):

    def __init__(self, name):
        super(GeneralizedTime, self).__init__(name,
                                              'GeneralizedTime',
                                              Tag.GENERALIZED_TIME)

    def encode_content(self, data, values=None):
        return generalized_time_from_datetime(data).encode('ascii')

    def decode_content(self, data, offset, length):

        pass


class Date(StandardEncodeMixin, StandardDecodeMixin, Type):

    def __init__(self, name):
        super(Date, self).__init__(name, 'DATE', Tag.DATE)

    def encode_content(self, data, values=None):
        return str(data).replace('-', '').encode('ascii')

    def decode_content(self, data, offset, length):

        pass


class TimeOfDay(StandardEncodeMixin, StandardDecodeMixin, Type):

    def __init__(self, name):
        super(TimeOfDay, self).__init__(name,
                                        'TIME-OF-DAY',
                                        Tag.TIME_OF_DAY)

    def encode_content(self, data, values=None):
        return str(data).replace(':', '').encode('ascii')

    def decode_content(self, data, offset, length):

        pass


class DateTime(StandardEncodeMixin, StandardDecodeMixin, Type):

    def __init__(self, name):
        super(DateTime, self).__init__(name,
                                       'DATE-TIME',
                                       Tag.DATE_TIME)

    def encode_content(self, data, values=None):
        return '{:04d}{:02d}{:02d}{:02d}{:02d}{:02d}'.format(*data.timetuple()).encode('ascii')

    def decode_content(self, data, offset, length):

        pass


class Any(Type):

    def __init__(self, name):
        super(Any, self).__init__(name, 'ANY', None)

    def encode(self, data, encoded):
        encoded.extend(data)

    def decode(self, data, offset, values=None):
        pass


class AnyDefinedBy(Type):

    def __init__(self, name, type_member, choices):
        super(AnyDefinedBy, self).__init__(name,
                                           'ANY DEFINED BY',
                                           None,
                                           None)
        self.type_member = type_member
        self.choices = choices

    def encode(self, data, encoded, values):
        if self.choices:
            try:
                self.choices[values[self.type_member]].encode(data, encoded)
            except KeyError:
                raise EncodeError('Bad AnyDefinedBy choice {}.'.format(
                    values[self.type_member]))
        else:
            encoded.extend(data)

    def decode(self, data, offset, values):
        """

        :param data:
        :param int offset: Byte offset in ASN1 data
        :param dict values: Dictionary of already decoded values in containing type
        :return:
        """
        pass


class ExplicitTag(StandardEncodeMixin, StandardDecodeMixin, Type):
    # no_error_location = True
    indefinite_allowed = True

    def __init__(self, name, inner):
        super(ExplicitTag, self).__init__(name, 'ExplicitTag', None)
        self.inner = inner

    def set_default(self, value):
        self.inner.set_default(value)

    def get_default(self):
        pass

    def is_default(self, value):
        return self.inner.is_default(value)

    def has_default(self):
        return self.inner.has_default()

    def set_tag(self, number, flags):
        super(ExplicitTag, self).set_tag(number,
                                         flags | Encoding.CONSTRUCTED)

    def encode_content(self, data, values=None):
        encoded_inner = bytearray()
        self.inner.encode(data, encoded_inner)
        return encoded_inner

    def decode_content(self, data, offset, length):

        pass


class Recursive(compiler.Recursive, Type):

    def __init__(self, name, type_name, module_name):
        super(Recursive, self).__init__(name, 'RECURSIVE', None)
        self.type_name = type_name
        self.module_name = module_name
        self.tag_number = None
        self.tag_flags = None
        self.inner = None
        self.choice_parents = []

    def set_tag(self, number, flags):
        self.tag_number = number
        self.tag_flags = flags

    def set_inner_type(self, inner):
        self.inner = copy(inner)

        if self.tag_number is not None:
            self.inner.set_tag(self.tag_number, self.tag_flags)

        for choice_parent in self.choice_parents:
            choice_parent.add_tags([self])

    def encode(self, data, encoded, values=None):
        self.inner.encode(data, encoded)

    def decode(self, data, offset, values=None):
        pass


class CompiledType(compiler.CompiledType):

    def encode(self, data):
        encoded = bytearray()
        try:
            self._type.encode(data, encoded)
        except ErrorWithLocation as e:
            # Add member location
            e.add_location(self._type)
            raise e

        return encoded

    def decode(self, data):
        pass

    def decode_with_length(self, data):
        """
        Decode and return decoded values as well as length of binary data decoded
        :param data:
        :return:
        """
        pass


def get_tag_no_encoding(member):
    pass


class Compiler(compiler.Compiler):

    def process_type(self, type_name, type_descriptor, module_name):
        compiled_type = self.compile_type(type_name,
                                          type_descriptor,
                                          module_name)

        return CompiledType(compiled_type)

    def compile_implicit_type(self, name, type_descriptor, module_name):
        type_name = type_descriptor['type']

        if type_name == 'SEQUENCE':
            compiled = Sequence(
                name,
                *self.compile_members(type_descriptor['members'],
                                      module_name))
        elif type_name == 'SEQUENCE OF':
            compiled = SequenceOf(name,
                                  self.compile_type('',
                                                    type_descriptor['element'],
                                                    module_name))
        elif type_name == 'SET':
            compiled = Set(
                name,
                *self.compile_members(type_descriptor['members'],
                                      module_name,
                                      sort_by_tag=True))
        elif type_name == 'SET OF':
            compiled = SetOf(name,
                             self.compile_type('',
                                               type_descriptor['element'],
                                               module_name))
        elif type_name == 'CHOICE':
            compiled = Choice(
                name,
                *self.compile_members(type_descriptor['members'],
                                      module_name))
        elif type_name == 'INTEGER':
            compiled = Integer(name)
        elif type_name == 'REAL':
            compiled = Real(name)
        elif type_name == 'ENUMERATED':
            compiled = Enumerated(name,
                                  self.get_enum_values(type_descriptor,
                                                       module_name),
                                  self._numeric_enums)
        elif type_name == 'BOOLEAN':
            compiled = Boolean(name)
        elif type_name == 'OBJECT IDENTIFIER':
            compiled = ObjectIdentifier(name)
        elif type_name == 'OCTET STRING':
            compiled = OctetString(name)
        elif type_name == 'TeletexString':
            compiled = TeletexString(name)
        elif type_name == 'NumericString':
            compiled = NumericString(name)
        elif type_name == 'PrintableString':
            compiled = PrintableString(name)
        elif type_name == 'IA5String':
            compiled = IA5String(name)
        elif type_name == 'VisibleString':
            compiled = VisibleString(name)
        elif type_name == 'GeneralString':
            compiled = GeneralString(name)
        elif type_name == 'UTF8String':
            compiled = UTF8String(name)
        elif type_name == 'BMPString':
            compiled = BMPString(name)
        elif type_name == 'GraphicString':
            compiled = GraphicString(name)
        elif type_name == 'UTCTime':
            compiled = UTCTime(name)
        elif type_name == 'UniversalString':
            compiled = UniversalString(name)
        elif type_name == 'GeneralizedTime':
            compiled = GeneralizedTime(name)
        elif type_name == 'DATE':
            compiled = Date(name)
        elif type_name == 'TIME-OF-DAY':
            compiled = TimeOfDay(name)
        elif type_name == 'DATE-TIME':
            compiled = DateTime(name)
        elif type_name == 'BIT STRING':
            has_named_bits = ('named-bits' in type_descriptor)
            compiled = BitString(name, has_named_bits)
        elif type_name == 'ANY':
            compiled = Any(name)
        elif type_name == 'ANY DEFINED BY':
            choices = {}

            for key, value in type_descriptor['choices'].items():
                choices[key] = self.compile_type(key,
                                                 value,
                                                 module_name)

            compiled = AnyDefinedBy(name,
                                    type_descriptor['value'],
                                    choices)
        elif type_name == 'NULL':
            compiled = Null(name)
        elif type_name == 'EXTERNAL':
            compiled = Sequence(
                name,
                *self.compile_members(self.external_type_descriptor()['members'],
                                      module_name))
            compiled.set_tag(Tag.EXTERNAL, 0)
        elif type_name == 'ObjectDescriptor':
            compiled = ObjectDescriptor(name)
        else:
            if type_name in self.types_backtrace:
                compiled = Recursive(name,
                                     type_name,
                                     module_name)
                self.recursive_types.append(compiled)
            else:
                compiled = self.compile_user_type(name,
                                                  type_name,
                                                  module_name)

        return compiled

    def compile_type(self, name, type_descriptor, module_name):
        module_name = self.get_module_name(type_descriptor, module_name)
        compiled = self.compile_implicit_type(name,
                                              type_descriptor,
                                              module_name)

        if self.is_explicit_tag(type_descriptor):
            compiled = ExplicitTag(name, compiled)

        # Set any given tag.
        if 'tag' in type_descriptor:
            compiled = self.copy(compiled)
            tag = type_descriptor['tag']
            class_ = tag.get('class', None)

            if class_ == 'APPLICATION':
                flags = Class.APPLICATION
            elif class_ == 'PRIVATE':
                flags = Class.PRIVATE
            elif class_ == 'UNIVERSAL':
                flags = 0
            else:
                flags = Class.CONTEXT_SPECIFIC

            compiled.set_tag(tag['number'], flags)

        return compiled

    def compile_members(self,
                        members,
                        module_name,
                        sort_by_tag=False):
        compiled_members = []
        in_extension = False
        additions = None

        for member in members:
            if member == EXTENSION_MARKER:
                in_extension = not in_extension

                if in_extension:
                    additions = []
            elif in_extension:
                self.compile_extension_member(member,
                                              module_name,
                                              additions)
            else:
                self.compile_root_member(member,
                                         module_name,
                                         compiled_members)

        if sort_by_tag:
            compiled_members = sorted(compiled_members, key=get_tag_no_encoding)

        return compiled_members, additions

    def compile_extension_member(self,
                                 member,
                                 module_name,
                                 additions):
        if isinstance(member, list):
            compiled_group = []

            for memb in member:
                compiled_member = self.compile_member(memb,
                                                      module_name)
                compiled_group.append(compiled_member)

            additions.append(compiled_group)
        else:
            compiled_member = self.compile_member(member,
                                                  module_name)
            additions.append(compiled_member)


def compile_dict(specification, numeric_enums=False):
    return Compiler(specification, numeric_enums).process()


def decode_full_length(data):
    """
    Get total byte length of ASN1 element (tag + contents length)
    :param data:
    :return:
    """
    pass


