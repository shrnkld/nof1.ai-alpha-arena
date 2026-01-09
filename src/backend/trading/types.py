"""
Common type definitions for all trading backends.

This module provides chain-agnostic abstractions for trading operations,
allowing the bot to work seamlessly across different exchanges and blockchains.
"""

from enum import Enum
from typing import Optional, Literal
from dataclasses import dataclass, field
from datetime import datetime, UTC


class ChainType(Enum):
    """Supported blockchain networks"""
    HYPERLIQUID = "hyperliquid"
    SOLANA = "solana"
    ETHEREUM = "ethereum"
    BASE = "base"
    ARBITRUM = "arbitrum"


class OrderType(Enum):
    """Order types across all backends"""
    MARKET = "market"
    LIMIT = "limit"
    STOP_LOSS = "stop_loss"
    TAKE_PROFIT = "take_profit"


class OrderSide(Enum):
    """Order direction"""
    BUY = "buy"
    SELL = "sell"


@dataclass
class OrderResult:
    """
    Standardized order execution result across all trading backends.
    
    This provides a consistent interface regardless of whether the order
    was executed on a CEX (Hyperliquid) or DEX (Solana).
    """
    success: bool
    tx_hash: Optional[str] = None
    order_id: Optional[str] = None
    filled_price: Optional[float] = None
    filled_amount: Optional[float] = None
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=lambda: datetime.now(UTC))
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization"""
        return {
            'success': self.success,
            'tx_hash': self.tx_hash,
            'order_id': self.order_id,
            'filled_price': self.filled_price,
            'filled_amount': self.filled_amount,
            'error': self.error,
            'timestamp': self.timestamp.isoformat()
        }


@dataclass
class UserBalance:
    """User balance for a specific asset"""
    asset: str
    total: float
    available: float
    locked: float
    usd_value: Optional[float] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization"""
        return {
            'asset': self.asset,
            'total': self.total,
            'available': self.available,
            'locked': self.locked,
            'usd_value': self.usd_value
        }


@dataclass
class Position:
    """
    Trading position (spot or leveraged).
    
    For spot trading (DEXs), leverage will be 1.0 and liquidation_price will be None.
    For perpetual futures (Hyperliquid), leverage and liquidation_price are relevant.
    """
    asset: str
    size: float
    entry_price: float
    current_price: float
    unrealized_pnl: float
    side: Literal["long", "short", "spot"]
    leverage: float = 1.0
    liquidation_price: Optional[float] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization"""
        return {
            'asset': self.asset,
            'size': self.size,
            'entry_price': self.entry_price,
            'current_price': self.current_price,
            'unrealized_pnl': self.unrealized_pnl,
            'side': self.side,
            'leverage': self.leverage,
            'liquidation_price': self.liquidation_price
        }


@dataclass
class SwapQuote:
    """
    DEX swap quote (Solana-specific).
    
    Contains all information needed to execute a swap on Jupiter or Raydium,
    including price impact, slippage tolerance, and routing information.
    """
    input_mint: str
    output_mint: str
    input_amount: int  # lamports
    output_amount: int  # lamports
    price_impact: float
    slippage_bps: int
    route_plan: list
    other_amount_threshold: int
    swap_mode: str
    fees: dict
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization"""
        return {
            'input_mint': self.input_mint,
            'output_mint': self.output_mint,
            'input_amount': self.input_amount,
            'output_amount': self.output_amount,
            'price_impact': self.price_impact,
            'slippage_bps': self.slippage_bps,
            'route_plan': self.route_plan,
            'other_amount_threshold': self.other_amount_threshold,
            'swap_mode': self.swap_mode,
            'fees': self.fees
        }
