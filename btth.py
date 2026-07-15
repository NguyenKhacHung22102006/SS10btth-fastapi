from fastapi import FastAPI, status, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

app = FastAPI()

class ShipmentModel(Base):
    __tablename__ = "shipments"

    id = Column(Integer, primary_key=True)
    tracking_number = Column(String(50), unique=True, nullable=False)
    status = Column(String(50), default="PREPARING")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/shipments", status_code=status.HTTP_201_CREATED)
def create_shipment(tracking_number: str, db: Session = Depends(get_db)):

    existing = db.query(ShipmentModel)\
                 .filter(ShipmentModel.tracking_number == tracking_number)\
                 .first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Mã vận đơn này đã được khởi tạo trước đó"
        )

    new_shipment = ShipmentModel(tracking_number=tracking_number)

    try:
        db.add(new_shipment)
        db.commit()
        db.refresh(new_shipment)

        return {
            "message": "Tạo vận đơn thành công",
            "data": {
                "id": new_shipment.id,
                "tracking_number": new_shipment.tracking_number,
                "status": new_shipment.status
            }
        }

    except Exception as e:
        db.rollback()  # ⚠️ bắt buộc
        raise HTTPException(
            status_code=500,
            detail=f"Lỗi database: {str(e)}"
        )

@app.get("/shipments", status_code=status.HTTP_200_OK)
def get_all_shipments(db: Session = Depends(get_db)):

    shipments = db.query(ShipmentModel).all()

    return {
        "message": "Danh sách vận đơn",
        "data": [
            {
                "id": s.id,
                "tracking_number": s.tracking_number,
                "status": s.status
            }
            for s in shipments
        ]
    }