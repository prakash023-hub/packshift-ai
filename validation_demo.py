from pydantic import BaseModel, Field, ValidationError

class PackSize(BaseModel):
    quantity: int = Field(gt=0)

try:
    result = PackSize(quantity=-10)
    print(result)
except ValidationError as error:
    print(error)