from fastapi_mail import MessageSchema, MessageType, FastMail
from pydantic import EmailStr, BaseModel

from config import email_config


class EmailSchema(BaseModel):
    email: EmailStr


async def send_email(email_schema: EmailSchema, content: str):
    message = MessageSchema(
        subject="Test email",
        recipients=[email_schema.email],
        body=content,
        subtype=MessageType.plain
    )

    fmail = FastMail(email_config)
    await fmail.send_message(message)
