from typing import Optional
from pydantic import BaseModel


class Extracted(BaseModel):
    job_title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    remote: Optional[bool] = None
    employment_type: Optional[str] = None  # full-time, part-time, contract, internship
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    salary_currency: Optional[str] = None
    experience_years: Optional[int] = None
    skills: list[str] = []
