from uuid import UUID
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ...services.wallet_service import WalletService
from ...database import get_async_session
from ...schemas import OperationRequest, WalletResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/wallets", tags=["wallets"])


@router.post(
    "/{wallet_id}/operation",
    response_model=WalletResponse,
    status_code=status.HTTP_200_OK,
)
async def change_wallet_balance(
    wallet_id: UUID,
    request: OperationRequest,
    session: AsyncSession = Depends(get_async_session),
) -> WalletResponse:
    logger.info(
        f"Обработка операции для кошелька {wallet_id}: {request.operation_type} {request.amount}"
    )
    try:
        wallet = await WalletService.apply_operation(
            session,
            wallet_id,
            request.operation_type,
            request.amount,
        )
        logger.info(f"Операция успешно завершена для кошелька {wallet_id}")
        return WalletResponse(wallet_id=UUID(wallet.id), balance=wallet.balance)
    except HTTPException:
        # Пробросить HTTP исключения как есть
        raise
    except Exception as e:
        logger.error(f"Ошибка при обработке операции для кошелька {wallet_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/{wallet_id}",
    response_model=WalletResponse,
    status_code=status.HTTP_200_OK,
)
async def get_wallet_balance(
    wallet_id: UUID,
    session: AsyncSession = Depends(get_async_session),
) -> WalletResponse:
    logger.info(f"Получение баланса для кошелька {wallet_id}")
    try:
        wallet = await WalletService.get_wallet(session, wallet_id)
        if wallet is None:
            logger.info(f"Кошелек {wallet_id} не найден")
            raise HTTPException(status_code=404, detail="Кошелек не найден")
        logger.info(f"Кошелек {wallet_id} найден с балансом {wallet.balance}")
        return WalletResponse(wallet_id=UUID(wallet.id), balance=wallet.balance)
    except HTTPException:
        # Пробросить HTTP исключения как есть
        raise
    except Exception as e:
        logger.error(f"Ошибка при получении кошелька {wallet_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
