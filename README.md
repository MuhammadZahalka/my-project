# AI Software Testing Agent

## Overview

This project was developed for the Technion course
00560413 - AI Fluency and Agentic Methods for Engineers.

The project investigates whether an AI agent can automatically
generate and improve software test cases using feedback from
a testing simulator.

## Target functions

The project evaluates three Python functions:

- Shipping cost calculation
- Parking fee calculation
- Triangle classification

Each function has three deliberately introduced faulty
implementations, giving a total of nine seeded bugs.

## How the agent works

1. Gemini analyzes the target function's source code.
2. The agent generates test cases in JSON format.
3. The simulator validates and evaluates the tests.
4. The evaluation results are returned to the agent.
5. The agent attempts to improve the test suite.
6. The best test suite is retained.

The agent supports up to 20 tests per suite and 10 iterations.

## Evaluation metrics

- Mutation score
- Statement coverage
- Branch coverage
- Number of valid and invalid tests
- Execution time

## Installation

Install the project dependencies:

```bash
uv sync
```

Set the GEMINI_API_KEY environment variable using your
Google AI Studio API key before running the AI agent.

The default model is Gemini 3.1 Flash-Lite.
The model can be configured through GEMINI_MODEL.

## Running the simulator

```bash
uv run python -m simulator.evaluator examples/shipping_tests.json
uv run python -m simulator.evaluator examples/parking_tests.json
uv run python -m simulator.evaluator examples/triangle_tests.json
```

## Running the AI agent

```bash
uv run python -m agent.testing_agent --target shipping
uv run python -m agent.testing_agent --target parking
uv run python -m agent.testing_agent --target triangle
```

The test budget and iteration count can also be configured:

```bash
uv run python -m agent.testing_agent --target triangle --tests 5 --iterations 3
```

## Running the baselines

```bash
uv run python -m baselines.testing_baselines
```

## Running the experiments

```bash
uv run python -m experiments.repeat
```

This starts a new experiment batch and writes the results
to experiments/final_results.json.

Incomplete experiments can be retried using:

```bash
uv run python -m experiments.retry_incomplete
```

## Automated tests

```bash
uv run pytest
```

All 44 automated tests passed during final local verification.

## Experimental results

Five completed experiments were conducted for each target
function using three tests per suite.

| Function | Random | Boundary-value | AI agent |
|---|---:|---:|---:|
| Shipping | 0% | 100% | 80% |
| Parking | 66.67% | 66.67% | 73.33% |
| Triangle | 33.33% | 66.67% | 66.67% |
| Average mutation score | 33.33% | 77.78% | 73.33% |

The AI agent performed better than random testing overall.
Boundary-value testing achieved the highest average mutation
score, while the AI agent performed best on the parking function.

Random testing and the AI agent used three evaluation rounds.
The deterministic boundary-value baseline used one round.
Both baselines used the reference implementations to calculate
expected outputs.

API failures were recorded, and incomplete experiments were
retried. The final averages use completed runs.

## Project structure

- `simulator/` - Reference functions, mutants and evaluator
- `agent/` - AI testing agent
- `baselines/` - Traditional testing algorithms
- `experiments/` - Experiment runners and results
- `examples/` - JSON test suite examples
- `tests/` - Automated tests
- `docs/` - Project proposal and AI usage disclosure

## Course information

Course website:
https://technionaifluency.github.io/www/

Project documentation:
https://technionaifluency.github.io/www/project/

Development takes place on feature branches and develop.
Completed changes are merged into main through pull requests.