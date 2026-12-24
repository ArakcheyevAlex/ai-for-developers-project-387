import json
from pathlib import Path

import httpx2
from jsonschema import Draft202012Validator

SPEC = json.loads(Path("generated/openapi.json").read_text())


def assert_contract(response: httpx2.Response, route: str, status: int) -> None:
    assert response.status_code == status
    method = response.request.method.lower()
    operation = SPEC["paths"][route][method]
    content = operation["responses"][str(status)]["content"]
    media_type = response.headers["content-type"].split(";")[0]
    assert media_type == "application/json"
    schema = content[media_type]["schema"]
    Draft202012Validator({"components": SPEC["components"], **schema}).validate(
        response.json()
    )
