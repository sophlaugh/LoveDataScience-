"""Teaching model of limited CPU capacity, not an Apollo AGC emulator."""
def simulate(interrupts, policy):
    """Return completed jobs, deferred jobs, and unused CPU units.

    Interrupts are integer teaching-model CPU units between 0 and 100.
    """
    if type(interrupts) is not int or not 0 <= interrupts <= 100:
        raise ValueError("interrupts must be an integer between 0 and 100")
    if policy not in ("arrival", "priority"):
        raise ValueError("policy must be 'arrival' or 'priority'")
    budget = 100 - interrupts
    # (name, CPU units, priority); lower priority value is more urgent.
    jobs = [('Display', 15, 3), ('Background', 20, 4),
            ('Guidance', 35, 1), ('Control', 20, 2)]
    if policy == 'priority':
        jobs.sort(key=lambda job: job[2])
    completed, deferred = [], []
    for name, cost, _ in jobs:
        if cost <= budget:
            completed.append(name)
            budget -= cost
        else:
            deferred.append(name)
    return completed, deferred, budget

if __name__ == '__main__':
    for policy in ('arrival', 'priority'):
        done, waiting, left = simulate(15, policy)
        print(policy, 'completed:', done, 'deferred:', waiting,
              'unused:', left)
    assert simulate(15, 'priority')[0][:2] == ['Guidance', 'Control']
    assert 'Control' in simulate(15, 'arrival')[1]
