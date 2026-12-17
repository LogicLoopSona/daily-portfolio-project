import csv
from collections import Counter, defaultdict
from pathlib import Path

FOLDER = Path(__file__).resolve().parent


def main():
    with (FOLDER / "answer_key.csv").open(encoding="utf-8", newline="") as source:
        key = {row["question"]: row["correct_answer"] for row in csv.DictReader(source)}

    responses = defaultdict(Counter)
    seen = set()
    with (FOLDER / "answers.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            question = row["question"]
            student_question = row["student"], question
            if question not in key or student_question in seen:
                raise ValueError(f"Unknown question or duplicate response: {student_question}")
            seen.add(student_question)
            responses[question][row["answer"]] += 1

    print(f"{'Question':<10} {'Attempted':>9} {'Blank':>5} {'Correct':>8}  Top wrong answer")
    for question, correct in sorted(key.items()):
        counts = responses[question]
        attempted = counts.total() - counts[""]
        rate = f"{counts[correct] / attempted:.0%}" if attempted else "N/A"
        wrong = {answer: count for answer, count in counts.items() if answer and answer != correct}
        most_common = max(wrong.values(), default=0)
        tied = sorted(answer for answer, count in wrong.items() if count == most_common)
        top_wrong = ", ".join(tied) or "N/A"
        print(f"{question:<10} {attempted:>9} {counts['']:>5} {rate:>8}  {top_wrong}")


if __name__ == "__main__":
    main()
