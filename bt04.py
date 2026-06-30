from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, EmailStr

app = FastAPI(
    title="Student Registration API",
    description="Hệ thống API đăng ký học viên, áp dụng Pydantic để tự động validate Request Body",
    version="1.0.0"
)

# Giả lập Database chứa danh sách học viên hiện có trong hệ thống
students_db = [
    {
        "id": 1,
        "full_name": "Nguyen Van Binh",
        "email": "existing@gmail.com",
        "age": 25,
        "course": "python",
        "phone": "0912345678"
    }
]


class StudentCreate(BaseModel):
    # Field(...) nghĩa là bắt buộc (Required). min_length=3 xử lý quy tắc độ dài họ tên.
    full_name: str = Field(..., min_length=3, description="Họ và tên không được trống, tối thiểu 3 ký tự")
    
    # Kiểu dữ liệu EmailStr tự động bắt bẫy email sai định dạng (Bẫy 2) và check rỗng (Bẫy 1)
    email: EmailStr = Field(..., description="Email bắt buộc và phải đúng định dạng")
    
    age: int = Field(..., ge=16, le=100, description="Tuổi phải từ 16 đến 100")
    course: str = Field(..., description="Khóa học đăng ký")
    phone: str = Field(..., description="Số điện thoại liên hệ")


@app.post("/students", status_code=status.HTTP_201_CREATED)
def register_student(student_in: StudentCreate): # Gọi Model làm kiểu dữ liệu đầu vào cho Request Body
    """
    API Endpoint tiếp nhận Request Body để thêm mới một học viên.
    Tự động xử lý bẫy thiếu trường, sai định dạng email qua Pydantic,
    và xử lý logic trùng email thủ công.
    """
    
    # BẪY 3: Kiểm tra email đã tồn tại trong hệ thống chưa
    for current_student in students_db:
        if current_student["email"] == student_in.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email đã tồn tại trong hệ thống"
            )
            
    # Tạo cấu trúc dữ liệu mới để lưu vào Database, cấp ID tự động
    new_student_id = len(students_db) + 1
    
    # Biến đổi dữ liệu từ Pydantic Model sang Dictionary gốc của Python bằng .model_dump()
    new_student_data = student_in.model_dump()
    
    # Bổ sung ID vào bản ghi
    new_student_data["id"] = new_student_id
    
    # Lưu vào Database giả lập
    students_db.append(new_student_data)
    
    # Trả về Response thành công thân thiện
    return {
        "message": "Đăng ký học viên thành công",
        "student": new_student_data
    }