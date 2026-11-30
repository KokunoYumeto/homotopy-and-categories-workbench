#!/usr/bin/env python3
"""Combine exact integer code measures into thirty measures of mass sixteen."""
import collections
import json
from pathlib import Path


def egcd(a, b):
    r0, r1, s0, s1, t0, t1 = a, b, 1, 0, 0, 1
    while r1:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        s0, s1 = s1, s0 - q * s1
        t0, t1 = t1, t0 - q * t1
    return r0, s0, t0


def main():
    root = Path(__file__).resolve().parents[1] / 'certificates'
    records = []
    for number in range(30):
        names = [f'frex_repeated_witness_d3_all1_p11_type{number:02d}.json',
                 f'frex_repeated_witness_d4_all0_p3_type{number:02d}.json']
        if number == 8:
            names.append('frex_repeated_witness_d4_all0_p5_type08.json')
        if number == 9:
            names.append('frex_repeated_witness_d3_all1_p11_type09_seed1.json')
        inputs = [json.loads((root / name).read_text()) for name in names]
        order = inputs[0]['reference_order']
        assert all(data['reference_order'] == order for data in inputs)
        masses = [data['integer_mass'] for data in inputs]
        g, coefficients = masses[0], [1]
        for mass in masses[1:]:
            g, u, v = egcd(g, mass)
            coefficients = [u * x for x in coefficients] + [v]
        assert g > 0 and 16 % g == 0
        coefficients = [x * (16 // g) for x in coefficients]
        assert sum(x * y for x, y in zip(coefficients, masses)) == 16
        combined = collections.defaultdict(int)
        for coefficient, data in zip(coefficients, inputs):
            for code, weight in data['codes_and_weights']:
                combined[tuple(code)] += coefficient * weight
        weights = [[list(code), weight] for code, weight in
                   sorted(combined.items(), key=lambda item: (len(item[0]), item[0]))
                   if weight]
        assert sum(weight for code, weight in weights) == 16
        records.append({'type': number, 'reference_order': order, 'mass': 16,
                        'source_certificates': names, 'source_masses': masses,
                        'bezout_coefficients': coefficients, 'source_mass_gcd': g,
                        'codes_and_weights': weights})
        print(number, 'gcd', g, 'combined support', len(weights), flush=True)
    output = root / 'frex_dyadic_three_dimensional.json'
    output.write_text(json.dumps({'coefficient_ring': 'Z[1/2]',
                                 'integer_mass': 16, 'records': records}, indent=2) + '\n')


if __name__ == '__main__':
    main()
