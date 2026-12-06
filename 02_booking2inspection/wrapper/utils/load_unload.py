#!/usr/bin/env python
"""Provides utilities to generate MD5 hashes for binary files and key strings.

The MD5 message-digest algorithm is a widely used hash function producing a 128-bit hash value. 
Although MD5 was initially designed to be used as a cryptographic hash function, it has been found 
to suffer from extensive vulnerabilities. It can still be used as a checksum to verify data 
integrity, but only against unintentional corruption. It remains suitable for other 
non-cryptographic purposes, for example for determining the partition for a particular key 
in a partitioned database.

See https://en.wikipedia.org/wiki/MD5 for more details
"""

import hashlib

__author__ = "ORB"
__copyright__ = "Copyright reducted"
__credits__ = ["ORB"]
__license__ = "Internal use only"
__version__ = "1.0.1"
__maintainer__ = "George Vyshnya"
__email__ = "orb@abc.com"
__status__ = "Production"

def file_as_bytes(file):
    with file:
        return file.read()

def generate_md5(path):
    # Note: hash_md5.hexdigest() will return the hex string representation for the digest
    return hashlib.md5(file_as_bytes(open(path, "rb"))).hexdigest()

def generate_md5_from_string(string):
    # Note: hash_md5.hexdigest() will return the hex string representation for the digest
    return hashlib.md5(str.encode(string)).hexdigest()
