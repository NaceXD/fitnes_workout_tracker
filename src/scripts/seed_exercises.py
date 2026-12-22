import asyncio
from uuid import uuid4

from sqlalchemy import func, select

from app.database import SessionFactory
from app.infrastructure.models import ExerciseORM

EXERCISES = [
    {"name": "Жим лежа", "muscle_group": "Грудь", "description": "Базовое упражнение на грудь"},
    {"name": "Приседание", "muscle_group": "Ноги", "description": "Базовое упражнение на ноги"},
    {
        "name": "Становая тяга",
        "muscle_group": "Спина",
        "description": "Базовое упражнение на спину",
    },
    {
        "name": "Подтягивания",
        "muscle_group": "Спина",
        "description": "Базовое упражнение на турнике",
    },
    {"name": "Отжимания", "muscle_group": "Грудь", "description": None},
    {"name": "Жим стоя", "muscle_group": "Плечи", "description": None},
    {
        "name": "Тяга штанги в наклоне",
        "muscle_group": "Спина",
        "description": "Упражнение на спину",
    },
    {"name": "Планка", "muscle_group": "Пресс", "description": "Упражнение на пресс"},
    {"name": "Выпады", "muscle_group": "Ноги", "description": ""},
    {"name": "Скручивания", "muscle_group": "Пресс", "description": None},
    {"name": "Жим гантелей", "muscle_group": "Грудь", "description": "Упражнение с гантелями"},
    {"name": "Разводка гантелей", "muscle_group": "Грудь", "description": "Упражнение с гантелями"},
]


async def main():
    skipped = 0
    exercises = 0
    async with SessionFactory() as session:
        for exercise in EXERCISES:
            existing = await session.execute(
                select(ExerciseORM).where(
                    func.lower(ExerciseORM.name) == exercise["name"].lower(),
                    func.lower(ExerciseORM.muscle_group) == exercise["muscle_group"].lower(),
                )
            )
            if existing.scalar_one_or_none() is None:
                new_exercise = ExerciseORM(
                    id=uuid4(),
                    name=exercise["name"],
                    muscle_group=exercise["muscle_group"],
                    description=exercise["description"],
                )
                session.add(new_exercise)
                exercises += 1
            else:
                skipped += 1
        await session.commit()

    print(f"Создано упражнений {exercises}, пропущено {skipped}")


if __name__ == "__main__":
    asyncio.run(main())
