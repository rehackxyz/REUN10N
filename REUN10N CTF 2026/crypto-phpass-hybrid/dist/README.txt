phpass — handout
================

wp_users.txt  one WordPress password hash (hashcat -m 400)
words.txt     the top 5000 entries of the rockyou list

The password is a word from that list followed by one punctuation character
from ! @ # $, no separator. This hash uses a low iteration count (2^10), which
is why a CPU can still chew through a few thousand candidates.
