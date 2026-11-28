import pandas as pd
import numpy as np
from collections import Counter, defaultdict
from math import log
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

file_name = "2020_bn_nb_data.txt"

data = pd.read_csv(file_name, sep=r"\s+")

courses = [
    "EC100", "EC160", "IT101", "IT161",
    "MA101", "PH100", "PH160", "HS101"
]

classes = ["y", "n"]

grades = [
    "AA", "AB", "BB", "BC",
    "CC", "CD", "DD", "F"
]

print("Dataset shape:", data.shape)
print("\nQualification count:")
print(data["QP"].value_counts())

def fit_naive_bayes(train):

    course_counts = {}

    for course in courses:
        course_counts[course] = {}

        for q in classes:
            subset = train[train["QP"] == q]
            course_counts[course][q] = Counter(subset[course])

    class_counts = Counter(train["QP"])

    return course_counts, class_counts


def predict_naive_bayes(train, test):

    course_counts, class_counts = fit_naive_bayes(train)

    total = len(train)
    predictions = []

    for _, row in test.iterrows():

        scores = {}

        for q in classes:

            score = log(
                (class_counts[q] + 1) /
                (total + len(classes))
            )

            for course in courses:

                count = course_counts[course][q][row[course]]

                probability = (
                    count + 1
                ) / (
                    class_counts[q] + len(grades)
                )

                score += log(probability)

            scores[q] = score

        prediction = max(scores, key=scores.get)
        predictions.append(prediction)

    return predictions


def predict_ph100(train):

    course_counts, class_counts = fit_naive_bayes(train)

    evidence = {
        "EC100": "DD",
        "IT101": "CC",
        "MA101": "CD"
    }

    total = len(train)

    probabilities = {}

    for grade in grades:

        probability = 0.0

        for q in classes:

            prior = (
                class_counts[q] + 1
            ) / (
                total + len(classes)
            )

            value = prior

            for course, grade_value in evidence.items():

                count = course_counts[course][q][grade_value]

                p = (
                    count + 1
                ) / (
                    class_counts[q] + len(grades)
                )

                value *= p

            count = course_counts["PH100"][q][grade]

            p = (
                count + 1
            ) / (
                class_counts[q] + len(grades)
            )

            value *= p

            probability += value

        probabilities[grade] = probability

    total_probability = sum(probabilities.values())

    for grade in grades:
        probabilities[grade] /= total_probability

    return probabilities


ph100_probabilities = predict_ph100(data)

print("\nPH100 prediction probabilities:")

for grade, probability in ph100_probabilities.items():
    print(
        grade,
        ":", 
        round(probability * 100, 2),
        "%"
    )

predicted_grade = max(
    ph100_probabilities,
    key=ph100_probabilities.get
)

print("\nPredicted PH100 grade:", predicted_grade)

nb_results = []

for seed in range(1, 21):

    train, test = train_test_split(
        data,
        test_size=0.30,
        random_state=seed,
        stratify=data["QP"]
    )

    predictions = predict_naive_bayes(
        train,
        test
    )

    accuracy = accuracy_score(
        test["QP"],
        predictions
    ) * 100

    nb_results.append(accuracy)

print("\nNaive Bayes Results")

for i, accuracy in enumerate(nb_results, 1):
    print(
        "Experiment",
        i,
        ":",
        round(accuracy, 2),
        "%"
    )

print(
    "\nAverage Naive Bayes Accuracy:",
    round(np.mean(nb_results), 2),
    "%"
)

print(
    "Standard Deviation:",
    round(np.std(nb_results), 2),
    "%"
)

def conditional_mutual_information(
    train,
    course1,
    course2
):

    result = 0.0
    total = len(train)

    for q in classes:

        subset = train[
            train["QP"] == q
        ]

        nq = len(subset)

        if nq == 0:
            continue

        count1 = Counter(subset[course1])
        count2 = Counter(subset[course2])
        joint = Counter(
            zip(
                subset[course1],
                subset[course2]
            )
        )

        for x in grades:

            for y in grades:

                pxy = (
                    joint[(x, y)] + 1
                ) / (
                    nq + len(grades) ** 2
                )

                px = (
                    count1[x] + len(grades)
                ) / (
                    nq + len(grades) ** 2
                )

                py = (
                    count2[y] + len(grades)
                ) / (
                    nq + len(grades) ** 2
                )

                result += (
                    nq / total
                ) * pxy * log(
                    pxy / (px * py)
                )

    return result


def learn_tree(train):

    root = courses[0]

    visited = {root}
    edges = []

    while len(visited) < len(courses):

        best_edge = None

        for course1 in visited:

            for course2 in courses:

                if course2 in visited:
                    continue

                weight = conditional_mutual_information(
                    train,
                    course1,
                    course2
                )

                if (
                    best_edge is None
                    or weight > best_edge[0]
                ):
                    best_edge = (
                        weight,
                        course1,
                        course2
                    )

        edges.append(best_edge)
        visited.add(best_edge[2])

    return edges


def predict_tan(train, test):

    edges = learn_tree(train)

    graph = defaultdict(list)

    for weight, a, b in edges:

        graph[a].append(b)
        graph[b].append(a)

    root = courses[0]

    parent = {
        root: None
    }

    stack = [root]

    while stack:

        current = stack.pop()

        for child in graph[current]:

            if child not in parent:

                parent[child] = current
                stack.append(child)

    class_counts = Counter(
        train["QP"]
    )

    total = len(train)

    predictions = []

    for _, row in test.iterrows():

        scores = {}

        for q in classes:

            score = log(
                (class_counts[q] + 1) /
                (total + len(classes))
            )

            subset = train[
                train["QP"] == q
            ]

            nq = len(subset)

            for course in courses:

                p = parent[course]

                if p is None:

                    count = (
                        subset[course] ==
                        row[course]
                    ).sum()

                    probability = (
                        count + 1
                    ) / (
                        nq + len(grades)
                    )

                else:

                    parent_count = (
                        subset[p] ==
                        row[p]
                    ).sum()

                    joint_count = (
                        (
                            subset[p] ==
                            row[p]
                        ) &
                        (
                            subset[course] ==
                            row[course]
                        )
                    ).sum()

                    probability = (
                        joint_count + 1
                    ) / (
                        parent_count + len(grades)
                    )

                score += log(probability)

            scores[q] = score

        predictions.append(
            max(scores, key=scores.get)
        )

    return predictions, edges


# ---------------------------------------------------------
# 20 TAN experiments
# ---------------------------------------------------------

tan_results = []

for seed in range(1, 21):

    train, test = train_test_split(
        data,
        test_size=0.30,
        random_state=seed,
        stratify=data["QP"]
    )

    predictions, edges = predict_tan(
        train,
        test
    )

    accuracy = accuracy_score(
        test["QP"],
        predictions
    ) * 100

    tan_results.append(accuracy)


print("\nTAN Results")

for i, accuracy in enumerate(tan_results, 1):

    print(
        "Experiment",
        i,
        ":",
        round(accuracy, 2),
        "%"
    )

print(
    "\nAverage TAN Accuracy:",
    round(np.mean(tan_results), 2),
    "%"
)

print(
    "Standard Deviation:",
    round(np.std(tan_results), 2),
    "%"
)


print("\nLearned dependency structure:")

full_edges = learn_tree(data)

for weight, a, b in full_edges:

    print(
        a,
        "<->",
        b,
        "Weight:",
        round(weight, 4)
    )