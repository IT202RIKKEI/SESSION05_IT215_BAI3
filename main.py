from fastapi import FastAPI, status, HTTPException
from pydantic import BaseModel, Field


app = FastAPI()

students = [
    {"id": 1, "name": "Nguyen Van A"},
    {"id": 2, "name": "Tran Thi B"},
    {"id": 3, "name": "Le Van C"}
]
courses = [
    {"id": 1, "name": "FastAPI Basic", "capacity": 2},
    {"id": 2, "name": "Python OOP", "capacity": 2}
]
registrations = [
    {"id": 1, "student_id": 1, "course_id": 1},
    {"id": 2, "student_id": 2, "course_id": 1}
]

# hợp đồng đăng kí mẫu


class register_form(BaseModel):

    student_id: int = Field(..., gt=0, description="Nhập vào id hợp lệ")
    course_id: int = Field(..., gt=0, description="Nhập vào id hợp lệ")


# đăng kí thêm khóa học mới
@app.post("/registrations")
def new_registration(form: register_form, status=status.HTTP_201_CREATED):

    # ktra khóa học và hsinh phải tồn tại

    exists_student = any(st.get("id") == form.student_id for st in students)
    target_course = next(
        (c for c in courses if c.get("id", 0) == form.course_id), None)

    if not exists_student:
        raise HTTPException(status_code=404, detail="Student not found")

    if target_course is None:
        raise HTTPException(status_code=404, detail="Course not found")

    duplicate_student = next((st for st in registrations if st.get(
        "student_id") == form.student_id and st.get("id", 0) == form.course_id), None)

    if duplicate_student:
        raise HTTPException(
            status_code=409,
            detail="Student already registered this course"
        )

    # bẫy check max capacity

    count_current_student = sum(
        1 for c in registrations if c.get("course_id", 0) == form.course_id)

    if count_current_student >= target_course.get("capacity", 0):
        raise HTTPException(
            status_code=409,
            detail="Course is full"
        )

    # ổn r thì tạo
    new_registration = form.model_dump()

    new_registration["id"] = len(registrations) + 1

    registrations.append(new_registration)

    return {
        "status": 200,
        "message": "Đăng kí khóa học thành công"

    }


# nhận vào student_id hoặc course_id
# trả ra là đăng kí thành công
# thất bại trả ra nhiều lắm ạ ở trên em có viết