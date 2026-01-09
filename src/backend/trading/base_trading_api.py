"""
Abstract base class for all trading backends.

This module defines the interface that all trading implementations must follow,
enabling the bot to work seamlessly across different exchanges and blockchains.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from .types import OrderResult


class BaseTradingAPI(ABC):
    """
    Abstract base class for all trading backends.
    
    All trading implementations (Hyperliquid, Solana DEX, EVM DEX, etc.)
    must inherit from this class and implement all abstract methods.
    
    This ensures a consistent interface regardless of the underlying
    exchange or blockchain being used.
    """
    
    @abstractmethod
    async def place_buy_order(
        self, 
        asset: str, 
        amount: float, 
        slippage: float = 0.01,
        **kwargs
    ) -> OrderResult:
        """
        Place a market buy order.
        
        Args:
            asset: Asset symbol to buy (e.g., "BTC", "SOL")
            amount: Amount to buy in asset units
            slippage: Maximum acceptable slippage (0.01 = 1%)
            **kwargs: Backend-specific parameters
            
        Returns:
            OrderResult with execution details
            
        Raises:
            Exception: If order fails to execute
        """
        pass
    
    @abstractmethod
    async def place_sell_order(
        self, 
        asset: str, 
        amount: float, 
        slippage: float = 0.01,
        **kwargs
    ) -> OrderResult:
        """
        Place a market sell order.
        
        Args:
            asset: Asset symbol to sell (e.g., "BTC", "SOL")
            amount: Amount to sell in asset units
            slippage: Maximum acceptable slippage (0.01 = 1%)
            **kwargs: Backend-specific parameters
            
        Returns:
            OrderResult with execution details
            
        Raises:
            Exception: If order fails to execute
        """
        pass
    
    @abstractmethod
    async def place_take_profit(
        self,
        asset: str,
        is_buy: bool,
        amount: float,
        tp_price: float
    ) -> OrderResult:
        """
        Place a take-profit order (if supported by backend).
        
        For CEX (Hyperliquid): Creates a trigger order
        For DEX (Solana): May require polling-based simulation
        
        Args:
            asset: Asset symbol
            is_buy: True if original position is long (TP sells)
            amount: Amount to close
            tp_price: Trigger price for take-profit
            
        Returns:
            OrderResult with order details
            
        Raises:
            NotImplementedError: If backend doesn't support TP orders
        """
        pass
    
    @abstractmethod
    async def place_stop_loss(
        self,
        asset: str,
        is_buy: bool,
        amount: float,
        sl_price: float
    ) -> OrderResult:
        """
        Place a stop-loss order (if supported by backend).
        
        For CEX (Hyperliquid): Creates a trigger order
        For DEX (Solana): May require polling-based simulation
        
        Args:
            asset: Asset symbol
            is_buy: True if original position is long (SL sells)
            amount: Amount to close
            sl_price: Trigger price for stop-loss
            
        Returns:
            OrderResult with order details
            
        Raises:
            NotImplementedError: If backend doesn't support SL orders
        """
        pass
    
    @abstractmethod
    async def get_user_state(self) -> Dict:
        """
        Get user account state with balance and positions.
        
        Returns:
            Dictionary with keys:
                - balance: Available balance (float)
                - total_value: Total account value (float)
                - positions: List of open positions (List[Dict])
                
        Raises:
            Exception: If unable to fetch account state
        """
        pass
    
    @abstractmethod
    async def get_current_price(self, asset: str) -> float:
        """
        Get current market price for asset.
        
        Args:
            asset: Asset symbol (e.g., "BTC", "SOL")
            
        Returns:
            Current price as float
            
        Raises:
            Exception: If unable to fetch price
        """
        pass
    
    @abstractmethod
    async def get_open_orders(self) -> List[Dict]:
        """
        Get list of open orders.
        
        Returns:
            List of order dictionaries with keys:
                - coin/asset: Asset symbol
                - oid/order_id: Order identifier
                - is_buy: Boolean indicating buy/sell
                - size/amount: Order size
                - price: Order price
                - order_type: Type of order (limit, trigger, etc.)
                
        Raises:
            Exception: If unable to fetch orders
        """
        pass
    
    @abstractmethod
    async def cancel_order(self, asset: str, order_id: str) -> bool:
        """
        Cancel a specific order.
        
        Args:
            asset: Asset symbol
            order_id: Order identifier to cancel
            
        Returns:
            True if successfully cancelled, False otherwise
            
        Raises:
            Exception: If cancellation fails
        """
        pass
    
    @abstractmethod
    async def cancel_all_orders(self, asset: str) -> Dict:
        """
        Cancel all orders for an asset.
        
        Args:
            asset: Asset symbol
            
        Returns:
            Dictionary with keys:
                - status: "ok" or "error"
                - cancelled_count: Number of orders cancelled
                - message: Optional error message
                
        Raises:
            Exception: If cancellation fails
        """
        pass
    
    @abstractmethod
    async def get_recent_fills(self, limit: int = 50) -> List[Dict]:
        """
        Get recent filled orders.
        
        Args:
            limit: Maximum number of fills to return
            
        Returns:
            List of fill dictionaries with keys:
                - timestamp: Fill time (ISO format string)
                - coin/asset: Asset symbol
                - is_buy: Boolean indicating buy/sell
                - size/amount: Fill size
                - price: Fill price
                
        Raises:
            Exception: If unable to fetch fills
        """
        pass
    
    @abstractmethod
    def round_size(self, asset: str, amount: float) -> float:
        """
        Round order size to asset precision.
        
        Different assets have different precision requirements
        (e.g., BTC: 8 decimals, SOL: 9 decimals).
        
        Args:
            asset: Asset symbol
            amount: Amount to round
            
        Returns:
            Rounded amount
        """
        pass
    
    # Optional methods with default implementations
    
    async def get_open_interest(self, asset: str) -> Optional[float]:
        """
        Get open interest for asset (if supported).
        
        Only relevant for perpetual futures (Hyperliquid).
        DEXs will return None.
        
        Args:
            asset: Asset symbol
            
        Returns:
            Open interest as float, or None if not supported
        """
        return None
    
    async def get_funding_rate(self, asset: str) -> Optional[float]:
        """
        Get funding rate for asset (if supported).
        
        Only relevant for perpetual futures (Hyperliquid).
        DEXs will return None.
        
        Args:
            asset: Asset symbol
            
        Returns:
            Funding rate as float, or None if not supported
        """
        return None
