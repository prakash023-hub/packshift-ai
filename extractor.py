
import json
from datetime import date

import ollama
from pydantic import BaseModel, Field, model_validator


class SupplierNotice(BaseModel):

    supplier_id: str = Field(
        pattern=r"^SUP-[0-9]+$",
        description="Complete supplier identifier"
    )

    product_id: str = Field(
        pattern=r"^[A-Z0-9]+-[A-Z0-9]+$",
        description="Complete product identifier"
    )

    old_pack_size: int = Field(gt=0)

    new_pack_size: int = Field(gt=0)

    effective_date: date

    @model_validator(mode="after")
    def validate_change(self):
        if self.old_pack_size == self.new_pack_size:
            raise ValueError("No packaging change detected")
        return self


def extract_notice(notice: str) -> SupplierNotice:

    response = ollama.chat(
        model="qwen3:1.7b",
        messages=[
            {
                "role": "system",
                "content": (
                    "Extract supplier packaging changes. "
                    "Preserve complete identifiers. "
                    "Use only information explicitly "
                    "provided in the notice. "
                    "Do not invent missing information. "
                    "Return JSON only."
                )
            },
            {
                "role": "user",
                "content": notice
            }
        ],
        format=SupplierNotice.model_json_schema(),
        think=False,
        options={
            "temperature": 0
        }
    )

    return SupplierNotice.model_validate_json(
        response.message.content
    )


if __name__ == "__main__":

    notice = """
    Supplier SUP-001 announces that product BX-100
    will change from 24 units per case to 18 units
    per case, effective December 15, 2026.
    """

    extracted = extract_notice(notice)

    print(
        extracted.model_dump_json(indent=2)
    )
