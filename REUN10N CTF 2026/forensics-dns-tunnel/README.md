# Night Shift

**Category:** forensics · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> At 02:40 the storage graph on a design workstation stepped up and stayed up.
> The SOC pulled ten minutes of traffic from its switch port and handed you the
> capture. The box has been reimaged since.

## What you get

| file | notes |
|------|-------|
| `dist/night-shift.pcap` | 261 frames, ten minutes, one workstation |

## Objective

Something left this network that night. Recover it.

## Notes

* No guessing: the capture contains everything, including the traffic that
  matters and a lot that does not.
* The workstation is well behaved most of the time. The interesting traffic is
  also well formed — whatever carried the data did it inside a protocol that is
  supposed to be small and boring.
* Some of what you need is missing or wrong on purpose. Real captures lose
  packets and corrupt them; a reconstruction that trusts every packet it sees
  will fail.
* You do not need Wireshark, but it will not hurt.
