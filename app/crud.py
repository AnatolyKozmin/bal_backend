from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from . import models, schemas


async def create_init(db: AsyncSession, init: schemas.InitData):
    reg = models.Registration(telegram_user_id=init.telegram_user_id, init_data=init.init_data)
    db.add(reg)
    await db.commit()
    await db.refresh(reg)
    return reg


async def submit_answers(db: AsyncSession, data: schemas.SubmitData):
    reg = None
    if data.telegram_user_id:
        q = select(models.Registration).where(models.Registration.telegram_user_id == data.telegram_user_id)
        res = await db.execute(q)
        reg = res.scalars().first()

    if reg:
        reg.answers = data.answers
    else:
        reg = models.Registration(telegram_user_id=data.telegram_user_id, answers=data.answers)
        db.add(reg)

    await db.commit()
    await db.refresh(reg)
    return reg
