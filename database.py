

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-50376824ce0941bc8c88a00873781eab-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODAwNTU4ODgsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU3Mzk5LTQ5MDEtNzE4Yi04ZWNiLWI2YjY1NDZiN2IxOSJdfSwicnciOnsibnMiOlsiMDE5ZTczOTktNDkwMS03MThiLThlY2ItYjZiNjU0NmI3YjE5Il19fSwicmlkIjoiNTEyOTBiNDYtMTZlYi00MzU0LThmNmQtNzU3NzA2M2QxZTE3In0.cN98RFyRcuNU7HUz0VZ6tYb7zFKRa74LfsRFI7PRVq7h0I2ruESMPFcLeHW8YtN1N5W2oMfNlzKyyEBmhDklCA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

