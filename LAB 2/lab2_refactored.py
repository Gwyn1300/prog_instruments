import numpy as np
import matplotlib.pyplot as plt


# Параметры эксперимента
MATRIX_SIZES = list(range(2, 11))
PIVOT_EPS_FACTOR = 1.0


def calculate_matrix_norms(matrix):
    """Вычислить основные нормы матрицы."""
    return {
        "1-норма": np.linalg.norm(matrix, ord=1),
        "Бесконечная норма": np.linalg.norm(matrix, ord=np.inf),
        "Норма Фробениуса": np.linalg.norm(matrix, ord="fro"),
    }


def calculate_condition_numbers(matrix):
    """Вычислить числа обусловленности матрицы для трех норм."""
    return {
        "cond_1": np.linalg.cond(matrix, p=1),
        "cond_inf": np.linalg.cond(matrix, p=np.inf),
        "cond_fro": np.linalg.cond(matrix, p="fro"),
    }


def gauss_solve(matrix, vector):
    """
    Решить СЛАУ методом Гаусса с частичным выбором главного элемента.

    Исходные matrix и vector не изменяются.
    """
    working_matrix = np.asarray(matrix, dtype=float).copy()
    working_vector = np.asarray(vector, dtype=float).copy()

    if working_matrix.ndim != 2:
        raise ValueError("Матрица должна быть двумерным массивом")

    rows, columns = working_matrix.shape
    if rows == 0 or rows != columns:
        raise ValueError("Матрица должна быть непустой и квадратной")

    if working_vector.ndim != 1 or working_vector.size != rows:
        raise ValueError("Вектор правой части должен иметь размерность n")

    if not np.all(np.isfinite(working_matrix)):
        raise ValueError("Матрица содержит NaN или бесконечные значения")

    if not np.all(np.isfinite(working_vector)):
        raise ValueError("Вектор правой части содержит NaN или бесконечные значения")

    n = rows
    original_scale = np.linalg.norm(working_matrix, ord=np.inf)

    if original_scale == 0:
        raise ValueError("Нулевая матрица не имеет единственного решения")

    # Относительный порог зависит от масштаба исходной матрицы.
    tolerance = (
        PIVOT_EPS_FACTOR
        * np.finfo(float).eps
        * n
        * original_scale
    )

    # Прямой ход метода Гаусса.
    for pivot_index in range(n):
        # Частичный выбор главного элемента в текущем столбце.
        pivot_row = pivot_index + np.argmax(
            np.abs(working_matrix[pivot_index:, pivot_index])
        )

        if pivot_row != pivot_index:
            working_matrix[[pivot_index, pivot_row]] = (
                working_matrix[[pivot_row, pivot_index]]
            )
            working_vector[[pivot_index, pivot_row]] = (
                working_vector[[pivot_row, pivot_index]]
            )

        pivot = working_matrix[pivot_index, pivot_index]

        if abs(pivot) <= tolerance:
            raise ValueError(
                "Матрица вырождена или численно плохо обусловлена: "
                "главный элемент слишком мал"
            )

        # Исключение элементов ниже главного элемента.
        for row_index in range(pivot_index + 1, n):
            factor = (
                working_matrix[row_index, pivot_index] / pivot
            )
            working_matrix[row_index, pivot_index:] -= (
                factor * working_matrix[pivot_index, pivot_index:]
            )
            working_vector[row_index] -= (
                factor * working_vector[pivot_index]
            )

    # Обратный ход метода Гаусса.
    solution = np.zeros(n, dtype=float)

    for row_index in range(n - 1, -1, -1):
        diagonal_element = working_matrix[row_index, row_index]

        if abs(diagonal_element) <= tolerance:
            raise ValueError("Нулевой или слишком малый диагональный элемент")

        known_sum = np.dot(
            working_matrix[row_index, row_index + 1:],
            solution[row_index + 1:]
        )
        solution[row_index] = (
            working_vector[row_index] - known_sum
        ) / diagonal_element

    return solution


