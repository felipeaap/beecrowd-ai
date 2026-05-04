from dataclasses import dataclass

@dataclass
class Problem:
    id: int
    title: str
    statement: str
    input_format: str
    output_format: str
    constraints: str
    sample_input: str
    expected_output: str