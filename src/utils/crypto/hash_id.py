"""
Generate a youtube like hash based in 64 bits. Short sized with high capacity.
"""

import random as rand

__64SYMBOLS__ = b"0123456789" \
                b"abcdefghijklmnopqrstuvwxyz" \
                b"ABCDEFGHIJKLMNOPQRSTUVWXYZ" \
                b"_-"

__32SYMBOLS__ = b"23456789ABCDEFGHIJKLMNPRSTUVWXYZ"

__BITS_PER_32_LETTER__ = 5
__32_LETTER_MASK__ = (1 << __BITS_PER_32_LETTER__) - 1

__BITS_PER_64_LETTER__ = 6
__64_LETTER_MASK__ = (1 << __BITS_PER_64_LETTER__) - 1


def rand_64_bytes(n):
    cache = rand.getrandbits(__BITS_PER_64_LETTER__ * n)
    return bytes(__64SYMBOLS__[(cache >> (i * __BITS_PER_64_LETTER__)) &
                               __64_LETTER_MASK__] for i in range(0, n))


def rand_64_string(n):
    """
    Generate a random string with n char. Each char will be a number from 0-9,
    a letter capital or not, a - or _.
    :param n: Length of the output
    :return: String with size n.
    """
    return rand_64_bytes(n).decode()


def generate_64_hash():
    return rand_64_string(32)


def rand_32_bytes(n):
    cache = rand.getrandbits(__BITS_PER_32_LETTER__ * n)
    return bytes(__32SYMBOLS__[(cache >> (i * __BITS_PER_32_LETTER__)) &
                               __32_LETTER_MASK__] for i in range(0, n))


def rand_32_string(n):
    """
    Generate a random string with n char. Each char will be a number from 0-9,
    a letter capital or not, a - or _.
    :param n: Length of the output
    :return: String with size n.
    """
    return rand_32_bytes(n).decode()


def generate_32_hash():
    return rand_32_string(32)
