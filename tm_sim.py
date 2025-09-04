# tm_sim.py
import json
import sys
import argparse
from typing import Dict, Tuple

def load_spec(path: str):
    with open(path, 'r', encoding='utf-8') as f:
        spec = json.load(f)
    trans = {}
    for t in spec.get("transitions", []):
        key = (t["from"], t["read"])
        trans[key] = (t["to"], t["write"], t["dir"])
    initial = spec["initial"]
    finals = set(spec.get("final", []))
    blank = spec.get("white", "_")
    return trans, initial, finals, blank

def run_tm(transitions: Dict[Tuple[int, str], Tuple[int, str, str]],
           initial: int,
           finals: set,
           blank: str,
           input_str: str,
           max_steps: int = 10_000_000):
    tape: Dict[int, str] = {}
    for i, ch in enumerate(input_str):
        tape[i] = ch

    head = 0
    state = initial

    min_i = 0 if input_str else 0
    max_i = len(input_str) - 1 if input_str else 0

    steps = 0
    while steps < max_steps:
        steps += 1
        cur = tape.get(head, blank)
        key = (state, cur)
        if key not in transitions:
            accept = 1 if state in finals else 0
            return accept, tape, (min_i, max_i), state, steps-1

        to_state, write, direction = transitions[key]

        if write == blank:
            tape.pop(head, None)
        else:
            tape[head] = write

        if direction == 'L':
            head -= 1
        elif direction == 'R':
            head += 1
        elif direction in ('S', 'N'): 
            pass
        else:
            raise ValueError(f"Direção inválida na transição: {direction}")

        if tape:
            min_i = min(min_i, head)
            max_i = max(max_i, head)
        else:
            min_i, max_i = 0, 0

        state = to_state

    return 0, tape, (min_i, max_i), state, steps

def tape_to_string(tape: Dict[int, str], blank: str, span: Tuple[int, int]) -> str:
    lo, hi = span
    if tape:
        lo = min(tape.keys())
        hi = max(tape.keys())
    else:
        return blank
    return ''.join(tape.get(i, blank) for i in range(lo, hi + 1))

def main():
    parser = argparse.ArgumentParser(description="Simulador de Máquina de Turing (JSON spec)")
    parser.add_argument("spec", help="Caminho para o arquivo .json com a especificação da MT")
    parser.add_argument("input", help="Caminho para o arquivo .txt com a fita de entrada")
    parser.add_argument("-o", "--output", default="out.txt", help="Arquivo de saída (fita final em .txt)")
    parser.add_argument("--max-steps", type=int, default=10_000_000, help="Limite de passos para evitar loop infinito")
    args = parser.parse_args()

    transitions, initial, finals, blank = load_spec(args.spec)
    with open(args.input, 'r', encoding='utf-8') as f:
        input_str = f.read().strip('\n')

    accept, tape, span, final_state, steps = run_tm(transitions, initial, finals, blank, input_str, args.max_steps)
    out_str = tape_to_string(tape, blank, span)

    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(out_str)


    print(accept)

if __name__ == "__main__":
    main()
