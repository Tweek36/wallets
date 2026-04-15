from uuid import UUID
import logging

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import Wallet
from ..schemas import OperationType

logger = logging.getLogger(__name__)


class WalletService:
    """Сервис для работы с кошельками."""

    @staticmethod
    async def get_wallet(session: AsyncSession, wallet_id: UUID) -> Wallet | None:
        """Получить кошелек по ID."""
        logger.info(f"WalletService: получение кошелька {wallet_id}")
        result = await session.execute(
            select(Wallet).where(Wallet.id == str(wallet_id))
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def apply_operation(
        session: AsyncSession,
        wallet_id: UUID,
        operation_type: OperationType,
        amount: int,
    ) -> Wallet:
        """Применить операцию к кошельку (пополнение или снятие)."""
        wallet_id_str = str(wallet_id)
        logger.info(
            f"WalletService: применение {operation_type} операции для кошелька {wallet_id} сумма {amount}"
        )

        if operation_type == OperationType.DEPOSIT:
            return await WalletService._handle_deposit(session, wallet_id_str, amount)

        return await WalletService._handle_withdraw(session, wallet_id_str, amount)

    @staticmethod
    async def _handle_deposit(
        session: AsyncSession, wallet_id_str: str, amount: int
    ) -> Wallet:
        """Обработать операцию пополнения с пессимистичным блокированием."""
        async with session.begin():
            # Заблокировать строку кошелька для обновления
            result = await session.execute(
                select(Wallet).where(Wallet.id == wallet_id_str).with_for_update()
            )
            wallet = result.scalar_one_or_none()

            if wallet is not None:
                # Обновить существующий кошелек
                wallet.balance += amount
                await session.execute(
                    update(Wallet)
                    .where(Wallet.id == wallet_id_str)
                    .values(balance=wallet.balance)
                )
                logger.info(
                    f"WalletService: пополнение успешно для {wallet_id_str}, новый баланс {wallet.balance}"
                )
                return wallet
            else:
                # Создать новый кошелек
                wallet = Wallet(id=wallet_id_str, balance=amount)
                session.add(wallet)
                logger.info(
                    f"WalletService: создан новый кошелек {wallet_id_str} с балансом {amount}"
                )
                return wallet

    @staticmethod
    async def _handle_withdraw(
        session: AsyncSession, wallet_id_str: str, amount: int
    ) -> Wallet:
        """Обработать операцию снятия с пессимистичным блокированием."""
        async with session.begin():
            # Заблокировать строку кошелька для обновления
            result = await session.execute(
                select(Wallet).where(Wallet.id == wallet_id_str).with_for_update()
            )
            wallet = result.scalar_one_or_none()

            if wallet is None:
                logger.warning(f"WalletService: кошелек {wallet_id_str} не найден")
                raise HTTPException(status_code=404, detail="Кошелек не найден")

            if wallet.balance < amount:
                logger.warning(
                    f"WalletService: недостаточно средств для {wallet_id_str}, баланс {wallet.balance}"
                )
                raise HTTPException(status_code=400, detail="Недостаточно средств")

            # Обновить баланс кошелька
            wallet.balance -= amount
            await session.execute(
                update(Wallet)
                .where(Wallet.id == wallet_id_str)
                .values(balance=wallet.balance)
            )
            logger.info(
                f"WalletService: снятие успешно для {wallet_id_str}, новый баланс {wallet.balance}"
            )
            return wallet
