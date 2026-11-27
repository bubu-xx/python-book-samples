import datetime as dt
import json

from pydantic import BaseModel, ConfigDict, ValidationError


class LaxRecord(BaseModel):
    date: dt.date
    quantity: int


class StrictRecord(LaxRecord):
    model_config = ConfigDict(strict=True)


for text in [
    '{"date": "2026-11-12", "quantity": 30}',
    '{"date": "2026-11-12", "quantity": "30"}',
    '{"date": "2026-11-12", "quantity": true}',
]:
    for model in (LaxRecord, StrictRecord):
        try:
            print(model.__name__, text, "→", model.model_validate_json(text))
        except ValidationError as e:
            print(model.__name__, text, "→", e.errors()[0]["msg"])

text = '{"date": "2026-11-12", "quantity": 30}'
try:
    StrictRecord.model_validate(json.loads(text))
except ValidationError as e:
    print("json.loads の後で検証:", e.errors()[0]["msg"])
