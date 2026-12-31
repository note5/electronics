# Meter simulator

A small electricity meter made of code. It speaks DLMS/COSEM, the language many smart meters use, over a normal network connection. Use it to learn how a meter is read, or to test a reader without wiring anything to the mains.

It needs only Python 3. There is nothing to install.

```bash
python3 meter.py      # the meter, on port 4059 of this computer
python3 reader.py     # in a second window: connect and read it
python3 test.py       # 22 checks
```

## What it does

| Part | What is in it |
|---|---|
| Objects | Serial number, clock, energy, power, voltage, current, power factor, maximum demand, load profile, event log, relay and a list of everything |
| Messages | Get, set and action. Long answers come in blocks. Part of the profile can be read from one time to another |
| Security | Both sides prove they have the key before anything is read. Every message after that is encrypted and numbered, so an old one cannot be sent again |
| House | A fridge, a small morning peak and a bigger evening one. The same time always gives the same answer |
| Memory | One row every 15 minutes, 40 days, oldest row out first |
| Push | The message a meter sends without being asked. It is built and checked but not sent anywhere |

## How it is checked

`test.py` compares the encryption with published examples (FIPS 197, the NIST GCM test cases and the worked example in the DLMS standard). Then it starts the meter and reads it over a real connection. It checks that volts x amps x power factor gives the power, that the energy counter never goes back, and that a wrong key, a repeated message and a changed message are refused.

## What it is not

- It is not a certified meter and it covers a small part of the standard
- It was tested with the reader in this folder, not with a commercial head-end
- The keys are the example keys printed in the standard. Never use them for anything real
- Only one kind of login is supported (HLS 5, GMAC with security suite 0), over the TCP wrapper. There is no serial or HDLC mode

## Files

- `meter.py` the meter
- `reader.py` a reader for it
- `test.py` the checks, also writes `data.json` with the bytes shown in the videos
