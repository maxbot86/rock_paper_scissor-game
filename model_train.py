import random

GESTOS = ["piedra", "papel", "tijera"]
MAP = {g: i for i, g in enumerate(GESTOS)}
INV_MAP = {i: g for g, i in MAP.items()}


class RPSPredictor:
    def __init__(self):
        # Matriz de transición 3x3
        self.transitions = [[1, 1, 1] for _ in range(3)]
        self.last_move = None

    def train(self, current_move):
        if self.last_move is not None:
            i = MAP[self.last_move]
            j = MAP[current_move]
            self.transitions[i][j] += 1
        self.last_move = current_move

    def predict(self):
        if self.last_move is None:
            return random.choice(GESTOS)

        i = MAP[self.last_move]
        row = self.transitions[i]
        predicted_index = row.index(max(row))
        return INV_MAP[predicted_index]



model = RPSPredictor()