from pydantic import BaseModel, constr

SixDigitCode = constr(
  min_length=6,
  max_length=6,
  pattern=r'^\d{6}$'
)

class PaginatedResponse(BaseModel):
  total: int
  page: int
  limit: int
  total_pages: int

