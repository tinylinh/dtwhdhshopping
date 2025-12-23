from sqlalchemy import create_engine

def get_engine():
    # Thay đổi các thông số sau cho đúng với máy của bạn
    user = "retail_user"        # hoặc postgres
    password = "your_password"  # mật khẩu PostgreSQL bạn đã đặt
    host = "localhost"          # thường là localhost
    port = "5432"               # cổng mặc định PostgreSQL
    database = "retail_db"      # tên database bạn đã tạo

    DATABASE_URL = f"postgresql://{user}:{password}@{host}:{port}/{database}"
    
    engine = create_engine(DATABASE_URL)
    return engine

if __name__ == "__main__":
    try:
        engine = get_engine()
        print("Kết nối PostgreSQL thành công!")
    except Exception as e:
        print("Kết nối thất bại:", e)
