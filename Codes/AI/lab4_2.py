import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from itertools import product


# 1. LOAD DATA

df = pd.read_csv("2020_bn_nb_data.txt", sep=r"\s+")

# Every column except QP is a feature.
features = list(df.columns[:-1])

# All possible grade values: AA, AB, BB, ...
possible_grades = df[features].stack().unique()

classes = ["y", "n"]


# 2. EXAMPLE CONDITIONAL PROBABILITY

# Select students having:
# EC100 = DD
# IT101 = CC
# MA101 = CD

filtered_students = df[
    (df["EC100"] == "DD") &
    (df["IT101"] == "CC") &
    (df["MA101"] == "CD")
]

print("P(PH100 | EC100=DD, IT101=CC, MA101=CD)")
print(
    filtered_students["PH100"]
    .value_counts(normalize=True)
)


# 3. NAIVE BAYES

def naive_bayes(train_data, test_data):

    predictions = []

    for _, student in test_data.iterrows():

        # We will calculate:
        #
        # P(y | features)
        # P(n | features)
        #
        # separately.
        class_scores = {}

        for class_value in classes:

            # Students belonging to this class
            class_students = train_data[
                train_data["QP"] == class_value
            ]

            # Prior probability:
            #
            # P(class)
            probability = (
                len(class_students) / len(train_data)
            )

            # Naive Bayes assumes:
            #
            # P(features | class)
            # =
            # product P(feature_i | class)

            for feature in features:

                observed_value = student[feature]

                # Number of training students in this class
                # having the observed grade.
                matching_students = class_students[
                    class_students[feature] == observed_value
                ]

                count = len(matching_students)

                # Laplace smoothing:
                #
                # P(feature=value | class)
                #
                # = (count + 1)
                #   ----------------
                #   (class_count + number_of_values)

                conditional_probability = (
                    count + 1
                ) / (
                    len(class_students)
                    + len(possible_grades)
                )

                probability *= conditional_probability

            class_scores[class_value] = probability

        # Convert the two scores into:
        #
        # P(y | features)
        #
        # by normalization.
        probability_of_y = (
            class_scores["y"]
            / (
                class_scores["y"]
                + class_scores["n"]
            )
        )

        predictions.append(probability_of_y)

    return np.array(predictions)


# 4. MUTUAL INFORMATION

def mutual_information(feature_a, feature_b, data):

    information = 0.0

    # Iterate over every possible pair of grade values.
    for value_a, value_b in product(
        possible_grades,
        repeat=2
    ):

        # P(A=a, B=b)
        both_values = (
            (data[feature_a] == value_a) &
            (data[feature_b] == value_b)
        )

        p_ab = both_values.mean()

        # If this combination never occurs,
        # its contribution is zero.
        if p_ab == 0:
            continue

        # P(A=a)
        p_a = (
            data[feature_a] == value_a
        ).mean()

        # P(B=b)
        p_b = (
            data[feature_b] == value_b
        ).mean()

        # MI contribution:
        #
        # P(a,b) * log2(P(a,b)/(P(a)P(b)))

        information += (
            p_ab
            * np.log2(
                p_ab / (p_a * p_b)
            )
        )

    return information


# 5. BUILD TAN TREE

def build_tan_tree(train_data):

    # Start with the first feature.
    connected_features = {features[0]}

    edges = []

    # Keep adding one new feature at a time.
    while len(connected_features) < len(features):

        candidate_edges = []

        for connected_feature in connected_features:

            for new_feature in features:

                # Don't connect a feature that is
                # already in the tree.
                if new_feature in connected_features:
                    continue

                # Calculate class-weighted mutual information.
                edge_weight = 0.0

                for class_value in classes:

                    class_students = train_data[
                        train_data["QP"] == class_value
                    ]

                    class_probability = (
                        len(class_students)
                        / len(train_data)
                    )

                    mi_value = mutual_information(
                        connected_feature,
                        new_feature,
                        class_students
                    )

                    edge_weight += (
                        class_probability * mi_value
                    )

                candidate_edges.append(
                    (
                        connected_feature,
                        new_feature,
                        edge_weight
                    )
                )

        # Choose the highest-weight edge.
        best_edge = max(
            candidate_edges,
            key=lambda edge: edge[2]
        )

        parent_feature = best_edge[0]
        child_feature = best_edge[1]

        edges.append(
            (parent_feature, child_feature)
        )

        connected_features.add(child_feature)

    return edges


