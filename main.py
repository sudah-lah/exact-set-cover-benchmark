"""Exact minimum set cover, tuned for least CPU time.

Method: bitmask subsets; drop empty and duplicate subsets; renumber
elements by ascending degree (then conflict size) so the lowest
uncovered bit is a minimum-branching element and greedy packing
bounds read low bits first.  Lower bounds -- a packing of elements no
two of which share a subset, a fractional packing with weight 1/3 per
chosen element (each subset holds at most three chosen), and the sum
of the largest subset sizes -- start an iterative-deepening decision
search for a cover of that many subsets, then one more, and so on,
capped by a greedy cover.  The search branches on the subsets covering
the lowest uncovered element, largest new coverage first, skipping
candidates whose new coverage is contained in an earlier candidate's,
and memoises uncovered masks already proven uncoverable within a
budget.
"""

import os
import sys


def solve_one(universe, masks):
    full = (1 << universe) - 1
    union = 0
    for mask in masks:
        union |= mask
    if union != full:
        return -1
    uniq = list({mask for mask in masks if mask})
    if full in uniq:
        return 1
    degree = [0] * universe
    conflict = [0] * universe
    for mask in uniq:
        rest = mask
        while rest:
            bit = rest & -rest
            elem = bit.bit_length() - 1
            degree[elem] += 1
            conflict[elem] |= mask
            rest ^= bit
    order = sorted(
        range(universe),
        key=lambda elem: (degree[elem], conflict[elem].bit_count()),
    )
    position = [0] * universe
    for index, elem in enumerate(order):
        position[elem] = index
    renumbered = []
    for mask in uniq:
        new_mask = 0
        rest = mask
        while rest:
            bit = rest & -rest
            new_mask |= 1 << position[bit.bit_length() - 1]
            rest ^= bit
        renumbered.append(new_mask)
    # Largest subsets first: per-element lists inherit this order.
    renumbered.sort(key=int.bit_count, reverse=True)
    masks = renumbered
    elem_sets = [[] for _ in range(universe)]
    conflict = [0] * universe
    covermask = [0] * universe
    for idx, mask in enumerate(masks):
        rest = mask
        while rest:
            bit = rest & -rest
            elem = bit.bit_length() - 1
            elem_sets[elem].append(mask)
            conflict[elem] |= mask
            covermask[elem] |= 1 << idx
            rest ^= bit
    # prefix[budget] = most elements any `budget` subsets can cover.
    sizes = [mask.bit_count() for mask in masks]
    prefix = [0]
    for size in sizes:
        prefix.append(prefix[-1] + size)

    def frac3_exceeds(uncovered, limit):
        """True if a greedy 1/3-weight fractional packing of the
        uncovered elements proves more than limit/3 subsets are
        needed.  Loads are bitmasks over subset indices: loadK holds
        the subsets already containing K chosen elements."""
        load1 = load2 = load3 = 0
        chosen = 0
        rest = uncovered
        while rest:
            bit = rest & -rest
            cm = covermask[bit.bit_length() - 1]
            rest ^= bit
            if cm & load3:
                continue
            chosen += 1
            if chosen > limit:
                return True
            load3 |= cm & load2
            load2 |= cm & load1
            load1 |= cm
        return False

    # Root lower bound: packing, size prefix, fractional packing.
    bound = 0
    rest = full
    while rest:
        bit = rest & -rest
        bound += 1
        rest &= ~conflict[bit.bit_length() - 1]
    size_bound = 1
    while prefix[size_bound] < universe:
        size_bound += 1
    if size_bound > bound:
        bound = size_bound
    while frac3_exceeds(full, 3 * bound):
        bound += 1
    # Greedy upper bound: no need to search at or above it.
    uncovered = full
    upper = 0
    while uncovered:
        best_mask = 0
        best_count = -1
        for mask, size in zip(masks, sizes):
            if size <= best_count:
                break  # sizes descend; no later subset can beat best
            count = (mask & uncovered).bit_count()
            if count > best_count:
                best_count = count
                best_mask = mask
        uncovered &= ~best_mask
        upper += 1

    memo = {}

    def search(uncovered, budget, elem_sets=elem_sets, conflict=conflict,
               prefix=prefix, memo=memo, frac3_exceeds=frac3_exceeds):
        if not uncovered:
            return True
        if budget == 1:
            elem = (uncovered & -uncovered).bit_length() - 1
            for mask in elem_sets[elem]:
                if not uncovered & ~mask:
                    return True
            return False
        popcount = uncovered.bit_count()
        if prefix[budget] < popcount:
            return False
        packed = 0
        rest = uncovered
        while rest:
            bit = rest & -rest
            packed += 1
            if packed > budget:
                return False
            rest &= ~conflict[bit.bit_length() - 1]
        if packed >= budget - 1 and frac3_exceeds(uncovered, 3 * budget):
            return False
        seen = memo.get(uncovered)
        if seen is not None and seen >= budget:
            return False
        elem = (uncovered & -uncovered).bit_length() - 1
        candidates = []
        for mask in elem_sets[elem]:
            candidates.append(((mask & uncovered).bit_count(), mask))
        candidates.sort(reverse=True)
        # One chosen subset must cover `elem`; the rest cover at most
        # prefix[budget - 1] further elements.
        if candidates and popcount > candidates[0][0] + prefix[budget - 1]:
            return False
        tried = []
        for _count, mask in candidates:
            cover = mask & uncovered
            for other in tried:
                if cover | other == other:
                    break
            else:
                tried.append(cover)
                remainder = uncovered & ~mask
                if budget == 2:
                    if not remainder:
                        return True
                    elem2 = (remainder & -remainder).bit_length() - 1
                    for mask2 in elem_sets[elem2]:
                        if not remainder & ~mask2:
                            return True
                    continue
                if search(remainder, budget - 1):
                    return True
        if seen is None or budget > seen:
            memo[uncovered] = budget
        return False

    answer = bound
    while answer < upper:
        if search(full, answer):
            return answer
        answer += 1
    return upper


def solve_batch(data):
    numbers = list(map(int, data.split()))
    if not numbers:
        return []
    answers = []
    index = 1
    for _ in range(numbers[0]):
        universe = numbers[index]
        count = numbers[index + 1]
        index += 2
        masks = []
        for _ in range(count):
            size = numbers[index]
            index += 1
            mask = 0
            for elem in numbers[index:index + size]:
                mask |= 1 << elem
            index += size
            masks.append(mask)
        answers.append(solve_one(universe, masks))
    return answers


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    try:
        for entry in os.listdir(input_dir):
            if entry.endswith(".in"):
                name = entry
                break
    except OSError:
        name = None
    if name is not None:
        with open(os.path.join(input_dir, name), "rb") as handle:
            data = handle.read()
    else:
        data = sys.stdin.buffer.read()
    answers = solve_batch(data)
    text = "\n".join(map(str, answers))
    if text:
        text += "\n"
    if name is not None:
        os.makedirs(output_dir, exist_ok=True)
        with open(os.path.join(output_dir, name[:-3] + ".out"), "w") as handle:
            handle.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
