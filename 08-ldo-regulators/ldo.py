# Five questions about LDO regulators, answered with arithmetic. Needs only Python. Writes results/ldo.json
# Values marked DS are from the datasheets. Values marked EST are my own estimates.
import json, os
OUT = 3.3
CHIPS = {  # drop_V at drop_A, current it uses for itself (no load)
    'AMS1117-3.3': {'drop_V': 1.3, 'drop_A': 0.8, 'own_A': 5e-3},     # DS: max dropout, typical current
    'AP7361C-33': {'drop_V': 0.34, 'drop_A': 1.0, 'own_A': 60e-6},    # DS: typical
    'TPS7A0233': {'drop_V': 0.27, 'drop_A': 0.2, 'own_A': 25e-9},     # DS: max dropout up to 85 C, typical current
}
THETA = 100      # C per W, AP7361C in SO-8EP on a 2 x 2 inch board (DS). Your board will differ
T_LIMIT, T_OFF = 125, 150   # C, where I want to stay (EST) and thermal shutdown (DS)
R = {}

# 1 heat: an LDO burns (in - out) x current
def heat(i, vin=5.0, room=25): w = (vin - OUT) * i; return {'W': round(w, 3), 'rise_C': round(w * THETA), 'chip_C': round(room + w * THETA)}
R['heat'] = {f'{i} A': heat(i) for i in (0.1, 0.23, 0.4, 0.44, 0.56, 1.0)}
R['heat_warm_box_40C'] = {f'{i} A': heat(i, room=40) for i in (0.4, 0.44, 0.56, 1.0)}
R['most_current_at_40C'] = round((T_LIMIT - 40) / THETA / (5 - OUT), 2)
R['efficiency_5_to_3.3'] = round(OUT / 5, 2)

# 2 one chip or two: loads of the two halves of the board (EST), most and normal
A, B = {'most': 0.56, 'normal': 0.23}, {'most': 0.44, 'normal': 0.10}
R['one_or_two'] = {k: {'one chip': heat(A[k] + B[k])['rise_C'], 'two chips': [heat(A[k])['rise_C'], heat(B[k])['rise_C']]} for k in A}

# 3 dropout: below out + drop the output follows the battery down
def rail(vin, name, i): c = CHIPS[name]; return min(OUT, vin - c['drop_V'] / c['drop_A'] * i)
R['input_needed_V'] = {n: round(OUT + c['drop_V'], 2) for n, c in CHIPS.items()}
R['battery_board_at_0.15A'] = {f'{v / 100:.2f}': round(rail(v / 100, 'TPS7A0233', 0.15), 2) for v in range(300, 425, 10)}
R['holds_until_V'] = round(OUT + 0.27 / 0.2 * 0.15, 2)

# 4 sleep: 2000 mAh cell, everything else asleep at 6 uA (EST)
R['sleep_days_2000mAh'] = {n: round(2.0 / (c['own_A'] + 6e-6) / 24) for n, c in CHIPS.items()}
R['cell_leak_uA_at_1_to_2_percent_a_month'] = [round(2.0 * p / 730 * 1e6) for p in (0.01, 0.02)]

# 5 two resistors: MIC29302, 1.24 V reference (DS 1.228 to 1.252)
v = lambda top, low, ref=1.24: ref * (1 + top / low)
R['adjustable'] = {'100k over 47k': round(v(100, 47), 2), 'swapped': round(v(47, 100), 2),
                   'lowest': round(v(99, 47.47, 1.228), 2), 'highest': round(v(101, 46.53, 1.252), 2), 'modem_V': [3.4, 4.4],
                   'burst_W': round((5 - v(100, 47)) * 2, 2), 'average_W_at_1_in_8': round((5 - v(100, 47)) * 2 / 8, 2)}
if __name__ == '__main__':
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results'); os.makedirs(p, exist_ok=True)
    json.dump(R, open(p + '/ldo.json', 'w'), indent=1); print(json.dumps(R, indent=1))
