# Prepaid meter token

A prepaid meter with no internet can still tell that you paid, because everything it needs is inside the 20 digits. This is a small working model of that.

[Blog post](https://ccb-technologies.co.ke/blog/how-a-prepaid-meter-checks-a-token-offline) | [Video](https://youtube.com/shorts/M8NMgUNV-Gk)

![One wrong digit turns the bits to garbage](images/token-typo.gif)

**This does not make real tokens.** The field layout follows the public descriptions of the STS standard, but the cipher is a different one (XTEA) and the keys are made up.

| Test | Result |
|---|---|
| Right token, right meter | Accepted, adds 50.0 kWh |
| Same token again | Refused as used |
| Same token, another meter's key | Rejected |
| All 180 one-digit typos | Rejected |

## Run it

`python3 sim-token.py` needs only Python. It packs a token, scrambles it, runs the tests above and checks the field layout against the [worked example from the STS Association](https://www.sts.org.za/wiki/what-is-a-tid/). Results go to `data/token.json`.

![What the 66 bits hold](images/token-layout.png)

![Bits that come out wrong for each typo](images/token-typos.png)
