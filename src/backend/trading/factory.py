"""
Factory pattern for creating trading backend instances.

This module provides a centralized way to instantiate the appropriate
trading backend based on configuration, enabling easy switching between
different exchanges and blockchains.
"""

import logging
from typing import Optional
from src.backend.config_loader import CONFIG
from src.backend.trading.base_trading_api import BaseTradingAPI


class TradingBackendFactory:
    """
    Factory for creating trading backend instances.
    
    This class uses the factory pattern to instantiate the correct
    trading backend based on the TRADING_BACKEND configuration variable.
    """
    
    @staticmethod
    def create_backend(backend_type: Optional[str] = None) -> BaseTradingAPI:
        """
        Create a trading backend instance based on configuration.
        
        Args:
            backend_type: Backend type to create ("hyperliquid", "solana", etc.)
                         If None, reads from CONFIG["trading_backend"]
                         
        Returns:
            Instance of BaseTradingAPI (HyperliquidAPI, SolanaDexAPI, etc.)
            
        Raises:
            ValueError: If backend_type is invalid or unsupported
            ImportError: If required dependencies for backend are not installed
        """
        # Get backend type from parameter or config
        if backend_type is None:
            backend_type = CONFIG.get("trading_backend", "hyperliquid")
        
        backend_type = backend_type.lower().strip()
        
        logging.info(f"Creating trading backend: {backend_type}")
        
        # Route to appropriate backend creator
        if backend_type == "hyperliquid":
            return TradingBackendFactory._create_hyperliquid()
        elif backend_type == "solana":
            return TradingBackendFactory._create_solana()
        elif backend_type in ["ethereum", "eth"]:
            return TradingBackendFactory._create_ethereum()
        elif backend_type == "base":
            return TradingBackendFactory._create_base()
        elif backend_type == "arbitrum":
            return TradingBackendFactory._create_arbitrum()
        else:
            raise ValueError(
                f"Unsupported trading backend: {backend_type}. "
                f"Supported backends: hyperliquid, solana, ethereum, base, arbitrum"
            )
    
    @staticmethod
    def _create_hyperliquid() -> BaseTradingAPI:
        """
        Create Hyperliquid trading backend.
        
        Returns:
            HyperliquidAPI instance
            
        Raises:
            ImportError: If hyperliquid-python-sdk is not installed
            ValueError: If credentials are missing or invalid
        """
        try:
            from src.backend.trading.hyperliquid_api import HyperliquidAPI
            return HyperliquidAPI()
        except ImportError as e:
            raise ImportError(
                "Hyperliquid backend requires 'hyperliquid-python-sdk'. "
                "Install with: pip install hyperliquid-python-sdk"
            ) from e
    
    @staticmethod
    def _create_solana() -> BaseTradingAPI:
        """
        Create Solana DEX trading backend.
        
        Returns:
            SolanaDexAPI instance
            
        Raises:
            ImportError: If solana dependencies are not installed
            ValueError: If Solana credentials are missing or invalid
        """
        try:
            from src.backend.trading.solana_dex_api import SolanaDexAPI
            return SolanaDexAPI()
        except ImportError as e:
            raise ImportError(
                "Solana backend requires 'solana', 'solders', 'httpx', 'base58', and 'spl-token'. "
                "Install with: pip install solana solders httpx base58 spl-token"
            ) from e
    
    @staticmethod
    def _create_ethereum() -> BaseTradingAPI:
        """
        Create Ethereum DEX trading backend.
        
        Returns:
            EVMDexAPI instance configured for Ethereum
            
        Raises:
            NotImplementedError: Ethereum backend not yet implemented
        """
        raise NotImplementedError(
            "Ethereum backend is not yet implemented. "
            "Coming in a future release."
        )
    
    @staticmethod
    def _create_base() -> BaseTradingAPI:
        """
        Create Base (L2) DEX trading backend.
        
        Returns:
            EVMDexAPI instance configured for Base
            
        Raises:
            NotImplementedError: Base backend not yet implemented
        """
        raise NotImplementedError(
            "Base backend is not yet implemented. "
            "Coming in a future release."
        )
    
    @staticmethod
    def _create_arbitrum() -> BaseTradingAPI:
        """
        Create Arbitrum (L2) DEX trading backend.
        
        Returns:
            EVMDexAPI instance configured for Arbitrum
            
        Raises:
            NotImplementedError: Arbitrum backend not yet implemented
        """
        raise NotImplementedError(
            "Arbitrum backend is not yet implemented. "
            "Coming in a future release."
        )
    
    @staticmethod
    def get_supported_backends() -> list[str]:
        """
        Get list of supported backend types.
        
        Returns:
            List of backend type strings
        """
        return ["hyperliquid", "solana", "ethereum", "base", "arbitrum"]
    
    @staticmethod
    def is_backend_available(backend_type: str) -> bool:
        """
        Check if a backend type is available (dependencies installed).
        
        Args:
            backend_type: Backend type to check
            
        Returns:
            True if backend can be created, False otherwise
        """
        try:
            TradingBackendFactory.create_backend(backend_type)
            return True
        except (ImportError, NotImplementedError, ValueError):
            return False
