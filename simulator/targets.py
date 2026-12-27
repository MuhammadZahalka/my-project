from simulator.shipping import shipping_cost
from simulator.parking import parking_fee
from simulator.triangle import classify_triangle

from simulator import mutants
from simulator import parking_mutants
from simulator import triangle_mutants


TARGETS = {
    "shipping": {
        "function": shipping_cost,
        "parameters": ["weight"],
        "mutants": [
            mutants.mutant_1,
            mutants.mutant_2,
            mutants.mutant_3,
        ],
    },
    "parking": {
        "function": parking_fee,
        "parameters": ["hours"],
        "mutants": [
            parking_mutants.mutant_1,
            parking_mutants.mutant_2,
            parking_mutants.mutant_3,
        ],
    },
    "triangle": {
        "function": classify_triangle,
        "parameters": ["a", "b", "c"],
        "mutants": [
            triangle_mutants.mutant_1,
            triangle_mutants.mutant_2,
            triangle_mutants.mutant_3,
        ],
    },
}