def hilbert(n):
    """Создать матрицу Гильберта размера n × n."""
    if (
        not isinstance(n, (int, np.integer))
        or isinstance(n, (bool, np.bool_))
        or n <= 0
    ):
        raise ValueError("Размер матрицы должен быть положительным целым числом")

    return 1.0 / np.fromfunction(
        lambda row, column: row + column + 1,
        (n, n),
        dtype=float
    )


def plot_condition_numbers(matrix_sizes, condition_numbers):
    """Построить график роста числа обусловленности матрицы Гильберта."""
    plt.figure(figsize=(8, 5))
    plt.semilogy(
        matrix_sizes,
        condition_numbers,
        "o-",
        color="red",
        linewidth=2
    )
    plt.title("Рост числа обусловленности матрицы Гильберта")
    plt.xlabel("Размер матрицы n")
    plt.ylabel("Число обусловленности (логарифмическая шкала)")
    plt.grid(True, which="both", linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.show()


def main():
    """Выполнить все задания лабораторной работы."""
    print("=" * 60)
    print("ЛАБОРАТОРНАЯ РАБОТА №2")
    print("=" * 60)

    matrix = np.array([
        [4.0, 1.0, 1.0, 1.0],
        [1.0, 4.0, 1.0, 1.0],
        [1.0, 1.0, 4.0, 1.0],
        [1.0, 1.0, 1.0, 4.0],
    ])

    # Задание 1. Вычисление норм матрицы.
    print("\n--- Задание 1: Нормы матрицы ---")
    print("Матрица A:")
    print(matrix)

    matrix_norms = calculate_matrix_norms(matrix)
    for norm_name, norm_value in matrix_norms.items():
        print(f"{norm_name}: {norm_value:.4f}")

    # Задание 2. Вычисление чисел обусловленности.
    print("\n--- Задание 2: Число обусловленности ---")
    condition_numbers = calculate_condition_numbers(matrix)

    print(f"cond_1 (по 1-норме): {condition_numbers['cond_1']:.4f}")
    print(
        "cond_inf (по бесконечной норме): "
        f"{condition_numbers['cond_inf']:.4f}"
    )
    print(f"cond_fro (по норме Фробениуса): {condition_numbers['cond_fro']:.4f}")

    # Задание 3. Решение СЛАУ методом Гаусса.
    right_hand_side = np.array([2.0, 1.0, 0.0, 2.0])

    print("\n--- Задание 3: Решение СЛАУ методом Гаусса ---")
    print("Вектор правой части b:")
    print(right_hand_side)

    gauss_solution = gauss_solve(matrix, right_hand_side)
    numpy_solution = np.linalg.solve(matrix, right_hand_side)

    print("Решение методом Гаусса:")
    print(gauss_solution)
    print("Решение методом np.linalg.solve:")
    print(numpy_solution)

    solution_difference = np.linalg.norm(
        gauss_solution - numpy_solution,
        ord=np.inf
    )
    residual = matrix @ gauss_solution - right_hand_side
    residual_norm = np.linalg.norm(residual, ord=np.inf)

    print(
        "Разница между решениями (бесконечная норма): "
        f"{solution_difference:.2e}"
    )
    print(f"Норма невязки: {residual_norm:.2e}")

    # Задание 4. Исследование обусловленности матриц Гильберта.
    print(
        "\n--- Задание 4: Исследование обусловленности "
        "матриц Гильберта ---"
    )

    condition_numbers_hilbert = []

    for matrix_size in MATRIX_SIZES:
        hilbert_matrix = hilbert(matrix_size)
        condition_number = np.linalg.cond(
            hilbert_matrix,
            p=np.inf
        )
        condition_numbers_hilbert.append(condition_number)

        if np.isfinite(condition_number):
            print(
                f"n = {matrix_size:2d}: "
                f"cond(H) = {condition_number:.2e}"
            )
        else:
            print(
                f"n = {matrix_size:2d}: "
                "число обусловленности не является конечным"
            )

    plot_condition_numbers(
        MATRIX_SIZES,
        condition_numbers_hilbert
    )


if __name__ == "__main__":
    main()
