import json

from bugfix_agent.trace import Trace


def test_saves_each_record_immediately_as_one_line(tmp_path):
    path = tmp_path / "traces" / "run.jsonl"
    trace = Trace(path)

    trace.record("tool", name="read_file", result="line 1\nline 2 é")
    assert len(path.read_text(encoding="utf-8").splitlines()) == 1

    trace.record("llm", seconds=1.5)
    lines = path.read_text(encoding="utf-8").splitlines()
    assert [json.loads(line) for line in lines] == trace.records
    assert trace.records[0]["result"] == "line 1\nline 2 é"


def test_adds_up_one_field_of_one_type():
    trace = Trace()
    trace.record("llm", seconds=1.5, input_tokens=100)
    trace.record("llm", seconds=2.0, input_tokens=None)
    trace.record("tool", seconds=10)

    assert trace.total("llm", "seconds") == 3.5
    assert trace.total("llm", "input_tokens") == 100
    assert trace.total("retry", "wait_seconds") == 0