# 6. TAN CLASSIFIER

def tan_classifier(train_data, test_data):

    # First construct the dependency tree.
    edges = build_tan_tree(train_data)

    # Convert:
    #
    # [(A,B), (A,C), (B,D)]
    #
    # into:
    #
    # {B:A, C:A, D:B}

    parent_of = dict(edges)

    predictions = []

    for _, student in test_data.iterrows():

        class_scores = {}

        for class_value in classes:

            class_students = train_data[
                train_data["QP"] == class_value
            ]

            # Start with P(class).
            probability = (
                len(class_students)
                / len(train_data)
            )

            # Find the root feature.
            root_features = [
                feature
                for feature in features
                if feature not in parent_of
            ]

            # Root uses:
            #
            # P(root | class)

            for root in root_features:

                count = len(
                    class_students[
                        class_students[root]
                        == student[root]
                    ]
                )

                probability *= (
                    count + 1
                ) / (
                    len(class_students)
                    + len(possible_grades)
                )

            # Every other feature has a parent.
            #
            # P(feature | parent, class)

            for feature, parent in parent_of.items():

                parent_value = student[parent]
                feature_value = student[feature]

                # Number of students where BOTH
                # parent and feature have the observed values.
                joint_count = len(
                    class_students[
                        (class_students[parent] == parent_value) &
                        (class_students[feature] == feature_value)
                    ]
                )

                # Number of students having the observed
                # parent value.
                parent_count = len(
                    class_students[
                        class_students[parent] == parent_value
                    ]
                )

                # Laplace-smoothed:
                #
                # P(feature | parent, class)
                #
                # = (joint_count + 1)
                #   -------------------------
                #   (parent_count + K)

                conditional_probability = (
                    joint_count + 1
                ) / (
                    parent_count
                    + len(possible_grades)
                )

                probability *= conditional_probability

            class_scores[class_value] = probability

        # Normalize to obtain P(y | features).
        probability_of_y = (
            class_scores["y"]
            / (
                class_scores["y"]
                + class_scores["n"]
            )
        )

        predictions.append(probability_of_y)

    return np.array(predictions), edges


# 7. COMPARE NAIVE BAYES AND TAN

naive_bayes_accuracies = []
tan_accuracies = []

for seed in range(20):

    train_data, test_data = train_test_split(
        df,
        test_size=0.30,
        random_state=seed,
        stratify=df["QP"]
    )

    # -------------------------
    # Naive Bayes
    # -------------------------

    nb_probabilities = naive_bayes(
        train_data,
        test_data
    )

    nb_predictions = np.where(
        nb_probabilities >= 0.5,
        "y",
        "n"
    )

    nb_accuracy = accuracy_score(
        test_data["QP"],
        nb_predictions
    )

    naive_bayes_accuracies.append(nb_accuracy)


    # -------------------------
    # TAN
    # -------------------------

    tan_probabilities, tan_edges = tan_classifier(
        train_data,
        test_data
    )

    tan_predictions = np.where(
        tan_probabilities >= 0.5,
        "y",
        "n"
    )

    tan_accuracy = accuracy_score(
        test_data["QP"],
        tan_predictions
    )

    tan_accuracies.append(tan_accuracy)


# 8. RESULTS

print("\nNaive Bayes")
print(naive_bayes_accuracies)
print("Average:", np.mean(naive_bayes_accuracies))

print("\nTAN / Dependent Model")
print("Tree:", tan_edges)
print(tan_accuracies)
print("Average:", np.mean(tan_accuracies))
