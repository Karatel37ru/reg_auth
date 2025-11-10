# models/unit.py
class Unit:
    def __init__(self):
        self.name = "swordsman"
        self.hp = 10
        self.attack = 1
        self.armor = 1
        self.speed = 0.05
        self.cost = {"wood": 1, "stone": 1, "gold": 1, "food": 1}
