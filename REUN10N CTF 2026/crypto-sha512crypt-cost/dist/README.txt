sha512crypt — handout
=====================

passwd.txt   one /etc/shadow entry, 5000 rounds (hashcat -m 1800)
words.txt    the top 5000 entries of the rockyou list

The password is one word from that list, unmodified. That is the whole hint:
the difficulty is the key derivation, not the search space.
