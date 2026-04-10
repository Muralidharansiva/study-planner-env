def grade_easy(plan, available_hours):
    total = sum(plan.values())
    return 1.0 if (total > 0 and total <= available_hours) else 0.0


def grade_medium(subjects):
    coverage = len([s for s in subjects if subjects[s]["progress"] > 0.3]) / len(subjects)
    weak_focus = min(subjects.values(), key=lambda x: x["progress"])["progress"]
    return min(1.0, 0.5 * coverage + 0.5 * weak_focus)


def grade_hard(subjects, exams):
    score = 0.0
    for subject, days in exams.items():
        if days <= 2:
            score += subjects[subject]["progress"]
    return min(1.0, score / len(exams))