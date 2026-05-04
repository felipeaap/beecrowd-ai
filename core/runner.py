import subprocess
import tempfile

def run_code(code, input_data):
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(code)
        filename = f.name

    try:
        result = subprocess.run(
            ["python3", filename],
            input=input_data,
            text=True,
            capture_output=True,
            timeout=2
        )
        return result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return "", "TIMEOUT"