NTLM — handout
==============

hashes.txt   one local account from a domain controller's cache
words.txt    the top 500 entries of the rockyou list

The password is two words from that list, one after the other, no separator.
Hash format is the usual pwdump/SAM one (hashcat -m 1000, john --format=nt).
