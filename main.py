from typing import Optional
from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field

app = FastAPI(title="Course Management API")



courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]


class CourseCreate(BaseModel):
    code: str = Field(..., min_length=1, description="Mã khóa học không được rỗng")
    name: str = Field(..., min_length=1, description="Tên khóa học không được rỗng")
    duration: int = Field(..., gt=0, description="Thời lượng phải lớn hơn 0")
    fee: int = Field(..., ge=0, description="Học phí phải lớn hơn hoặc bằng 0")

class CourseUpdate(BaseModel):
    code: Optional[str] = Field(None, min_length=1)
    name: Optional[str] = Field(None, min_length=1)
    duration: Optional[int] = Field(None, gt=0)
    fee: Optional[int] = Field(None, ge=0)



@app.get("/courses", status_code=status.HTTP_200_OK)
def get_courses(
    keyword: Optional[str] = Query(None, description="Tìm theo name hoặc code"),
    min_fee: Optional[int] = Query(None, ge=0, description="Học phí tối thiểu"),
    max_fee: Optional[int] = Query(None, ge=0, description="Học phí tối đa")
):
    filtered_courses = courses.copy()
   
    if keyword:
        keyword_lower = keyword.lower()
        filtered_courses = [
            c for c in filtered_courses 
            if keyword_lower in c["name"].lower() or keyword_lower in c["code"].lower()
        ]
        

    if min_fee is not None:
        filtered_courses = [c for c in filtered_courses if c["fee"] >= min_fee]
        

    if max_fee is not None:
        filtered_courses = [c for c in filtered_courses if c["fee"] <= max_fee]
        
    return filtered_courses



@app.get("/courses/{course_id}", status_code=status.HTTP_200_OK)
def get_course(course_id: int):
    for course in courses:
        if course["id"] == course_id:
            return course
    raise HTTPException(status_code=404, detail="Course not found")



@app.post("/courses", status_code=status.HTTP_201_CREATED)
def create_course(course_data: CourseCreate):
   
    for course in courses:
        if course["code"].upper() == course_data.code.upper():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail=f"Course code '{course_data.code}' already exists."
            )
            
  
    new_id = max([c["id"] for c in courses]) + 1 if courses else 1
    
    new_course = {
        "id": new_id,
        "code": course_data.code,
        "name": course_data.name,
        "duration": course_data.duration,
        "fee": course_data.fee
    }
    courses.append(new_course)
    return new_course



@app.put("/courses/{course_id}", status_code=status.HTTP_200_OK)
def update_course(course_id: int, course_data: CourseUpdate):
    target_course = None
    for course in courses:
        if course["id"] == course_id:
            target_course = course
            break
            
    if not target_course:
        raise HTTPException(status_code=404, detail="Course not found")
        
 
    if course_data.code:
        for course in courses:
            if course["id"] != course_id and course["code"].upper() == course_data.code.upper():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, 
                    detail=f"Course code '{course_data.code}' already exists."
                )
        target_course["code"] = course_data.code


    if course_data.name is not None:
        target_course["name"] = course_data.name
    if course_data.duration is not None:
        target_course["duration"] = course_data.duration
    if course_data.fee is not None:
        target_course["fee"] = course_data.fee
        
    return target_course



@app.delete("/courses/{course_id}", status_code=status.HTTP_200_OK)
def delete_course(course_id: int):
    for index, course in enumerate(courses):
        if course["id"] == course_id:
            deleted_course = courses.pop(index)
            return {"message": "Deleted successfully", "course": deleted_course}
            
    raise HTTPException(status_code=404, detail="Course not found")